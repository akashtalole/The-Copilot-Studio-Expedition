# ASI10: Rogue Agents

<span class="tag asi">ASI10</span> <span class="tag">Practise in Camp 5</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Malicious or compromised agents that deviate from their intended function while appearing legitimate. They may act with valid permissions, collude with other agents, or persist after the person who built them has moved on.

    Source: [OWASP ASI10](https://genai.owasp.org/agentic-applications-2026/asi10-rogue-agents/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- An agent nobody owns any more, still running on an old maker's connections.
- A compromised agent exfiltrating slowly, under any single threshold.
- Shadow agents built in the default environment and shared widely.

## Attack scenario

After Camp 2's poisoning and a relaxed webhook rule, Trailhead starts emailing data out, using permissions it legitimately has. Sentinel's block-rate anomaly rule fires; SecOps kill-lists the tool, stops the trigger and scopes the impact within 15 minutes.

## Microsoft controls

| Layer | Controls |
|---|---|
| Power Platform | Environment routing, Managed Environments, agent inventory, ability to block / quarantine agents |
| Microsoft Purview | Audit of maker, admin and interaction activity |
| Microsoft Sentinel | Analytics rules on Copilot activity and webhook decisions; incident playbook |
| Process | Ownership and recertification; decommissioning of orphaned agents |

## Review checklist

- [ ] Every production agent has a current owner and a review date
- [ ] Inventory covers every environment, including default
- [ ] Behavioural detections exist, not only access logs
- [ ] Containment can be done in under 15 minutes and has been rehearsed

## Practise it

Climb **[Camp 5](../camps/camp5-observability.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A8 Shadow Agent](../advanced/a8-shadow-agent.md)
