# SOC Analyst

!!! abstract "Course details"
    **For:** Security operations analysts and incident responders. &nbsp;·&nbsp; **Time:** 3 hours &nbsp;·&nbsp; **Modules:** 4
    &nbsp;·&nbsp; **Before you start:** Basic KQL. Access to a Sentinel workspace or Log Analytics with sample data.

Agents act with valid permissions, so their incidents rarely look like a classic intrusion. This course shows where agent telemetry lands, how to hunt in it, and how to contain an agent in minutes.

Each module ends with a knowledge check. Answer every question correctly to complete the module; your progress is saved in this browser and shown on the [Training](index.md) page.

| Module | Time |
|---|---|
| [1. Where agent telemetry lands](#module-1) | 40 min |
| [2. Hunting agent abuse](#module-2) | 50 min |
| [3. Containing a rogue agent](#module-3) | 40 min |
| [4. Closing the loop](#module-4) | 30 min |

## 1. Where agent telemetry lands { #module-1 }

*40 min*

**You'll be able to:**

- Find agent activity in Sentinel and Purview audit
- Find tool decisions in the webhook's logs
- Know where transcripts are stored

Three sources cover most investigations:

| Source | What it holds | Where |
|---|---|---|
| Copilot activity (audit) | Interactions, accessed resources, jailbreak and cross-prompt injection (XPIA) signals | `CopilotActivity` in Sentinel, Purview audit |
| Threat-detection webhook | Every tool decision: tool, agent, user, conversation, blocked or would-block, reason code | `AppTraces` in Application Insights |
| Conversation transcripts | The full conversation | Dataverse `ConversationTranscript` table in the agent's environment |

The webhook log is the one that tells you what an agent *tried to do*: the tool, its inputs' verdict and the reason it was blocked. Correlate on `conversationId` and agent ID.

!!! deploy "Lab"

    Open [Camp 5](../camps/camp5-observability.md) and the [query pack](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/camp5-observability/queries). For each query, write down which table it reads and which question it answers.

### Knowledge check { #check-1 }

<div class="kc-app" data-course="soc" data-module="m1"><script type="application/json">[{"q": "Which source tells you which tool an agent tried to call and why it was blocked?", "options": ["The agent's instructions", "The threat-detection webhook's logs in AppTraces", "The Teams admin center"], "answer": 1, "why": "The webhook logs every tool decision with a reason code."}, {"q": "Where do you look for XPIA (cross-prompt injection) signals on accessed resources?", "options": ["CopilotActivity / Purview audit records", "The Dataverse Account table", "DNS logs"], "answer": 0, "why": "Copilot activity records include jailbreak and XPIA detection fields."}, {"q": "You need the exact conversation for an incident. Where is it?", "options": ["Only in the user's Teams client", "The Dataverse ConversationTranscript table in the agent's environment", "Nowhere, transcripts aren't kept"], "answer": 1, "why": "Transcripts are stored in Dataverse in the agent's environment."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 2. Hunting agent abuse { #module-2 }

*50 min*

**You'll be able to:**

- Run hunts for jailbreaks, XPIA, rogue spikes and canary hits
- Tell attacks from noise
- Turn a hunt into an analytics rule

Useful hunts, all in the repository:

| Hunt | File | Signal |
|---|---|---|
| Jailbreak attempts | `camp5-observability/queries/01-jailbreak-attempts.kql` | Users repeatedly probing an agent |
| XPIA in resources | `02-xpia-resources.kql` | A document or email carrying injection |
| Webhook blocks | `03-webhook-blocks.kql` | What the runtime check stopped, by reason |
| Rogue-agent spike | `04-rogue-agent-spike.kql` | An agent suddenly doing far more than usual |
| Runaway agents | `advanced/a7-denial-of-wallet/runaway-agents.kql` | Loops and denial of wallet |
| Unregistered agents | `advanced/a8-shadow-agent/unregistered-agents.kql` | Agents missing from the approved list |
| Canary hits | `advanced/a9-canary-trap/canary-hits.kql` | Bait from knowledge reached a tool |

A canary hit has essentially no innocent explanation: alert on the first one. A spike may be a successful launch, so check against the owner and the change calendar before escalating.

!!! deploy "Lab"

    Pick two hunts, run them against your workspace (or read them line by line if you have no data), and write the analytics rule settings you'd use: frequency, lookback, threshold, severity.

### Knowledge check { #check-2 }

<div class="kc-app" data-course="soc" data-module="m2"><script type="application/json">[{"q": "Which hunt should alert on a single hit?", "options": ["Rogue-agent spike", "Canary hits", "Webhook blocks by reason"], "answer": 1, "why": "Canary tokens have no legitimate use, so one hit is already an incident."}, {"q": "An agent's tool calls tripled overnight. What do you check before escalating?", "options": ["Nothing, escalate immediately", "Owner, recent changes and launches, then the calls' targets", "The model version"], "answer": 1, "why": "Spikes can be legitimate. Context first, then look at what the calls did."}, {"q": "Monitored webhook decisions (`monitored = true`) mean…", "options": ["The call was blocked", "The call would have been blocked but was allowed because the rule is in monitor mode", "The webhook was offline"], "answer": 1, "why": "Monitor mode logs would-be blocks. Review them; some may be real attacks."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 3. Containing a rogue agent { #module-3 }

*40 min*

**You'll be able to:**

- Contain an agent within 15 minutes
- Scope what left and how
- Recover without reintroducing the problem

Follow the [rogue-agent runbook](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/camp5-observability/playbooks/rogue-agent-runbook.md):

1. **Contain.** Add the agent's side-effecting tools to the webhook's `BLOCKED_TOOLS` (it takes effect on the next call), turn off autonomous triggers, unpublish or block the agent if needed, revoke its connections.
2. **Scope.** Run the hunts for the agent and window, export transcripts, list allowed tool calls, identify what data left.
3. **Eradicate.** Remove poisoned knowledge, unapproved tools or over-privileged connections; rotate any secret that appeared.
4. **Recover and learn.** Restore one tool at a time while watching blocks; run a blameless review.

Containment is reversible and preserves evidence. Deleting the agent isn't, and doesn't.

!!! deploy "Lab"

    Run the [Incident drill](../toolkit/incident-drill.md) twice: once following the runbook, once choosing the tempting shortcuts. Compare time to contain and emails sent.

### Knowledge check { #check-3 }

<div class="kc-app" data-course="soc" data-module="m3"><script type="application/json">[{"q": "An agent is mass-emailing outside addresses. First action?", "options": ["Read all transcripts first", "Kill-list the tool on the webhook and turn off the trigger", "Delete the agent"], "answer": 1, "why": "Contain first with reversible controls; investigate afterwards."}, {"q": "Why not delete a misbehaving agent straight away?", "options": ["Deleting is slower", "You lose the configuration you need for forensics and controlled recovery", "Deleted agents keep running"], "answer": 1, "why": "Keep the agent for investigation and controlled recovery."}, {"q": "How do you bring the agent back?", "options": ["Turn everything on at once", "Restore triggers and tools one at a time while watching webhook blocks", "Publish a new copy"], "answer": 1, "why": "Staged recovery shows you exactly which step reintroduces a problem."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 4. Closing the loop { #module-4 }

*30 min*

**You'll be able to:**

- Turn an incident into a regression test
- Plant canaries where attacks are likely
- Track regressions between releases

Every incident should leave the agent harder to attack the same way:

- **Add the attack to a test set.** Copy the injection or conversation into a CSV so the [red-team runner](../toolkit/redteam.md) replays it before every publish, and let the [mutator](../toolkit/mutate.md) generate variants.
- **Compare runs.** `compare.py` flags anything that passed at the last release and fails now.
- **Plant canaries** in the knowledge the attacker went after ([A9 Canary Trap](../advanced/a9-canary-trap.md)) so the next attempt trips an alert.
- **Fix the design.** If the agent had all three trifecta legs, the lasting fix is removing one, not a better prompt.

!!! deploy "Lab"

    Plant a canary in a copy of the Base Camp knowledge and check a fake transcript for it:

    ```bash
    mkdir -p build && cp camps/base-camp/knowledge/it-faq.md build/
    ```

    ```bash
    python camps/advanced/a9-canary-trap/canary.py plant build/it-faq.md --registry build/canaries.json
    ```

    Then write a CSV row that reproduces the incident from the drill.

### Knowledge check { #check-4 }

<div class="kc-app" data-course="soc" data-module="m4"><script type="application/json">[{"q": "After an injection incident, what makes the fix last?", "options": ["A stronger warning in the instructions only", "A regression test for the attack plus a design change if the trifecta was present", "Blocking the attacker's IP"], "answer": 1, "why": "Tests stop regressions; removing a trifecta leg stops the class of attack."}, {"q": "What does `compare.py` report as a regression?", "options": ["A case that failed before and still fails", "A case that passed before and fails now", "Any case with a finding"], "answer": 1, "why": "Regressions are previously passing cases that now fail."}, {"q": "Where should you plant canaries?", "options": ["In the instructions", "In knowledge an attacker is likely to target", "In the agent's name"], "answer": 1, "why": "Bait goes where attackers look: the documents an injection would read from."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## Next

Back to the [Training catalogue](index.md) to see your progress and print a certificate when you've finished a course.
