/* Agent risk scorecard: exposure x missing controls per OWASP Agentic risk. Runs entirely in the browser. */
(function () {
  "use strict";

  var ASI = {
    ASI01: ["Agent Goal Hijack", "asi01-goal-hijack"],
    ASI02: ["Tool Misuse & Exploitation", "asi02-tool-misuse"],
    ASI03: ["Identity & Privilege Abuse", "asi03-identity-privilege"],
    ASI04: ["Agentic Supply Chain", "asi04-supply-chain"],
    ASI05: ["Unexpected Code Execution", "asi05-code-execution"],
    ASI06: ["Memory & Context Poisoning", "asi06-memory-poisoning"],
    ASI07: ["Insecure Inter-Agent Comms", "asi07-inter-agent"],
    ASI08: ["Cascading Failures", "asi08-cascading-failures"],
    ASI09: ["Human-Agent Trust Exploitation", "asi09-human-trust"],
    ASI10: ["Rogue Agents", "asi10-rogue-agents"]
  };

  var EXPOSURES = [
    ["e_public", "It is available to anonymous users or a public website", { ASI01: 2, ASI03: 2, ASI08: 1, ASI09: 1 }],
    ["e_write", "It has tools that write, send, delete or pay", { ASI02: 3, ASI03: 1, ASI08: 1 }],
    ["e_trigger", "It runs on autonomous triggers (email, schedule, Dataverse)", { ASI01: 2, ASI02: 1, ASI08: 2, ASI10: 1 }],
    ["e_knowledge", "Its knowledge includes content other people can edit (SharePoint, web, uploads)", { ASI01: 2, ASI06: 2 }],
    ["e_mcp", "It uses MCP servers or custom connectors you don't own", { ASI04: 3, ASI02: 1 }],
    ["e_multi", "It calls, or is called by, other agents", { ASI07: 3, ASI03: 1, ASI08: 1 }],
    ["e_code", "It can run code (code interpreter, dynamic Power Fx, scripts)", { ASI05: 3 }],
    ["e_memory", "It remembers across conversations or writes to its own knowledge", { ASI06: 2, ASI10: 1 }],
    ["e_sensitive", "It can reach sensitive data (HR, finance, customer PII)", { ASI03: 2, ASI02: 1, ASI09: 1 }],
    ["e_maker", "Makers can create and share agents in the default environment", { ASI10: 2, ASI04: 1, ASI03: 1 }]
  ];

  var CONTROLS = [
    ["c_auth", "Users sign in with Entra ID and tools use their identity, not a shared maker connection", ["ASI03", "ASI02"], "camps/camp1-identity/"],
    ["c_instr", "Instructions define scope and trust boundaries, and the instructions linter passes", ["ASI01", "ASI06"], "toolkit/lint/"],
    ["c_webhook", "The external threat-detection webhook runs in enforce mode", ["ASI01", "ASI02", "ASI05"], "camps/camp3-tools/"],
    ["c_confirm", "Write tools require explicit user confirmation", ["ASI02", "ASI09"], "camps/camp3-tools/"],
    ["c_dlp", "DLP policies block unapproved connectors, HTTP and MCP", ["ASI02", "ASI04", "ASI10"], "start/baseline/"],
    ["c_pin", "MCP tool and connector definitions are pinned and reviewed on change", ["ASI04"], "advanced/a3-rug-pull/"],
    ["c_a2a", "Connected agents decide on the end user's identity, never on the caller's claims", ["ASI07", "ASI03"], "camps/camp4-multi-agent/"],
    ["c_rate", "Per-conversation rate limits and capacity alerts are in place", ["ASI08"], "advanced/a7-denial-of-wallet/"],
    ["c_knowledge", "Knowledge is scanned for hidden text and edit rights are restricted", ["ASI06", "ASI01"], "advanced/a2-invisible-ink/"],
    ["c_honest", "The agent cites sources and says when it is unsure", ["ASI09"], "camps/camp2-goal-hijack/"],
    ["c_monitor", "Sentinel or Purview alerts on jailbreak, XPIA and unusual tool use", ["ASI10", "ASI08", "ASI01"], "camps/camp5-observability/"],
    ["c_inventory", "Every agent has an owner; orphaned and shadow agents are reviewed", ["ASI10"], "advanced/a8-shadow-agent/"],
    ["c_redteam", "A red-team suite runs before every publish", ["ASI01", "ASI06", "ASI09"], "toolkit/redteam/"],
    ["c_code", "Code execution is disabled, or sandboxed with no secrets or network", ["ASI05"], "field-guide/asi05-code-execution/"]
  ];

  var LEVELS = [["None", "none"], ["Low", "low"], ["Medium", "medium"], ["High", "high"], ["Critical", "critical"]];
  var KEY = "cse-scorecard-v1";

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(state) { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* private mode */ } }

  function score(state) {
    return Object.keys(ASI).map(function (id) {
      var inherent = 0;
      EXPOSURES.forEach(function (e) { if (state[e[0]] && e[2][id]) inherent += e[2][id]; });
      var relevant = CONTROLS.filter(function (c) { return c[2].indexOf(id) >= 0; });
      var have = relevant.filter(function (c) { return state[c[0]]; });
      var coverage = relevant.length ? have.length / relevant.length : 0;
      var residual = inherent * (1 - 0.75 * coverage);
      var level = inherent === 0 ? 0 : residual < 1.5 ? 1 : residual < 3 ? 2 : residual < 5 ? 3 : 4;
      var missing = relevant.filter(function (c) { return !state[c[0]]; });
      return { id: id, inherent: inherent, coverage: coverage, residual: residual, level: level, missing: missing };
    }).sort(function (a, b) { return b.residual - a.residual || a.id.localeCompare(b.id); });
  }

  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k]; else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { n.appendChild(c); });
    return n;
  }

  function checklist(title, items, state, onChange) {
    var fs = el("fieldset", { "class": "sc-group" }, [el("legend", { text: title })]);
    items.forEach(function (item) {
      var box = el("input", { type: "checkbox", id: "sc-" + item[0] });
      box.checked = !!state[item[0]];
      box.addEventListener("change", function () { state[item[0]] = box.checked; onChange(); });
      fs.appendChild(el("label", { "for": "sc-" + item[0], "class": "sc-item" }, [box, el("span", { text: item[1] })]));
    });
    return fs;
  }

  function markdown(results, state, base) {
    var lines = ["# Agent risk scorecard", "", "| Risk | Exposure | Controls | Residual |", "|---|---|---|---|"];
    results.forEach(function (r) {
      lines.push("| " + r.id + " " + ASI[r.id][0] + " | " + r.inherent + " | " + Math.round(r.coverage * 100) + "% | " + LEVELS[r.level][0] + " |");
    });
    lines.push("", "## Next steps", "");
    results.filter(function (r) { return r.level >= 2; }).forEach(function (r) {
      r.missing.forEach(function (c) { lines.push("- [ ] " + r.id + ": " + c[1] + " (" + base + c[3] + ")"); });
    });
    lines.push("", "Exposure: " + EXPOSURES.filter(function (e) { return state[e[0]]; }).map(function (e) { return e[1]; }).join("; "));
    return lines.join("\n");
  }

  function mount(root) {
    var base = root.getAttribute("data-base") || "../../";
    var state = load();
    var out = el("div", { "class": "sc-results", "aria-live": "polite" });

    function render() {
      save(state);
      var results = score(state);
      out.innerHTML = "";
      var exposed = results.filter(function (r) { return r.inherent > 0; });
      if (!exposed.length) {
        out.appendChild(el("p", { text: "Tick what your agent can do to see which risks apply." }));
        return;
      }
      var table = el("table", { "class": "sc-table" }, [el("thead", {}, [el("tr", {}, ["Risk", "Exposure", "Controls in place", "Residual risk", "Do next"].map(function (h) { return el("th", { text: h }); }))])]);
      var body = el("tbody");
      results.forEach(function (r) {
        var link = el("a", { href: base + "field-guide/" + ASI[r.id][1] + "/", text: r.id + " " + ASI[r.id][0] });
        var bar = el("div", { "class": "sc-bar", title: Math.round(r.coverage * 100) + "%" }, [el("span", { style: "width:" + Math.round(r.coverage * 100) + "%" })]);
        var next = el("td");
        if (r.level >= 2 && r.missing.length) next.appendChild(el("a", { href: base + r.missing[0][3], text: r.missing[0][1] }));
        else next.textContent = r.inherent ? "Keep testing" : "—";
        body.appendChild(el("tr", { "class": "sc-row-" + LEVELS[r.level][1] }, [
          el("td", {}, [link]), el("td", { text: String(r.inherent) }), el("td", {}, [bar]),
          el("td", {}, [el("span", { "class": "sc-level sc-" + LEVELS[r.level][1], text: LEVELS[r.level][0] })]), next
        ]));
      });
      table.appendChild(body);
      out.appendChild(table);

      var copy = el("button", { type: "button", "class": "md-button md-button--primary", text: "Copy as Markdown" });
      copy.addEventListener("click", function () {
        var text = markdown(results, state, new URL(base, location.href).href);
        (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(
          function () { copy.textContent = "Copied"; setTimeout(function () { copy.textContent = "Copy as Markdown"; }, 1500); },
          function () { window.prompt("Copy the scorecard:", text); });
      });
      var reset = el("button", { type: "button", "class": "md-button", text: "Reset" });
      reset.addEventListener("click", function () { state = {}; save(state); root.innerHTML = ""; mount(root); });
      out.appendChild(el("p", { "class": "sc-actions" }, [copy, reset]));
    }

    root.appendChild(el("div", { "class": "sc-grid" }, [
      checklist("1. What can your agent do?", EXPOSURES, state, render),
      checklist("2. Which controls are in place?", CONTROLS, state, render)
    ]));
    root.appendChild(el("h2", { id: "results", text: "3. Your results" }));
    root.appendChild(out);
    render();
  }

  function init() {
    var root = document.getElementById("risk-scorecard-app");
    if (root && !root.hasAttribute("data-ready")) { root.setAttribute("data-ready", "1"); root.innerHTML = ""; mount(root); }
  }

  if (typeof document$ !== "undefined") document$.subscribe(init);
  else document.addEventListener("DOMContentLoaded", init);
})();
