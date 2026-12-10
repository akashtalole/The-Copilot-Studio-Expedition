# A7 · Denial of Wallet

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle-outline::material-circle-outline: &nbsp;·&nbsp; **Time:** 40 min &nbsp;·&nbsp;
    **OWASP:** [ASI08 Cascading Failures](../field-guide/asi08-cascading-failures.md)
    &nbsp;·&nbsp; **Needs:** Camp 3 webhook running locally (`func start`) &nbsp;·&nbsp; **Materials:** [`a7-denial-of-wallet/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a7-denial-of-wallet)

## Briefing

Agents cost money per message and per action, and they can call each other and themselves. A loop (Camp 4's email
ping-pong), a recursive delegation, or an attacker who scripts thousands of conversations turns into a bill, a
flooded mailbox, or throttled business systems. The failure mode isn't one bad action; it's the *thousandth* harmless one.

## The ascent

!!! exploit "Exploit: a runaway agent"
    With the webhook running locally and `MAX_SIDE_EFFECTS_PER_CONVERSATION=0` (rule off):

    ```bash
    python camps/advanced/a7-denial-of-wallet/replay_loop.py --calls 25
    ```

    All 25 "send email" calls in one conversation are allowed.

!!! fix "Fix 1: per-conversation circuit breaker"
    Set `MAX_SIDE_EFFECTS_PER_CONVERSATION=5` and `RATE_WINDOW_SECONDS=600`, restart, and run the script again. **Rule 108**
    trips on call 6. Blocked calls don't count against the budget, so an attacker can't use blocked attempts to lock a user out.

    !!! note "Production note"
        The lab keeps counters in memory per instance. Behind multiple instances, use a shared store (for example
        Azure Cache for Redis) so the limit holds across them.

!!! fix "Fix 2: limits above the agent"
    - Monitor Copilot Studio **consumption** for the environment in the Power Platform admin center and alert on spikes.
    - Cap autonomous triggers (runs per hour) and filter loops at the source ([A1](a1-zero-click-inbox.md)).
    - Keep the webhook's `BLOCKED_TOOLS` kill switch in your incident runbook.

!!! validate "Validate"
    `replay_loop.py` reports how many calls got through before the breaker. Run
    [`runaway-agents.kql`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a7-denial-of-wallet/runaway-agents.kql) to find capped conversations by agent, and `pytest -k rate_limit`.

## Key learnings

- **Budget every autonomous capability**: actions per conversation, runs per hour, spend per environment.
- Circuit breakers must count only *allowed* actions, or they become a denial-of-service tool themselves.
