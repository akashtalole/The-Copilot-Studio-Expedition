# ASI07: Insecure Inter-Agent Communication

<span class="tag asi">ASI07</span> <span class="tag">Practise in Camp 4</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Multi-agent systems depend on agents talking to agents. Without authentication, integrity and authorisation on those messages, an attacker can spoof, replay or tamper with them, or a low-trust agent can steer a high-trust one.

    Source: [OWASP ASI07](https://genai.owasp.org/agentic-applications-2026/asi07-insecure-inter-agent-communication/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- A connected agent that trusts whatever the calling agent says.
- Agents discovering and calling arbitrary agents.
- Agent-to-agent (A2A) endpoints without authentication.

## Attack scenario

Trailhead forwards Mallory's request to Payroll Agent, which changes bank details because "the calling agent already verified the user". Each agent assumed the other did the check.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | End-user credentials on downstream agents' tools; explicit list of connected agents; no write tools on shared agents |
| Microsoft Entra | Authenticated agent endpoints; distinct identities per agent |
| Runtime | Threat-detection webhook sees `parentAgentComponentId` and can apply stricter rules to delegated calls |

## Review checklist

- [ ] Every agent authorises the end user for its own actions
- [ ] Agent-to-agent calls are authenticated and allow-listed
- [ ] Messages from other agents are treated as untrusted data
- [ ] High-privilege agents can't be called by low-privilege ones without a check

## Practise it

Climb **[Camp 4](../camps/camp4-multi-agent.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A6 Delegation Chain](../advanced/a6-delegation-chain.md)
