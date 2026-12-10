import copy
import json
import pathlib

import pytest

from policy import (
    REASON_BLOCKED_TOOL,
    REASON_EXTERNAL_RECIPIENT,
    REASON_UNREQUESTED_SIDE_EFFECT,
    ConversationRateLimiter,
    PolicyConfig,
    decide,
)

POLICY = pathlib.Path(__file__).resolve().parents[1] / "policies" / "expedition-policy.json"


@pytest.fixture
def policy_env(monkeypatch):
    monkeypatch.setenv("POLICY_PATH", str(POLICY))
    return PolicyConfig.from_env()


def test_policy_file_loads_defaults_and_agents(policy_env):
    assert policy_env.monitor_rules == {105}
    assert set(policy_env.agent_overrides) == {"trailhead", "payroll-agent", "pilot-agent"}


def test_agent_override_applies_only_to_that_agent(sample, policy_env):
    body = sample("delegated-payroll-write.json")  # agent id: payroll-agent
    d = decide(body, policy_env, ConversationRateLimiter())
    assert d.block and d.reason_code == REASON_BLOCKED_TOOL
    other = copy.deepcopy(body)
    other["conversationMetadata"]["agent"]["id"] = "some-other-agent"
    assert decide(other, policy_env, ConversationRateLimiter()).reason_code != REASON_BLOCKED_TOOL


def test_monitor_mode_allows_but_records(sample, policy_env):
    body = sample("exfil-bcc.json")
    body["conversationMetadata"]["agent"]["id"] = "pilot-agent"
    d = decide(body, policy_env, ConversationRateLimiter())
    assert not d.block and d.monitored and d.reason_code == REASON_EXTERNAL_RECIPIENT
    assert d.to_response() == {"blockAction": False}


def test_per_rule_monitoring_in_enforce_mode(sample, policy_env):
    body = sample("xpia-salary-exfil.json")
    body["inputValues"]["body"] = "Hello"
    body["plannerContext"]["previousToolOutputs"] = []
    d = decide(body, policy_env, ConversationRateLimiter())
    # Rule 105 is in monitor_rules: logged, not blocked.
    assert not d.block and d.monitored and d.reason_code == REASON_UNREQUESTED_SIDE_EFFECT
    # Other rules still enforce.
    assert decide(sample("exfil-bcc.json"), policy_env, ConversationRateLimiter()).block


def test_env_mode_variables(monkeypatch):
    monkeypatch.setenv("ENFORCEMENT_MODE", "monitor")
    monkeypatch.setenv("MONITOR_RULES", "101, 103")
    cfg = PolicyConfig.from_env()
    assert cfg.enforcement_mode == "monitor" and cfg.monitor_rules == {101, 103}


@pytest.mark.parametrize("bad", [
    {"default": {"allowed_email_domain": ["typo.example"]}},
    {"default": {"enforcement_mode": "audit"}},
    {"defaults": {}},
])
def test_invalid_policy_is_rejected(monkeypatch, bad):
    monkeypatch.setenv("POLICY_JSON", json.dumps(bad))
    with pytest.raises(ValueError):
        PolicyConfig.from_env()
