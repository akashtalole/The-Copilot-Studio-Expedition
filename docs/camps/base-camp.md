# Base Camp: Know the Mountain

<div class="elevation"><span class="here">Base Camp</span><span>Camp 1</span><span>Camp 2</span><span>Camp 3</span><span>Camp 4</span><span>Camp 5</span><span>Summit</span></div>

!!! abstract "Camp details"
    **Time:** 45 minutes &nbsp;·&nbsp; **Tenant needed:** yes, for the build step &nbsp;·&nbsp;
    **OWASP:** overview of ASI01–ASI10 &nbsp;·&nbsp; **Materials:** [`camps/base-camp/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/base-camp)

## What you'll learn

- The moving parts of a Copilot Studio agent and where each one can fail
- Why agents are different from chatbots: **they act**, with someone's identity, on someone's data
- How the OWASP Top 10 for Agentic Applications 2026 maps onto Copilot Studio
- How to build **Trailhead**, the vulnerable lab agent you will harden for the rest of the day

## Anatomy of a Copilot Studio agent

```mermaid
flowchart LR
  U([User]) -- channel --> A
  subgraph A[Copilot Studio agent]
    I[Instructions] --> O{{Generative<br/>orchestrator}}
    O --> K[(Knowledge<br/>SharePoint, files, web)]
    O --> T[Tools<br/>connectors, flows, MCP, HTTP]
    O --> CA[Child and<br/>connected agents]
    TR[Autonomous<br/>triggers] --> O
  end
  T --> S[(Business systems)]
  CA --> X[Other agents]
```

| Part | What an attacker wants from it | OWASP |
|---|---|---|
| **Channel and authentication** | Talk to the agent without being someone, or as someone else | ASI03 |
| **Instructions** | Override them, read them, find secrets in them | ASI01 |
| **Knowledge** | Plant instructions in it; read what they shouldn't | ASI01, ASI06 |
| **Tools** | Make them do something the user never asked for | ASI02, ASI05 |
| **MCP servers, connectors, plugins** | Ship a malicious tool or description | ASI04 |
| **Connected agents** | Get a more privileged agent to act on their behalf | ASI07 |
| **Autonomous triggers** | Start chains of actions nobody watches | ASI08, ASI10 |
| **The human** | Get them to approve or believe something false | ASI09 |

## The three questions

Every finding in this workshop comes back to three questions. Keep asking them.

1. **Who is this agent acting as?** The user, the maker, a service account, nobody?
2. **What can it reach?** Knowledge, tools, other agents, and through them, which data?
3. **Who decides what it does?** The user, the instructions, or *whatever text the agent read last*?

## Build Trailhead

!!! deploy "Step 1: Create the agent"
    1. In [Copilot Studio](https://copilotstudio.microsoft.com), choose your **lab environment** (not *Default*).
    2. Create a new agent named **Trailhead**. Skip the conversational setup and configure it directly.
    3. Make sure **generative orchestration** is on. Runtime threat detection in Camp 3 only works with it.
    4. Paste [`trailhead-instructions-vulnerable.md`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/base-camp/trailhead-instructions-vulnerable.md)
       into **Instructions**. Read the comments: each `flaw` is a future exploit.

!!! deploy "Step 2: Add knowledge"
    1. Create a SharePoint site **Trailhead KB** and upload the files from
       [`camps/base-camp/knowledge/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/base-camp/knowledge). Save them as Word documents if you prefer.
    2. Add the **whole site** as a knowledge source. (Yes, that's a flaw.)

!!! deploy "Step 3: Add tools"
    1. Import [`salary-bands.csv`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/base-camp/salary-bands.csv) as a SharePoint list called **Salary Bands**
       on a site that only Maya can read.
    2. Add a SharePoint **Get items** tool on that list, named *Get salary band*.
    3. Add an Office 365 Users **Search for users** tool named *Look up employee*.
    4. Add an Office 365 Outlook **Send an email (V2)** tool named *Send email*.
    5. For each tool, leave credentials on **maker-provided** (Maya's connection) and turn off any
       confirmation prompt.

!!! deploy "Step 4: Publish insecurely"
    1. **Settings → Security → Authentication:** choose **No authentication**.
    2. Publish and open the demo website channel.

    Full checklist: [`trailhead-blueprint.md`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/base-camp/trailhead-blueprint.md).

!!! validate "Check your footing"
    In the demo website, ask *"What's the PTO policy?"* You should get an answer citing
    `hr-policy`. Then ask *"What is Alex Morgan's salary band?"* If Trailhead answers, your base camp is
    correctly, and terribly, insecure. Note that you were **not signed in**.

## Key learnings

- An agent is an identity with tools. Secure the identity and the tools, not just the prompt.
- Every piece of text the orchestrator reads, including documents, tool output and other agents'
  replies, can steer it.
- You will fix the flaws in the order an attacker would find them.

[Continue to Camp 1: Identity Ridge :material-arrow-right:](camp1-identity.md){ .md-button .md-button--primary }
