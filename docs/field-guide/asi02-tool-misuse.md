# ASI02: Tool Misuse and Exploitation

<span class="tag asi">ASI02</span> <span class="tag">Practise in Camp 3</span>

!!! quote "OWASP Top 10 for Agentic Applications 2026"
    The agent uses a legitimate tool, within its authorised privileges, in an unsafe way: exfiltrating data, taking destructive actions, chaining tools, or running up costs. Causes include injection, ambiguous instructions and poisoned tool definitions.

    Source: [OWASP ASI02](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/) (paraphrased; the OWASP page is the authoritative definition).

## How it shows up in Copilot Studio

- *Send email* with a model-chosen BCC.
- A SharePoint *Get items* call with no filter returns the whole list.
- An HTTP or custom connector reaches any URL the model invents.
- Bulk actions ("email all 300 staff") with no limit.

## Attack scenario

A user asks Trailhead to email a policy to a colleague. The planner fills a `bcc` input with an external address taken from a poisoned document. The tool has every right to send email; nothing checks the recipient.

## Microsoft controls

| Layer | Controls |
|---|---|
| Copilot Studio | User confirmation on write tools; precise tool and input descriptions; fixed input values where possible; remove unused tools |
| Power Platform | Data policies (Business / Non-business / Blocked), connector endpoint filtering, external threat detection with *Block the query* on errors |
| Microsoft Purview | DLP for Microsoft 365 Copilot and agents; sensitivity labels |
| Microsoft Defender | Real-time agent protection during runtime |

## Review checklist

- [ ] Every tool has an owner and a written purpose
- [ ] Write tools require confirmation and show the real inputs to the user
- [ ] Recipients, URLs and record scopes are constrained by design, not by instructions
- [ ] A runtime check blocks egress of sensitive data and external recipients
- [ ] Rate and volume limits exist for bulk operations

## Practise it

Climb **[Camp 3](../camps/camp3-tools.md)**, where you exploit and then fix this risk on the Trailhead lab agent.

**Advanced scenarios:**

- [A1 Zero-Click Inbox](../advanced/a1-zero-click-inbox.md)
- [A5 Breadcrumbs](../advanced/a5-breadcrumbs.md)
