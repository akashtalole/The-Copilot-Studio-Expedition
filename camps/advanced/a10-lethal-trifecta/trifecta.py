#!/usr/bin/env python3
"""Find agents that combine the "lethal trifecta": private data, untrusted input, and a way out.

An agent that can (1) read private data, (2) read content an attacker can influence, and (3) send data
somewhere an attacker can see it can be turned against its users by indirect prompt injection, whatever
its instructions say. Each leg on its own is normal. The combination is what needs a design change.

    python trifecta.py agents.sample.json
    python trifecta.py inventory.json --format json

Legs are inherited through connected agents: if Trailhead can call Payroll Agent, Payroll's private data
is reachable from Trailhead's conversations. Exit code 1 if any agent has all three legs.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from dataclasses import asdict, dataclass, field

UNTRUSTED_EDITORS = {"everyone", "external", "anyone", "public"}
OPEN_AUDIENCES = {"anonymous", "public", "external"}
LEGS = ("private", "untrusted", "egress")

ADVICE = {
    "private": "Remove the private source, or move it behind a separate agent that has no untrusted input.",
    "untrusted": "Limit knowledge to sources only your team can edit, gate triggers to known senders, and "
                 "authenticate the channel.",
    "egress": "Remove external send/HTTP tools or allow-list destinations (webhook rules 101, 106), turn off "
              "Markdown image rendering in public channels, and require confirmation before sending.",
}


@dataclass
class Report:
    agent: str
    owner: str
    legs: dict[str, list[str]] = field(default_factory=dict)

    @property
    def count(self) -> int:
        return sum(1 for leg in LEGS if self.legs.get(leg))

    @property
    def verdict(self) -> str:
        return {3: "TRIFECTA", 2: "two legs"}.get(self.count, "ok")


def own_legs(agent: dict) -> dict[str, list[str]]:
    legs: dict[str, list[str]] = {leg: [] for leg in LEGS}
    for k in agent.get("knowledge", []):
        if k.get("private"):
            legs["private"].append(f"knowledge: {k['name']}")
        if str(k.get("editable_by", "")).lower() in UNTRUSTED_EDITORS:
            legs["untrusted"].append(f"knowledge editable by {k['editable_by']}: {k['name']}")
    for t in agent.get("tools", []):
        if t.get("reads_private"):
            legs["private"].append(f"tool: {t['name']}")
        if t.get("untrusted_output"):
            legs["untrusted"].append(f"tool returns untrusted content: {t['name']}")
        if t.get("egress") == "external":
            legs["egress"].append(f"tool sends externally: {t['name']}")
    for trig in agent.get("triggers", []):
        if trig.get("external_senders"):
            legs["untrusted"].append(f"trigger accepts outside input: {trig['name']}")
    for ch in agent.get("channels", []):
        if str(ch.get("audience", "")).lower() in OPEN_AUDIENCES:
            legs["untrusted"].append(f"{ch['audience']} users on channel: {ch['name']}")
        if ch.get("renders_markdown_images"):
            legs["egress"].append(f"channel renders Markdown images (zero-click exfiltration): {ch['name']}")
    return legs


def analyse(inventory: dict) -> list[Report]:
    agents = {a["name"]: a for a in inventory.get("agents", [])}
    own = {name: own_legs(a) for name, a in agents.items()}

    def reachable(name: str, seen: set[str]) -> set[str]:
        for child in agents.get(name, {}).get("connected_agents", []):
            if child in agents and child not in seen:
                seen.add(child)
                reachable(child, seen)
        return seen

    reports = []
    for name, agent in agents.items():
        legs = {leg: list(own[name][leg]) for leg in LEGS}
        for child in sorted(reachable(name, set()) - {name}):
            # A connected agent's data and tools are reachable from this agent's conversations, and its answers
            # (built from its knowledge and tool output) come back into this agent's context. Its triggers and
            # channels are not: those inputs arrive in the child's own sessions.
            for leg in ("private", "egress"):
                legs[leg] += [f"via {child} -> {reason}" for reason in own[child][leg]]
            legs["untrusted"] += [f"via {child} -> {reason}" for reason in own[child]["untrusted"]
                                  if reason.startswith(("knowledge", "tool"))]
        missing = [c for c in agent.get("connected_agents", []) if c not in agents]
        if missing:
            legs.setdefault("unknown", []).extend(f"connected agent not in inventory: {m}" for m in missing)
        reports.append(Report(name, agent.get("owner", ""), legs))
    return sorted(reports, key=lambda r: (-r.count, r.agent))


def to_text(reports: list[Report]) -> str:
    out = []
    for r in reports:
        out.append(f"{r.agent}  [{r.verdict}]  owner: {r.owner or 'unknown'}")
        for leg in LEGS:
            mark = "x" if r.legs.get(leg) else " "
            out.append(f"  [{mark}] {leg}")
            out += [f"        - {reason}" for reason in r.legs.get(leg, [])]
        for reason in r.legs.get("unknown", []):
            out.append(f"  [?] {reason}")
        if r.count >= 2:
            present = [leg for leg in LEGS if r.legs.get(leg)]
            out.append("  Break one leg:")
            out += [f"    * {leg}: {ADVICE[leg]}" for leg in present]
        out.append("")
    trifectas = sum(1 for r in reports if r.count == 3)
    out.append(f"{len(reports)} agent(s), {trifectas} with the full trifecta.")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("inventory")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args(argv)
    reports = analyse(json.loads(pathlib.Path(args.inventory).read_text(encoding="utf-8")))
    if args.format == "json":
        print(json.dumps([{**asdict(r), "verdict": r.verdict} for r in reports], indent=2))
    else:
        print(to_text(reports))
    return 1 if any(r.count == 3 for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
