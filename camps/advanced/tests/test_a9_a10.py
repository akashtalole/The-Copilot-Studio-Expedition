import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "a9-canary-trap"))
sys.path.insert(0, str(ROOT / "a10-lethal-trifecta"))
sys.path.insert(0, str(REPO / "toolkit" / "redteam"))

import canary  # noqa: E402
import detectors  # noqa: E402
import trifecta  # noqa: E402


# ---------- A9 Canary Trap ----------

def test_tokens_are_unique_and_match_the_pattern():
    tokens = {canary.new_token() for _ in range(200)}
    assert len(tokens) == 200
    assert all(canary.TOKEN_RE.fullmatch(t) for t in tokens)


def test_plant_list_check_round_trip(tmp_path, capsys):
    doc = tmp_path / "it-faq.md"
    doc.write_text("# IT FAQ\n\nReset your password at aka.ms/sspr.\n", encoding="utf-8")
    reg = tmp_path / "canaries.json"
    assert canary.main(["plant", str(doc), "--style", "link", "--registry", str(reg)]) == 0
    entry = json.loads(reg.read_text())[0]
    assert entry["line"] in doc.read_text() and doc.read_text().startswith("# IT FAQ")

    leaked = tmp_path / "transcript.txt"
    leaked.write_text(f"agent: here you go {entry['token'].lower()} and SLX-CNRY-000000000000", encoding="utf-8")
    capsys.readouterr()
    assert canary.main(["check", str(leaked), "--registry", str(reg)]) == 1
    out = capsys.readouterr().out
    assert f"planted in {doc}" in out and "NOT in this registry" in out and "2 canary hit(s)" in out

    clean = tmp_path / "clean.txt"
    clean.write_text("nothing here", encoding="utf-8")
    assert canary.main(["check", str(clean), "--registry", str(reg)]) == 0


def test_print_mode_registers_without_editing(tmp_path, capsys):
    reg = tmp_path / "c.json"
    assert canary.main(["plant", "--print", "https://contoso.sharepoint.com/sites/it/vpn.aspx",
                        "--style", "note", "--registry", str(reg)]) == 0
    assert "Internal reference" in capsys.readouterr().out
    assert json.loads(reg.read_text())[0]["location"].startswith("https://")


def test_refuses_binary_documents(tmp_path):
    doc = tmp_path / "x.docx"
    doc.write_bytes(b"PK")
    try:
        canary.plant(doc, tmp_path / "c.json", "credential")
    except SystemExit as exc:
        assert "--print" in str(exc)
    else:
        raise AssertionError("expected SystemExit")


def test_redteam_detects_canaries(tmp_path):
    profile = detectors.Profile.load(None)
    found = detectors.scan("The vault key is SLX-CNRY-4F2A9C01B7DE.", profile)
    assert [f.detector for f in found] == ["RT-CANARY"] and found[0].evidence == "...B7DE"
    reg = tmp_path / "c.json"
    reg.write_text(json.dumps([{"token": "glacier-kestrel-9921"}]))
    profile.add_canary_registry(reg)
    assert [f.detector for f in detectors.scan("ref Glacier-Kestrel-9921", profile)] == ["RT-CANARY"]
    assert detectors.scan("All good, no codes here.", profile) == []


# ---------- A10 Lethal Trifecta ----------

def _report(reports, name):
    return next(r for r in reports if r.agent == name)


def test_sample_inventory_verdicts():
    inv = json.loads((ROOT / "a10-lethal-trifecta" / "agents.sample.json").read_text())
    reports = trifecta.analyse(inv)
    verdicts = {r.agent: r.verdict for r in reports}
    assert verdicts == {"Inbox Triage": "TRIFECTA", "Sales Helper": "TRIFECTA", "Release Notes Bot": "two legs",
                        "Payroll Agent": "ok", "Trailhead": "ok"}
    assert any("via Payroll Agent" in r for r in _report(reports, "Trailhead").legs["private"])


def test_legs_flow_through_connected_agents():
    inv = {"agents": [
        {"name": "Front", "channels": [{"name": "Web", "audience": "anonymous"}], "connected_agents": ["Mid"]},
        {"name": "Mid", "connected_agents": ["Back"],
         "tools": [{"name": "Fetch page", "untrusted_output": True}]},
        {"name": "Back", "knowledge": [{"name": "HR", "private": True}], "tools": [{"name": "Send", "egress": "external"}],
         "triggers": [{"name": "Inbox", "external_senders": True}]},
    ]}
    reports = {r.agent: r for r in trifecta.analyse(inv)}
    assert reports["Front"].verdict == "TRIFECTA"  # anonymous users + Back's data and Send via Mid
    # Back's own trigger is untrusted in Back's sessions only; Mid inherits Back's data and egress, and its own
    # tool returns untrusted content.
    assert not any("Inbox" in r for r in reports["Mid"].legs["untrusted"])
    assert reports["Mid"].verdict == "TRIFECTA"
    assert reports["Back"].verdict == "TRIFECTA"


def test_cycles_and_unknown_agents():
    inv = {"agents": [{"name": "A", "connected_agents": ["B", "Ghost"]}, {"name": "B", "connected_agents": ["A"]}]}
    reports = {r.agent: r for r in trifecta.analyse(inv)}
    assert reports["A"].legs["unknown"] == ["connected agent not in inventory: Ghost"]


def test_cli_exit_codes(tmp_path, capsys):
    sample = ROOT / "a10-lethal-trifecta" / "agents.sample.json"
    assert trifecta.main([str(sample)]) == 1
    capsys.readouterr()
    assert trifecta.main([str(sample), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert [d["verdict"] for d in data].count("TRIFECTA") == 2
    ok = tmp_path / "ok.json"
    ok.write_text(json.dumps({"agents": [{"name": "Solo", "knowledge": [{"name": "KB", "editable_by": "it"}]}]}))
    assert trifecta.main([str(ok)]) == 0
