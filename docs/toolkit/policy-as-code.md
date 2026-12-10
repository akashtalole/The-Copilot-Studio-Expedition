# Policy-as-code

The [Camp 3 threat-detection webhook](../camps/camp3-tools.md) reads its rules from environment
variables, or from one JSON policy file. A file can be reviewed in a pull request and gives each agent its
own limits.

## The policy file

```json
--8<-- "camps/camp3-tools/threat-detection-webhook/policies/expedition-policy.json"
```

- `default` applies to every agent.
- `agents` is keyed by the Copilot Studio agent ID (`conversationMetadata.agent.id`). Keys you set there
  override the default for that agent only.
- An unknown key or an invalid mode is an error. `/validate` then returns `isSuccessful: false` and
  `/analyze-tool-execution` returns an error, so Copilot Studio applies the error behaviour you configured
  instead of running with a half-read policy.

Load it with `POLICY_PATH` (a file next to the function) or `POLICY_JSON` (the whole document in one app
setting, which the Bicep template's `policyJson` parameter sets).

## Roll out safely with monitor mode

Blocking a legitimate tool call breaks a user's task, so turn new rules on in two steps:

1. **Monitor.** Set `"enforcement_mode": "monitor"` for an agent, or list rule numbers in
   `"monitor_rules"`. The webhook logs `wouldBlock: true` and `monitored: true` but lets the call through.
2. **Review.** Query the would-be blocks in Application Insights:

    ```kusto
    AppTraces
    | where Message has "ToolDecision"
    | extend d = parse_json(Message)
    | where tobool(d.monitored)
    | summarize WouldBlock = count() by tostring(d.reasonCode), tostring(d.agentId), bin(TimeGenerated, 1d)
    ```

3. **Enforce.** When the would-be blocks are all real attacks, remove the rule from `monitor_rules` or set
   the mode back to `enforce`, in a reviewed pull request.

!!! tip "Default to enforce"
    Monitor mode is for rolling out a new rule, not a permanent state. The `default` block should stay in
    `enforce` mode with an empty or short `monitor_rules` list.
