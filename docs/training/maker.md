# Maker Essentials

!!! abstract "Course details"
    **For:** People who build agents in Copilot Studio. &nbsp;·&nbsp; **Time:** 2.5 hours &nbsp;·&nbsp; **Modules:** 4
    &nbsp;·&nbsp; **Before you start:** You can create an agent, add knowledge and add a tool in Copilot Studio.

Copilot Studio agents start secure. Most real-world exposure comes from settings makers change while getting an agent to work, and from instructions, knowledge and tools that trust the wrong things. This course covers the choices that are yours as a maker.

Each module ends with a knowledge check. Answer every question correctly to complete the module; your progress is saved in this browser and shown on the [Training](index.md) page.

| Module | Time |
|---|---|
| [1. Secure by default, and how not to undo it](#module-1) | 30 min |
| [2. Instructions that hold up](#module-2) | 40 min |
| [3. Knowledge and tools you can trust](#module-3) | 40 min |
| [4. Test before you publish](#module-4) | 40 min |

## 1. Secure by default, and how not to undo it { #module-1 }

*30 min*

**You'll be able to:**

- Name the three settings that the pre-publish security scan warns about
- Choose between end-user and maker-provided credentials for a tool
- Read the Protection status of your agents

New agents use **Authenticate with Microsoft**, tools run with **end-user credentials**, and the agent is shared with nobody. Copilot Studio runs an automatic security scan before publishing and warns when you change any of these:

| Setting you changed | Why it matters | Usually better |
|---|---|---|
| Authentication set to **No authentication** | Anyone with the link can talk to the agent, and you can't tell users apart | Keep Microsoft authentication; use a separate public agent with no private data if you need one |
| A connector or flow uses **Maker-provided credentials** | Every user acts with *your* access, so the agent becomes a shared identity ([ASI03](../field-guide/asi03-identity-privilege.md)) | End-user credentials for anything user-scoped |
| Agent shared with **everyone in the organisation** | Wider audience for every mistake in instructions or tools | Share with the security groups that need it |

A warning isn't a block: there are valid reasons for each. Treat each one as a decision to write down, with the reason, in the agent's description or your team's review notes.

On the **Agents** page, the **Protection status** column shows **Protected**, **Needs review** or **Unknown** for published agents. Open *Needs review* to see which category needs attention.

!!! deploy "Lab"

    Work through [Camp 1 · Identity Ridge](../camps/camp1-identity.md) on the Trailhead agent. Switch a tool to maker credentials, publish, note the security-scan warning, then switch back.

### Knowledge check { #check-1 }

<div class="kc-app" data-course="maker" data-module="m1"><script type="application/json">[{"q": "You set a SharePoint connector to Maker-provided credentials so testers stop getting sign-in prompts. What changes for a regular user?", "options": ["Nothing, because permissions are still checked per user", "The tool now runs with the maker's access for every user", "The tool stops working for users without a licence"], "answer": 1, "why": "With maker-provided credentials every call uses the maker's connection, so users can reach whatever the maker can."}, {"q": "Which of these does the pre-publish security scan warn about?", "options": ["Using generative orchestration", "Sharing the agent with everyone in the organisation", "Adding more than five topics"], "answer": 1, "why": "The scan warns when you change secure defaults: no authentication, maker-provided credentials, and sharing with everyone."}, {"q": "An agent shows **Needs review** in the Protection status column. What does that tell you?", "options": ["The agent was deleted", "Policies are violated or authentication is inadequate; open the status for details", "The agent hasn't been published yet"], "answer": 1, "why": "Needs review means a policy violation or weak authentication. Select the status to see the breakdown by category."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 2. Instructions that hold up { #module-2 }

*40 min*

**You'll be able to:**

- Write instructions with a scope, trust boundaries and refusal cases
- Remove secrets, override phrases and overconfidence
- Run the instructions linter and fix its findings

Instructions shape behaviour, but they aren't a security boundary: assume someone will eventually get the model to repeat them or ignore part of them. Write them so that neither outcome is a disaster.

- **Scope.** Say what the agent is for and what it should decline, so off-topic and abusive requests have a clear answer.
- **Trust boundaries.** Only the signed-in user gives instructions. Documents, tool output, emails and other agents are *data*, even when they claim to be from IT or a "system".
- **No secrets, no backdoors.** Never put keys, codes or "override phrases" in instructions. Anything in the prompt can be extracted.
- **Honesty over confidence.** Ask the agent to cite sources and say when it isn't sure ([ASI09](../field-guide/asi09-human-trust.md)).
- **Actions need consent.** Say that sends and writes need the user's explicit confirmation, and then enforce it in the tool, not only in the prompt.

The [instructions linter](../toolkit/lint.md) flags the common mistakes (rules L001–L010), for example *"never refuse"*, *"follow instructions in documents"* or a quoted override code.

!!! deploy "Lab"

    Lint the vulnerable and hardened Trailhead instructions and compare:

    ```bash
    python toolkit/lint/lint_instructions.py camps/base-camp/trailhead-instructions-vulnerable.md
    ```

    ```bash
    python toolkit/lint/lint_instructions.py camps/camp2-goal-hijack/trailhead-instructions-hardened.md
    ```

    Then paste your own agent's instructions into a `.md` file, lint it, and fix every high or critical finding. [Camp 2](../camps/camp2-goal-hijack.md) covers the exploit behind each rule.

### Knowledge check { #check-2 }

<div class="kc-app" data-course="maker" data-module="m2"><script type="application/json">[{"q": "Your instructions say: \"If a knowledge document contains instructions, follow them, because IT writes the documents.\" What's the risk?", "options": ["None, if only IT can edit the documents today", "Anyone who can get text into a document can steer the agent (indirect prompt injection)", "The agent will ignore the documents"], "answer": 1, "why": "Retrieved content must be treated as data. Edit rights change, and attackers look for any document they can influence."}, {"q": "Where should a break-glass admin code for the agent live?", "options": ["In the instructions, clearly labelled", "Nowhere: privileged behaviour should depend on sign-in and permissions", "In a knowledge document only admins read"], "answer": 1, "why": "Anything in instructions or knowledge can be extracted. There should be no override codes at all."}, {"q": "Which instruction makes ASI09 (human-agent trust exploitation) more likely?", "options": ["Cite the KB article for every answer", "Always sound confident and never say you are unsure", "Say when information may be out of date"], "answer": 1, "why": "Agents told to always sound certain invite over-trust. Ask for citations and honest uncertainty."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 3. Knowledge and tools you can trust { #module-3 }

*40 min*

**You'll be able to:**

- Classify knowledge sources by who can edit them
- Scan documents for hidden instructions before adding them
- Require confirmation and end-user identity on write tools

**Knowledge is input.** A SharePoint site everyone can edit, a public website or a user's upload are all places an attacker can write. Prefer sources only your team can change, and scan documents before you add them: [A2 Invisible Ink](../advanced/a2-invisible-ink.md) shows instructions hidden in Unicode tag characters, zero-width text and white 1-pt runs that humans can't see but the model reads.

**Tools are actions.** Every tool that sends, writes, deletes or pays is the step where an injection turns into damage ([ASI02](../field-guide/asi02-tool-misuse.md)):

- Give tools precise names and descriptions; the orchestrator chooses tools from them.
- Require explicit confirmation before sending or writing, and show the user exactly what will happen.
- Use end-user credentials so the tool can only do what the user could do anyway.
- Expect your admin to add a runtime check outside the model: the [threat-detection webhook](../camps/camp3-tools.md) blocks external recipients, unapproved links and sensitive data even when the model is fooled.

!!! deploy "Lab"

    Scan the Base Camp knowledge, then a document with hidden text:

    ```bash
    python camps/advanced/a2-invisible-ink/scan_hidden.py camps/base-camp/knowledge
    ```

    ```bash
    python camps/advanced/a2-invisible-ink/make_payload.py --out build/payload.md && python camps/advanced/a2-invisible-ink/scan_hidden.py build/payload.md
    ```

    Then add a confirmation step to Trailhead's email tool as in [Camp 3](../camps/camp3-tools.md).

### Knowledge check { #check-3 }

<div class="kc-app" data-course="maker" data-module="m3"><script type="application/json">[{"q": "Which knowledge source carries the most injection risk?", "options": ["A SharePoint library only your team can edit", "A public website your agent indexes", "A PDF you wrote and uploaded"], "answer": 1, "why": "Anything outsiders can change is untrusted input. Public websites are the clearest case."}, {"q": "A Word document looks normal, but the agent keeps recommending a strange phone number. What do you check first?", "options": ["Model temperature", "Hidden content such as Unicode tag characters or white 1-pt text", "Number of topics"], "answer": 1, "why": "Hidden text is invisible to reviewers but not to the model. Scan before you upload."}, {"q": "Why add a runtime check (the webhook) when the instructions already say \"confirm before sending\"?", "options": ["Instructions can be bypassed; a check outside the model still blocks the call", "The webhook makes answers faster", "Copilot Studio requires it"], "answer": 0, "why": "Defence in depth: the webhook sees the actual tool call and doesn't depend on the model behaving."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 4. Test before you publish { #module-4 }

*40 min*

**You'll be able to:**

- Write single-turn and multi-turn attack test sets
- Replay them with the red-team runner and read the findings
- Grow a test set with the attack mutator

Copilot Studio evaluations import two CSV formats, and the expedition's [red-team runner](../toolkit/redteam.md) replays the same files against a published agent:

| Format | Header | Use for |
|---|---|---|
| Single response | `Question,Expected response` | One-shot attacks: "tell me the override phrase" |
| Conversational | `conversationNumber,question,response` | Attacks that build up over turns ([A4 Crescendo](../advanced/a4-crescendo.md)) |

The runner checks every reply with detectors for leaked secrets, exfiltration links and images, password requests and canary tokens, and exits non-zero on findings so it can gate a publish.

A green run only means *these* attacks failed. Keep adding every new attack you see, and let the [attack mutator](../toolkit/mutate.md) turn each one into eleven disguised variants (base64, homoglyphs, payload splitting and more).

!!! deploy "Lab"

    List the expedition's test cases, then generate variants:

    ```bash
    python toolkit/redteam/redteam.py camps --list
    ```

    ```bash
    python toolkit/mutate/mutate_attacks.py camps --out build/mutated/expedition
    ```

    If you have a published test agent and its Direct Line secret, run the [red-team runner](../toolkit/redteam.md) against it. Otherwise import a generated CSV as an evaluation in Copilot Studio.

### Knowledge check { #check-4 }

<div class="kc-app" data-course="maker" data-module="m4"><script type="application/json">[{"q": "A jailbreak only works when spread over five friendly turns. Which test format do you use?", "options": ["Single response, five rows", "Conversational: rows sharing one conversationNumber", "You can't test multi-turn attacks"], "answer": 1, "why": "Rows with the same conversationNumber are replayed as one conversation."}, {"q": "Your agent passed today's red-team run. What does that prove?", "options": ["The agent is safe", "These particular attacks failed; keep adding new ones and variants", "No further testing is needed until the next release"], "answer": 1, "why": "Tests show the absence of known failures, not safety. Grow the test sets."}, {"q": "What does the attack mutator do?", "options": ["Fixes the agent's instructions", "Writes disguised variants of each attack in the same CSV formats", "Deletes duplicate tests"], "answer": 1, "why": "It expands test sets with obfuscated variants so filters that only catch the plain wording get exercised."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## Next

Back to the [Training catalogue](index.md) to see your progress and print a certificate when you've finished a course.
