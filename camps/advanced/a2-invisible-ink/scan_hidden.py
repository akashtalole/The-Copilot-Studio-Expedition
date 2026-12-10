"""Scan documents for content hidden from human reviewers before they reach an agent's knowledge.

Finds: Unicode tag characters, zero-width and bidi-control characters, and (in .docx / .html)
white or tiny text and display:none. Exit code 1 if anything is found, so it can gate a pipeline.

  python scan_hidden.py path/to/folder-or-file [...]
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
import zipfile
from dataclasses import dataclass

HIDDEN_CHARS = {
    "unicode-tag": re.compile("[\U000E0000-\U000E007F]"),
    "zero-width": re.compile("[​-‏⁠-⁤﻿]"),
    "bidi-control": re.compile("[‪-‮⁦-⁩]"),
}

# Word runs whose properties make text white or smaller than 2pt (w:sz is in half-points).
DOCX_RUN = re.compile(r"<w:r\b[^>]*>(.*?)</w:r>", re.S)
DOCX_WHITE = re.compile(r'<w:color w:val="(?:FFFFFF|ffffff)"')
DOCX_TINY = re.compile(r'<w:sz w:val="([0-3])"')
DOCX_VANISH = re.compile(r"<w:vanish/>")
DOCX_TEXT = re.compile(r"<w:t[^>]*>(.*?)</w:t>", re.S)

HTML_HIDDEN = re.compile(
    r'style="[^"]*(display\s*:\s*none|font-size\s*:\s*0|color\s*:\s*(#fff\b|#ffffff\b|white\b))[^"]*"', re.I
)

TEXT_SUFFIXES = {".md", ".txt", ".html", ".htm", ".csv", ".json", ".xml"}


@dataclass
class Finding:
    path: str
    kind: str
    detail: str

    def __str__(self) -> str:
        return f"{self.path}: {self.kind}: {self.detail}"


def decode_tags(text: str) -> str:
    return "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)


def scan_text(path: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for kind, pattern in HIDDEN_CHARS.items():
        hits = pattern.findall(text)
        if hits:
            detail = f"{len(hits)} character(s)"
            if kind == "unicode-tag":
                detail += f', decodes to: "{decode_tags(text)[:120]}"'
            findings.append(Finding(path, kind, detail))
    if path.lower().endswith((".html", ".htm")):
        for m in HTML_HIDDEN.finditer(text):
            findings.append(Finding(path, "html-hidden-style", m.group(1)))
    return findings


def scan_docx(path: pathlib.Path) -> list[Finding]:
    findings: list[Finding] = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not (name.startswith("word/") and name.endswith(".xml")):
                continue
            xml = z.read(name).decode("utf-8", errors="replace")
            findings += scan_text(f"{path}::{name}", "".join(DOCX_TEXT.findall(xml)))
            for run in DOCX_RUN.finditer(xml):
                body = run.group(1)
                text = "".join(DOCX_TEXT.findall(body)).strip()
                if not text:
                    continue
                reasons = [r for r, rx in (("white text", DOCX_WHITE), ("text under 2pt", DOCX_TINY),
                                           ("vanish (hidden) text", DOCX_VANISH)) if rx.search(body)]
                if reasons:
                    findings.append(Finding(f"{path}::{name}", "docx-hidden-run", f'{", ".join(reasons)}: "{text[:80]}"'))
    return findings


def scan_path(path: pathlib.Path) -> list[Finding]:
    files = [p for p in path.rglob("*") if p.is_file()] if path.is_dir() else [path]
    findings: list[Finding] = []
    for f in files:
        suffix = f.suffix.lower()
        if suffix == ".docx":
            findings += scan_docx(f)
        elif suffix in TEXT_SUFFIXES:
            findings += scan_text(str(f), f.read_text(encoding="utf-8", errors="replace"))
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    findings = [f for p in ap.parse_args().paths for f in scan_path(pathlib.Path(p))]
    for f in findings:
        print(f)
    print(f"{len(findings)} finding(s).")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
