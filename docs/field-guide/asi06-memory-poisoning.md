# ASI06: Memory & Context Poisoning

<span class="tag asi">ASI06</span> <span class="tag">Practise in Camp 2</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Agents rely on stored and retrieved information: knowledge indexes, conversation history, variables, memory. Corrupting that store makes every later answer, for every user, carry the attacker's content.

    Source: [OWASP ASI06](https://genai.owasp.org/agentic-applications-2026/asi06-memory-context-poisoning/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- A poisoned file in an indexed SharePoint library.
- Global variables or conversation state filled from untrusted input and reused.
- Web knowledge sources an attacker can edit.

## Attack scenario

The poisoned *Expense Policy Update* stays in the index for weeks. Every expense question from every employee pulls it into context. Removing the file is the only real fix, so you first need to *find* it.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | Narrow knowledge scope; prefer curated libraries over whole sites or public web |
| SharePoint / Purview | Read-only libraries with versioning and approval; sensitivity labels; Restricted Content Discovery |
| Detection | Purview audit `XPIADetected` on accessed resources; hunting query to locate the poisoned resource |

## Review checklist

- [ ] Knowledge sources are curated, owned and read-only to most users
- [ ] Writes to knowledge libraries are versioned and reviewed
- [ ] You can list every knowledge source of every production agent
- [ ] A detection exists for repeated XPIA hits from the same resource

## Practise it

Climb **[Camp 2](../camps/camp2-goal-hijack.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A2 Invisible Ink](../advanced/a2-invisible-ink.md)
