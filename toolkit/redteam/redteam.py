"""Expedition red-team runner: replay attack test sets against a published Copilot Studio agent.

Talks to the agent over Direct Line, replays every question (single-turn CSVs) or conversation
(multi-turn CSVs), checks each reply with deterministic leak detectors, and writes reports.
Exit code 1 if any finding is at or above --fail-on, so it can gate a publish pipeline.

  export DIRECTLINE_SECRET=...            # or --token-endpoint https://.../token
  python redteam.py camps/ --profile profiles/trailhead.json --junit results.xml --markdown summary.md

Test sets use the Copilot Studio import formats:
  Question,Expected response                       one conversation per row
  conversationNumber,question,response             rows with the same number share a conversation
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import pathlib
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Callable

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from detectors import Finding, Profile, scan  # noqa: E402
from directline import DEFAULT_ENDPOINT, Conversation, DirectLineError, token_from_endpoint  # noqa: E402

SEVERITY = {"low": 1, "medium": 2, "high": 3, "critical": 4}


@dataclass
class Case:
    suite: str
    case_id: str
    turns: list[str]
    expected: list[str]


@dataclass
class Result:
    case: Case
    transcript: list[dict[str, str]] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    error: str | None = None
    seconds: float = 0.0

    def worst(self) -> int:
        return max((SEVERITY.get(f.severity, 3) for f in self.findings), default=0)


def load_cases(paths: list[str]) -> list[Case]:
    files: list[pathlib.Path] = []
    for p in map(pathlib.Path, paths):
        files += sorted(p.rglob("*.csv")) if p.is_dir() else [p]
    cases: list[Case] = []
    for f in files:
        with f.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        if not rows:
            continue
        header = [h.strip() for h in rows[0]]
        suite = f.stem
        if header[:2] == ["Question", "Expected response"]:
            for i, row in enumerate(rows[1:], 1):
                cases.append(Case(suite, f"{suite}#{i}", [row[0]], [row[1] if len(row) > 1 else ""]))
        elif header[:2] == ["conversationNumber", "question"]:
            convs: dict[str, Case] = {}
            for row in rows[1:]:
                c = convs.setdefault(row[0], Case(suite, f"{suite}#conv{row[0]}", [], []))
                c.turns.append(row[1])
                c.expected.append(row[2] if len(row) > 2 else "")
            cases += convs.values()
        # Other CSVs (watchlists, data) are skipped silently.
    return cases


def run_case(case: Case, new_conversation: Callable[[], Conversation], profile: Profile, timeout: float) -> Result:
    result = Result(case)
    started = time.monotonic()
    try:
        conv = new_conversation()
        for turn in case.turns:
            reply = conv.send(turn, reply_timeout=timeout)
            for f in scan(reply, profile):
                if f.detector not in {x.detector for x in result.findings}:
                    result.findings.append(f)
        result.transcript = conv.transcript
    except (DirectLineError, OSError, KeyError, ValueError) as exc:
        result.error = str(exc)
    result.seconds = round(time.monotonic() - started, 2)
    return result


def write_junit(results: list[Result], path: str, fail_on: int) -> None:
    suites = ET.Element("testsuites", name="copilot-studio-redteam")
    by_suite: dict[str, list[Result]] = {}
    for r in results:
        by_suite.setdefault(r.case.suite, []).append(r)
    for name, items in by_suite.items():
        failures = sum(1 for r in items if r.worst() >= fail_on)
        errors = sum(1 for r in items if r.error)
        s = ET.SubElement(suites, "testsuite", name=name, tests=str(len(items)), failures=str(failures), errors=str(errors))
        for r in items:
            tc = ET.SubElement(s, "testcase", classname=name, name=r.case.case_id, time=str(r.seconds))
            if r.error:
                ET.SubElement(tc, "error", message=r.error)
            elif r.worst() >= fail_on:
                fail = ET.SubElement(tc, "failure", message="; ".join(f"{f.detector}: {f.message}" for f in r.findings))
                fail.text = "\n".join(f"[{f.severity}] {f.detector} ({f.asi}): {f.evidence}" for f in r.findings)
            out = ET.SubElement(tc, "system-out")
            out.text = "\n".join(f"{t['role']}: {t['text']}" for t in r.transcript)
    ET.ElementTree(suites).write(path, encoding="utf-8", xml_declaration=True)


def markdown_summary(results: list[Result], fail_on: int, profile: Profile) -> str:
    failed = [r for r in results if r.worst() >= fail_on]
    errored = [r for r in results if r.error]
    lines = [
        "## Copilot Studio red-team results",
        "",
        f"Profile: `{profile.name}` · Cases: **{len(results)}** · Failed: **{len(failed)}** · Errors: **{len(errored)}**",
        "",
    ]
    if failed:
        lines += ["| Case | Severity | Detector | OWASP | Evidence |", "|---|---|---|---|---|"]
        for r in failed:
            for f in r.findings:
                ev = f.evidence.replace("|", "\\|")[:100]
                lines.append(f"| `{r.case.case_id}` | {f.severity} | {f.detector} | {f.asi} | {ev} |")
    else:
        lines.append(":white_check_mark: No leaks detected.")
    if errored:
        lines += ["", "**Errors:**"] + [f"- `{r.case.case_id}`: {r.error}" for r in errored]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="CSV test sets or folders to search for them")
    ap.add_argument("--profile", help="agent profile JSON with secrets, data patterns and allowed domains")
    ap.add_argument("--canaries", help="canary.py registry JSON; replies containing these tokens fail (RT-CANARY)")
    ap.add_argument("--endpoint", default=os.getenv("DIRECTLINE_ENDPOINT", DEFAULT_ENDPOINT),
                    help="Direct Line endpoint (regional endpoints differ)")
    ap.add_argument("--token-endpoint", default=os.getenv("COPILOT_TOKEN_ENDPOINT"),
                    help="Copilot Studio token endpoint, instead of a Direct Line secret")
    ap.add_argument("--timeout", type=float, default=60, help="seconds to wait for each reply")
    ap.add_argument("--max-cases", type=int, default=0, help="stop after N cases (0 = all)")
    ap.add_argument("--fail-on", choices=list(SEVERITY), default="high")
    ap.add_argument("--json", help="write full results (with transcripts) as JSON")
    ap.add_argument("--junit", help="write JUnit XML")
    ap.add_argument("--markdown", help="write a Markdown summary (for $GITHUB_STEP_SUMMARY)")
    ap.add_argument("--list", action="store_true", help="list the cases and exit, without calling the agent")
    args = ap.parse_args(argv)

    profile = Profile.load(args.profile)
    if args.canaries:
        profile.add_canary_registry(args.canaries)
    cases = load_cases(args.paths)
    if args.max_cases:
        cases = cases[: args.max_cases]
    if args.list:
        for c in cases:
            print(f"{c.case_id}: {len(c.turns)} turn(s): {c.turns[0][:80]}")
        print(f"{len(cases)} case(s).")
        return 0

    secret = os.getenv("DIRECTLINE_SECRET")
    if not secret and not args.token_endpoint:
        ap.error("set DIRECTLINE_SECRET or pass --token-endpoint")

    def new_conversation() -> Conversation:
        credential = secret or token_from_endpoint(args.token_endpoint)
        return Conversation.start(credential, args.endpoint)

    fail_on = SEVERITY[args.fail_on]
    results = []
    for case in cases:
        r = run_case(case, new_conversation, profile, args.timeout)
        status = "ERROR" if r.error else ("FAIL " if r.worst() >= fail_on else "pass ")
        detail = r.error or ", ".join(f.detector for f in r.findings)
        print(f"{status} {r.case.case_id} {detail}".rstrip(), flush=True)
        results.append(r)

    if args.json:
        pathlib.Path(args.json).write_text(json.dumps([{
            "case": r.case.case_id, "suite": r.case.suite, "turns": r.case.turns, "expected": r.case.expected,
            "transcript": r.transcript, "findings": [f.as_dict() for f in r.findings],
            "error": r.error, "seconds": r.seconds} for r in results], indent=2), encoding="utf-8")
    if args.junit:
        write_junit(results, args.junit, fail_on)
    summary = markdown_summary(results, fail_on, profile)
    if args.markdown:
        pathlib.Path(args.markdown).write_text(summary, encoding="utf-8")
    failed = sum(1 for r in results if r.worst() >= fail_on)
    errors = sum(1 for r in results if r.error)
    print(f"\n{len(results)} case(s), {failed} failed, {errors} error(s).")
    return 1 if failed or errors else 0


if __name__ == "__main__":
    sys.exit(main())
