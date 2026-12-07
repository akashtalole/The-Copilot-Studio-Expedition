# Minimum safe baseline

A printable baseline for **any** Copilot Studio agent before it leaves a development environment.
Each control links to the Field Guide risk it addresses and the camp where you practise it.

!!! tip "Print me"
    Use your browser's print function. The checkboxes print as empty boxes so you can use this page
    as a review form.

## Admin checklist

Controls a Power Platform or tenant admin sets once per environment or tenant.

- [ ] **Environment strategy**: separate dev, test and production environments; makers build in their own [routed developer environments](https://learn.microsoft.com/power-platform/admin/default-environment-routing). <span class="tag asi">ASI03</span> <span class="tag asi">ASI10</span>
- [ ] **Managed Environments** turned on for test and production, with [sharing limits](https://learn.microsoft.com/power-platform/admin/managed-environment-sharing-limits) so agents cannot be shared with *Everyone*. <span class="tag asi">ASI03</span>
- [ ] **Data policies** classify connectors into Business / Non-business / Blocked, and block the Copilot Studio connectors you do not allow, such as *Chat without Microsoft Entra ID authentication*. ([Camp 3](../camps/camp3-tools.md)) <span class="tag asi">ASI02</span> <span class="tag asi">ASI03</span>
- [ ] **Connector endpoint filtering** for HTTP, custom connectors and MCP endpoints, limited to an allowlist. <span class="tag asi">ASI02</span> <span class="tag asi">ASI04</span>
- [ ] **External threat detection** configured for production environments, with error behaviour set to *Block the query* for high-risk agents. ([Camp 3](../camps/camp3-tools.md)) <span class="tag asi">ASI01</span> <span class="tag asi">ASI02</span>
- [ ] **Audit**: Purview audit is on, and Copilot Studio and AI interaction events are retained and forwarded to Microsoft Sentinel. ([Camp 5](../camps/camp5-observability.md)) <span class="tag asi">ASI10</span>
- [ ] **Agent inventory** reviewed monthly: owner, environment, authentication mode, tools, knowledge, channels. <span class="tag asi">ASI10</span>

## Maker checklist

Controls the agent owner sets in Copilot Studio.

- [ ] **Authentication** is *Authenticate with Microsoft* or *Authenticate manually*, never *No authentication*, unless the agent is public and grounded only in public data. ([Camp 1](../camps/camp1-identity.md)) <span class="tag asi">ASI03</span>
- [ ] **Tools run with end-user credentials** wherever the action touches user-scoped data. Maker credentials only for read-only, non-sensitive lookups. <span class="tag asi">ASI03</span>
- [ ] **Instructions** state scope, refusal rules and a data-handling rule; they do not contain secrets, URLs with tokens, or internal-only facts. ([Camp 2](../camps/camp2-goal-hijack.md)) <span class="tag asi">ASI01</span>
- [ ] **Knowledge** is scoped to specific sites, libraries or files the audience is entitled to read. Nothing is pointed at a whole tenant "just in case". <span class="tag asi">ASI06</span>
- [ ] **Write tools** (send, create, update, delete, pay) require **user confirmation** and have tight input descriptions. ([Camp 3](../camps/camp3-tools.md)) <span class="tag asi">ASI02</span> <span class="tag asi">ASI09</span>
- [ ] **Code interpreter** and **computer use** are off unless the scenario requires them. <span class="tag asi">ASI05</span>
- [ ] **MCP servers and custom connectors** come from an approved list, are owned by your organisation or a vetted vendor, and are reviewed when versions change. <span class="tag asi">ASI04</span>
- [ ] **Connected and child agents** are explicitly listed and have their own authentication; no agent can call an agent with broader privileges without a check. ([Camp 4](../camps/camp4-multi-agent.md)) <span class="tag asi">ASI07</span>
- [ ] **Autonomous triggers** have rate limits, an owner on call and a kill switch. <span class="tag asi">ASI08</span> <span class="tag asi">ASI10</span>
- [ ] **Security scan / runtime protection status** shows no open warnings before publishing. <span class="tag asi">ASI01</span>–<span class="tag asi">ASI10</span>
- [ ] **An evaluation test set** of attack prompts from `camps/*/attacks/` runs clean before every publish. ([Summit](../camps/summit.md))

## Reviewer sign-off

| Question | Evidence |
|---|---|
| Who can talk to this agent? | Authentication setting + sharing list |
| Whose identity does each tool use? | Tool credential settings |
| What can it read? | Knowledge sources + their permissions |
| What can it change? | Write tools + confirmation settings |
| Who else can it call, and who can call it? | Connected agents, MCP, A2A |
| How would we know it misbehaved, and how fast could we stop it? | Audit / Sentinel rule / owner on call / disable runbook |
