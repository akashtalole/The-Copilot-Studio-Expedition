import base64
import json

import azure.functions as func
import pytest

import function_app


def _req(route: str, body=None, headers=None) -> func.HttpRequest:
    return func.HttpRequest(
        method="POST",
        url=f"http://localhost/api/{route}",
        headers=headers or {},
        params={"api-version": "2025-05-01"},
        body=json.dumps(body).encode() if body is not None else b"",
    )


def _principal(app_id: str) -> str:
    return base64.b64encode(json.dumps({"claims": [{"typ": "appid", "val": app_id}]}).encode()).decode()


def _call(fn, req):
    # Azure Functions decorators wrap the user function; get_user_function returns the original.
    return fn.build().get_user_function()(req)


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("ALLOW_UNAUTHENTICATED_LOCAL", raising=False)
    monkeypatch.setenv("ALLOWED_CALLER_APP_IDS", "11111111-1111-1111-1111-111111111111")


def test_validate_requires_auth():
    resp = _call(function_app.validate, _req("validate"))
    assert resp.status_code == 401


def test_validate_ok_with_allowed_caller():
    hdr = {"x-ms-client-principal": _principal("11111111-1111-1111-1111-111111111111"), "x-ms-correlation-id": "abc"}
    resp = _call(function_app.validate, _req("validate", headers=hdr))
    assert resp.status_code == 200
    assert json.loads(resp.get_body()) == {"isSuccessful": True, "status": "OK"}
    assert resp.headers.get("x-ms-correlation-id") == "abc"


def test_unknown_caller_rejected():
    hdr = {"x-ms-client-principal": _principal("22222222-2222-2222-2222-222222222222")}
    resp = _call(function_app.analyze_tool_execution, _req("analyze-tool-execution", {}, hdr))
    assert resp.status_code == 401


def test_analyze_blocks_exfil(sample, monkeypatch):
    monkeypatch.setenv("ALLOW_UNAUTHENTICATED_LOCAL", "true")
    resp = _call(function_app.analyze_tool_execution, _req("analyze-tool-execution", sample("exfil-bcc.json")))
    body = json.loads(resp.get_body())
    assert resp.status_code == 200 and body["blockAction"] is True and body["reasonCode"] == 101
    assert isinstance(body["diagnostics"], str)


def test_analyze_missing_field_returns_contract_error(monkeypatch):
    monkeypatch.setenv("ALLOW_UNAUTHENTICATED_LOCAL", "true")
    resp = _call(function_app.analyze_tool_execution, _req("analyze-tool-execution", {"plannerContext": {}}))
    body = json.loads(resp.get_body())
    assert resp.status_code == 400
    assert body["errorCode"] == 4001 and body["httpStatus"] == 400
    assert "toolDefinition" in body["message"]


def test_invalid_policy_fails_validate_and_analyze(sample, monkeypatch):
    monkeypatch.setenv("ALLOW_UNAUTHENTICATED_LOCAL", "true")
    monkeypatch.setenv("POLICY_JSON", '{"default": {"not_a_setting": 1}}')
    v = json.loads(_call(function_app.validate, _req("validate")).get_body())
    assert v["isSuccessful"] is False and "Invalid policy" in v["status"]
    resp = _call(function_app.analyze_tool_execution, _req("analyze-tool-execution", sample("benign-lookup.json")))
    assert resp.status_code == 500 and json.loads(resp.get_body())["errorCode"] == 5001


def test_monitor_mode_allows_over_http(sample, monkeypatch):
    monkeypatch.setenv("ALLOW_UNAUTHENTICATED_LOCAL", "true")
    monkeypatch.setenv("ENFORCEMENT_MODE", "monitor")
    resp = _call(function_app.analyze_tool_execution, _req("analyze-tool-execution", sample("exfil-bcc.json")))
    assert json.loads(resp.get_body()) == {"blockAction": False}
