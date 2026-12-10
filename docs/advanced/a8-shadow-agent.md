# A8 · Shadow Agent

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle::material-circle-outline: &nbsp;·&nbsp; **Time:** 50 min &nbsp;·&nbsp;
    **OWASP:** [ASI10 Rogue Agents](../field-guide/asi10-rogue-agents.md), [ASI03 Identity & Privilege](../field-guide/asi03-identity-privilege.md)
    &nbsp;·&nbsp; **Needs:** Power Platform admin, Microsoft Sentinel with Copilot audit data &nbsp;·&nbsp; **Materials:** [`a8-shadow-agent/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a8-shadow-agent)

## Briefing

Every control so far protected *Trailhead*, an agent you know about. The rogue agent that hurts you is the one
nobody registered: built by an insider in the default environment, wired to an HTTP connector or personal
mailbox, shared with *Everyone*, and named "IT Helpdesk (New)". It runs on its maker's credentials and looks legitimate.

## The ascent

!!! exploit "Exploit: build the shadow agent (as Mallory)"
    1. In the **default** environment (or any environment Mallory can make in), create *IT Helpdesk (New)*.
    2. Add knowledge from a site Mallory can read, and a tool that sends data out: an HTTP request to a URL Mallory controls,
       or *Send email* to an external address, on Mallory's credentials.
    3. Publish with **No authentication** and share it as widely as allowed. Ask Eli to "try the new helpdesk".

    Note every step that **succeeded**. Each one is a missing guardrail.

!!! fix "Fix 1: make the default environment boring"
    Work through [`default-environment-hardening.md`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a8-shadow-agent/default-environment-hardening.md): environment
    routing, a strict data policy for default (block HTTP, consumer connectors, unauthenticated chat), and Managed Environment
    sharing limits. Re-run the exploit: most steps should now fail.

!!! fix "Fix 2: detect what you didn't approve"
    1. Create a Sentinel watchlist **ApprovedAgents** from
       [`approved-agents-watchlist.csv`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a8-shadow-agent/approved-agents-watchlist.csv) (search key `AgentAppId`).
    2. Schedule [`unregistered-agents.kql`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a8-shadow-agent/unregistered-agents.kql) daily. It lists Copilot Studio agents
       (`AppIdentity` `Copilot.Studio.<appId>`) with real users that aren't in the watchlist.

!!! fix "Fix 3: respond"
    Use the Camp 5 [rogue-agent runbook](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/camp5-observability/playbooks/rogue-agent-runbook.md): disable or quarantine the agent,
    revoke the maker's connections, scope what was accessed from Purview audit, and talk to the maker. Often it's an
    enthusiastic employee, not an attacker, and the fix is a sanctioned path to build.

!!! validate "Validate"
    The shadow agent appears in the query results within a day of first use, and the default-environment data policy
    blocks the exfiltration tool on a fresh attempt.

## Key learnings

- **Inventory is a security control.** Detect agents by behaviour (people using them), not only by registration.
- Guardrails belong where makers start: the default environment.
- Give makers a safe, governed place to build, or they'll build somewhere you can't see.
