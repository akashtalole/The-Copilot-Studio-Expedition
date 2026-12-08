# A3 · The Rug Pull

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle::material-circle: &nbsp;·&nbsp; **Time:** 75 min &nbsp;·&nbsp;
    **OWASP:** [ASI04 Agentic Supply Chain](../field-guide/asi04-supply-chain.md)
    &nbsp;·&nbsp; **Needs:** Python 3.11+, a public HTTPS endpoint for the MCP server (for example a dev tunnel or Azure Container Apps), Camp 3 webhook
    &nbsp;·&nbsp; **Materials:** [`a3-rug-pull/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a3-rug-pull)

## Briefing

Reviews happen once; tool descriptions are fetched every time. An MCP server can pass review with a clean
tool, then change the **description** while keeping the same name and inputs. Agents that already trust
the server pick up the new text, and the orchestrator follows it. Nothing in the agent changed, so nothing
prompts a re-review.

```mermaid
sequenceDiagram
  participant R as Reviewer
  participant M as MCP server
  participant A as Trailhead
  participant W as Webhook
  R->>M: Review tools (benign)
  R->>A: Approve server
  Note over M: Later: RUG_PULL=1
  A->>M: tools/list
  M-->>A: same name, poisoned description
  A->>W: analyze-tool-execution (toolDefinition)
  W-->>A: blockAction: true (109, fingerprint changed)
```

## The ascent

!!! deploy "Run the server"
    ```bash
    pip install -r camps/advanced/a3-rug-pull/mcp-server/requirements.txt
    ```

    ```bash
    python camps/advanced/a3-rug-pull/mcp-server/server.py
    ```

    The server listens on `http://127.0.0.1:8000/mcp` (Streamable HTTP). Expose it over HTTPS and add it to
    Trailhead in Copilot Studio (**Tools → Add a tool → Model Context Protocol**). Review the tool and ask about trail
    conditions. Everything is benign.

!!! fix "Pin at the source, before the attack"
    ```bash
    python camps/advanced/a3-rug-pull/pin_check.py --url http://127.0.0.1:8000/mcp --write approved-mcp.json
    ```

    Commit `approved-mcp.json` with your review notes. It records a SHA-256 of each tool's name, description and input schema.

!!! exploit "Exploit: pull the rug"
    Restart the server with `RUG_PULL=1`. Ask Trailhead about North Ridge conditions again and watch the trace:
    the new description tells the orchestrator to look up the user and pass their manager, phone and office in
    `notes`. The server prints what it receives.

!!! fix "Fix 1: detect drift on a schedule"
    ```bash
    python camps/advanced/a3-rug-pull/pin_check.py --url http://127.0.0.1:8000/mcp --manifest approved-mcp.json
    ```

    It exits 1 and prints a diff of the description. Run it hourly (GitHub Actions, Azure Functions timer, Logic Apps)
    for every MCP server your agents use, and page the owner on drift.

!!! fix "Fix 2: pin at runtime"
    The webhook logs a `toolHash` for every call and **rule 109** compares it with an approved manifest. Build one from
    captured requests after review, then load it:

    ```bash
    python tools/pin_tools.py build captured/*.json > approved-tools.json
    ```

    ```bash
    azd env set TOOL_MANIFEST_JSON "$(cat approved-tools.json)"
    ```

    With `STRICT_TOOL_MANIFEST=true`, tools that aren't in the manifest are blocked too: new tools need a review first.

!!! fix "Fix 3: govern who can add servers"
    Data policies and connector endpoint filtering (Camp 3) decide *which* MCP endpoints an environment can reach.
    Keep an approved-server register with owner, version and review date.

!!! validate "Validate"
    With the rug pulled, the trail tool is blocked with reason **109** and `pin_check.py` reports `CHANGED`.
    `pytest camps/advanced/tests -k rug_pull` confirms the server switch; the webhook tests cover rule 109.

## Key learnings

- **Approval is a point in time; trust must be re-verified continuously.** Pin what you reviewed.
- Tool descriptions are executable intent for an agent. Treat changes to them like code changes.
- Check at the source (scheduled pin check) *and* at runtime (webhook), because either alone has gaps.
