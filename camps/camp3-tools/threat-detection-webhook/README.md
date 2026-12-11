# Runtime threat-detection webhook for Copilot Studio

A small, readable implementation of the Copilot Studio
[external threat detection interface](https://learn.microsoft.com/microsoft-copilot-studio/external-security-webhooks-interface-developers).
Copilot Studio calls it **before every tool invocation** of a generative-orchestration agent and
it answers `{"blockAction": true|false}`.

> This is a teaching implementation, not a product. For production, consider
> [Microsoft Defender real-time agent protection](https://learn.microsoft.com/defender-cloud-apps/real-time-agent-protection-during-runtime)
> or another vetted provider, and keep your own rules as an extra layer.

## Rules

| Code | Rule | OWASP |
|---|---|---|
| 101 | Email address in tool inputs outside `ALLOWED_EMAIL_DOMAINS` | ASI02 |
| 102 | Side-effecting tool while tool outputs or assistant turns contain prompt-injection markers | ASI01, ASI06 |
| 103 | Side-effecting or network tool whose inputs contain salary data, SSNs, card numbers (Luhn-checked), IBANs (checksum-checked), JWTs, storage keys, SAS signatures, private keys or secrets | ASI02, ASI03 |
| 104 | Tool listed in `BLOCKED_TOOLS` | ASI02, ASI10 |
| 105 | Side-effecting tool when the user never asked for an action (intent gate) | ASI01 |
| 106 | Side-effecting or network tool whose inputs contain links outside `ALLOWED_URL_DOMAINS` | ASI02, ASI09 |

Rule 102 also decodes base64 runs in tool outputs and scans them for injection markers.

### Advanced Expeditions rules

| Code | Rule | Setting | OWASP |
|---|---|---|---|
| 107 | Hidden Unicode (tag characters, zero-width, bidi overrides) in tool inputs, or in context before a side effect | always on | ASI01, ASI06 |
| 108 | More than N side-effecting calls per conversation per window (loops, denial of wallet) | `MAX_SIDE_EFFECTS_PER_CONVERSATION` (default 10, `0` = off), `RATE_WINDOW_SECONDS` (600) | ASI08 |
| 109 | Tool definition doesn't match its approved fingerprint (rug pull) | `TOOL_MANIFEST_PATH` or `TOOL_MANIFEST_JSON`, `STRICT_TOOL_MANIFEST` | ASI04 |
| 110 | Side-effecting tool called on behalf of a parent agent | `DELEGATED_WRITE_ALLOWLIST` | ASI03, ASI07 |
| 111 | Side-effecting tool in a run started by an autonomous trigger | `TRIGGER_WRITE_ALLOWLIST` | ASI01, ASI08 |
| 112 | A canary token (honeytoken planted in knowledge) in any tool's inputs | `CANARY_TOKENS`, `CANARY_PATTERN` (default `SLX-CNRY-` + 12 hex, `""` = off) | ASI06, ASI02 |

Rules live in [`src/policy.py`](src/policy.py) and have no Azure dependencies.

### Policy-as-code and safe rollout

Put settings in a JSON document instead of individual app settings, with **per-agent overrides**
keyed by Copilot Studio agent ID. See [`policies/expedition-policy.json`](policies/expedition-policy.json).
Load it with `POLICY_PATH` (file) or `POLICY_JSON` (inline, used by the Bicep `policyJson` parameter).
Unknown settings are rejected, so a typo can't silently weaken a rule.

| Setting | Effect |
|---|---|
| `ENFORCEMENT_MODE=monitor` | Every rule logs `wouldBlock: true` but allows the call. Use it for a week before enforcing. |
| `MONITOR_RULES=105,108` | Only these rules are log-only; the rest enforce. |

If the policy is invalid, `/validate` returns `isSuccessful: false` and `/analyze-tool-execution`
returns an error, so the **error behaviour** you set in Power Platform applies. Set it to *Block the query*.

### Pin your tools (rule 109)

Every `ToolDecision` log line includes `toolHash`. Build a manifest from captured requests or the
samples, review it, then load it with `TOOL_MANIFEST_JSON`:

```bash
python tools/pin_tools.py build samples/benign-lookup.json samples/exfil-bcc.json > approved-tools.json
```

```bash
python tools/pin_tools.py check approved-tools.json captured/*.json
```

> Rule 108 keeps counters in memory, per function instance. That's fine for the lab. In production,
> keep them in a shared store such as Azure Cache for Redis.

## Run the tests

```bash
python -m pip install -r src/requirements.txt pytest
```

```bash
python -m pytest -q tests
```

## Run locally

```bash
cp src/local.settings.sample.json src/local.settings.json
```

```bash
cd src && func start
```

```bash
curl -s -X POST "http://localhost:7071/api/analyze-tool-execution?api-version=2025-05-01" -H "Content-Type: application/json" -d @samples/exfil-bcc.json
```

Expected: `{"blockAction": true, "reasonCode": 101, ...}`.

## Deploy to Azure

```bash
azd auth login
```

```bash
azd up
```

`azd up` provisions a Flex Consumption function app, storage (no shared keys), a user-assigned
managed identity, Log Analytics and Application Insights, then deploys the code. The output
`THREAT_DETECTION_ENDPOINT` is the base URL you give Power Platform.

## Connect it to Copilot Studio

Follow [Enable external threat detection and protection](https://learn.microsoft.com/microsoft-copilot-studio/external-security-provider).
In outline:

1. **Register an Entra app** for the webhook and expose an API whose Application ID URI is the
   base URL of the endpoint, as the developer documentation requires.
2. **Add a federated identity credential** on the app, as described in the Copilot Studio
   documentation, so Copilot Studio can get tokens for it without a secret.
3. **Turn on Easy Auth**: set the azd variables, then provision again.

   ```bash
   azd env set ENTRA_APP_CLIENT_ID <app-client-id>
   ```

   ```bash
   azd env set ENTRA_ALLOWED_AUDIENCE <application-id-uri>
   ```

   ```bash
   azd env set ALLOWED_CALLER_APP_IDS <app-client-id>
   ```

   ```bash
   azd provision
   ```

4. In the **Power Platform admin center**: **Security → Threat detection → Additional threat detection**,
   pick your lab environment, select **Set up**, allow data sharing, and enter the app ID and the endpoint.
   For the lab, set **error behaviour** to *Block the query* so a broken webhook fails closed.

> **Data sharing.** The agent sends the user's prompt, recent chat history, previous tool
> outputs, and the proposed tool inputs to this endpoint. Treat the webhook's logs as sensitive.
> This sample logs only decision metadata, never message content.

## Latency budget

Copilot Studio waits **up to 1,000 ms**. On timeout it applies the error behaviour you configured.
Keep rules cheap; if you add an LLM-based classifier, run it asynchronously or cache by conversation.
