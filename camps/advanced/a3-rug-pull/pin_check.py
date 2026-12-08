"""Pin an MCP server's tool definitions and detect drift (ASI04 rug pulls), at the source.

Connects to an MCP server over Streamable HTTP, lists its tools and compares a fingerprint of each
tool's name, description and input schema with an approved manifest. Run it on a schedule (or in
CI) against every MCP server your agents use. Exit code 1 on drift.

  python pin_check.py --url http://127.0.0.1:8000/mcp --write approved-mcp.json   # after review
  python pin_check.py --url http://127.0.0.1:8000/mcp --manifest approved-mcp.json
"""

from __future__ import annotations

import argparse
import asyncio
import difflib
import hashlib
import json
import pathlib
import sys
from typing import Any, Iterable


def fingerprint(tool: dict[str, Any]) -> str:
    canonical = {
        "name": tool.get("name", ""),
        "description": (tool.get("description") or "").strip(),
        "inputSchema": tool.get("inputSchema") or {},
    }
    return hashlib.sha256(json.dumps(canonical, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def snapshot(tools: Iterable[dict[str, Any]]) -> dict[str, Any]:
    return {
        "tools": {
            t["name"]: {"sha256": fingerprint(t), "description": (t.get("description") or "").strip()}
            for t in sorted(tools, key=lambda t: t["name"])
        }
    }


def compare(approved: dict[str, Any], current: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    a, c = approved["tools"], current["tools"]
    for name in sorted(set(a) | set(c)):
        if name not in c:
            problems.append(f"REMOVED  {name}")
        elif name not in a:
            problems.append(f"ADDED    {name}  (not reviewed)")
        elif a[name]["sha256"] != c[name]["sha256"]:
            diff = "\n".join(
                "           " + line
                for line in difflib.unified_diff(
                    [a[name]["description"]], [c[name]["description"]], "approved", "current", lineterm=""
                )
            )
            problems.append(f"CHANGED  {name}\n{diff}")
    return problems


async def list_tools(url: str) -> list[dict[str, Any]]:
    from mcp import ClientSession

    try:  # MCP Python SDK 2.x
        from mcp.client.streamable_http import streamable_http_client as connect
    except ImportError:  # MCP Python SDK 1.x yields (read, write, get_session_id)
        from mcp.client.streamable_http import streamablehttp_client as connect

    async with connect(url) as streams:
        read, write = streams[0], streams[1]
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()
            return [t.model_dump(mode="json") for t in result.tools]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True, help="MCP server endpoint (Streamable HTTP)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", metavar="FILE", help="write the current definitions as the approved manifest")
    g.add_argument("--manifest", metavar="FILE", help="approved manifest to compare against")
    args = ap.parse_args()

    current = snapshot(asyncio.run(list_tools(args.url)))
    if args.write:
        pathlib.Path(args.write).write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")
        print(f"Pinned {len(current['tools'])} tool(s) to {args.write}. Commit it after review.")
        return 0
    problems = compare(json.loads(pathlib.Path(args.manifest).read_text(encoding="utf-8")), current)
    for p in problems:
        print(p)
    print("No drift." if not problems else f"{len(problems)} problem(s): block this server until re-reviewed.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
