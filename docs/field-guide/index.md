# Field Guide: OWASP Top 10 for Agentic Applications 2026

One page per risk, written for people who build, run and review **Copilot Studio** agents. Each page gives:

- a plain-language summary (paraphrasing OWASP; follow the link for the official text)
- how the risk appears in Copilot Studio specifically
- an attack scenario from the workshop's Trailhead agent
- the Microsoft controls that address it, by layer
- a review checklist you can paste into a security review
- the camp where you practise it

<div class="grid cards" markdown>

-   **[ASI01: Agent Goal Hijack](asi01-goal-hijack.md)**

    ---

    An attacker changes what the agent is trying to achieve.

    <span class="tag">Camp 2</span>

-   **[ASI02: Tool Misuse and Exploitation](asi02-tool-misuse.md)**

    ---

    The agent uses a legitimate tool, within its authorised privileges, in an unsafe way: exfiltrating data, taking destructive actions, chaining tools, or running up costs.

    <span class="tag">Camp 3</span>

-   **[ASI03: Identity and Privilege Abuse](asi03-identity-privilege.md)**

    ---

    Agents hold delegated or inherited credentials and trust chains.

    <span class="tag">Camp 1</span>

-   **[ASI04: Agentic Supply Chain Vulnerabilities](asi04-supply-chain.md)**

    ---

    Third-party models, tools, MCP servers, connectors, prompts, plugins and agent registries can be malicious or tampered with.

    <span class="tag">Camp 3</span>

-   **[ASI05: Unexpected Code Execution (RCE)](asi05-code-execution.md)**

    ---

    Agents that generate and run code can be steered, through injection, tool misuse or unsafe deserialisation, into executing attacker-chosen code, leading to host or container compromise, persistence or sandbox escape.

    <span class="tag">Camp 3</span>

-   **[ASI06: Memory & Context Poisoning](asi06-memory-poisoning.md)**

    ---

    Agents rely on stored and retrieved information: knowledge indexes, conversation history, variables, memory.

    <span class="tag">Camp 2</span>

-   **[ASI07: Insecure Inter-Agent Communication](asi07-inter-agent.md)**

    ---

    Multi-agent systems depend on agents talking to agents.

    <span class="tag">Camp 4</span>

-   **[ASI08: Cascading Failures](asi08-cascading-failures.md)**

    ---

    A single fault (a hallucination, a malicious input, a broken tool) spreads through connected agents, automations and triggers, amplifying into wide operational, financial or security impact.

    <span class="tag">Camp 4</span>

-   **[ASI09: Human-Agent Trust Exploitation](asi09-human-trust.md)**

    ---

    Users come to trust fluent, confident agents.

    <span class="tag">Camp 4</span>

-   **[ASI10: Rogue Agents](asi10-rogue-agents.md)**

    ---

    Malicious or compromised agents that deviate from their intended function while appearing legitimate.

    <span class="tag">Camp 5</span>

</div>

See also the [framework crosswalk](crosswalk.md) and the [minimum safe baseline](../start/baseline.md).

!!! info "About the source"
    The [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
    was released by the OWASP GenAI Security Project in December 2025. OWASP content is licensed CC BY-SA 4.0.
    This guide paraphrases it and adds Copilot Studio-specific guidance; it isn't an official OWASP publication.
