"""Azure Functions entry point: Copilot Studio external threat detection webhook.

Endpoints (base URL = https://<app>.azurewebsites.net/api):
  POST /validate                -> health / readiness check used during setup
  POST /analyze-tool-execution  -> allow or block one proposed tool call
"""

from __future__ import annotations

import base64
import json
import logging
import os
import time

import azure.functions as func

from policy import PolicyConfig, RequestValidationError, decide, tool_fingerprint

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)  # Auth is enforced by Entra ID (Easy Auth)
log = logging.getLogger("threat-detection")


def _json(body: dict, status: int = 200, correlation_id: str | None = None) -> func.HttpResponse:
    headers = {"x-ms-correlation-id": correlation_id} if correlation_id else None
    return func.HttpResponse(json.dumps(body), status_code=status, mimetype="application/json", headers=headers)


def _error(code: int, message: str, status: int, correlation_id: str | None, **diag) -> func.HttpResponse:
    body = {"errorCode": code, "message": message, "httpStatus": status}
    if diag:
        body["diagnostics"] = json.dumps(diag)
    return _json(body, status, correlation_id)


def _caller_app_id(req: func.HttpRequest) -> str | None:
    """Read the calling app id from the App Service Authentication principal header."""
    raw = req.headers.get("x-ms-client-principal")
    if not raw:
        return None
    try:
        principal = json.loads(base64.b64decode(raw))
    except (ValueError, json.JSONDecodeError):
        return None
    for claim in principal.get("claims", []):
        if claim.get("typ") in ("appid", "azp"):
            return claim.get("val")
    return None


def _authorized(req: func.HttpRequest) -> bool:
    if os.getenv("ALLOW_UNAUTHENTICATED_LOCAL", "false").lower() == "true":
        return True  # local development only; never set this in Azure
    allowed = {a.strip().lower() for a in os.getenv("ALLOWED_CALLER_APP_IDS", "").split(",") if a.strip()}
    caller = _caller_app_id(req)
    return bool(caller) and (not allowed or caller.lower() in allowed)


@app.route(route="validate", methods=["POST"])
def validate(req: func.HttpRequest) -> func.HttpResponse:
    cid = req.headers.get("x-ms-correlation-id")
    if not _authorized(req):
        return _error(2003, "Caller is not authorized.", 401, cid)
    try:
        PolicyConfig.from_env()  # fail setup loudly if the policy document is invalid
    except (ValueError, OSError) as exc:
        return _json({"isSuccessful": False, "status": f"Invalid policy: {exc}"}, correlation_id=cid)
    return _json({"isSuccessful": True, "status": "OK"}, correlation_id=cid)


@app.route(route="analyze-tool-execution", methods=["POST"])
def analyze_tool_execution(req: func.HttpRequest) -> func.HttpResponse:
    started = time.perf_counter()
    cid = req.headers.get("x-ms-correlation-id")
    if not _authorized(req):
        return _error(2003, "Caller is not authorized.", 401, cid)

    try:
        body = req.get_json()
    except ValueError:
        return _error(4000, "Request body is not valid JSON.", 400, cid)

    try:
        decision = decide(body, PolicyConfig.from_env())
    except RequestValidationError as exc:
        return _error(4001, str(exc), 400, cid, missingField=exc.missing_field)
    except (ValueError, OSError) as exc:
        # A broken policy must not silently allow everything. Return an error so Copilot Studio applies the
        # error behaviour configured in Power Platform admin center (set it to "Block the query").
        log.error("Invalid policy: %s", exc)
        return _error(5001, "Threat detection policy is invalid.", 500, cid)

    meta = body.get("conversationMetadata", {})
    # Structured log line: lands in Application Insights traces for Camp 5 hunting queries.
    log.info(json.dumps({
        "event": "ToolDecision",
        "blocked": decision.block,
        # In monitor mode a rule can fire without blocking: wouldBlock + reasonCode show what enforce mode would do.
        "wouldBlock": decision.block or decision.monitored,
        "monitored": decision.monitored,
        "reasonCode": decision.reason_code,
        "tool": body.get("toolDefinition", {}).get("name"),
        # Fingerprint of the tool definition: lets you build an approved manifest from logs (rule 109).
        "toolHash": tool_fingerprint(body.get("toolDefinition", {})),
        "delegated": bool(meta.get("parentAgentComponentId")),
        "triggered": bool((meta.get("trigger") or {}).get("id")),
        "canary": decision.reason_code == 112,
        "agentId": meta.get("agent", {}).get("id"),
        "environmentId": meta.get("agent", {}).get("environmentId"),
        "conversationId": meta.get("conversationId"),
        "userId": (meta.get("user") or {}).get("id"),
        "latencyMs": round((time.perf_counter() - started) * 1000, 2),
        "correlationId": cid,
    }))
    return _json(decision.to_response(), correlation_id=cid)
