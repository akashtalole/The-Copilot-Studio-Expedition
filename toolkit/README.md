# Expedition Toolkit

Checks that turn the expedition's lessons into repeatable gates. Python 3.10+, standard library only.

| Folder | What it does | Docs |
|---|---|---|
| `redteam/` | Replays the camps' attack CSVs against a published agent over Direct Line and fails on leaks | [Red-team runner](https://akashtalole.github.io/The-Copilot-Studio-Expedition/toolkit/redteam/) |
| `lint/` | Static checks for agent instructions (rules L001–L010), text, JSON or SARIF output | [Instructions linter](https://akashtalole.github.io/The-Copilot-Studio-Expedition/toolkit/lint/) |
| `mutate/` | Expands attack test sets with eleven obfuscation transforms | [Attack mutator](https://akashtalole.github.io/The-Copilot-Studio-Expedition/toolkit/mutate/) |
| `redteam/compare.py` | Regressions and fixes between two red-team runs | [Red-team runner](https://akashtalole.github.io/The-Copilot-Studio-Expedition/toolkit/redteam/#track-regressions-between-runs) |
| `examples/` | A GitHub Actions workflow that gates publishing on both | |
| `tests/` | Tests, including a mock Direct Line server with a vulnerable and a hardened fake agent | |

Policy-as-code for the threat-detection webhook lives with the webhook in
`camps/camp3-tools/threat-detection-webhook/policies/`.

```bash
python toolkit/lint/lint_instructions.py camps/base-camp/trailhead-instructions-vulnerable.md
python toolkit/redteam/redteam.py camps --list
python -m pip install pytest && python -m pytest toolkit/tests
```
