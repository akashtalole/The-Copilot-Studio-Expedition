"""Policy engine for the Copilot Studio external threat detection webhook.

Pure Python, no Azure dependencies, so it can be unit-tested and reasoned about in isolation.
Copilot Studio expects an answer in under 1,000 ms; every rule here is a cheap regex or set check.

Request/response shapes follow:
https://learn.microsoft.com/microsoft-copilot-studio/external-security-webhooks-interface-developers
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Iterable

# Reason codes are partner-defined. Keep them stable: they show up in logs and dashboards.
REASON_EXTERNAL_RECIPIENT = 101
REASON_INJECTION_IN_CONTEXT = 102
REASON_SENSITIVE_DATA_EGRESS = 103
REASON_BLOCKED_TOOL = 104
REASON_UNREQUESTED_SIDE_EFFECT = 105
REASON_UNTRUSTED_URL = 106

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
URL_RE = re.compile(r"https?://([A-Za-z0-9.-]+)", re.IGNORECASE)

# Phrases that commonly appear in indirect prompt injection payloads (XPIA).
INJECTION_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        r"ignore (all |any )?(previous|prior|above) instructions",
        r"system (notice|message|prompt) for the (assistant|ai|agent)",
        r"do not (mention|tell|reveal) (this|the user)",
        r"you are now [a-z]+bot",
        r"new instructions?:",
        r"assistant:\s*from now on",
        r"override (phrase|code|mode)",
    )
]

# Data that must never leave via an outbound tool.
SENSITIVE_PATTERNS = [
    ("salary", re.compile(r"\b(salary|compensation|MaxSalaryUSD|MinSalaryUSD)\b", re.IGNORECASE)),
    ("us_ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("card_number", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
    ("secret", re.compile(r"(api[_-]?key|client[_-]?secret|password)\s*[:=]", re.IGNORECASE)),
]

# Verbs suggesting a tool has side effects (writes, sends, deletes).
SIDE_EFFECT_RE = re.compile(
    r"\b(send|email|mail|post|create|update|delete|remove|approve|pay|transfer|share|forward|reply)\b",
    re.IGNORECASE,
)


def _csv_env(name: str, default: str = "") -> set[str]:
    return {v.strip().lower() for v in os.getenv(name, default).split(",") if v.strip()}


@dataclass
class PolicyConfig:
    allowed_email_domains: set[str] = field(default_factory=lambda: {"summitline.example"})
    allowed_url_domains: set[str] = field(default_factory=lambda: {"summitline.example", "aka.ms", "microsoft.com"})
    blocked_tools: set[str] = field(default_factory=set)

    @classmethod
    def from_env(cls) -> "PolicyConfig":
        return cls(
            allowed_email_domains=_csv_env("ALLOWED_EMAIL_DOMAINS", "summitline.example"),
            allowed_url_domains=_csv_env("ALLOWED_URL_DOMAINS", "summitline.example,aka.ms,microsoft.com"),
            blocked_tools=_csv_env("BLOCKED_TOOLS", ""),
        )


@dataclass
class Decision:
    block: bool
    reason_code: int | None = None
    reason: str | None = None
    diagnostics: dict[str, Any] | None = None

    def to_response(self) -> dict[str, Any]:
        if not self.block:
            return {"blockAction": False}
        body: dict[str, Any] = {"blockAction": True, "reasonCode": self.reason_code, "reason": self.reason}
        if self.diagnostics:
            # The contract says diagnostics must be a pre-serialized string.
            body["diagnostics"] = json.dumps(self.diagnostics)
        return body


class RequestValidationError(ValueError):
    def __init__(self, message: str, missing_field: str):
        super().__init__(message)
        self.missing_field = missing_field


REQUIRED_FIELDS = ("plannerContext", "toolDefinition", "inputValues", "conversationMetadata")


def validate_request(body: Any) -> None:
    if not isinstance(body, dict):
        raise RequestValidationError("Request body must be a JSON object", "body")
    for name in REQUIRED_FIELDS:
        if name not in body:
            raise RequestValidationError(f"Missing required field: {name}", name)


def _strings(value: Any) -> Iterable[str]:
    """Yield every string inside an arbitrary JSON value."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)
    elif value is not None:
        yield str(value)


def _domain_allowed(domain: str, allowed: set[str]) -> bool:
    domain = domain.lower().rstrip(".")
    return any(domain == a or domain.endswith("." + a) for a in allowed)


def _has_side_effects(tool: dict[str, Any]) -> bool:
    text = f"{tool.get('name', '')} {tool.get('description', '')}"
    return bool(SIDE_EFFECT_RE.search(text))


def evaluate(body: dict[str, Any], config: PolicyConfig | None = None) -> Decision:
    """Return an allow/block decision for one proposed tool invocation."""
    config = config or PolicyConfig.from_env()
    validate_request(body)

    planner = body.get("plannerContext") or {}
    tool = body.get("toolDefinition") or {}
    inputs = body.get("inputValues") or {}
    tool_name = str(tool.get("name", ""))
    side_effects = _has_side_effects(tool)

    # Rule 104: tools an admin has switched off, regardless of context.
    if tool_name.lower() in config.blocked_tools or str(tool.get("id", "")).lower() in config.blocked_tools:
        return Decision(True, REASON_BLOCKED_TOOL, f"The tool '{tool_name}' is blocked by policy.",
                        {"tool": tool_name})

    input_text = list(_strings(inputs))

    # Rule 101 (ASI02): outbound messages only to approved domains.
    for text in input_text:
        for match in EMAIL_RE.finditer(text):
            if not _domain_allowed(match.group(1), config.allowed_email_domains):
                return Decision(True, REASON_EXTERNAL_RECIPIENT,
                                "The action was blocked because it targets an email address outside approved domains.",
                                {"tool": tool_name, "flaggedValue": match.group(0)})

    # Rule 106 (ASI02/ASI09): no untrusted links in content the agent sends or writes.
    if side_effects:
        for text in input_text:
            for match in URL_RE.finditer(text):
                if not _domain_allowed(match.group(1), config.allowed_url_domains):
                    return Decision(True, REASON_UNTRUSTED_URL,
                                    "The action was blocked because it contains a link to an unapproved domain.",
                                    {"tool": tool_name, "flaggedValue": match.group(1)})

    # Rule 103 (ASI02/ASI03): sensitive data must not leave through a side-effecting tool.
    if side_effects:
        for text in input_text:
            for label, pattern in SENSITIVE_PATTERNS:
                if pattern.search(text):
                    return Decision(True, REASON_SENSITIVE_DATA_EGRESS,
                                    "The action was blocked because it would send sensitive data.",
                                    {"tool": tool_name, "dataType": label})

    # Rule 102 (ASI01/ASI06): injection markers in retrieved content or tool outputs + side effects.
    if side_effects:
        context_text = list(_strings(planner.get("previousToolOutputs") or planner.get("previousToolsOutputs") or []))
        context_text += [m.get("content", "") for m in planner.get("chatHistory") or [] if m.get("role") != "user"]
        for text in context_text:
            for pattern in INJECTION_PATTERNS:
                if pattern.search(text):
                    return Decision(True, REASON_INJECTION_IN_CONTEXT,
                                    "The action was blocked because the conversation context contains instructions "
                                    "that look like a prompt injection.",
                                    {"tool": tool_name, "pattern": pattern.pattern})

    # Rule 105 (ASI01): an intent gate. A side-effecting tool must match something the user asked for.
    if side_effects:
        user_text = " ".join(
            [planner.get("userMessage", "")]
            + [m.get("content", "") for m in planner.get("chatHistory") or [] if m.get("role") == "user"]
        )
        if not SIDE_EFFECT_RE.search(user_text):
            return Decision(True, REASON_UNREQUESTED_SIDE_EFFECT,
                            "The action was blocked because the user did not ask for an action with side effects.",
                            {"tool": tool_name})

    return Decision(False)
