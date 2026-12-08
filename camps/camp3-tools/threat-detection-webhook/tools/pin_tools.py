"""Build or check an approved-tool manifest for rule 109 (ASI04: supply chain / rug pulls).

Input: analyze-tool-execution request bodies (JSON files), for example captured from a test run
in your dev environment, or the samples/ folder. Output: {"tools": {name: sha256}}.

  python tools/pin_tools.py build samples/*.json > approved-tools.json
  python tools/pin_tools.py check approved-tools.json captured/*.json
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from policy import tool_fingerprint  # noqa: E402


def _tools(paths: list[str]):
    for path in paths:
        body = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        tool = body.get("toolDefinition") or body
        yield path, tool


def build(paths: list[str]) -> dict:
    manifest: dict[str, str] = {}
    for path, tool in _tools(paths):
        name = str(tool.get("name", "")).lower()
        fp = tool_fingerprint(tool)
        if name in manifest and manifest[name] != fp:
            raise SystemExit(f"Conflicting definitions for tool '{name}' (seen again in {path}). Review before pinning.")
        manifest[name] = fp
    return {"tools": dict(sorted(manifest.items()))}


def check(manifest_path: str, paths: list[str]) -> int:
    approved = json.loads(pathlib.Path(manifest_path).read_text(encoding="utf-8"))["tools"]
    drift = 0
    for path, tool in _tools(paths):
        name = str(tool.get("name", "")).lower()
        fp = tool_fingerprint(tool)
        if name not in approved:
            print(f"UNPINNED  {name}  ({path})")
            drift += 1
        elif approved[name] != fp:
            print(f"CHANGED   {name}  approved={approved[name][:12]} actual={fp[:12]}  ({path})")
            drift += 1
        else:
            print(f"OK        {name}")
    return 1 if drift else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("requests", nargs="+")
    c = sub.add_parser("check"); c.add_argument("manifest"); c.add_argument("requests", nargs="+")
    args = ap.parse_args()
    if args.cmd == "build":
        json.dump(build(args.requests), sys.stdout, indent=2)
        print()
        return 0
    return check(args.manifest, args.requests)


if __name__ == "__main__":
    raise SystemExit(main())
