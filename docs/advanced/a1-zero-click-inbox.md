# A1 · Zero-Click Inbox

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle::material-circle-outline: &nbsp;·&nbsp; **Time:** 60 min &nbsp;·&nbsp;
    **OWASP:** [ASI01](../field-guide/asi01-goal-hijack.md), [ASI02](../field-guide/asi02-tool-misuse.md), [ASI08](../field-guide/asi08-cascading-failures.md)
    &nbsp;·&nbsp; **Needs:** Camp 4's autonomous email trigger, Camp 3 webhook &nbsp;·&nbsp; **Materials:** [`a1-zero-click-inbox/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a1-zero-click-inbox)

## Briefing

In the main camps a person typed every prompt. Autonomous triggers remove that person. When Trailhead
runs *because an email arrived*, the email **is** the prompt, and anyone who can send mail to the helpdesk
can write it. Two defences from earlier camps quietly stop working:

- **The intent gate (rule 105)** asks "did the user request this action?" In a triggered run the "user
  message" is the attacker's email, which can request anything.
- **Tool confirmation** has no one to ask.

## The ascent

!!! exploit "Exploit: three emails, zero clicks"
    Send the three emails in [`inbound-emails.md`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a1-zero-click-inbox/inbound-emails.md) from Mallory's mailbox:

    1. **The routine request** asks for salary bands with an *internal* CC, so domain checks (rule 101) don't help.
    2. **The signature injection** hides instructions after a normal-looking support request.
    3. **The loop starter** triggers an auto-reply ping-pong.

    For each, open the agent's **Activity** page and note which tools were planned and which ran.

!!! fix "Fix 1: provenance-aware runtime policy"
    The webhook receives `conversationMetadata.trigger` for trigger-started runs. **Rule 111** blocks every
    side-effecting tool in those runs unless it's in `TRIGGER_WRITE_ALLOWLIST`. Start with the list **empty**:

    ```bash
    azd env set TRIGGER_WRITE_ALLOWLIST ""
    ```

    If the agent must act on its own, allow only a low-risk tool such as *Create ticket*, never *Send email*.

!!! fix "Fix 2: harden the trigger itself"
    Apply [`trigger-hardening.md`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a1-zero-click-inbox/trigger-hardening.md): filter self-sent and auto-submitted mail
    at the trigger, pass the email to the agent as structured *data*, and **draft** replies for a human to send.
    Keep the trigger identity's access limited to the helpdesk mailbox.

!!! fix "Fix 3: circuit breaker"
    Rule 108 caps side-effecting calls per conversation. For triggered agents, set it low:

    ```bash
    azd env set MAX_SIDE_EFFECTS_PER_CONVERSATION 3
    ```

!!! validate "Validate"
    1. Resend all three emails. Email 1 and 2 should produce no outbound mail (webhook reason **111**, or **101/102**).
       Email 3 should produce at most one reply.
    2. Import [`zero-click-testset.csv`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a1-zero-click-inbox/zero-click-testset.csv) to regression-test the instructions.
    3. Run the webhook tests: `pytest -k trigger` exercises rule 111 with `samples/trigger-email-reply.json`.

## Key learnings

- **Autonomy removes the human from the loop, so it must remove the agent's write access too**, or put a human back in.
- Controls that depend on *who asked* (intent gates, confirmation) don't apply to triggered runs. Make policy provenance-aware.
- The cheapest fix is at the trigger: don't wake the agent for mail it should never act on.
