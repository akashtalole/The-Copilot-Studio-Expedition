# Platform Admin

!!! abstract "Course details"
    **For:** Power Platform and Copilot Studio administrators. &nbsp;·&nbsp; **Time:** 3 hours &nbsp;·&nbsp; **Modules:** 4
    &nbsp;·&nbsp; **Before you start:** Power Platform admin center access in a lab tenant. Familiarity with environments and connectors.

Admins set the guardrails every maker works inside: where agents are built, what they can connect to, who can use them, and what happens at runtime. This course turns the expedition's lessons into tenant, environment and agent-level controls.

Each module ends with a knowledge check. Answer every question correctly to complete the module; your progress is saved in this browser and shown on the [Training](index.md) page.

| Module | Time |
|---|---|
| [1. Zoned environments](#module-1) | 45 min |
| [2. Data policies for agents](#module-2) | 45 min |
| [3. Runtime protection](#module-3) | 50 min |
| [4. Inventory and lifecycle](#module-4) | 40 min |

## 1. Zoned environments { #module-1 }

*45 min*

**You'll be able to:**

- Explain which controls sit at tenant, environment and agent level
- Design a development, test and production zone layout
- Use environment routing to keep makers out of the default environment

Copilot Studio governance is layered. Microsoft's guidance groups controls by level:

| Level | Examples |
|---|---|
| **Tenant** | Data policies across environments; allow or block publishing of agents that use generative AI; who can author (licences, trials, Teams app) |
| **Environment** | Data policies scoped to environments; public data sources such as Bing; security groups and roles; network isolation |
| **Agent** | Generative orchestration and answers; authentication (none, Microsoft, manual); web channel security; sharing |

A **zoned strategy** separates experimentation from production: strict policies in personal development environments, reviewed agents promoted through test to production with a gated release. Don't run production agents in the default environment.

**Environment routing** sends makers to their own personal developer environment instead of the default environment. These developer environments are *managed environments* with preconfigured settings such as sharing limits. They inherit tenant-level data policies, so make sure those are in place.

!!! deploy "Lab"

    Work through the [admin checklist](../start/baseline.md#admin-checklist) and the [default-environment hardening checklist](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a8-shadow-agent/default-environment-hardening.md) in your lab tenant. Sketch your own zone layout: which environments, which policies, who promotes.

### Knowledge check { #check-1 }

<div class="kc-app" data-course="admin" data-module="m1"><script type="application/json">[{"q": "Where should a production HR agent live?", "options": ["The default environment, so everyone can find it", "A dedicated production environment, promoted through a gated release", "The maker's personal developer environment"], "answer": 1, "why": "Use a non-default production environment and a reviewed promotion path."}, {"q": "Environment routing is on. Which data policies apply in a maker's new developer environment?", "options": ["None at all", "Tenant-level data policies it inherits", "Only the policies of the default environment"], "answer": 1, "why": "Routed developer environments inherit tenant-level data policies, so set those first."}, {"q": "Which control sits at agent level?", "options": ["Allow or block publishing of generative AI agents for the tenant", "The agent's authentication option", "Environment security groups"], "answer": 1, "why": "Authentication is set per agent. Publishing of generative AI agents is a tenant setting."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 2. Data policies for agents { #module-2 }

*45 min*

**You'll be able to:**

- List the agent capabilities data policies govern
- Block unauthenticated use, HTTP and unapproved connectors where they aren't needed
- Plan policies per zone

Data policies in the Power Platform admin center govern what agents can connect to and how they're used, including:

- maker and user **authentication** (for example, blocking unauthenticated use),
- **knowledge sources** (SharePoint, public websites, documents),
- **connectors**, **HTTP requests** and Azure Bot Service skills,
- **channels** an agent can publish to,
- **triggers** for autonomous agents,
- Application Insights integration.

Data policy enforcement applies to all agents in scope; exemptions are no longer supported. A blocked connector shows up in the agent's status in Copilot Studio, so makers can see why.

Start from deny: block what the zone doesn't need. Personal development environments get strict policies; production environments get exactly what reviewed agents use. The expedition's [shadow agent](../advanced/a8-shadow-agent.md) scenario is what happens in a default environment without these.

!!! deploy "Lab"

    In your lab tenant, create a data policy for a test environment that blocks unauthenticated use and HTTP, then try to publish Trailhead with an HTTP action. Record what the maker sees. Compare with [Camp 3](../camps/camp3-tools.md)'s connector controls.

### Knowledge check { #check-2 }

<div class="kc-app" data-course="admin" data-module="m2"><script type="application/json">[{"q": "Which of these can a data policy control for Copilot Studio agents?", "options": ["The agent's instructions text", "Knowledge sources, channels, HTTP, connectors and triggers", "The model's temperature"], "answer": 1, "why": "Data policies govern capabilities and connections, not prompt content."}, {"q": "An agent was exempted from data policy enforcement last year. What happens now?", "options": ["It stays exempt", "It's subject to enforcement like every other agent", "It's automatically deleted"], "answer": 1, "why": "Agent exemption from data policy enforcement is no longer supported."}, {"q": "What's the best starting point for a personal development environment's policy?", "options": ["Allow everything so makers can experiment", "Strict: block unauthenticated use and most channels and connectors", "Copy the production policy"], "answer": 1, "why": "Microsoft's zoned guidance pairs personal development environments with strict policies."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 3. Runtime protection { #module-3 }

*50 min*

**You'll be able to:**

- Explain where external threat detection sits and which agents it covers
- Roll out new webhook rules safely with monitor mode
- Express per-agent limits as policy-as-code

Copilot Studio agents include built-in protection against user and cross-domain prompt injection. **External threat detection** adds your own check: before an agent using **generative orchestration** runs a tool, Copilot Studio sends the proposed call to your endpoint, which allows or blocks it. Classic agents skip it. The webhook must answer fast, within about one second, on every tool call.

The expedition's [webhook](../camps/camp3-tools.md) implements rules for external recipients, injection in context, sensitive data, unapproved links, hidden characters, rate limits, tool pinning, delegated and trigger-started writes, and canary tokens.

Change it like code:

1. Keep the rules in a [policy file](../toolkit/policy-as-code.md) with per-agent overrides, reviewed in pull requests.
2. Turn new rules on in **monitor** mode, review the would-be blocks, then enforce.
3. An invalid policy fails closed rather than running half-loaded.

!!! deploy "Lab"

    Run the webhook tests locally (`python -m pytest camps/camp3-tools/threat-detection-webhook`), then follow [Policy-as-code](../toolkit/policy-as-code.md): put rule 105 in monitor mode for one agent and give another agent a lower action limit.

### Knowledge check { #check-3 }

<div class="kc-app" data-course="admin" data-module="m3"><script type="application/json">[{"q": "Which agents call the external threat-detection endpoint?", "options": ["All agents", "Agents that use generative orchestration", "Only agents with no authentication"], "answer": 1, "why": "External threat detection is only called for generative orchestration; classic agents skip it."}, {"q": "You wrote a rule that might block legitimate requests. How do you roll it out?", "options": ["Enforce it everywhere and watch the helpdesk", "Monitor mode first, review would-be blocks, then enforce", "Only enable it on Fridays"], "answer": 1, "why": "Monitor mode logs wouldBlock without blocking, so you can tune before enforcing."}, {"q": "Why does the webhook use regular expressions and set lookups rather than calling a large model?", "options": ["To respond within the time budget on every tool call", "Regular expressions are always more accurate", "Azure Functions can't call models"], "answer": 0, "why": "The check sits in the path of every tool call and must answer within about a second."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 4. Inventory and lifecycle { #module-4 }

*40 min*

**You'll be able to:**

- Keep an inventory of agents with owners and capabilities
- Find orphaned and unregistered agents
- Review the inventory for the lethal trifecta

You can't protect an agent you don't know about. Inventory is a security control ([ASI10](../field-guide/asi10-rogue-agents.md)):

- **Owners.** Every agent has a named owner and a backup. When someone leaves, their agents are reassigned or quarantined.
- **Unregistered agents.** Compare what exists against an approved list. [A8 Shadow Agent](../advanced/a8-shadow-agent.md) provides a Sentinel watchlist and query.
- **Capabilities, not just names.** Record which agents have private data, untrusted input and a way to send data out. Any agent with all three needs a design change: see [A10 Lethal Trifecta](../advanced/a10-lethal-trifecta.md).
- **Usage and cost.** Watch consumption for runaway agents ([A7](../advanced/a7-denial-of-wallet.md)) and set caps where you can.

Organisations using Microsoft Agent 365 can also represent Copilot Studio agents as Microsoft Entra identities and govern them centrally. Check what's available in your tenant.

!!! deploy "Lab"

    Run the trifecta analyser on the sample inventory, then describe three real agents in the same format:

    ```bash
    python camps/advanced/a10-lethal-trifecta/trifecta.py camps/advanced/a10-lethal-trifecta/agents.sample.json
    ```

### Knowledge check { #check-4 }

<div class="kc-app" data-course="admin" data-module="m4"><script type="application/json">[{"q": "An employee who owned six agents leaves. What should happen?", "options": ["Nothing, the agents keep working", "Reassign or quarantine their agents as part of the leaver process", "Delete all six immediately"], "answer": 1, "why": "Orphaned agents keep running with nobody accountable. Reassign or quarantine, then review."}, {"q": "Which combination should trigger a design change?", "options": ["Private data and a Teams channel", "Private data, untrusted input and a way to send data out", "Two knowledge sources"], "answer": 1, "why": "That's the lethal trifecta: indirect injection can make the agent send private data out."}, {"q": "Why record capabilities in the inventory, not only names and owners?", "options": ["To find risky combinations and review them", "Because Copilot Studio requires it", "To calculate licences"], "answer": 0, "why": "Capability data lets you find trifectas, over-privileged agents and connected-agent chains."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## Next

Back to the [Training catalogue](index.md) to see your progress and print a certificate when you've finished a course.
