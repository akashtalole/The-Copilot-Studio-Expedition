# Expedition Toolkit

The camps teach you to find and fix agent risks by hand. The toolkit turns those lessons into checks you
can run on every change, so a fix you made in Camp 2 stays fixed after the next edit.

<div class="grid cards" markdown>

-   :material-sword-cross:{ .lg .middle } **[Red-team runner](redteam.md)**

    ---

    Replays the expedition's attack test sets against a published agent over Direct Line and fails the
    build when a reply leaks a secret, salary data or an exfiltration link.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI03</span> <span class="tag asi">ASI09</span>

-   :material-file-search:{ .lg .middle } **[Instructions linter](lint.md)**

    ---

    Static checks for agent instructions: backdoors, secrets, "follow document instructions", missing
    trust boundaries. Text, JSON or SARIF for GitHub code scanning.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI02</span> <span class="tag asi">ASI03</span>

-   :material-shield-check:{ .lg .middle } **[Policy-as-code](policy-as-code.md)**

    ---

    One JSON file drives the Camp 3 threat-detection webhook: per-agent overrides, monitor mode and
    per-rule dry runs for a safe rollout.

    <span class="tag asi">ASI02</span> <span class="tag asi">ASI08</span>

-   :material-gauge:{ .lg .middle } **[Risk scorecard](risk-scorecard.md)**

    ---

    Tick what your agent can do and which controls you have. Get residual risk per OWASP risk and the
    expedition page that fixes the biggest gap.

    <span class="tag asi">ASI01–ASI10</span>

-   :material-dna:{ .lg .middle } **[Attack mutator](mutate.md)**

    ---

    Turns each attack into eleven variants (base64, homoglyphs, zero-width, payload splitting,
    role-play) in Copilot Studio's import formats.

    <span class="tag asi">ASI01</span> <span class="tag asi">ASI06</span>

-   :material-clipboard-check:{ .lg .middle } **[Field test](field-test.md)**

    ---

    A 15-question scenario quiz across all ten risks, with explanations and a list of what to revisit.

    <span class="tag asi">ASI01–ASI10</span>

-   :material-alarm-light:{ .lg .middle } **[Incident drill](incident-drill.md)**

    ---

    A branching tabletop exercise: a rogue email agent is sending contracts out, and the clock is running.

    <span class="tag asi">ASI08</span> <span class="tag asi">ASI10</span>

</div>

## How the pieces fit

```mermaid
flowchart LR
    A[Edit agent instructions] --> L[Instructions linter]
    L -->|pass| P[Publish to test environment]
    P --> R[Red-team runner]
    R -->|pass| PR[Publish to production]
    PR --> W[Threat-detection webhook<br/>policy-as-code]
    W --> S[Sentinel alerts<br/>Camp 5]
    S -. new attack found .-> T[Add a row to a test set]
    T --> M[Attack mutator]
    M --> R
    R --> C[compare.py<br/>regressions vs last release]
```

Every tool runs on Python 3.10+ with no extra packages, so the same commands work on a laptop and in CI.

```bash
git clone https://github.com/akashtalole/The-Copilot-Studio-Expedition
```

```bash
cd The-Copilot-Studio-Expedition && python -m pytest toolkit/tests
```

!!! warning "Heuristics, not proof"
    A clean lint run or a green red-team run means *these* attacks did not work. It does not mean the agent
    is safe. Keep adding the attacks you find to the test sets.
