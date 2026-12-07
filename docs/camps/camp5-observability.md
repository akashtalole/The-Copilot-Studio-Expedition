# Camp 5: Observation Peak

<div class="elevation"><span>Base Camp</span><span>Camp 1</span><span>Camp 2</span><span>Camp 3</span><span>Camp 4</span><span class="here">Camp 5</span><span>Summit</span></div>

!!! abstract "Camp details"
    **Time:** 50 minutes &nbsp;·&nbsp; **Primary risks:** [ASI10 Rogue Agents](../field-guide/asi10-rogue-agents.md),
    [ASI08 Cascading Failures](../field-guide/asi08-cascading-failures.md) &nbsp;·&nbsp; **Roles:** admin, SecOps
    &nbsp;·&nbsp; **Materials:** [`camps/camp5-observability/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/camp5-observability)

*From the peak you can see the whole route, including the climbers who've wandered off it.*

## What you'll learn

- Which signals exist for Copilot Studio agents, and where they land
- How to hunt for jailbreaks, poisoned documents and misbehaving agents with KQL
- How to contain a rogue agent in minutes, not days

## Signal map

| Signal | Where | What it tells you |
|---|---|---|
| Copilot & AI interaction audit (`CopilotInteraction`, `JailbreakDetected`, `XPIADetected`) | Microsoft Purview Audit → Microsoft Sentinel (`CopilotActivity`) | Who talked to which agent, what it accessed, whether an attack was detected |
| Maker and admin activity (create, publish, share, change auth) | Microsoft Purview Audit | Who changed the agent, and when |
| Webhook decisions (`ToolDecision`) | Application Insights → Log Analytics (`AppTraces`) | Every tool call allowed or blocked, with reason code |
| Agent runtime protection status, Activity page | Copilot Studio | Maker-facing view of attacks, auth and policy state |
| Conversation transcripts | Dataverse | Full content for investigation (sensitive, so limit access) |

Docs: [Purview audit for Copilot & AI apps](https://learn.microsoft.com/purview/audit-copilot) ·
[CopilotActivity table](https://learn.microsoft.com/azure/azure-monitor/reference/tables/copilotactivity)

## The ascent

!!! deploy "Wire the signals"
    1. Make sure **Purview Audit** is on for the tenant.
    2. In **Microsoft Sentinel**, connect the data connector that ingests Copilot audit data into `CopilotActivity`.
    3. Confirm the Camp 3 webhook writes `ToolDecision` traces to Application Insights.

!!! exploit "Simulate a rogue agent (ASI10)"
    Pretend Trailhead has been compromised: re-upload the Camp 2 poisoned document, temporarily set the webhook's
    `ALLOWED_EMAIL_DOMAINS` to include `summitline-audit.example`, and run the Camp 2 and 3 test sets several times.
    The agent is now doing things nobody intended, using permissions it legitimately has.

!!! fix "Hunt"
    Run the queries in [`queries/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/camp5-observability/queries):

    | Query | Finds |
    |---|---|
    | `01-jailbreak-attempts.kql` | Users and agents with detected jailbreak attempts |
    | `02-xpia-resources.kql` | The **document** that keeps injecting, so you can remove it |
    | `03-webhook-blocks.kql` | Blocked tool calls by agent and reason |
    | `04-rogue-agent-spike.kql` | Agents whose block rate jumps far above their own baseline |
    | `05-latency-budget.kql` | Webhook p95/p99 against Copilot Studio's 1-second budget |

    Turn `04` into a scheduled **analytics rule** that creates an incident.

!!! fix "Respond"
    Follow [`rogue-agent-runbook.md`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/camp5-observability/playbooks/rogue-agent-runbook.md):
    **contain** (kill-list tools in the webhook, stop triggers, unpublish or block the agent, revoke connections),
    **scope**, **eradicate**, **recover**.

!!! validate "Validate"
    Time yourself from the first alert to *tools blocked*. Target: **under 15 minutes**.
    Then revert the webhook setting and confirm query `03` shows blocks again.

## Key learnings

- A rogue agent usually has **valid** permissions. Detect behaviour, not just access.
- Keep a kill switch you control outside the agent: the webhook kill-list, trigger off, unpublish.
- Inventory is a security control: you can't contain an agent you didn't know existed.

[Final ascent: The Summit :material-arrow-right:](summit.md){ .md-button .md-button--primary }
