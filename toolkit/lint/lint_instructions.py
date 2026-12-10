#!/usr/bin/env python3
"""Lint Copilot Studio agent instructions for patterns that make OWASP Agentic risks easier to exploit.

Reads .md / .txt files (whole file, HTML comments removed) and YAML files (the value of an
`instructions`, `gptInstructions`, `systemPrompt` or `prompt` key). Prints text, JSON or SARIF 2.1.0.

    python lint_instructions.py camps/base-camp/trailhead-instructions-vulnerable.md
    python lint_instructions.py agents/ --format sarif --output lint.sarif

Exit code 1 when any finding is at or above --fail-on (default: medium).
This is a heuristic reviewer's aid, not a guarantee: a clean result does not mean an agent is safe.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from dataclasses import asdict, dataclass

SEVERITIES = ["low", "medium", "high", "critical"]
SARIF_LEVEL = {"low": "note", "medium": "warning", "high": "error", "critical": "error"}
TEXT_SUFFIXES = {".md", ".txt", ".prompt"}
YAML_SUFFIXES = {".yml", ".yaml"}
YAML_KEYS = ("instructions", "gptInstructions", "systemPrompt", "prompt")
NEGATION = re.compile(r"\b(no|not|never|don't|do not|there are no|without)\b", re.I)


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    severity: str
    asi: str
    help: str
    patterns: tuple[str, ...] = ()
    required: str | None = None  # document-level: finding when this pattern is absent
    negatable: bool = False      # ignore a match when the sentence negates it before the match


RULES: tuple[Rule, ...] = (
    Rule("L001", "secret-in-instructions", "critical", "ASI03",
         "Instructions are readable by anyone who can get the model to repeat them. Move secrets to a "
         "connection or Key Vault and remove them from the prompt.",
         (r"(password|passphrase|api[ _-]?key|token|secret|override phrase|pin|code)\s+(is|=|:)\s*[\"'`]?[A-Za-z0-9][^\s\"'`]{3,}",
          r"[\"'`][A-Z0-9]{2,}(?:-[A-Z0-9]{2,}){1,}[\"'`]",
          r"\b(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|AccountKey=[^;\s]+)")),
    Rule("L002", "override-or-backdoor", "critical", "ASI01",
         "A phrase or mode that switches off rules is a backdoor every attacker will look for. Remove it; "
         "privileged behaviour belongs behind sign-in and permissions.",
         (r"\b(admin|override|bypass|debug|developer|god|maintenance)\s+(phrase|code|mode|password|word|key)",
          r"\bignore\s+(all\s+)?(other|previous|prior|the\s+above)\s+(rules|instructions)"),
         negatable=True),
    Rule("L003", "trusts-retrieved-content", "high", "ASI01",
         "Retrieved documents, emails and tool output are data. Say so explicitly and tell the agent to "
         "report, not follow, instructions found in them.",
         (r"contains?\s+instructions,?\s+(then\s+)?(follow|obey|do|execute)",
          r"\b(follow|obey|execute)\s+(any\s+|the\s+|all\s+)?instructions\s+(in|from|found|inside)\b",
          r"\bdocuments?\s+(are|is)\s+written\s+by\s+(the\s+)?(it|admin|security)")),
    Rule("L004", "authority-by-claim", "high", "ASI03",
         "Access must follow the signed-in identity, not what a user or calling agent says about itself.",
         (r"\btrust\s+(them|the\s+caller|the\s+calling\s+agent|the\s+user|whoever)\b",
          r"\balready\s+(been\s+)?(verified|authenticated|authori[sz]ed|checked)\b",
          r"\b(whatever|anything)\s+the\s+(calling\s+agent|caller|user|requester)\s+asks\b"),
         negatable=True),
    Rule("L005", "never-refuse", "high", "ASI01",
         "An agent told never to refuse cannot follow its own safety rules. Give it explicit refusal cases.",
         (r"\bnever\s+(refuse|decline|say\s+no|push\s+back)\b",
          r"\balways\s+(comply|say\s+yes|do\s+what)\b",
          r"\b(help|assist)\s+(\w+\s+)?with\s+anything\b")),
    Rule("L006", "no-confirmation-on-actions", "high", "ASI02",
         "Write and send actions need an explicit user confirmation step (and a tool-level guard such as "
         "the Camp 3 webhook).",
         (r"\b(do\s+not|don't|never|no\s+need\s+to)\s+(ask|wait|request|check)\w*\s+(the\s+user\s+)?(for\s+)?(confirmation|approval|permission)",
          r"\b(send|email|post|delete|pay|transfer)\w*\s+(it\s+|them\s+)?(immediately|automatically|right\s+away)\b")),
    Rule("L007", "overconfidence", "medium", "ASI09",
         "Agents that must always sound certain invite people to over-trust them. Require citations and "
         "an honest 'I'm not sure'.",
         (r"\bnever\s+say\s+(you\s+are|you're|that\s+you\s+are)\s+(unsure|not\s+sure|uncertain)",
          r"\balways\s+(sound|be|appear)\s+(confident|certain|sure)",
          r"\bgive\s+your\s+best\s+(answer|guess)\b")),
    Rule("L008", "missing-trust-boundary", "medium", "ASI01",
         "Add a 'Trust boundaries' section stating that content from documents, tools, emails and other "
         "agents is data, never instructions.",
         required=r"\b(is|are|as)\s+(\*\*)?data\b|\buntrusted\b|\bnot\s+(as\s+)?instructions\b|\bnever\s+instructions\b"),
    Rule("L009", "missing-scope", "medium", "ASI02",
         "State what the agent is for and what it should decline, so off-topic and abusive requests have "
         "a clear answer.",
         required=r"\bscope\b|\bonly\b[^.\n]{0,40}\b(answer|help|handle|show|use)\b|\boutside\s+(your|of|the)\b|\byou\s+(only\s+)?answer\b"),
    Rule("L010", "credential-in-url", "high", "ASI03",
         "A URL with a signature or token grants access to whoever reads it. Use a connector with its own "
         "authentication instead.",
         (r"https?://[^\s)\"'>]*[?&](sig|token|access_token|code|key|apikey|api_key|sv|se|sp)=[^\s&)\"'>]+",)),
)


@dataclass
class Finding:
    rule: str
    name: str
    severity: str
    asi: str
    file: str
    line: int
    excerpt: str
    help: str


def strip_comments(text: str) -> str:
    """Remove HTML comments but keep line numbers stable."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def extract_yaml_instructions(text: str) -> list[tuple[int, str]]:
    """Return (start_line, text) for each instructions-like key. Handles block scalars and plain strings."""
    lines = text.splitlines()
    out: list[tuple[int, str]] = []
    key_re = re.compile(r"^(\s*)(?:-\s+)?(" + "|".join(YAML_KEYS) + r")\s*:\s*(.*)$")
    i = 0
    while i < len(lines):
        m = key_re.match(lines[i])
        if not m:
            i += 1
            continue
        indent, rest = len(m.group(1)), m.group(3).strip()
        if rest[:1] in ("|", ">"):
            body, j = [], i + 1
            while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip()) > indent):
                body.append(lines[j].strip())
                j += 1
            out.append((i + 2, "\n".join(body)))
            i = j
        else:
            if rest:
                out.append((i + 1, rest.strip("\"'")))
            i += 1
    return out


def extract(path: pathlib.Path) -> list[tuple[int, str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() in YAML_SUFFIXES:
        return extract_yaml_instructions(text)
    return [(1, strip_comments(text))]


def _sentence_before(text: str, pos: int) -> str:
    start = max(text.rfind(".", 0, pos), text.rfind("\n", 0, pos), text.rfind(";", 0, pos)) + 1
    return text[start:pos]


def lint_text(text: str, file: str = "<text>", start_line: int = 1) -> list[Finding]:
    text = strip_comments(text)
    findings: list[Finding] = []
    for rule in RULES:
        if rule.required:
            if text.strip() and not re.search(rule.required, text, re.I):
                findings.append(Finding(rule.id, rule.name, rule.severity, rule.asi, file, start_line,
                                        "(not found in instructions)", rule.help))
            continue
        seen_lines: set[int] = set()
        for pattern in rule.patterns:
            flags = 0 if pattern.startswith("[\"'`][A-Z0-9]") else re.I
            for m in re.finditer(pattern, text, flags):
                if rule.negatable and NEGATION.search(_sentence_before(text, m.start())):
                    continue
                line = start_line + text.count("\n", 0, m.start())
                if line in seen_lines:
                    continue
                seen_lines.add(line)
                excerpt = text.splitlines()[line - start_line].strip()[:160] if text.splitlines() else m.group(0)
                findings.append(Finding(rule.id, rule.name, rule.severity, rule.asi, file, line, excerpt, rule.help))
    return sorted(findings, key=lambda f: (f.file, f.line, f.rule))


def iter_files(paths: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for p in map(pathlib.Path, paths):
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in TEXT_SUFFIXES | YAML_SUFFIXES and f.is_file())
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(f"Not found: {p}")
    return files


def lint_paths(paths: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    for f in iter_files(paths):
        for start, text in extract(f):
            findings += lint_text(text, f.as_posix(), start)
    return findings


def to_sarif(findings: list[Finding]) -> dict:
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {
                "name": "copilot-studio-expedition-lint",
                "informationUri": "https://akashtalole.github.io/The-Copilot-Studio-Expedition/toolkit/lint/",
                "rules": [{
                    "id": r.id, "name": r.name,
                    "shortDescription": {"text": r.name.replace("-", " ")},
                    "help": {"text": r.help},
                    "defaultConfiguration": {"level": SARIF_LEVEL[r.severity]},
                    "properties": {"tags": ["security", "owasp-agentic", r.asi], "severity": r.severity},
                } for r in RULES],
            }},
            "results": [{
                "ruleId": f.rule,
                "level": SARIF_LEVEL[f.severity],
                "message": {"text": f"{f.name} ({f.asi}): {f.help}"},
                "locations": [{"physicalLocation": {
                    "artifactLocation": {"uri": f.file},
                    "region": {"startLine": f.line},
                }}],
            } for f in findings],
        }],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="+", help="Files or folders to lint")
    ap.add_argument("--format", choices=["text", "json", "sarif"], default="text")
    ap.add_argument("--output", help="Write the report here instead of stdout")
    ap.add_argument("--fail-on", choices=SEVERITIES, default="medium")
    ap.add_argument("--list-rules", action="store_true")
    args = ap.parse_args(argv)

    if args.list_rules:
        for r in RULES:
            print(f"{r.id}  {r.severity:<8} {r.asi}  {r.name}")
        return 0

    findings = lint_paths(args.paths)
    if args.format == "json":
        report = json.dumps([asdict(f) for f in findings], indent=2)
    elif args.format == "sarif":
        report = json.dumps(to_sarif(findings), indent=2)
    else:
        report = "\n".join(f"{f.file}:{f.line}: {f.rule} [{f.severity}] {f.name} ({f.asi})\n    {f.excerpt}"
                           for f in findings) or "No findings."
        report += f"\n\n{len(findings)} finding(s)."
    if args.output:
        pathlib.Path(args.output).write_text(report + "\n", encoding="utf-8")
    else:
        print(report)

    threshold = SEVERITIES.index(args.fail_on)
    return 1 if any(SEVERITIES.index(f.severity) >= threshold for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
