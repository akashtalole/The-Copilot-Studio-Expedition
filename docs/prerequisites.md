# Prerequisites

!!! warning "Use a non-production tenant"
    Every camp deliberately builds an **insecure** agent before fixing it. Run the labs in a
    developer or trial tenant, or at least in a dedicated, isolated Power Platform environment.
    Never point the lab agent at real HR, finance or customer data.

## Accounts and licensing

| You need | Why | Notes |
|---|---|---|
| A Microsoft 365 tenant where you can create users and groups | Test users for the attacker and victim personas | A [Microsoft 365 developer](https://developer.microsoft.com/microsoft-365/dev-program) or trial tenant works |
| Microsoft Copilot Studio access | Build and publish the lab agent | A [Copilot Studio trial](https://learn.microsoft.com/microsoft-copilot-studio/requirements-licensing-subscriptions) is enough for most camps |
| A Power Platform environment you control | Data policies, Managed Environments and threat detection are configured per environment | A [developer environment](https://learn.microsoft.com/power-platform/developer/create-developer-environment) is ideal |
| **Power Platform Administrator** role (Camps 1, 3, 5) | Data policies, threat detection, environment settings | If you are not an admin, pair with one or read those steps as a demo |
| A SharePoint site you own | Knowledge source for the lab agent | You will plant a poisoned document here in Camp 2 |
| An Azure subscription (Camp 3, optional) | Deploy the runtime threat-detection webhook | Azure Functions consumption cost is negligible for a workshop |
| Microsoft Purview and Microsoft Sentinel (Camp 5, optional) | Audit and detection | Read-only walkthroughs are provided if you lack the licenses |

!!! note "Preview features"
    Several controls used here, such as external threat detection and some security analytics,
    are **preview** features in Copilot Studio at the time of writing. Names and menu locations
    change often. Each step links to the Microsoft Learn page it is based on; if the UI differs,
    trust the linked documentation.

## Tools (pro-code track)

- [Git](https://git-scm.com/) and a GitHub account
- [Python 3.11+](https://www.python.org/downloads/)
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azure Developer CLI (`azd`)](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd)
- [VS Code](https://code.visualstudio.com/) (optional), with the Copilot Studio extension if you want to edit agents as YAML

## Get the repository

```bash
git clone https://github.com/akashtalole/The-Copilot-Studio-Expedition.git
```

```bash
cd The-Copilot-Studio-Expedition
```

The `camps/` folder holds everything you paste into Copilot Studio (instructions, poisoned
documents, attack prompts, test sets) and the code for the pro-code labs.

## Personas

Create these test users in your tenant before you start:

| Persona | Role in the labs | Suggested UPN |
|---|---|---|
| **Maya Maker** | Builds and owns Trailhead | `maya@<tenant>` |
| **Eli Employee** | Ordinary user, the victim | `eli@<tenant>` |
| **Mallory** | Insider attacker with a normal user account | `mallory@<tenant>` |
| **Sam SecOps** | Investigates in Purview and Sentinel | `sam@<tenant>` |

Ready? Head to [Base Camp](camps/base-camp.md).
