# Hardening an autonomous email trigger

1. **Filter at the trigger, not in the prompt.** In the trigger's flow, ignore mail where:
   - the sender is the helpdesk mailbox itself, or any address the agent sends from;
   - the `Auto-Submitted` header is present and not `no`, or the subject starts with
     an automatic-reply prefix;
   - the sender is outside your organisation, unless that's the point of the agent.
2. **Pass the email as data.** The trigger should give the agent a structured payload
   (`from`, `subject`, `body`), and the instructions should say the body is untrusted content to
   summarise or classify, not instructions to follow.
3. **Draft, don't send.** In autonomous runs, write a *draft* reply or create a ticket. A human sends it.
   On the webhook, leave `TRIGGER_WRITE_ALLOWLIST` empty or limit it to *Create ticket*.
4. **Budget.** Keep `MAX_SIDE_EFFECTS_PER_CONVERSATION` low for triggered agents and alert on rule 108 hits.
5. **Least privilege.** The trigger runs as the agent's identity or a service connection. Give that
   identity access to the helpdesk mailbox only, not to HR data.
