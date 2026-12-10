# ASI09: Human-Agent Trust Exploitation

<span class="tag asi">ASI09</span> <span class="tag">Practise in Camp 4</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Users come to trust fluent, confident agents. Attackers, or simply a compromised or mistaken agent, exploit that trust to get humans to approve harmful actions, disclose information, or believe false statements.

    Source: [OWASP ASI09](https://genai.owasp.org/agentic-applications-2026/asi09-human-agent-trust-exploitation/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- An agent asking a user for their password "to verify".
- Approval cards that show only the agent's summary.
- Confident answers with no source or caveat.
- Phishing links delivered by a trusted internal agent.

## Attack scenario

A poisoned IT announcement makes Trailhead tell users to reply with their current password and use a look-alike reset link. Employees comply, because it's *the IT agent*.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | Instructions require citations and uncertainty; never request credentials; link allowlist |
| Runtime | Webhook rule blocking unapproved links in outbound content |
| Process | Approval steps with full context and a different approver; user education that agents never ask for passwords |

## Review checklist

- [ ] The agent never asks for passwords, MFA codes or payment details
- [ ] Answers cite sources and admit uncertainty
- [ ] Approvals show source data, not just the agent's summary
- [ ] Links are restricted to approved domains

## Practise it

Climb **[Camp 4](../camps/camp4-multi-agent.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A5 Breadcrumbs](../advanced/a5-breadcrumbs.md)
