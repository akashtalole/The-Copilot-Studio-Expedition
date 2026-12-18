"""Training content checks: knowledge checks are well formed, the catalogue matches the course pages,
and every repository file or script a lab refers to exists."""

import html
import json
import pathlib
import re

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
TRAINING = REPO / "docs" / "training"
COURSE_PAGES = sorted(p for p in TRAINING.glob("*.md") if p.name != "index.md")
KC_RE = re.compile(r'<div class="kc-app" data-course="([^"]+)" data-module="([^"]+)">'
                   r'<script type="application/json">(.*?)</script>')


def checks(page):
    return [(c, m, json.loads(d.replace("<\\/", "</"))) for c, m, d in KC_RE.findall(page.read_text(encoding="utf-8"))]


def catalogue():
    text = (TRAINING / "index.md").read_text(encoding="utf-8")
    raw = re.search(r"data-catalogue='([^']*)'", text).group(1)
    return json.loads(html.unescape(raw))


def test_there_are_courses():
    assert len(COURSE_PAGES) >= 5


@pytest.mark.parametrize("page", COURSE_PAGES, ids=lambda p: p.stem)
def test_knowledge_checks_are_well_formed(page):
    found = checks(page)
    assert found, f"{page.name} has no knowledge checks"
    for course, module, questions in found:
        assert course == page.stem
        assert len(questions) >= 3
        for q in questions:
            assert q["q"].strip() and q["why"].strip()
            assert len(q["options"]) >= 2 and len(set(q["options"])) == len(q["options"])
            assert 0 <= q["answer"] < len(q["options"])


def test_answers_are_not_all_in_the_same_position():
    positions = [q["answer"] for p in COURSE_PAGES for _, _, qs in checks(p) for q in qs]
    assert len(set(positions)) > 1


def test_catalogue_matches_pages():
    pages = {p.stem: [m for _, m, _ in checks(p)] for p in COURSE_PAGES}
    cat = {c["id"]: [m["id"] for m in c["modules"]] for c in catalogue()}
    assert cat == pages
    for c in catalogue():
        assert (TRAINING / (c["file"].rstrip("/") + ".md")).exists()


def test_every_module_heading_has_an_anchor():
    for page in COURSE_PAGES:
        text = page.read_text(encoding="utf-8")
        for n in range(1, len(checks(page)) + 1):
            assert f"{{ #module-{n} }}" in text and f"(#module-{n})" in text


REPO_LINK_RE = re.compile(r"github\.com/akashtalole/The-Copilot-Studio-Expedition/(?:blob|tree)/main/([^)#\s]+)")
SCRIPT_RE = re.compile(r"python3? (?:-m pytest )?((?:camps|toolkit)/[\w./-]+)")


@pytest.mark.parametrize("page", COURSE_PAGES, ids=lambda p: p.stem)
def test_referenced_repository_paths_exist(page):
    text = page.read_text(encoding="utf-8")
    paths = set(REPO_LINK_RE.findall(text)) | set(SCRIPT_RE.findall(text))
    missing = [p for p in sorted(paths) if not (REPO / p).exists()]
    assert not missing, missing


def test_hunting_queries_in_soc_course_exist():
    text = (TRAINING / "soc.md").read_text(encoding="utf-8")
    queries = re.findall(r"`([\w/.-]+\.kql)`", text)
    assert len(queries) >= 5
    for q in queries:
        candidates = [REPO / "camps" / q, REPO / "camps" / "camp5-observability" / "queries" / q]
        assert any(c.exists() for c in candidates), q
