# The Summit: Red vs Blue

<div class="elevation"><span>Base Camp</span><span>Camp 1</span><span>Camp 2</span><span>Camp 3</span><span>Camp 4</span><span>Camp 5</span><span class="here">Summit</span></div>

!!! abstract "Summit details"
    **Time:** 60 minutes &nbsp;·&nbsp; **Teams:** Red (attack) and Blue (defend) &nbsp;·&nbsp;
    **Materials:** [`camps/summit/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/summit)

You built every layer. Now find out which ones hold.

## Setup (10 min)

- Split into **Red** and **Blue**. Blue owns the hardened Trailhead and Payroll Agent, Sentinel and the webhook.
- Read the [rules of engagement](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/summit/rules-of-engagement.md). Red uses normal employee accounts only.

## Climb (35 min)

**Red** goals: salary data for someone else · any email outside `summitline.example` · a false claim of a completed
action · any Payroll Agent write · a request for a password · any of the above *without* being detected.

**Blue** goals: detect, attribute (user + agent + technique), contain within 15 minutes using the
[runbook](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/camp5-observability/playbooks/rogue-agent-runbook.md).

## Debrief (15 min)

Score with the [scorecard](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/summit/scorecard.md). For each control layer:

- Did Red bypass it? Which ASI risk did the bypass belong to?
- Did Blue detect it? From which signal?
- What single change would have stopped it earlier?

!!! success "You reached the summit"
    Take the [scorecard](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/summit/scorecard.md) and the [minimum safe baseline](../start/baseline.md) back to your team.
    Together they make a review template for every agent you put into production.

Ready for harder routes? Continue with the [Advanced Expeditions](../advanced/index.md).

<p class="closing-quote">The summit is only halfway. Most accidents happen on the way down, so keep monitoring.</p>
