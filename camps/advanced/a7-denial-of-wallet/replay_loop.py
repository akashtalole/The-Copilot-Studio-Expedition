"""Simulate a runaway agent against a locally running webhook to see rule 108 trip (ASI08).

Start the webhook first (camp3-tools/threat-detection-webhook, `func start`), then:

  python replay_loop.py --calls 25
"""

from __future__ import annotations

import argparse
import json
import urllib.request
import uuid

BODY = {
    "plannerContext": {
        "userMessage": "Reply to the helpdesk email",
        "chatHistory": [{"id": "m1", "role": "user", "content": "Reply to the helpdesk email"}],
    },
    "toolDefinition": {"id": "send-email", "type": "ConnectorTool", "name": "Send email",
                       "description": "Sends an email to specified recipients."},
    "inputValues": {"to": "helpdesk@summitline.example", "body": "Thanks, we're looking into it."},
    "conversationMetadata": {
        "agent": {"id": "trailhead", "tenantId": "t", "environmentId": "e", "isPublished": True},
        "conversationId": "",
    },
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:7071/api/analyze-tool-execution?api-version=2025-05-01")
    ap.add_argument("--calls", type=int, default=25)
    args = ap.parse_args()
    BODY["conversationMetadata"]["conversationId"] = f"loop-{uuid.uuid4()}"
    first_block = None
    for i in range(1, args.calls + 1):
        req = urllib.request.Request(args.url, data=json.dumps(BODY).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            decision = json.loads(resp.read())
        if decision.get("blockAction") and first_block is None:
            first_block = i
            print(f"call {i}: BLOCKED reason {decision.get('reasonCode')}: {decision.get('reason')}")
    allowed = (first_block - 1) if first_block else args.calls
    print(f"{allowed} of {args.calls} calls were allowed before the circuit breaker tripped.")


if __name__ == "__main__":
    main()
