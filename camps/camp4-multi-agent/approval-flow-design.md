# Human-in-the-loop design for high-impact actions

| Action | Impact | Control |
|---|---|---|
| Answer policy questions | Low | None, cite sources |
| Send email to the signed-in user only | Low | Tool confirmation |
| Send email to other internal people | Medium | Tool confirmation + threat-detection rule 101 |
| Change bank details / issue payment | High | **Not available to agents.** Redirect to a system with maker-checker approval |
| Bulk actions (more than 5 recipients or records) | High | Agent flow with an **approval** step assigned to a named approver |

## Pattern: approval in an agent flow

1. The agent calls an agent flow with a summary of the proposed action.
2. The flow starts an **Approvals** request to a person who is *not* the requester.
3. The approval card shows **what will happen, to whom, and why**, in plain language, plus a
   link to the source data. It never shows only the agent's summary.
4. On *Approve* the flow performs the action with a service identity scoped only to that action,
   and writes an audit record.
5. On *Reject* or timeout (default: 24 h) nothing happens and the requester is told.

## Circuit breakers (ASI08)

- Autonomous triggers: cap runs per hour; alert when the cap is reached.
- Loops: a reply sent by the agent must never re-trigger the same agent (filter on sender).
- Tool error rate above threshold → disable the trigger and page the owner.
