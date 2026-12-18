# Leadership Briefing

!!! abstract "Course details"
    **For:** Executives, risk owners and product leaders. &nbsp;·&nbsp; **Time:** 45 minutes &nbsp;·&nbsp; **Modules:** 2
    &nbsp;·&nbsp; **Before you start:** None.

Agents don't just answer questions; they take actions with your organisation's permissions. This briefing explains what changes, what to ask your teams, and how to tell whether the programme is working.

Each module ends with a knowledge check. Answer every question correctly to complete the module; your progress is saved in this browser and shown on the [Training](index.md) page.

| Module | Time |
|---|---|
| [1. What's different about agents](#module-1) | 20 min |
| [2. Questions to ask and numbers to watch](#module-2) | 25 min |

## 1. What's different about agents { #module-1 }

*20 min*

**You'll be able to:**

- Explain why agents carry different risk from chatbots
- Recognise the OWASP agentic risks in plain language
- Understand why prompts alone aren't a control

A chatbot can say something wrong. An agent can **do** something wrong: send the email, change the record, call the next agent. And it reads content written by people you don't control, such as emails, web pages and shared documents, which can contain instructions.

The [OWASP Top 10 for Agentic Applications](../field-guide/index.md), in one line each:

| Risk | In plain words |
|---|---|
| ASI01 Goal hijack | Someone else's text redirects the agent |
| ASI02 Tool misuse | The agent's actions are turned against you |
| ASI03 Identity & privilege | The agent acts with more access than the user should have |
| ASI04 Supply chain | A tool or plug-in you trusted changes |
| ASI05 Code execution | The agent runs code it shouldn't |
| ASI06 Memory & context poisoning | Bad information gets into what the agent knows |
| ASI07 Inter-agent | Agents trust each other too much |
| ASI08 Cascading failures | One mistake repeats at machine speed |
| ASI09 Human trust | People believe a confident agent that's wrong |
| ASI10 Rogue agents | Agents nobody owns or watches |

Instructions help, but they can be talked round. Lasting protection comes from limiting what each agent *can* do, checking actions outside the model, and watching what agents do.

!!! deploy "Lab"

    Take the [Field test](../toolkit/field-test.md) (10 minutes) to see the kinds of decisions your teams face.

### Knowledge check { #check-1 }

<div class="kc-app" data-course="leaders" data-module="m1"><script type="application/json">[{"q": "What's the biggest difference between a chatbot and an agent?", "options": ["Agents are more polite", "Agents take actions with real permissions", "Agents can't be wrong"], "answer": 1, "why": "Actions turn a wrong answer into a real-world effect."}, {"q": "Why aren't well-written instructions enough?", "options": ["They can be bypassed by text the agent reads", "They're too long", "Regulators ban them"], "answer": 0, "why": "Prompt injection can override instructions; controls must also sit outside the model."}, {"q": "Which risk describes agents nobody owns or monitors?", "options": ["ASI04", "ASI10 Rogue agents", "ASI05"], "answer": 1, "why": "Shadow and orphaned agents are ASI10."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## 2. Questions to ask and numbers to watch { #module-2 }

*25 min*

**You'll be able to:**

- Ask five questions that reveal agent risk
- Track a small set of programme metrics
- Set risk appetite for agent capabilities

**Five questions for any team shipping an agent:**

1. Who owns it, and who is the backup?
2. What can it *do* without a person approving: send, write, pay, call other agents?
3. Who can influence what it reads (public sites, inbound email, shared documents)?
4. How was it tested against attacks, and is that test re-run before every change?
5. If it misbehaved at 2 a.m., how fast could we stop it, and who would?

**Numbers to watch:**

| Metric | Good direction |
|---|---|
| Agents with a named owner | 100% |
| Production agents in governed, non-default environments | Up |
| Agents with runtime threat detection in enforce mode | Up |
| Agents with all three trifecta legs | Zero, or each formally accepted |
| Red-team pass rate before publish | Up, with a growing test set |
| Time from alert to containment | Down, target under 15 minutes |

**Risk appetite.** Decide which capabilities need extra approval, for example external sends, payments, anonymous access and third-party tools, so teams know the bar before they build.

!!! deploy "Lab"

    Score one important agent with your team using the [risk scorecard](../toolkit/risk-scorecard.md) and agree on the first three actions.

### Knowledge check { #check-2 }

<div class="kc-app" data-course="leaders" data-module="m2"><script type="application/json">[{"q": "Which metric best shows you can stop a misbehaving agent?", "options": ["Number of agents", "Time from alert to containment", "Messages per day"], "answer": 1, "why": "Containment time measures your ability to respond."}, {"q": "A team wants an agent that reads inbound customer email, sees contract data and replies externally. Your response?", "options": ["Approve: it saves time", "Ask them to remove one of those capabilities or formally accept the risk", "Ask for a longer prompt"], "answer": 1, "why": "That's the lethal trifecta; require a design change or an explicit risk decision."}, {"q": "Why set risk appetite before teams build?", "options": ["So teams know which capabilities need extra approval", "To slow everyone down", "It's a licensing requirement"], "answer": 0, "why": "A clear bar avoids late surprises and inconsistent decisions."}]</script><noscript>The knowledge check needs JavaScript.</noscript></div>

## Next

Back to the [Training catalogue](index.md) to see your progress and print a certificate when you've finished a course.
