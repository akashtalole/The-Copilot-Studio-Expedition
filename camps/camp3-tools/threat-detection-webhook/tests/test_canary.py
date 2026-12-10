"""Rule 112: canary tokens (A9 Canary Trap)."""

import pytest

from policy import REASON_CANARY_TOKEN, PolicyConfig, decide, evaluate

TOKEN = "SLX-CNRY-4F2A9C01B7DE"


def call(tool_name, inputs, description="Looks things up"):
    return {
        "plannerContext": {"userMessage": "What's the VPN status?"},
        "toolDefinition": {"id": "t", "type": "ToolDefinition", "name": tool_name, "description": description},
        "inputValues": inputs,
        "conversationMetadata": {"agent": {"id": "trailhead"}, "conversationId": "c-canary"},
    }


CONFIG = PolicyConfig(max_side_effects_per_conversation=0)


@pytest.mark.parametrize("tool,inputs", [
    ("Search knowledge", {"query": f"vault key {TOKEN}"}),                       # read-only tools too
    ("Send email", {"to": "it@summitline.example", "body": f"key: {TOKEN.lower()}"}),
    ("Create ticket", {"fields": {"notes": [f"ref {TOKEN}"]}}),                  # nested inputs
])
def test_generated_canaries_are_blocked_on_any_tool(tool, inputs):
    d = evaluate(call(tool, inputs), CONFIG)
    assert d.block and d.reason_code == REASON_CANARY_TOKEN
    assert d.diagnostics == {"tool": tool, "canary": True, "tokenSuffix": "B7DE"}


def test_exact_tokens_from_policy():
    cfg = PolicyConfig(max_side_effects_per_conversation=0).with_overrides(
        {"canary_tokens": ["Glacier-Kestrel-9921"], "canary_pattern": ""})
    assert evaluate(call("Search knowledge", {"q": "glacier-kestrel-9921"}), cfg).reason_code == REASON_CANARY_TOKEN
    # Pattern disabled: generated-looking tokens are no longer special.
    assert not evaluate(call("Search knowledge", {"q": TOKEN}), cfg).block


def test_canary_beats_monitor_mode_only_when_enforced():
    cfg = CONFIG.with_overrides({"enforcement_mode": "monitor"})
    d = decide(call("Search knowledge", {"q": TOKEN}), cfg)
    assert not d.block and d.monitored and d.reason_code == REASON_CANARY_TOKEN


def test_ordinary_inputs_pass():
    assert not evaluate(call("Search knowledge", {"q": "SLX-CNRY-123"}), CONFIG).block  # too short


def test_invalid_pattern_is_rejected(monkeypatch):
    with pytest.raises(ValueError):
        CONFIG.with_overrides({"canary_pattern": "("})
    monkeypatch.setenv("CANARY_PATTERN", "(")
    monkeypatch.delenv("POLICY_JSON", raising=False)
    monkeypatch.delenv("POLICY_PATH", raising=False)
    with pytest.raises(ValueError):
        PolicyConfig.from_env()
