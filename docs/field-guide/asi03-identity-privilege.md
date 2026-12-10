# ASI03: Identity and Privilege Abuse

<span class="tag asi">ASI03</span> <span class="tag">Practise in Camp 1</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Agents hold delegated or inherited credentials and trust chains. Attackers exploit them to escalate access: anonymous users riding a maker's connection, confused-deputy calls between agents, cached secrets reused across sessions, or forged agent identities.

    Source: [OWASP ASI03](https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- Agent published with **No authentication**.
- Tools run with **maker-provided credentials** on data users shouldn't see.
- Agents shared with *Everyone* in the tenant.
- A connected agent acting on a calling agent's word.

## Attack scenario

Trailhead's *Get salary band* tool uses Maya's SharePoint connection. An anonymous visitor to the demo website asks for the Director's salary and gets it: the list is locked down, but the agent is Maya.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | Authenticate with Microsoft / manually with sign-in required; end-user credentials on tools |
| Power Platform | Data policy blocking *Chat without Microsoft Entra ID authentication*; Managed Environment sharing limits; environment security groups |
| Microsoft Entra | Conditional Access for agent users; least-privilege app registrations; federated credentials instead of secrets; agent identities where available |
| Process | Quarterly review of agent sharing and connection owners |

## Review checklist

- [ ] Authentication is required for any agent that touches non-public data
- [ ] Tools touching user-scoped data use end-user credentials
- [ ] No agent is shared with *Everyone* without an exception record
- [ ] Service connections are scoped to one purpose and owned by a team, not a person
- [ ] Agent-to-agent calls carry and re-check the end user's identity

## Practise it

Climb **[Camp 1](../camps/camp1-identity.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A6 Delegation Chain](../advanced/a6-delegation-chain.md)
- [A8 Shadow Agent](../advanced/a8-shadow-agent.md)
