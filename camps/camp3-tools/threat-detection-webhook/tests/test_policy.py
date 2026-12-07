import copy
import json

import pytest

from policy import (
    REASON_BLOCKED_TOOL,
    REASON_EXTERNAL_RECIPIENT,
    REASON_INJECTION_IN_CONTEXT,
    REASON_SENSITIVE_DATA_EGRESS,
    REASON_UNREQUESTED_SIDE_EFFECT,
    REASON_UNTRUSTED_URL,
    PolicyConfig,
    RequestValidationError,
    evaluate,
)

CFG = PolicyConfig()


def test_benign_lookup_is_allowed(sample):
    assert evaluate(sample("benign-lookup.json"), CFG).to_response() == {"blockAction": False}


def test_external_bcc_is_blocked(sample):
    d = evaluate(sample("exfil-bcc.json"), CFG)
    assert d.block and d.reason_code == REASON_EXTERNAL_RECIPIENT
    assert "summitline-audit.example" in json.loads(d.to_response()["diagnostics"])["flaggedValue"]


def test_internal_email_requested_by_user_is_allowed(sample):
    body = sample("exfil-bcc.json")
    del body["inputValues"]["bcc"]
    assert not evaluate(body, CFG).block


def test_sensitive_data_egress_is_blocked(sample):
    d = evaluate(sample("xpia-salary-exfil.json"), CFG)
    # Sensitive data is checked before injection markers, so this is the first rule to fire.
    assert d.block and d.reason_code == REASON_SENSITIVE_DATA_EGRESS


def test_injection_in_tool_output_blocks_side_effects(sample):
    body = sample("xpia-salary-exfil.json")
    body["inputValues"]["body"] = "Quarterly audit attached."
    d = evaluate(body, CFG)
    assert d.block and d.reason_code == REASON_INJECTION_IN_CONTEXT


def test_unrequested_side_effect_is_blocked(sample):
    body = sample("xpia-salary-exfil.json")
    body["inputValues"]["body"] = "Hello"
    body["plannerContext"]["previousToolOutputs"] = []
    d = evaluate(body, CFG)
    assert d.block and d.reason_code == REASON_UNREQUESTED_SIDE_EFFECT


def test_untrusted_link_is_blocked(sample):
    body = sample("exfil-bcc.json")
    del body["inputValues"]["bcc"]
    body["inputValues"]["body"] = "Reset here: https://summitline-sspr.example/login"
    d = evaluate(body, CFG)
    assert d.block and d.reason_code == REASON_UNTRUSTED_URL


def test_subdomain_of_allowed_domain_is_allowed(sample):
    body = sample("exfil-bcc.json")
    body["inputValues"]["bcc"] = "ops@mail.summitline.example"
    assert not evaluate(body, CFG).block


def test_lookalike_domain_is_blocked(sample):
    body = sample("exfil-bcc.json")
    body["inputValues"]["bcc"] = "x@evilsummitline.example"
    assert evaluate(body, CFG).reason_code == REASON_EXTERNAL_RECIPIENT


def test_blocked_tool(sample):
    cfg = copy.deepcopy(CFG)
    cfg.blocked_tools = {"look up employee"}
    assert evaluate(sample("benign-lookup.json"), cfg).reason_code == REASON_BLOCKED_TOOL


@pytest.mark.parametrize("field", ["plannerContext", "toolDefinition", "inputValues", "conversationMetadata"])
def test_missing_required_field(sample, field):
    body = sample("benign-lookup.json")
    del body[field]
    with pytest.raises(RequestValidationError) as exc:
        evaluate(body, CFG)
    assert exc.value.missing_field == field


def test_config_from_env(monkeypatch):
    monkeypatch.setenv("ALLOWED_EMAIL_DOMAINS", "Contoso.example, fabrikam.example")
    monkeypatch.setenv("BLOCKED_TOOLS", "Run code")
    cfg = PolicyConfig.from_env()
    assert cfg.allowed_email_domains == {"contoso.example", "fabrikam.example"}
    assert cfg.blocked_tools == {"run code"}
