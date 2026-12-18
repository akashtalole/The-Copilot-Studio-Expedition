# The Copilot Studio Expedition

**A hands-on workshop for securing Microsoft Copilot Studio agents against the
[OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/).**

📖 **Workshop site:** https://akashtalole.github.io/The-Copilot-Studio-Expedition/

You build **Trailhead**, a deliberately vulnerable IT and HR helpdesk agent, then climb six camps.
At each one you exploit a class of agentic risk and fix it with Microsoft-native controls:
**build → exploit → fix → validate**.

## The route

| Camp | Theme | OWASP ASI | You add |
|---|---|---|---|
| Base Camp | Know the Mountain | Overview | Threat model, the Trailhead lab agent |
| Camp 1 | Identity Ridge | ASI03 | Entra ID authentication, end-user credentials, sharing limits |
| Camp 2 | Hijack Glacier | ASI01, ASI06 | Hardened instructions, knowledge scoping, Purview labels |
| Camp 3 | Tool Traverse | ASI02, ASI04, ASI05 | Data policies, tool confirmation, **runtime threat-detection webhook** |
| Camp 4 | Crevasse of Many Agents | ASI07, ASI08, ASI09 | Agent boundaries, circuit breakers, approvals |
| Camp 5 | Observation Peak | ASI10, ASI08 | Purview audit, Sentinel hunting, rogue-agent runbook |
| Summit | Red vs Blue | All | Capstone exercise and review scorecard |

**Advanced Expeditions** add ten standalone scenarios: zero-click email triggers, invisible-ink
injection, MCP rug pulls, multi-turn crescendo jailbreaks, response-channel exfiltration, delegation
chains, denial of wallet, shadow agents, canary tokens, and the lethal trifecta. Each comes with runnable
material in `camps/advanced/`.

**Training** adds five role-based courses (maker, platform admin, SOC analyst, security architect,
leadership) with 18 modules of lessons, hands-on labs and knowledge checks, plus progress tracking and
printable certificates.

The **Toolkit** turns the lessons into CI gates: a red-team runner that replays the attack test sets
against a published agent over Direct Line (with a regression compare between runs), an attack mutator
that grows the test sets with obfuscated variants, an instructions linter with SARIF output,
policy-as-code with monitor mode for the threat-detection webhook, an interactive risk scorecard, and a
scenario quiz.

The site also includes a **Field Guide** with one page per OWASP ASI risk (Copilot Studio specifics,
Microsoft controls, review checklist), a printable **minimum safe baseline**, and a framework crosswalk.

## Repository layout

```
docs/                 MkDocs Material site (published to GitHub Pages)
camps/                Lab materials: instructions, poisoned docs, attack test sets, code
  advanced/           Advanced Expeditions: payload generator and scanner, MCP rug-pull
                      server and pin checker, test sets, KQL
  camp3-tools/threat-detection-webhook/
                      Azure Functions (Python) implementation of the Copilot Studio
                      external threat detection API, with tests, azd/Bicep infra
                      and a JSON policy file (policy-as-code, monitor mode)
toolkit/              Red-team runner and regression compare, attack mutator,
                      instructions linter, CI gate example, tests
.github/workflows/    Pages deployment, webhook, advanced and toolkit CI
```

## Run the site locally

```bash
pip install -r requirements-docs.txt
```

```bash
mkdocs serve
```

## Enable GitHub Pages

In the repository settings: **Pages → Build and deployment → Source: GitHub Actions**. The
`Deploy site to GitHub Pages` workflow publishes on every push to `main`.

## Related projects

- [Sherpa: MCP Security Summit Workshop](https://github.com/Azure-Samples/sherpa): the camp-based format this workshop follows, for MCP servers on Azure
- [OWASP MCP Top 10 Security Guidance for Azure](https://github.com/microsoft/mcp-azure-security-guide)
- [Copilot Studio Agent Academy](https://github.com/microsoft/agent-academy): learn to build agents first

## Disclaimer

Community project. Not affiliated with or endorsed by Microsoft or OWASP. Lab materials are
intentionally insecure; use a non-production tenant. All sample data is fictitious.
OWASP content is paraphrased under CC BY-SA 4.0 with links to the source.

## License

[MIT](LICENSE)
