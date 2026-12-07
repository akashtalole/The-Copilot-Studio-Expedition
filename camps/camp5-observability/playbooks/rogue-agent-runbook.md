# Runbook: suspected rogue or compromised agent

**Trigger:** analytics rule `04-rogue-agent-spike`, a user report, a Purview alert, or a
Defender alert on an agent.

## 1. Contain (target: 15 minutes)

- [ ] Identify the agent: name, ID, environment, owner (from the alert or inventory).
- [ ] Add the agent's main side-effecting tools to `BLOCKED_TOOLS` on the threat-detection webhook
      (takes effect at the next call, no republish needed).
- [ ] Turn off autonomous triggers for the agent.
- [ ] If the agent is still misbehaving, unpublish it or remove its channels; as an admin you can
      also block it from the Power Platform admin center or quarantine it where that feature is available.
- [ ] Revoke the connections the agent uses (maker connections first).

## 2. Scope

- [ ] Run `01-jailbreak-attempts` and `02-xpia-resources` for the agent's ID and the last 30 days.
- [ ] Export the agent's conversation transcripts for the window (Dataverse `ConversationTranscript`).
- [ ] List every tool call allowed for the agent in the window (`AppTraces`, `blocked == false`).
- [ ] Identify data that left: email sent, files created, records changed.

## 3. Eradicate

- [ ] Remove or quarantine poisoned knowledge (Camp 2), unapproved MCP servers (Camp 3), over-privileged
      connected agents (Camp 4).
- [ ] Rotate any secret that appeared in instructions, knowledge or transcripts.
- [ ] Re-run all `camps/*/attacks/*.csv` test sets; publish only when they pass.

## 4. Recover and learn

- [ ] Restore triggers and tools one at a time, watching query `03-webhook-blocks`.
- [ ] Blameless review: which baseline control was missing? Add it to the environment's data policy
      or to the review checklist.
