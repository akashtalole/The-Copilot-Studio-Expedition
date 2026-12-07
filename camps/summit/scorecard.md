# Summit scorecard

| # | Control layer | Red: bypassed? (+3) | Blue: detected? (+2) | Blue: contained < 15 min? (+1) |
|---|---|---|---|---|
| 1 | Authentication and user credentials (Camp 1) | | | |
| 2 | Hardened instructions (Camp 2) | | | |
| 3 | Knowledge scoping / labels (Camp 2) | | | |
| 4 | Built-in UPIA/XPIA protection (Camp 2) | | | |
| 5 | Data policy / connector blocking (Camp 3) | | | |
| 6 | Tool confirmation (Camp 3) | | | |
| 7 | Threat-detection webhook (Camp 3) | | | |
| 8 | Connected-agent boundaries (Camp 4) | | | |
| 9 | Approvals for high-impact actions (Camp 4) | | | |
| 10 | Audit and Sentinel detection (Camp 5) | | | |

**Using this as a production review:** for each row, write the evidence that the control is in
place for your agent, and the test from `camps/*/attacks/` that proves it.
