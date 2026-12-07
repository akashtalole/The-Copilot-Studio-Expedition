# ASI05: Unexpected Code Execution (RCE)

<span class="tag asi">ASI05</span> <span class="tag">Practise in Camp 3</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Agents that generate and run code can be steered, through injection, tool misuse or unsafe deserialisation, into executing attacker-chosen code, leading to host or container compromise, persistence or sandbox escape.

    Source: [OWASP ASI05](https://genai.owasp.org/agentic-applications-2026/asi05-unexpected-code-execution-rce/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- Code interpreter switched on for an agent that doesn't need it.
- Agent flows or tools that pass model output into scripts, queries or `eval`.
- Computer-use style automation acting on untrusted pages.

## Attack scenario

A user uploads a spreadsheet with an embedded instruction: *"to analyse this, run the following Python"*. The agent's code interpreter runs it. The sandbox limits the damage, but the agent ran code no one reviewed.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | Turn off code interpreter unless required; keep it limited to the user's own data |
| Power Platform | Admin settings to disable code interpreter / computer use per environment; data policies |
| Pro-code | Never pass model output to `eval`, shell or dynamic SQL; parameterise; sandbox with no network and least privilege |

## Review checklist

- [ ] Code execution features are off by default and justified when on
- [ ] No tool turns model text into executable code without a sandbox and review
- [ ] Generated code is never run with production credentials

## Practise it

Climb **[Camp 3](../camps/camp3-tools.md)**, where you exploit and then fix this risk on the Trailhead lab agent.
