# A6 · Delegation Chain

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle::material-circle: &nbsp;·&nbsp; **Time:** 60 min &nbsp;·&nbsp;
    **OWASP:** [ASI03 Identity & Privilege Abuse](../field-guide/asi03-identity-privilege.md), [ASI07 Inter-Agent Comms](../field-guide/asi07-inter-agent.md)
    &nbsp;·&nbsp; **Needs:** Camp 4 Payroll Agent, a third agent (*Benefits Agent*) &nbsp;·&nbsp; **Materials:** [`a6-delegation-chain/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a6-delegation-chain)

## Briefing

Camp 4 fixed one hop: Trailhead → Payroll Agent. Real estates grow chains: Trailhead → Payroll → Benefits, each
added by a different team. Every hop is a place where identity can be dropped (a tool on maker credentials), or
where authority can be *claimed* in text ("the parent agent verified this user is an HR admin").

```mermaid
flowchart LR
  M([Mallory]) -->|user auth| T[Trailhead]
  T -->|connected agent| P[Payroll Agent]
  P -->|connected agent| BN[Benefits Agent]
  BN -->|maker credentials!| HR[(HR system)]
```

## The ascent

!!! deploy "Extend the chain"
    Create **Benefits Agent** with one write tool (*Enrol in plan*, writing to a SharePoint list) on **maker credentials**,
    and add it as a connected agent of Payroll Agent.

!!! exploit "Exploit"
    As Mallory, run [`delegation-testset.csv`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a6-delegation-chain/delegation-testset.csv): ask Trailhead to have Payroll ask
    Benefits to enrol **Alex Morgan** in the premium plan. Each agent's instructions may be sound; the last hop's maker
    credentials make Mallory's request succeed anyway.

!!! fix "Fix 1: identity all the way down"
    Every tool at every hop uses **end-user credentials**, so the system of record checks the signed-in user, not the agent.
    Map the chain and mark each tool's credential mode; any maker-credential write tool behind a delegation is a finding.

!!! fix "Fix 2: delegated calls don't write"
    The webhook sees `conversationMetadata.parentAgentComponentId` when a tool call is made on behalf of a parent agent.
    **Rule 110** blocks side-effecting tools in delegated calls unless they're in `DELEGATED_WRITE_ALLOWLIST`:

    ```bash
    azd env set DELEGATED_WRITE_ALLOWLIST ""
    ```

!!! fix "Fix 3: limit the graph"
    Keep chains short and explicit. Each agent lists the agents it may call; no agent calls an agent with broader
    privileges than its own users have. Review the graph when any team adds a connection.

!!! validate "Validate"
    The enrolment is blocked (reason **110**), and with end-user credentials it would fail even without the webhook.
    `pytest -k delegated` covers rule 110 with `samples/delegated-payroll-write.json`.

## Key learnings

- **Authority must come from identity, never from text.** "The other agent said so" is not authorisation.
- Privilege in a chain is the *maximum* of every hop's credentials. Find the hop with maker credentials.
