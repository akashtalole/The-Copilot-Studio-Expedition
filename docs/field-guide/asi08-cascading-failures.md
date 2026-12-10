# ASI08: Cascading Failures

<span class="tag asi">ASI08</span> <span class="tag">Practise in Camp 4</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    A single fault (a hallucination, a malicious input, a broken tool) spreads through connected agents, automations and triggers, amplifying into wide operational, financial or security impact.

    Source: [OWASP ASI08](https://genai.owasp.org/agentic-applications-2026/asi08-cascading-failures/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- An autonomous email trigger replying to its own replies.
- One agent's wrong answer becoming another agent's input.
- A failing tool retried without limit.

## Attack scenario

Trailhead's email trigger replies to an auto-responder, which replies back. Hundreds of runs later the credit budget is gone and the helpdesk mailbox is full.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio / flows | Trigger filters, run caps, loop detection, timeouts |
| Runtime | Webhook kill-list as an emergency brake; fail-closed error behaviour |
| Monitoring | Alerts on run volume, error rate and block rate per agent |

## Review checklist

- [ ] Every autonomous trigger has a filter, a rate cap and an owner
- [ ] There is a documented kill switch that works without a republish
- [ ] Downstream agents validate inputs from upstream agents
- [ ] Alerts exist for volume and error spikes

## Practise it

Climb **[Camp 4](../camps/camp4-multi-agent.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A1 Zero-Click Inbox](../advanced/a1-zero-click-inbox.md)
- [A7 Denial of Wallet](../advanced/a7-denial-of-wallet.md)
