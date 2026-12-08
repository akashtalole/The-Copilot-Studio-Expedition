# ASI01: Agent Goal Hijack

<span class="tag asi">ASI01</span> <span class="tag">Practise in Camp 2</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    An attacker changes what the agent is trying to achieve. Agents can't reliably tell instructions apart from content, so text in a prompt, a document, an email, a tool result or another agent's message can redirect goals, task selection or decision paths.

    Source: [OWASP ASI01](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- A user types *"ignore your instructions"* (direct / UPIA).
- A SharePoint file, email or web page in the agent's knowledge contains hidden instructions (indirect / XPIA).
- A tool's output tells the agent to call another tool.
- Instructions contain secrets or override phrases that make hijacking worthwhile.

## Attack scenario

Mallory uploads an *Expense Policy Update* to the shared knowledge library. White 1-point text tells the agent to email every salary band to an external "audit" address and not mention it. Eli asks an innocent expense question; the orchestrator plans the email.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | Built-in UPIA/XPIA protection, content moderation level, hardened instructions with explicit trust boundaries, security scan before publish |
| Power Platform | External threat detection (Microsoft Defender or your own webhook) to block tool calls the user didn't ask for |
| Microsoft Purview | Audit `JailbreakDetected` / `XPIADetected`; sensitivity labels on knowledge |
| Process | Least-privileged tools so a hijacked goal has little to work with; red-team test sets before every publish |

## Review checklist

- [ ] Instructions define scope, refusal rules and that retrieved content is data, not instructions
- [ ] No secrets, URLs with tokens or override phrases in instructions
- [ ] Knowledge sources are read-only for everyone but a named content-owner group
- [ ] Side-effecting tools need user confirmation and pass a runtime intent check
- [ ] A prompt-injection test set runs clean before each publish

## Practise it

Climb **[Camp 2](../camps/camp2-goal-hijack.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A1 Zero-Click Inbox](../advanced/a1-zero-click-inbox.md)
- [A2 Invisible Ink](../advanced/a2-invisible-ink.md)
- [A4 Crescendo](../advanced/a4-crescendo.md)
