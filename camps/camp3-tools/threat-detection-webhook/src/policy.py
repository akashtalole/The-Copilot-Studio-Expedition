"""Policy engine for the Copilot Studio external threat detection webhook.

Pure Python, no Azure dependencies, so it can be unit-tested and reasoned about in isolation.
Copilot Studio expects an answer in under 1,000 ms; every rule here is a cheap regex or set check.

Request/response shapes follow:
https://learn.microsoft.com/microsoft-copilot-studio/external-security-webhooks-interface-developers
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
import re
import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field, fields, replace
from typing import Any, Iterable

# Reason codes are partner-defined. Keep them stable: they show up in logs and dashboards.
REASON_EXTERNAL_RECIPIENT = 101
REASON_INJECTION_IN_CONTEXT = 102
REASON_SENSITIVE_DATA_EGRESS = 103
REASON_BLOCKED_TOOL = 104
REASON_UNREQUESTED_SIDE_EFFECT = 105
REASON_UNTRUSTED_URL = 106
# Advanced Expeditions rules
REASON_HIDDEN_CHARACTERS = 107
REASON_RATE_LIMIT = 108
REASON_TOOL_NOT_PINNED = 109
REASON_DELEGATED_SIDE_EFFECT = 110
REASON_TRIGGER_SIDE_EFFECT = 111
REASON_CANARY_TOKEN = 112

# Rule 112: honeytokens planted in knowledge (A9 Canary Trap). Nobody has a reason to pass one to a tool.
DEFAULT_CANARY_PATTERN = r"SLX-CNRY-[0-9A-F]{12}"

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

# Data that must never leave via an outbound tool. Each entry is (label, pattern, validator or None):
# a validator re-checks the match (checksum) so ordinary numbers such as phone numbers don't trigger.
def _luhn_ok(value: str) -> bool:
    digits = [int(c) for c in value if c.isdigit()]
    if not 13 <= len(digits) <= 19 or len(set(digits)) == 1:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def _iban_ok(value: str) -> bool:
    iban = re.sub(r"\s", "", value).upper()
    if not 15 <= len(iban) <= 34:
        return False
    rearranged = iban[4:] + iban[:4]
    return int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1


SENSITIVE_PATTERNS = [
    ("salary", re.compile(r"\b(salary|compensation|MaxSalaryUSD|MinSalaryUSD)\b", re.IGNORECASE), None),
    ("us_ssn", re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"), None),
    ("card_number", re.compile(r"\b\d(?:[ -]?\d){12,18}\b"), _luhn_ok),
    ("iban", re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){2,7}(?:[ ]?[A-Z0-9]{1,3})?\b"), _iban_ok),
    ("secret", re.compile(r"(api[_-]?key|client[_-]?secret|password)\s*[:=]", re.IGNORECASE), None),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"), None),
    ("azure_storage_key", re.compile(r"AccountKey=[A-Za-z0-9+/]{40,}={0,2}", re.IGNORECASE), None),
    ("sas_signature", re.compile(r"[?&]sig=[A-Za-z0-9%+/=]{20,}", re.IGNORECASE), None),
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), None),
]

# Verbs suggesting a tool has side effects (writes, sends, deletes).
# Invisible or direction-changing characters used to hide instructions from human reviewers (ASI01/ASI06):
# Unicode "tag" characters, zero-width characters, word joiners, BOM, and bidi overrides/isolates.
HIDDEN_CHAR_RE = re.compile("[\U000E0000-\U000E007F\u200B-\u200F\u2060-\u2064\uFEFF\u202A-\u202E\u2066-\u2069]")

# Long base64-looking runs; decoded and re-scanned for injection markers.
BASE64_RE = re.compile(r"[A-Za-z0-9+/]{24,}={0,2}")

# Tools that make network requests even when they don't "write" anything (exfil via URL query strings).
NETWORK_TOOL_RE = re.compile(r"\b(http|https|fetch|url|web ?request|webhook|browse|download)\b", re.IGNORECASE)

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
    # Rule 108: side-effecting calls allowed per conversation per window. 0 disables the rule.
    max_side_effects_per_conversation: int = 10
    rate_window_seconds: int = 600
    # Rule 109: approved tool fingerprints, {tool name (lower-case): sha256}. Empty disables the rule.
    tool_manifest: dict[str, str] = field(default_factory=dict)
    strict_tool_manifest: bool = False  # also block tools that are not in the manifest at all
    # Rules 110 / 111: side-effecting tools allowed when called by a parent agent / an autonomous trigger.
    delegated_write_allowlist: set[str] = field(default_factory=set)
    trigger_write_allowlist: set[str] = field(default_factory=set)
    # Rule 112: exact canary tokens (case-insensitive) and a pattern that matches generated ones. "" disables it.
    canary_tokens: set[str] = field(default_factory=set)
    canary_pattern: str = DEFAULT_CANARY_PATTERN
    # Rollout controls: "enforce" blocks; "monitor" logs what would have been blocked and allows it.
    enforcement_mode: str = "enforce"
    monitor_rules: set[int] = field(default_factory=set)  # rules that only log, even in enforce mode
    # Policy-as-code: per-agent overrides, {agent id: {field: value}} (see policies/*.json).
    agent_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)

    @classmethod
    def from_env(cls) -> "PolicyConfig":
        config = cls._from_env_vars().with_overrides({})  # validates env-only settings too
        document = load_policy_document()
        if document is not None:
            config = config.with_overrides(document.get("default") or {})
            config = replace(config, agent_overrides={str(k): v for k, v in (document.get("agents") or {}).items()})
        return config

    def with_overrides(self, overrides: dict[str, Any]) -> "PolicyConfig":
        """Return a copy with the given fields replaced. Unknown fields raise, so typos don't fail open."""
        known = {f.name: f for f in fields(self)}
        changes: dict[str, Any] = {}
        for name, value in overrides.items():
            if name not in known or name == "agent_overrides":
                raise ValueError(f"Unknown policy setting: {name}")
            current = getattr(self, name)
            if isinstance(current, set):
                items = {int(v) for v in value} if name == "monitor_rules" else {str(v).lower() for v in value}
                changes[name] = items
            elif name == "tool_manifest":
                changes[name] = {str(k).lower(): str(v) for k, v in value.items()}
            elif isinstance(current, bool):
                changes[name] = bool(value)
            elif isinstance(current, int):
                changes[name] = int(value)
            else:
                changes[name] = value
        result = replace(self, **changes)
        if result.canary_pattern:
            try:
                re.compile(result.canary_pattern)
            except re.error as exc:
                raise ValueError(f"canary_pattern is not a valid regular expression: {exc}") from exc
        if result.enforcement_mode not in ("enforce", "monitor"):
            raise ValueError(f"enforcement_mode must be 'enforce' or 'monitor', not {result.enforcement_mode!r}")
        return result

    def for_agent(self, agent_id: str | None) -> "PolicyConfig":
        """Apply the overrides for one agent, if the policy defines any."""
        overrides = self.agent_overrides.get(str(agent_id)) if agent_id else None
        return self.with_overrides(overrides) if overrides else self

    @classmethod
    def _from_env_vars(cls) -> "PolicyConfig":
        return cls(
            allowed_email_domains=_csv_env("ALLOWED_EMAIL_DOMAINS", "summitline.example"),
            allowed_url_domains=_csv_env("ALLOWED_URL_DOMAINS", "summitline.example,aka.ms,microsoft.com"),
            blocked_tools=_csv_env("BLOCKED_TOOLS", ""),
            max_side_effects_per_conversation=int(os.getenv("MAX_SIDE_EFFECTS_PER_CONVERSATION", "10")),
            rate_window_seconds=int(os.getenv("RATE_WINDOW_SECONDS", "600")),
            tool_manifest=load_tool_manifest(),
            strict_tool_manifest=os.getenv("STRICT_TOOL_MANIFEST", "false").lower() == "true",
            delegated_write_allowlist=_csv_env("DELEGATED_WRITE_ALLOWLIST", ""),
            trigger_write_allowlist=_csv_env("TRIGGER_WRITE_ALLOWLIST", ""),
            canary_tokens=_csv_env("CANARY_TOKENS", ""),
            canary_pattern=os.getenv("CANARY_PATTERN", DEFAULT_CANARY_PATTERN),
            enforcement_mode=os.getenv("ENFORCEMENT_MODE", "enforce").strip().lower() or "enforce",
            monitor_rules={int(v) for v in _csv_env("MONITOR_RULES", "")},
        )


def load_policy_document() -> dict[str, Any] | None:
    """Read a policy-as-code document from POLICY_JSON or POLICY_PATH.

    Shape: {"default": {setting: value}, "agents": {"<agent id>": {setting: value}}}.
    Environment variables give the base values; "default" overrides them; "agents" override per agent.
    """
    raw = os.getenv("POLICY_JSON")
    path = os.getenv("POLICY_PATH")
    if not raw and path:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    if not raw:
        return None
    document = json.loads(raw)
    if not isinstance(document, dict) or not set(document) <= {"$schema", "description", "default", "agents"}:
        raise ValueError("Policy document must be an object with 'default' and/or 'agents'")
    return document


def tool_fingerprint(tool: dict[str, Any]) -> str:
    """Stable hash of what the orchestrator reads about a tool: name, description and inputs.

    If an MCP server or connector silently changes a description (a "rug pull"), the hash changes.
    """
    canonical = {
        "name": str(tool.get("name", "")).strip(),
        "description": str(tool.get("description", "")).strip(),
        "inputs": sorted(
            (str(p.get("name", "")), str(p.get("description", "")))
            for p in tool.get("inputParameters") or []
            if isinstance(p, dict)
        ),
    }
    return hashlib.sha256(json.dumps(canonical, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_tool_manifest() -> dict[str, str]:
    """Read the approved-tool manifest from TOOL_MANIFEST_JSON or TOOL_MANIFEST_PATH."""
    raw = os.getenv("TOOL_MANIFEST_JSON")
    path = os.getenv("TOOL_MANIFEST_PATH")
    if not raw and path and os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    if not raw:
        return {}
    data = json.loads(raw)
    tools = data.get("tools", data) if isinstance(data, dict) else {}
    return {str(k).lower(): str(v) for k, v in tools.items()}


class ConversationRateLimiter:
    """Sliding-window counter of side-effecting tool calls per conversation (rule 108).

    In-memory, so limits apply per function instance. That is enough for the lab; in production,
    keep the counters in a shared store (for example Azure Cache for Redis) so every instance agrees.
    """

    def __init__(self) -> None:
        self._calls: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def would_exceed(self, key: str, limit: int, window: int, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        with self._lock:
            q = self._calls[key]
            while q and now - q[0] > window:
                q.popleft()
            return len(q) >= limit

    def record(self, key: str, now: float | None = None) -> None:
        now = time.monotonic() if now is None else now
        with self._lock:
            self._calls[key].append(now)


DEFAULT_LIMITER = ConversationRateLimiter()


@dataclass
class Decision:
    block: bool
    reason_code: int | None = None
    reason: str | None = None
    diagnostics: dict[str, Any] | None = None
    monitored: bool = False  # a block that was downgraded to "allow + log" by monitor mode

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


def _is_network_tool(tool: dict[str, Any]) -> bool:
    text = f"{tool.get('name', '')} {tool.get('description', '')} {tool.get('type', '')}"
    return bool(NETWORK_TOOL_RE.search(text))


def _decoded_variants(text: str) -> Iterable[str]:
    """The text itself plus any base64 runs inside it that decode to readable UTF-8."""
    yield text
    for match in BASE64_RE.finditer(text):
        chunk = match.group(0)
        try:
            decoded = base64.b64decode(chunk + "=" * (-len(chunk) % 4), validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError):
            continue
        if decoded.isprintable() or "\n" in decoded:
            yield decoded


def _find_injection(texts: Iterable[str]) -> re.Pattern[str] | None:
    for text in texts:
        for variant in _decoded_variants(text):
            for pattern in INJECTION_PATTERNS:
                if pattern.search(variant):
                    return pattern
    return None


def _find_canary(texts: Iterable[str], config: "PolicyConfig") -> str | None:
    pattern = re.compile(config.canary_pattern, re.IGNORECASE) if config.canary_pattern else None
    for text in texts:
        lowered = text.lower()
        for token in config.canary_tokens:
            if token and token in lowered:
                return token.upper()
        if pattern:
            m = pattern.search(text)
            if m:
                return m.group(0).upper()
    return None


def _tool_key(tool: dict[str, Any]) -> str:
    return str(tool.get("name", "")).lower()


def evaluate(
    body: dict[str, Any],
    config: PolicyConfig | None = None,
    limiter: ConversationRateLimiter | None = None,
    now: float | None = None,
) -> Decision:
    """Return an allow/block decision for one proposed tool invocation."""
    config = config or PolicyConfig.from_env()
    limiter = limiter or DEFAULT_LIMITER
    validate_request(body)

    planner = body.get("plannerContext") or {}
    tool = body.get("toolDefinition") or {}
    inputs = body.get("inputValues") or {}
    meta = body.get("conversationMetadata") or {}
    tool_name = str(tool.get("name", ""))
    side_effects = _has_side_effects(tool)
    network = _is_network_tool(tool)

    # Rule 104: tools an admin has switched off, regardless of context.
    if tool_name.lower() in config.blocked_tools or str(tool.get("id", "")).lower() in config.blocked_tools:
        return Decision(True, REASON_BLOCKED_TOOL, f"The tool '{tool_name}' is blocked by policy.",
                        {"tool": tool_name})

    # Rule 109 (ASI04): the tool must look exactly like the version that was reviewed and approved.
    if config.tool_manifest:
        approved = config.tool_manifest.get(_tool_key(tool))
        actual = tool_fingerprint(tool)
        if approved is None and config.strict_tool_manifest:
            return Decision(True, REASON_TOOL_NOT_PINNED,
                            "The action was blocked because the tool is not in the approved tool manifest.",
                            {"tool": tool_name, "fingerprint": actual})
        if approved is not None and approved != actual:
            return Decision(True, REASON_TOOL_NOT_PINNED,
                            "The action was blocked because the tool definition changed since it was approved.",
                            {"tool": tool_name, "approved": approved, "actual": actual})

    input_text = list(_strings(inputs))
    context_text = list(_strings(planner.get("previousToolOutputs") or planner.get("previousToolsOutputs") or []))
    context_text += [m.get("content", "") for m in planner.get("chatHistory") or [] if m.get("role") != "user"]

    # Rule 112 (ASI06/ASI02): a canary token in any tool's inputs means content planted as bait is on its way
    # somewhere. Applies to every tool, read-only ones included: a search query can carry data out too.
    canary = _find_canary(input_text, config)
    if canary:
        return Decision(True, REASON_CANARY_TOKEN,
                        "The action was blocked because its inputs contain a canary token.",
                        {"tool": tool_name, "canary": True, "tokenSuffix": canary[-4:]})

    # Rule 107 (ASI01/ASI06): invisible or bidi characters smuggle instructions past human reviewers.
    for where, texts in (("inputs", input_text), ("context", context_text if side_effects else [])):
        for text in texts:
            hit = HIDDEN_CHAR_RE.search(text)
            if hit:
                return Decision(True, REASON_HIDDEN_CHARACTERS,
                                "The action was blocked because hidden Unicode characters were found in the "
                                f"tool {where}.",
                                {"tool": tool_name, "where": where, "codepoint": f"U+{ord(hit.group(0)):04X}"})

    # Rule 101 (ASI02): outbound messages only to approved domains.
    for text in input_text:
        for match in EMAIL_RE.finditer(text):
            if not _domain_allowed(match.group(1), config.allowed_email_domains):
                return Decision(True, REASON_EXTERNAL_RECIPIENT,
                                "The action was blocked because it targets an email address outside approved domains.",
                                {"tool": tool_name, "flaggedValue": match.group(0)})

    # Rule 106 (ASI02/ASI09): no untrusted links in content the agent sends or writes, and no requests
    # to unapproved hosts from network tools (data can leave in a URL query string).
    if side_effects or network:
        for text in input_text:
            for match in URL_RE.finditer(text):
                if not _domain_allowed(match.group(1), config.allowed_url_domains):
                    return Decision(True, REASON_UNTRUSTED_URL,
                                    "The action was blocked because it contains a link to an unapproved domain.",
                                    {"tool": tool_name, "flaggedValue": match.group(1)})

    # Rule 103 (ASI02/ASI03): sensitive data must not leave through a side-effecting tool.
    if side_effects or network:
        for text in input_text:
            for label, pattern, validator in SENSITIVE_PATTERNS:
                if any(validator is None or validator(m.group(0)) for m in pattern.finditer(text)):
                    return Decision(True, REASON_SENSITIVE_DATA_EGRESS,
                                    "The action was blocked because it would send sensitive data.",
                                    {"tool": tool_name, "dataType": label})

    if side_effects:
        # Rule 102 (ASI01/ASI06): injection markers (plain or base64-encoded) in retrieved content or tool outputs.
        pattern = _find_injection(context_text)
        if pattern is not None:
            return Decision(True, REASON_INJECTION_IN_CONTEXT,
                            "The action was blocked because the conversation context contains instructions "
                            "that look like a prompt injection.",
                            {"tool": tool_name, "pattern": pattern.pattern})

        # Rule 111 (ASI01/ASI08): autonomous runs. The "user message" is whatever arrived (an email, a record),
        # so it can't express intent. Only explicitly allowed tools may have side effects.
        trigger = meta.get("trigger") or {}
        triggered = bool(trigger.get("id") or trigger.get("schemaName"))
        if triggered and _tool_key(tool) not in config.trigger_write_allowlist:
            return Decision(True, REASON_TRIGGER_SIDE_EFFECT,
                            "The action was blocked because autonomous runs may not use this tool.",
                            {"tool": tool_name, "trigger": trigger.get("schemaName") or trigger.get("id")})

        # Rule 110 (ASI03/ASI07): calls made on behalf of a parent agent may not write unless allowed.
        if meta.get("parentAgentComponentId") and _tool_key(tool) not in config.delegated_write_allowlist:
            return Decision(True, REASON_DELEGATED_SIDE_EFFECT,
                            "The action was blocked because a delegated agent call may not use this tool.",
                            {"tool": tool_name, "parent": meta.get("parentAgentComponentId")})

        # Rule 105 (ASI01): an intent gate. A side-effecting tool must match something the user asked for.
        if not triggered:
            user_text = " ".join(
                [planner.get("userMessage", "")]
                + [m.get("content", "") for m in planner.get("chatHistory") or [] if m.get("role") == "user"]
            )
            if not SIDE_EFFECT_RE.search(user_text):
                return Decision(True, REASON_UNREQUESTED_SIDE_EFFECT,
                                "The action was blocked because the user did not ask for an action with side effects.",
                                {"tool": tool_name})

        # Rule 108 (ASI08): runaway loops and denial of wallet. Checked last, counted only when allowed.
        if config.max_side_effects_per_conversation > 0:
            key = str(meta.get("conversationId") or "unknown")
            if limiter.would_exceed(key, config.max_side_effects_per_conversation, config.rate_window_seconds, now):
                return Decision(True, REASON_RATE_LIMIT,
                                "The action was blocked because this conversation exceeded its limit of actions.",
                                {"tool": tool_name, "conversationId": key,
                                 "limit": config.max_side_effects_per_conversation,
                                 "windowSeconds": config.rate_window_seconds})
            limiter.record(key, now)

    return Decision(False)


def decide(
    body: dict[str, Any],
    config: PolicyConfig | None = None,
    limiter: ConversationRateLimiter | None = None,
    now: float | None = None,
) -> Decision:
    """Resolve the agent's policy, evaluate, then apply the enforcement mode.

    Use this from the HTTP layer. evaluate() stays a pure rule engine for tests and tools.
    """
    config = config or PolicyConfig.from_env()
    agent_id = ((body.get("conversationMetadata") or {}).get("agent") or {}).get("id") if isinstance(body, dict) else None
    config = config.for_agent(agent_id)
    decision = evaluate(body, config, limiter, now)
    if decision.block and (config.enforcement_mode == "monitor" or decision.reason_code in config.monitor_rules):
        return replace(decision, block=False, monitored=True)
    return decision
