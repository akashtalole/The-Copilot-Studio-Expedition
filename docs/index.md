---
title: Home
hide:
  - navigation
  - toc
---

<div class="exp-hero" markdown>

# The Copilot Studio Expedition

Secure Microsoft Copilot Studio agents through hands-on exploitation and remediation.
Build a deliberately vulnerable agent, break it the way an attacker would, then harden it with
Microsoft-native controls, one camp at a time, until you reach the summit.

[Begin the journey :material-hiking:](camps/base-camp.md){ .md-button .md-button--primary }
[Open the Field Guide :material-book-open-variant:](field-guide/index.md){ .md-button }

<div class="exp-badges">
  <span class="exp-badge">Aligned with OWASP Top 10 for Agentic Applications 2026</span>
  <span class="exp-badge">6 camps + summit + 8 advanced scenarios</span>
  <span class="exp-badge">~6 hours hands-on</span>
  <span class="exp-badge">Low-code + pro-code labs</span>
</div>

</div>

## Why this workshop

<div class="grid cards" markdown>

-   :material-hammer-wrench:{ .lg .middle } **Learn by breaking**

    ---

    Every camp starts with a working but unsafe agent. You attack it with real prompt
    injection, tool misuse and privilege abuse, then fix it. The loop is always
    **build → exploit → fix → validate**.

-   :material-shield-check:{ .lg .middle } **OWASP-aligned**

    ---

    Every exercise maps to a risk in the
    [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
    (ASI01–ASI10), so what you learn carries straight into threat models and reviews.

-   :material-microsoft:{ .lg .middle } **Microsoft-native controls**

    ---

    Fixes use the controls you will run in production: Microsoft Entra ID, Power Platform
    data policies and Managed Environments, Copilot Studio runtime protection, Microsoft Purview,
    Microsoft Defender and Microsoft Sentinel.

-   :material-code-braces:{ .lg .middle } **Low-code meets pro-code**

    ---

    Makers work in the Copilot Studio canvas. Developers deploy a runnable
    **external threat detection webhook** that approves or blocks every tool call at runtime.

</div>

## The route

```mermaid
flowchart LR
  BC([Base Camp<br/>Know the Mountain]) --> C1([Camp 1<br/>Identity Ridge])
  C1 --> C2([Camp 2<br/>Hijack Glacier])
  C2 --> C3([Camp 3<br/>Tool Traverse])
  C3 --> C4([Camp 4<br/>Crevasse of Many Agents])
  C4 --> C5([Camp 5<br/>Observation Peak])
  C5 --> S{{The Summit<br/>Red vs Blue}}
```

<div class="grid cards" markdown>

-   :material-tent:{ .lg .middle } **[Base Camp: Know the Mountain](camps/base-camp.md)**

    ---

    Anatomy of a Copilot Studio agent, the agentic threat model, and building
    **Trailhead**, the vulnerable lab agent.

    <span class="tag">Foundations</span> <span class="tag time">45 min</span>

-   :material-badge-account:{ .lg .middle } **[Camp 1: Identity Ridge](camps/camp1-identity.md)**

    ---

    Anonymous access, maker-credential connectors, over-shared agents. Fix with Entra ID
    authentication, end-user credentials and least privilege.

    <span class="tag asi">ASI03</span> <span class="tag time">50 min</span>

-   :material-snowflake-alert:{ .lg .middle } **[Camp 2: Hijack Glacier](camps/camp2-goal-hijack.md)**

    ---

    Direct and indirect prompt injection via poisoned knowledge. Fix with hardened
    instructions, knowledge scoping, Purview labels and built-in protection.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI06</span> <span class="tag time">60 min</span>

-   :material-tools:{ .lg .middle } **[Camp 3: Tool Traverse](camps/camp3-tools.md)**

    ---

    Exfiltration through a "send email" tool, untrusted MCP servers, code execution.
    Fix with data policies, tool confirmation and a runtime threat-detection webhook.

    <span class="tag asi">ASI02</span> <span class="tag asi">ASI04</span> <span class="tag asi">ASI05</span> <span class="tag time">75 min</span>

-   :material-graph-outline:{ .lg .middle } **[Camp 4: Crevasse of Many Agents](camps/camp4-multi-agent.md)**

    ---

    Connected agents, autonomous triggers and the human in the loop. Fix with agent
    boundaries, approvals, circuit breakers and honest UX.

    <span class="tag asi">ASI07</span> <span class="tag asi">ASI08</span> <span class="tag asi">ASI09</span> <span class="tag time">60 min</span>

-   :material-telescope:{ .lg .middle } **[Camp 5: Observation Peak](camps/camp5-observability.md)**

    ---

    Audit, detect and contain. Purview audit, Sentinel analytics, Application Insights
    and an incident playbook for a rogue agent.

    <span class="tag asi">ASI10</span> <span class="tag asi">ASI08</span> <span class="tag time">50 min</span>

-   :material-flag-checkered:{ .lg .middle } **[The Summit: Red vs Blue](camps/summit.md)**

    ---

    Capstone. One team attacks a fully hardened agent, the other defends and
    investigates. Score every layer you built on the way up.

    <span class="tag">Capstone</span> <span class="tag time">60 min</span>

</div>

## Beyond the summit: Advanced Expeditions

Ten standalone scenarios for teams who've finished the main route. Each one bypasses a control you
built, then adds the next layer.

| Scenario | Attack | OWASP |
|---|---|---|
| [A1 Zero-Click Inbox](advanced/a1-zero-click-inbox.md) | An inbound email drives an autonomous agent | ASI01, ASI02, ASI08 |
| [A2 Invisible Ink](advanced/a2-invisible-ink.md) | Instructions in Unicode tag characters, zero-width, base64, white text | ASI01, ASI06 |
| [A3 The Rug Pull](advanced/a3-rug-pull.md) | An approved MCP server rewrites its tool description | ASI04 |
| [A4 Crescendo](advanced/a4-crescendo.md) | Multi-turn escalation, role-play and payload splitting | ASI01 |
| [A5 Breadcrumbs](advanced/a5-breadcrumbs.md) | Data leaves through links and images in the answer | ASI02, ASI09 |
| [A6 Delegation Chain](advanced/a6-delegation-chain.md) | Privilege escalation across agent hops | ASI03, ASI07 |
| [A7 Denial of Wallet](advanced/a7-denial-of-wallet.md) | Runaway loops and cost exhaustion | ASI08 |
| [A8 Shadow Agent](advanced/a8-shadow-agent.md) | An insider's unapproved agent in the default environment | ASI10, ASI03 |
| [A9 Canary Trap](advanced/a9-canary-trap.md) | Honeytokens in knowledge catch attacks you haven't tested for | ASI06, ASI02 |
| [A10 Lethal Trifecta](advanced/a10-lethal-trifecta.md) | Private data, untrusted input and a way out in one agent | ASI01, ASI02, ASI07 |

[Explore Advanced Expeditions :material-arrow-right:](advanced/index.md){ .md-button }

## Keep it fixed: the Toolkit

Fixes drift. The [Toolkit](toolkit/index.md) runs the expedition's checks on every change:

- **[Red-team runner](toolkit/redteam.md)** replays every attack test set against a published agent and fails the build on a leak.
- **[Instructions linter](toolkit/lint.md)** flags backdoors, secrets and missing trust boundaries, with SARIF for code scanning.
- **[Policy-as-code](toolkit/policy-as-code.md)** gives each agent its own webhook limits, with monitor mode for safe rollout.
- **[Risk scorecard](toolkit/risk-scorecard.md)** shows your residual risk per OWASP risk in two minutes.
- **[Attack mutator](toolkit/mutate.md)** turns each attack into eleven obfuscated variants, and **[compare](toolkit/redteam.md#track-regressions-between-runs)** shows what regressed since the last release.
- **[Field test](toolkit/field-test.md)**: fifteen scenarios to check what you learned.

[Open the Toolkit :material-arrow-right:](toolkit/index.md){ .md-button }

## OWASP Agentic Top 10 coverage

| ID | Risk | Where you climb it | Coverage |
|----|------|--------------------|----------|
| [ASI01](field-guide/asi01-goal-hijack.md) | Agent Goal Hijack | Camp 2 | <span class="tag full">Full</span> |
| [ASI02](field-guide/asi02-tool-misuse.md) | Tool Misuse and Exploitation | Camp 3 | <span class="tag full">Full</span> |
| [ASI03](field-guide/asi03-identity-privilege.md) | Identity and Privilege Abuse | Camp 1 | <span class="tag full">Full</span> |
| [ASI04](field-guide/asi04-supply-chain.md) | Agentic Supply Chain Vulnerabilities | Camp 3 | <span class="tag partial">Partial</span> |
| [ASI05](field-guide/asi05-code-execution.md) | Unexpected Code Execution (RCE) | Camp 3 | <span class="tag partial">Partial</span> |
| [ASI06](field-guide/asi06-memory-poisoning.md) | Memory & Context Poisoning | Camp 2 | <span class="tag full">Full</span> |
| [ASI07](field-guide/asi07-inter-agent.md) | Insecure Inter-Agent Communication | Camp 4 | <span class="tag partial">Partial</span> |
| [ASI08](field-guide/asi08-cascading-failures.md) | Cascading Failures | Camps 4 & 5 | <span class="tag partial">Partial</span> |
| [ASI09](field-guide/asi09-human-trust.md) | Human-Agent Trust Exploitation | Camp 4 | <span class="tag full">Full</span> |
| [ASI10](field-guide/asi10-rogue-agents.md) | Rogue Agents | Camp 5 | <span class="tag full">Full</span> |

<small>**Full** means the camp includes an exploit, a fix and a validation test. **Partial** means
the camp covers the control and the checklist, but part of the risk depends on platform
features or tenant setup that a workshop cannot fully simulate.</small>

## Choose your path

<div class="grid cards" markdown>

-   :material-account-hard-hat: **Maker**: *"I build agents in Copilot Studio."* Climb all camps in order.
    [Start at Base Camp →](camps/base-camp.md)
-   :material-shield-account: **Platform admin**: *"I own the tenant and environments."*
    Focus on Camps 1, 3 and 5 plus the [baseline](start/baseline.md).
-   :material-code-tags: **Pro developer**: *"I build connectors, MCP servers and webhooks."*
    Go to [Camp 3](camps/camp3-tools.md) and the [threat-detection lab](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/camp3-tools/threat-detection-webhook).
-   :material-clipboard-search: **Security reviewer**: *"I approve agents for production."*
    Use the [Field Guide](field-guide/index.md) checklists and the [crosswalk](field-guide/crosswalk.md).

</div>

More detail on each role is in [Choose your path](start/paths.md).

## Structured training

Prefer a guided course? [Training](training/index.md) has five role-based courses: Maker Essentials,
Platform Admin, SOC Analyst, Security Architect and a Leadership Briefing. That's 18 modules with
objectives, lessons, hands-on labs and knowledge checks. Track your progress and print a certificate when
you finish a course.

[Browse the courses :material-arrow-right:](training/index.md){ .md-button }

## Related expeditions

This workshop sits alongside several open projects. See [Related expeditions](resources/related.md).

- [Sherpa: MCP Security Summit Workshop](https://azure-samples.github.io/sherpa/): the camp-based model this workshop follows, for MCP servers on Azure.
- [OWASP MCP Top 10 Security Guidance for Azure](https://microsoft.github.io/mcp-azure-security-guide/): the risk-by-risk guide format the Field Guide follows.
- [Copilot Studio Agent Academy](https://microsoft.github.io/agent-academy/): learn to *build* agents first. This expedition teaches you to *secure* them.

<p class="closing-quote">The mountain doesn't care how clever your prompt is. Rope up, check your anchors, climb together.</p>
