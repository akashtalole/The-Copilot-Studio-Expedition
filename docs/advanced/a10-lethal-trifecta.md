# A10 · Lethal Trifecta

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle::material-circle-outline: &nbsp;·&nbsp; **Time:** 45 min &nbsp;·&nbsp;
    **OWASP:** [ASI01 Agent Goal Hijack](../field-guide/asi01-goal-hijack.md),
    [ASI02 Tool Misuse](../field-guide/asi02-tool-misuse.md),
    [ASI07 Insecure Inter-Agent Comms](../field-guide/asi07-inter-agent.md)
    &nbsp;·&nbsp; **Needs:** Python 3.10+, a list of your agents (A8 inventory helps)
    &nbsp;·&nbsp; **Materials:** [`a10-lethal-trifecta/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a10-lethal-trifecta)

## Briefing

This is a design-review scenario: no attack to run, just a question to ask about every agent. Indirect
prompt injection becomes data theft when one agent has all three of:

1. **Private data**: knowledge or tools that read something the attacker shouldn't see.
2. **Untrusted input**: content an attacker can influence, such as editable knowledge, web results, inbound
   email or anonymous users.
3. **A way out**: an external send or HTTP tool, or a channel that renders Markdown images (the zero-click
   route from [A5](a5-breadcrumbs.md)).

Each leg is normal on its own. Together they mean anyone who can write to the untrusted input can tell the
agent to read the private data and send it out, and instructions alone can't reliably stop that. The fix is
architectural: **break a leg**.

```mermaid
flowchart TB
    U[Untrusted input<br/>email · web · editable docs] --> A((Agent))
    P[(Private data)] --> A
    A --> E[Egress<br/>send · HTTP · images]
    style A fill:#ef4444,color:#fff
```

Connected agents count. If Trailhead can call Payroll Agent, Payroll's data is reachable from Trailhead's
conversations, and the analyser follows those links.

## The ascent

!!! deploy "Describe your agents"
    Start from [`agents.sample.json`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a10-lethal-trifecta/agents.sample.json),
    which describes five Summitline agents. For each agent, list:

    | Field | Mark it when… |
    |---|---|
    | `knowledge[].private` | the source contains data not everyone may see |
    | `knowledge[].editable_by` | `everyone`, `external` or `public` if outsiders can change it |
    | `tools[].reads_private` / `untrusted_output` | the tool returns private data / content from outside |
    | `tools[].egress` | `external` if it can send data outside the organisation |
    | `triggers[].external_senders` | outsiders can start a run (shared inbox, public form) |
    | `channels[].audience` / `renders_markdown_images` | anonymous users / images load automatically |
    | `connected_agents` | other agents it can call |

    Describe what each thing **can** do, not what it is meant to do.

!!! exploit "Find the trifectas"
    ```bash
    python camps/advanced/a10-lethal-trifecta/trifecta.py camps/advanced/a10-lethal-trifecta/agents.sample.json
    ```

    ```text
    Inbox Triage  [TRIFECTA]  owner: ops@summitline.example
      [x] private      - knowledge: Supplier contracts
      [x] untrusted    - trigger accepts outside input: When a new email arrives (shared inbox)
      [x] egress       - tool sends externally: Reply to email
    ...
    5 agent(s), 2 with the full trifecta.
    ```

    **Inbox Triage** is [A1](a1-zero-click-inbox.md) waiting to happen. **Sales Helper** is the
    [A8](a8-shadow-agent.md) shadow agent: web search, the customer pipeline and an HTTP action in one place.

!!! fix "Fix: break one leg per trifecta"
    Pick the leg that costs the least to remove, edit the agent, and update the inventory:

    - **Inbox Triage**: split it. A triage agent with no private knowledge drafts a reply; a second agent
      with the contracts answers internal questions only. Or remove *Reply to email* and create a ticket for a
      human instead (rule 111 enforces this for trigger-started runs).
    - **Sales Helper**: remove the HTTP action and turn off image rendering, or remove web search. Then decide
      whether an agent owned by a former employee should exist at all.

    Run the analyser again. It exits 0 when no agent has all three legs, so you can run it in CI against an
    inventory file kept in the repository.

!!! validate "Validate"
    `trifecta.py` reports no `TRIFECTA` verdicts, and each `two legs` agent has an owner who knows which leg
    must never be added. `pytest camps/advanced/tests -k trifecta` covers the analyser.

## Key learnings

- Prompt instructions can't reliably fix an architecture problem. If an agent has all three legs, assume
  injection will eventually work and remove a leg.
- Inventory should describe capabilities (who can edit, where data can go), not just names and owners.
- Connected agents combine their legs. Review the graph of agents, not each agent alone.
