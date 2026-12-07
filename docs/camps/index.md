# The Expedition

Six camps and a summit. Each camp adds one layer of defence to the same agent, **Trailhead**,
so by the summit you have a defence-in-depth stack you can reason about, test and explain.

## How every camp works

Every camp uses the same four-step ascent:

<div class="grid cards" markdown>

-   :material-hammer-wrench: **1. Build**

    Add the camp's feature to Trailhead in its insecure form.

-   :material-bug: **2. Exploit**

    Attack it with the prompts in `camps/<camp>/attacks/`. Capture what leaked.

-   :material-shield-check: **3. Fix**

    Apply Microsoft-native controls: settings, policies, code.

-   :material-check-decagram: **4. Validate**

    Re-run the same test set as a Copilot Studio evaluation. It should now pass.

</div>

## Camp map

| Camp | Theme | OWASP | Layer you add | Time |
|---|---|---|---|---|
| [Base Camp](base-camp.md) | Know the Mountain | Overview | Threat model + lab agent | 45 min |
| [Camp 1](camp1-identity.md) | Identity Ridge | ASI03 | Who is talking, and as whom tools act | 50 min |
| [Camp 2](camp2-goal-hijack.md) | Hijack Glacier | ASI01, ASI06 | What the agent believes | 60 min |
| [Camp 3](camp3-tools.md) | Tool Traverse | ASI02, ASI04, ASI05 | What the agent can do | 75 min |
| [Camp 4](camp4-multi-agent.md) | Crevasse of Many Agents | ASI07, ASI08, ASI09 | Who the agent trusts | 60 min |
| [Camp 5](camp5-observability.md) | Observation Peak | ASI10, ASI08 | How you notice and respond | 50 min |
| [Summit](summit.md) | Red vs Blue | All | Proof | 60 min |

Lab materials: [`camps/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps).
