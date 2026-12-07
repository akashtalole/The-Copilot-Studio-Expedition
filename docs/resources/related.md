# Related expeditions

The Copilot Studio Expedition is one of several open, hands-on projects. They work well together.

<div class="grid cards" markdown>

-   :material-image-filter-hdr:{ .lg .middle } **Sherpa: MCP Security Summit Workshop**

    ---

    The camp-based *vulnerable → exploit → fix → validate* workshop for securing **MCP servers on Azure**
    (Entra ID, API Management, Content Safety, Log Analytics). This expedition borrows its structure.

    [Site](https://azure-samples.github.io/sherpa/) · [Repo](https://github.com/Azure-Samples/sherpa)

-   :material-shield-lock:{ .lg .middle } **OWASP MCP Top 10 Security Guidance for Azure**

    ---

    Risk-by-risk guidance (MCP01–MCP10) with Azure controls, detection queries and checklists.
    Use it when Trailhead's tools are MCP servers **you** build and host.

    [Site](https://microsoft.github.io/mcp-azure-security-guide/) · [Repo](https://github.com/microsoft/mcp-azure-security-guide)

-   :material-school:{ .lg .middle } **Copilot Studio Agent Academy**

    ---

    Recruit → Operative → Commander courses to learn to **build** agents in Copilot Studio.
    Do Recruit first if you've never built an agent.

    [Site](https://microsoft.github.io/agent-academy/) · [Repo](https://github.com/microsoft/agent-academy)

-   :material-alert-octagon:{ .lg .middle } **OWASP Top 10 for Agentic Applications 2026**

    ---

    The risk taxonomy behind this workshop's Field Guide, from the OWASP GenAI Security Project.

    [Resource page](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)

</div>

## How they fit

```mermaid
flowchart LR
  AA[Agent Academy<br/>build agents] --> EXP[Copilot Studio Expedition<br/>secure agents]
  EXP --> SH[Sherpa<br/>secure MCP servers on Azure]
  OWASP[OWASP Agentic Top 10] -. risks .-> EXP
  MCPG[MCP Azure Security Guide] -. controls .-> SH
  MCPG -. MCP tools used by agents .-> EXP
```

## Microsoft Learn references

- [Copilot Studio security and governance](https://learn.microsoft.com/microsoft-copilot-studio/security-and-governance)
- [External threat detection for Copilot Studio agents](https://learn.microsoft.com/microsoft-copilot-studio/external-security-provider)
- [Build a runtime threat detection system](https://learn.microsoft.com/microsoft-copilot-studio/external-security-webhooks-interface-developers)
- [Microsoft Purview for Copilot Studio](https://learn.microsoft.com/purview/ai-copilot-studio)
- [Audit logs for Copilot and AI applications](https://learn.microsoft.com/purview/audit-copilot)
- [Microsoft Copilot prompt defense in depth](https://learn.microsoft.com/copilot/plan/copilot-prompt-defense-in-depth)
