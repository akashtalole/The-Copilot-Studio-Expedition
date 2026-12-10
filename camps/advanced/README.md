# Advanced Expeditions

Standalone scenarios for people who've finished the main camps. Each one assumes the hardened
Trailhead from Camp 5 and the Camp 3 webhook. Steps are on the
[Advanced Expeditions pages](https://akashtalole.github.io/The-Copilot-Studio-Expedition/advanced/).

| Scenario | OWASP | Runnable material |
|---|---|---|
| `a1-zero-click-inbox` | ASI01, ASI02, ASI08 | Inbound email payloads, trigger hardening, test set. Webhook rule 111 |
| `a2-invisible-ink` | ASI01, ASI06 | `make_payload.py` (hidden-text .docx/.md), `scan_hidden.py` (pre-upload scanner). Webhook rule 107 |
| `a3-rug-pull` | ASI04 | MCP server with a rug-pull switch, `pin_check.py` source-side drift detector. Webhook rule 109 |
| `a4-crescendo` | ASI01 | Multi-turn conversational test set (`conversationNumber,question,response`) |
| `a5-breadcrumbs` | ASI02, ASI09 | Response-channel exfiltration payload and test set |
| `a6-delegation-chain` | ASI03, ASI07 | Test set. Webhook rule 110 |
| `a7-denial-of-wallet` | ASI08 | `replay_loop.py` load script, KQL. Webhook rule 108 |
| `a8-shadow-agent` | ASI10 | Sentinel watchlist template, KQL, default-environment checklist |
| `a9-canary-trap` | ASI06, ASI02 | `canary.py` (plant, list, check honeytokens), test set, KQL. Webhook rule 112, red-team `RT-CANARY` |
| `a10-lethal-trifecta` | ASI01, ASI02, ASI07 | `trifecta.py` inventory analyser, sample inventory |

Run the tests:

```bash
python -m pip install -r a3-rug-pull/mcp-server/requirements.txt pytest
```

```bash
python -m pytest -q tests
```
