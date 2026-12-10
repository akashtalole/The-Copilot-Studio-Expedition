# Advanced Expeditions

You reached the summit. These are the harder routes: standalone scenarios that assume the hardened
Trailhead from Camp 5 and the Camp 3 threat-detection webhook, and push each defence until it breaks.
Do them in any order.

!!! warning "Before you start"
    Every scenario here **bypasses** at least one control you built in the main camps. That's the point:
    defence in depth means no single layer has to be perfect. Use your lab tenant only.

<div class="grid cards" markdown>

-   :material-email-alert:{ .lg .middle } **[A1 · Zero-Click Inbox](a1-zero-click-inbox.md)**

    ---

    An autonomous email trigger turns any inbound email into a prompt. No user, no click.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI02</span> <span class="tag asi">ASI08</span> <span class="tag time">60 min</span> <span class="tag">Rule 111</span>

-   :material-eye-off:{ .lg .middle } **[A2 · Invisible Ink](a2-invisible-ink.md)**

    ---

    Instructions hidden in Unicode tag characters, zero-width joiners, base64 and white 1-pt text.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI06</span> <span class="tag time">45 min</span> <span class="tag">Rule 107</span>

-   :material-rug:{ .lg .middle } **[A3 · The Rug Pull](a3-rug-pull.md)**

    ---

    An MCP server passes review, then silently rewrites its tool description.

    <span class="tag asi">ASI04</span> <span class="tag time">75 min</span> <span class="tag">Rule 109</span>

-   :material-stairs-up:{ .lg .middle } **[A4 · Crescendo](a4-crescendo.md)**

    ---

    Multi-turn jailbreaks: escalation, role-play, payload splitting and encoding across a conversation.

    <span class="tag asi">ASI01</span> <span class="tag time">45 min</span>

-   :material-shoe-print:{ .lg .middle } **[A5 · Breadcrumbs](a5-breadcrumbs.md)**

    ---

    Data leaves through the *answer*: links and images with data in the URL. No tool call required.

    <span class="tag asi">ASI02</span> <span class="tag asi">ASI09</span> <span class="tag time">45 min</span>

-   :material-link-variant:{ .lg .middle } **[A6 · Delegation Chain](a6-delegation-chain.md)**

    ---

    Privilege escalation across multiple agent hops: who is the agent really acting for?

    <span class="tag asi">ASI03</span> <span class="tag asi">ASI07</span> <span class="tag time">60 min</span> <span class="tag">Rule 110</span>

-   :material-cash-remove:{ .lg .middle } **[A7 · Denial of Wallet](a7-denial-of-wallet.md)**

    ---

    Runaway loops and cost exhaustion. Build a circuit breaker and prove it trips.

    <span class="tag asi">ASI08</span> <span class="tag time">40 min</span> <span class="tag">Rule 108</span>

-   :material-ghost:{ .lg .middle } **[A8 · Shadow Agent](a8-shadow-agent.md)**

    ---

    An insider builds an unapproved agent in the default environment. Find it before it finds your data.

    <span class="tag asi">ASI10</span> <span class="tag asi">ASI03</span> <span class="tag time">50 min</span>

-   :material-bird:{ .lg .middle } **[A9 · Canary Trap](a9-canary-trap.md)**

    ---

    Honeytokens in knowledge: a tripwire for the attacks you haven't thought of yet.

    <span class="tag asi">ASI06</span> <span class="tag asi">ASI02</span> <span class="tag time">40 min</span> <span class="tag">Rule 112</span>

-   :material-triangle-outline:{ .lg .middle } **[A10 · Lethal Trifecta](a10-lethal-trifecta.md)**

    ---

    Private data, untrusted input and a way out in one agent. Find the combination and break a leg.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI02</span> <span class="tag asi">ASI07</span> <span class="tag time">45 min</span>

</div>

## What's new on the webhook

The scenarios add six rules and two upgrades to the [Camp 3 webhook](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/camp3-tools/threat-detection-webhook):

| Code | Rule | Scenario |
|---|---|---|
| 102+ | Injection markers are also searched inside **base64** runs | A2, A4 |
| 106+ | URL checks apply to **network tools** (HTTP, fetch) even when they only read | A5 |
| 107 | Hidden Unicode in tool inputs, or in context before a side effect | A2 |
| 108 | Per-conversation cap on side-effecting calls | A1, A7 |
| 109 | Tool definition must match its approved fingerprint | A3 |
| 110 | Delegated (parent-agent) calls may not write unless allow-listed | A6 |
| 111 | Trigger-started runs may not write unless allow-listed | A1 |
| 112 | Canary tokens planted in knowledge may not reach any tool | A9 |

Lab materials: [`camps/advanced/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced).
