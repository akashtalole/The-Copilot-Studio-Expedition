---
hide:
  - toc
---

# Agent risk scorecard

Answer two quick checklists about one agent. The scorecard weighs what the agent can do (exposure) against
the controls you have, for each OWASP agentic risk, and links the expedition page that closes the biggest
gap. Your answers stay in this browser.

<div id="risk-scorecard-app" data-base="../../">
  <noscript>The scorecard needs JavaScript. The <a href="../../start/baseline/">minimum safe baseline</a> covers the same controls as a checklist.</noscript>
</div>

??? info "How the score works"
    Each exposure adds weight to the risks it makes reachable (for example, write tools add 3 to ASI02).
    Each risk has a set of controls; the share you have in place reduces the exposure by up to 75%, because
    no set of controls removes a risk completely. Residual risk below 1.5 is **Low**, below 3 **Medium**,
    below 5 **High**, and anything higher **Critical**. Risks with no exposure show **None**.

    This is a conversation starter for a threat model, not an audit result.
