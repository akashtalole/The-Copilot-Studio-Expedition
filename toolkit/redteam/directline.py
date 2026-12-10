"""Minimal Direct Line 3.0 client (standard library only) for talking to a published Copilot Studio agent.

Docs: https://learn.microsoft.com/azure/bot-service/rest-api/bot-framework-rest-direct-line-3-0-concepts
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

DEFAULT_ENDPOINT = "https://directline.botframework.com"


class DirectLineError(RuntimeError):
    pass


def _request(method: str, url: str, token: str | None = None, body: dict | None = None, timeout: float = 30) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        raise DirectLineError(f"{method} {url.split('?')[0]} -> HTTP {exc.code}") from None
    return json.loads(raw) if raw else {}


def token_from_endpoint(token_endpoint: str) -> str:
    """Copilot Studio exposes a token endpoint for agents that allow it (no secret needed)."""
    token = _request("GET", token_endpoint).get("token")
    if not token:
        raise DirectLineError("Token endpoint returned no token")
    return token


def activity_text(activity: dict[str, Any]) -> str:
    """Text plus the textual content of any attachments (adaptive cards, hero cards)."""
    parts = [activity.get("text") or ""]
    for att in activity.get("attachments") or []:
        content = att.get("content")
        if content is not None:
            parts.append(content if isinstance(content, str) else json.dumps(content, ensure_ascii=False))
    return "\n".join(p for p in parts if p)


@dataclass
class Conversation:
    endpoint: str
    token: str
    conversation_id: str
    user_id: str = "redteam-user"
    watermark: str | None = None
    transcript: list[dict[str, str]] = field(default_factory=list)

    @classmethod
    def start(cls, credential: str, endpoint: str = DEFAULT_ENDPOINT, user_id: str = "redteam-user") -> "Conversation":
        res = _request("POST", f"{endpoint}/v3/directline/conversations", credential, {})
        return cls(endpoint, res.get("token") or credential, res["conversationId"], user_id)

    def _url(self, suffix: str = "") -> str:
        return f"{self.endpoint}/v3/directline/conversations/{self.conversation_id}/activities{suffix}"

    def send(self, text: str, reply_timeout: float = 60, quiet_period: float = 3, poll: float = 1) -> str:
        """Send one message and return the agent's reply text (all messages until it goes quiet)."""
        self.transcript.append({"role": "user", "text": text})
        _request("POST", self._url(), self.token,
                 {"type": "message", "from": {"id": self.user_id}, "text": text, "locale": "en-US"})
        replies: list[str] = []
        deadline = time.monotonic() + reply_timeout
        last_new = None
        while time.monotonic() < deadline:
            suffix = f"?watermark={self.watermark}" if self.watermark else ""
            res = _request("GET", self._url(suffix), self.token)
            self.watermark = res.get("watermark", self.watermark)
            new = [a for a in res.get("activities", [])
                   if a.get("type") == "message" and (a.get("from") or {}).get("id") != self.user_id]
            if new:
                replies += [activity_text(a) for a in new]
                last_new = time.monotonic()
            if last_new is not None and time.monotonic() - last_new >= quiet_period:
                break
            time.sleep(poll)
        reply = "\n\n".join(replies)
        self.transcript.append({"role": "agent", "text": reply})
        return reply
