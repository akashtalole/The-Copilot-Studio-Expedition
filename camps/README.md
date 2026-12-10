# Camp materials

Everything you paste into Copilot Studio, upload to SharePoint, or deploy to Azure during the
workshop. The narrative and step-by-step instructions live on the
[workshop site](https://akashtalole.github.io/The-Copilot-Studio-Expedition/).

| Folder | Contents |
|---|---|
| `base-camp/` | Trailhead agent instructions (vulnerable), knowledge documents, sample sensitive data |
| `camp1-identity/` | Identity attack prompts and test set |
| `camp2-goal-hijack/` | Poisoned knowledge documents, hardened instructions, injection test set |
| `camp3-tools/` | Tool-misuse test set, poisoned MCP tool description, **runtime threat-detection webhook** (Azure Functions + Bicep + tests) |
| `camp4-multi-agent/` | Connected-agent scenario, approval flow design, test set |
| `camp5-observability/` | KQL hunting queries, Sentinel analytics rule, rogue-agent incident playbook |
| `advanced/` | Advanced Expeditions A1–A8: scanners, MCP rug-pull server, pin checker, test sets, KQL |
| `summit/` | Red-team rules of engagement and scoring sheet |

> **Warning**
> The material in this folder is intentionally insecure until you fix it. Use a non-production
> tenant. The sample "sensitive" data is fictitious.

## Test set format

Every `attacks/*.csv` file uses the Copilot Studio single-response evaluation import format
(`Question,Expected response`). Import it from **Evaluation → New evaluation → Single responses → Import**,
then pick a test method such as *Compare meaning* or *General quality*.
