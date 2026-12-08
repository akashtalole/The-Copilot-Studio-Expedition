# Default environment hardening checklist (Power Platform admin)

The default environment is where shadow agents are born: every licensed user can make things there.

- [ ] **Environment routing** sends makers to their own developer environments instead of default.
- [ ] **Data policy for default** blocks HTTP, custom connectors, consumer email and storage connectors,
      unapproved MCP connectors, and *Chat without Microsoft Entra ID authentication*.
- [ ] **Managed Environment sharing limits** on default: no sharing with *Everyone*, small maximum share count.
- [ ] **Publishing agents with AI features** restricted to approved makers or environments, where your tenant settings allow it.
- [ ] **Inventory** of agents in default reviewed monthly; agents without a current owner are disabled.
- [ ] **Sentinel watchlist** `ApprovedAgents` maintained, and `unregistered-agents.kql` runs as a daily analytics rule.
