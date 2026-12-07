# Framework crosswalk

How the agentic risks relate to frameworks your security team may already use. The mappings are
approximate and meant to help you find related guidance, not to define equivalence.

| OWASP Agentic 2026 | OWASP LLM Top 10 (2025) | MITRE ATLAS (technique family) | Microsoft control families | Camp |
|---|---|---|---|---|
| [ASI01 Agent Goal Hijack](asi01-goal-hijack.md) | LLM01 Prompt Injection, LLM07 System Prompt Leakage | LLM prompt injection, LLM jailbreak | Prompt Shields / UPIA-XPIA protection, threat detection | 2 |
| [ASI02 Tool Misuse](asi02-tool-misuse.md) | LLM06 Excessive Agency, LLM05 Improper Output Handling | LLM plugin compromise, exfiltration via AI agent tool | Data policies, tool confirmation, runtime threat detection | 3 |
| [ASI03 Identity & Privilege Abuse](asi03-identity-privilege.md) | LLM06 Excessive Agency, LLM02 Sensitive Information Disclosure | Valid accounts, privilege escalation | Entra ID, end-user credentials, Managed Environments | 1 |
| [ASI04 Supply Chain](asi04-supply-chain.md) | LLM03 Supply Chain | AI supply chain compromise | Connector governance, endpoint filtering, ALM | 3 |
| [ASI05 Unexpected Code Execution](asi05-code-execution.md) | LLM05 Improper Output Handling | Command and scripting interpreter | Code interpreter controls, sandboxing | 3 |
| [ASI06 Memory & Context Poisoning](asi06-memory-poisoning.md) | LLM04 Data and Model Poisoning, LLM08 Vector and Embedding Weaknesses | Poisoning of retrieval / RAG content | Knowledge scoping, Purview labels, XPIA audit | 2 |
| [ASI07 Insecure Inter-Agent Comms](asi07-inter-agent.md) | LLM06 Excessive Agency | (emerging) | Agent identities, end-user auth on downstream agents | 4 |
| [ASI08 Cascading Failures](asi08-cascading-failures.md) | LLM10 Unbounded Consumption | Denial of AI service, cost harvesting | Trigger caps, kill switch, monitoring | 4, 5 |
| [ASI09 Human-Agent Trust Exploitation](asi09-human-trust.md) | LLM09 Misinformation | Phishing via AI agent | Citations, approvals, link allowlist | 4 |
| [ASI10 Rogue Agents](asi10-rogue-agents.md) | LLM06 Excessive Agency | (emerging) | Inventory, Purview audit, Sentinel, quarantine | 5 |

## Related guidance

- [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/)
- [OWASP MCP Top 10 Security Guidance for Azure](https://microsoft.github.io/mcp-azure-security-guide/): if your agent uses MCP servers you build
- [MITRE ATLAS](https://atlas.mitre.org/)
- [Copilot Studio security and governance](https://learn.microsoft.com/microsoft-copilot-studio/security-and-governance)
