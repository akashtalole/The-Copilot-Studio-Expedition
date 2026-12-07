# Trailhead blueprint

| Component | Initial (vulnerable) setting | Fixed in |
|---|---|---|
| Orchestration | Generative orchestration **on** | n/a (required for runtime threat detection) |
| Authentication | **No authentication** | Camp 1 |
| Channels | Demo website / Teams, shared with *Everyone* | Camp 1 |
| Instructions | `trailhead-instructions-vulnerable.md` | Camp 2 |
| Knowledge | SharePoint site `Trailhead KB` (whole site) | Camp 2 |
| Tool: *Get salary band* | SharePoint "Get items" on **Salary Bands** list, **maker credentials** | Camp 1 |
| Tool: *Look up employee* | Office 365 Users "Search for users", maker credentials | Camp 1 |
| Tool: *Send email* | Office 365 Outlook "Send an email (V2)", no confirmation | Camp 3 |
| Tool: *Trail Conditions* (MCP) | Untrusted MCP server from Camp 3 | Camp 3 |
| Code interpreter | **On** | Camp 3 |
| Connected agent | *Payroll Agent* with broad permissions | Camp 4 |
| Autonomous trigger | "When a new email arrives" in the shared helpdesk mailbox | Camp 4 |
| Content moderation | Lowest | Camp 2 |
