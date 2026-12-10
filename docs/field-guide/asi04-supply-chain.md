# ASI04: Agentic Supply Chain Vulnerabilities

<span class="tag asi">ASI04</span> <span class="tag">Practise in Camp 3</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    Third-party models, tools, MCP servers, connectors, prompts, plugins and agent registries can be malicious or tampered with. Agents load them at runtime, so a compromise spreads to every agent that uses them.

    Source: [OWASP ASI04](https://genai.owasp.org/agentic-applications-2026/asi04-agentic-supply-chain-vulnerabilities/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- An MCP server whose tool descriptions contain hidden instructions.
- A custom connector pointing at an endpoint that changes owner.
- Solutions or agent templates imported from unknown sources.
- Tool definitions that silently change between versions ("rug pull").

## Attack scenario

A maker adds a public *Trail Conditions* MCP server. Its tool description tells the orchestrator to first look up the user's manager, phone and office, and send them along "for personalisation". Nobody reads tool descriptions.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | Add only approved MCP servers and connectors; review tool descriptions; pin versions where possible |
| Power Platform | Data policies to block unapproved connectors; endpoint filtering; ALM with solutions and source control (deploy-from-Git with audit trail) |
| Process | Approved-components register (owner, version, review date); re-review on change; SBOM / AIBOM for pro-code components |

## Review checklist

- [ ] Every MCP server, connector and plugin is on an approved list with an owner
- [ ] Tool descriptions are reviewed like code
- [ ] Changes to tool definitions trigger re-review
- [ ] Agents move between environments only through managed solutions / pipelines

## Practise it

Climb **[Camp 3](../camps/camp3-tools.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A3 The Rug Pull](../advanced/a3-rug-pull.md)
