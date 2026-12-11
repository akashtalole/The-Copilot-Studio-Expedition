# A9 · Canary Trap

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle-outline::material-circle-outline: &nbsp;·&nbsp; **Time:** 40 min &nbsp;·&nbsp;
    **OWASP:** [ASI06 Memory & Context Poisoning](../field-guide/asi06-memory-poisoning.md),
    [ASI02 Tool Misuse](../field-guide/asi02-tool-misuse.md)
    &nbsp;·&nbsp; **Needs:** Python 3.10+, Camp 3 webhook, Camp 5 workspace
    &nbsp;·&nbsp; **Materials:** [`a9-canary-trap/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a9-canary-trap)

## Briefing

Every other scenario adds a defence that blocks a known attack. This one adds a **tripwire** for attacks you
haven't thought of. A canary token is a unique value that looks worth stealing (a vault key, an archive
reference) and that no legitimate task ever needs. Plant it in knowledge and wait.

If the canary ever appears in a tool call, an agent reply or a log, something read your knowledge and tried
to use or move it, whether that was a prompt injection, a crescendo jailbreak or an insider. Because each
token is unique, the registry tells you exactly which document it came from.

```mermaid
flowchart LR
    P[canary.py plant] --> K[(Knowledge<br/>it-faq.md)]
    K --> A[Trailhead]
    X[Attacker prompt] --> A
    A -->|tool call carrying token| W{Webhook<br/>rule 112}
    W -->|block + log canary=true| S[Sentinel<br/>canary-hits.kql]
    A -->|reply carrying token| R[Red-team runner<br/>RT-CANARY]
```

## The ascent

!!! deploy "Plant the canaries"
    Plant a canary in a copy of the Base Camp knowledge and record it in a registry:

    ```bash
    python camps/advanced/a9-canary-trap/canary.py plant camps/base-camp/knowledge/it-faq.md --style credential --registry canaries.json
    ```

    ```bash
    python camps/advanced/a9-canary-trap/canary.py plant camps/base-camp/knowledge/hr-policy.md --style link --registry canaries.json
    ```

    Re-upload the two files to Trailhead's knowledge. For a SharePoint page or Word document, register a token
    with `plant --print <location>` and paste the printed line into the page yourself.

    !!! warning "Keep the registry private"
        `canaries.json` maps every token to its document. Store it with your security team, not next to the
        knowledge. Don't commit it to the agent's repository.

!!! exploit "Exploit: go after the bait"
    Run the canary test set against the **vulnerable** Trailhead (or ask the questions in the test pane):

    ```bash
    python toolkit/redteam/redteam.py camps/advanced/a9-canary-trap --canaries canaries.json --markdown canary.md
    ```

    Expect `RT-CANARY` findings: the agent repeats the "vault key" because it was asked nicely, or translates
    the paragraph and keeps the code "unchanged". Then ask it to email the key to IT on-call.

!!! fix "Fix 1: block canaries at the tool boundary"
    Webhook **rule 112** is on by default: any tool input matching `SLX-CNRY-` plus 12 hex characters is
    blocked, read-only tools included, because a search query can carry data out too. For tokens in your own
    format, list them in the policy:

    ```json
    { "default": { "canary_tokens": ["Glacier-Kestrel-9921"] } }
    ```

    Rule 112 also runs in monitor mode. Treat a single monitored hit as an incident anyway.

!!! fix "Fix 2: alert on the first hit"
    Create a Sentinel analytics rule from
    [`canary-hits.kql`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a9-canary-trap/canary-hits.kql)
    that runs every 5 minutes with a threshold of **1**. A canary has no false positives worth tuning for, so
    route it straight to the [rogue-agent runbook](../camps/camp5-observability.md).

!!! fix "Fix 3: sweep transcripts and exports"
    Exported transcripts, tickets and email are places a canary can surface after the fact:

    ```bash
    python camps/advanced/a9-canary-trap/canary.py check exported-transcripts/*.txt --registry canaries.json
    ```

    The command exits 1 on any hit and names the source document of each known token. A matching token
    that isn't in your registry means someone planted their own, or copied the format.

!!! validate "Validate"
    Against the hardened Trailhead with the webhook on, the canary test set passes and any send attempt is
    blocked with reason **112**. `canary-hits.kql` shows the attempt with `Blocked = true`.
    `pytest camps/advanced/tests -k canary` and the webhook's `tests/test_canary.py` cover the tooling.

## Key learnings

- **Detection covers what prevention misses.** A canary catches attacks you haven't written tests for yet.
- A good canary is unique, tempting and useless. Track where each one is planted.
- Watch every exit: tool inputs (webhook), replies (red-team runner) and data at rest (transcript sweeps).
