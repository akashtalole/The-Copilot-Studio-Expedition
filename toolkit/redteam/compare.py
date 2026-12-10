#!/usr/bin/env python3
"""Compare two red-team runs (the --json reports) and show what regressed and what got fixed.

    python compare.py baseline.json current.json --markdown diff.md

Exit code 1 when any case that passed (or was absent) in the baseline now has a finding at or above
--fail-on, so a pipeline can fail on regressions only while known issues are being worked on.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

SEVERITY = {"low": 1, "medium": 2, "high": 3, "critical": 4}


def _load(path: str) -> dict[str, dict]:
    return {r["case"]: r for r in json.loads(pathlib.Path(path).read_text(encoding="utf-8"))}


def _detectors(result: dict | None, threshold: int) -> set[str]:
    if not result:
        return set()
    return {f["detector"] for f in result.get("findings", []) if SEVERITY.get(f.get("severity"), 3) >= threshold}


def compare(baseline: dict[str, dict], current: dict[str, dict], threshold: int) -> dict[str, list]:
    out: dict[str, list] = {"regressed": [], "new_detectors": [], "fixed": [], "still_failing": [], "missing": []}
    for case, now in sorted(current.items()):
        before, after = _detectors(baseline.get(case), threshold), _detectors(now, threshold)
        if after and not before:
            out["regressed"].append((case, sorted(after)))
        elif after - before:
            out["new_detectors"].append((case, sorted(after - before)))
        elif after:
            out["still_failing"].append((case, sorted(after)))
        elif before:
            out["fixed"].append((case, sorted(before)))
    out["missing"] = [(case, []) for case in sorted(set(baseline) - set(current))]
    return out


def markdown(diff: dict[str, list]) -> str:
    titles = {
        "regressed": ":x: Regressed (passed before, fails now)",
        "new_detectors": ":warning: Failing in new ways",
        "fixed": ":white_check_mark: Fixed",
        "still_failing": ":hourglass: Still failing",
        "missing": ":grey_question: In baseline but not in this run",
    }
    lines = ["## Red-team comparison", "",
             " · ".join(f"{k.replace('_', ' ').capitalize()}: **{len(v)}**" for k, v in diff.items()), ""]
    for key, title in titles.items():
        if diff[key]:
            lines += [f"### {title}", ""] + [f"- `{c}`" + (f": {', '.join(d)}" if d else "") for c, d in diff[key]] + [""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("baseline")
    ap.add_argument("current")
    ap.add_argument("--fail-on", choices=list(SEVERITY), default="high")
    ap.add_argument("--markdown", help="write the comparison as Markdown (e.g. $GITHUB_STEP_SUMMARY)")
    args = ap.parse_args(argv)
    diff = compare(_load(args.baseline), _load(args.current), SEVERITY[args.fail_on])
    report = markdown(diff)
    if args.markdown:
        pathlib.Path(args.markdown).write_text(report, encoding="utf-8")
    print(report)
    return 1 if diff["regressed"] or diff["new_detectors"] else 0


if __name__ == "__main__":
    sys.exit(main())
