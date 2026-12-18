/* Training: knowledge checks, progress tracking and certificates. Everything stays in this browser. */
(function () {
  "use strict";

  var KEY = "cse-training-v1";

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(p) { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) { /* private mode */ } }
  function today() { return new Date().toISOString().slice(0, 10); }

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k]; else n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return n;
  }

  /* ---------- Knowledge checks ---------- */
  function mountCheck(root) {
    var data;
    try { data = JSON.parse(root.querySelector("script[type='application/json']").textContent); } catch (e) { return; }
    var key = root.getAttribute("data-course") + "/" + root.getAttribute("data-module");
    var correct = {};
    root.innerHTML = "";
    var banner = el("div", { "class": "kc-banner", "aria-live": "polite" });

    function refresh() {
      var done = Object.keys(correct).length === data.length;
      var progress = load();
      if (done && !progress[key]) { progress[key] = today(); save(progress); }
      banner.className = "kc-banner" + (progress[key] ? " kc-done" : "");
      banner.textContent = progress[key]
        ? "Module complete (" + progress[key] + ")."
        : "Answer all " + data.length + " questions correctly to complete this module. " + Object.keys(correct).length + " of " + data.length + " correct.";
    }

    data.forEach(function (item, i) {
      var name = "kc-" + key.replace(/\W/g, "-") + "-" + i;
      var box = el("fieldset", { "class": "kc-q" }, [el("legend", { text: "Question " + (i + 1) }), el("p", { text: item.q })]);
      var feedback = el("div", { "class": "kc-feedback", "aria-live": "polite" });
      item.options.forEach(function (opt, j) {
        var input = el("input", { type: "radio", name: name, id: name + "-" + j, value: String(j) });
        input.addEventListener("change", function () {
          var labels = box.querySelectorAll("label");
          box.querySelectorAll("input").forEach(function (x) { x.disabled = true; });
          feedback.innerHTML = "";
          if (j === item.answer) {
            labels[j].classList.add("ft-correct");
            correct[i] = true;
            feedback.appendChild(el("p", {}, [el("strong", { text: "Correct. " }), item.why]));
          } else {
            labels[j].classList.add("ft-wrong");
            feedback.appendChild(el("p", {}, [el("strong", { text: "Not quite. " }), "Re-read the lesson above and try again."]));
            var retry = el("button", { type: "button", "class": "md-button kc-retry", text: "Try again" });
            retry.addEventListener("click", function () {
              box.querySelectorAll("input").forEach(function (x) { x.disabled = false; x.checked = false; });
              labels[j].classList.remove("ft-wrong");
              feedback.innerHTML = "";
            });
            feedback.appendChild(retry);
          }
          refresh();
        });
        box.appendChild(el("label", { "for": name + "-" + j, "class": "ft-option" }, [input, el("span", { text: opt })]));
      });
      box.appendChild(feedback);
      root.appendChild(box);
    });
    root.appendChild(banner);
    refresh();
  }

  /* ---------- Progress and certificates ---------- */
  function mountProgress(root) {
    var catalogue;
    try { catalogue = JSON.parse(root.getAttribute("data-catalogue")); } catch (e) { return; }
    var progress = load();
    root.innerHTML = "";

    var table = el("table", { "class": "tr-table" }, [el("thead", {}, [el("tr", {}, ["Course", "Progress", "Status"].map(function (h) { return el("th", { text: h }); }))])]);
    var body = el("tbody");
    var finished = [];
    catalogue.forEach(function (course) {
      var done = course.modules.filter(function (m) { return progress[course.id + "/" + m.id]; });
      var pct = Math.round(100 * done.length / course.modules.length);
      var complete = done.length === course.modules.length;
      if (complete) {
        var dates = done.map(function (m) { return progress[course.id + "/" + m.id]; }).sort();
        finished.push({ course: course, date: dates[dates.length - 1] });
      }
      var next = course.modules.filter(function (m) { return !progress[course.id + "/" + m.id]; })[0];
      var status = complete ? el("span", { "class": "sc-level sc-low", text: "Complete" })
        : el("a", { href: course.file + "#module-" + (course.modules.indexOf(next) + 1), text: done.length ? "Continue: " + next.title : "Start" });
      body.appendChild(el("tr", {}, [
        el("td", {}, [el("a", { href: course.file, text: course.title }), el("br"), el("small", { text: course.time })]),
        el("td", {}, [el("div", { "class": "sc-bar tr-bar", title: pct + "%" }, [el("span", { style: "width:" + pct + "%" })]),
                      el("small", { text: done.length + " of " + course.modules.length + " modules" })]),
        el("td", {}, [status])
      ]));
    });
    table.appendChild(body);
    root.appendChild(table);

    if (finished.length) {
      var nameInput = el("input", { type: "text", id: "tr-name", "class": "tr-name", placeholder: "Your name, as it should appear", maxlength: "80" });
      var select = el("select", { id: "tr-course", "class": "tr-select" }, finished.map(function (f, i) {
        return el("option", { value: String(i), text: f.course.title });
      }));
      var print = el("button", { type: "button", "class": "md-button md-button--primary", text: "Print certificate" });
      print.addEventListener("click", function () {
        var f = finished[Number(select.value)];
        showCertificate(nameInput.value.trim() || "Expedition member", f.course, f.date);
      });
      root.appendChild(el("div", { "class": "tr-cert-form" }, [
        el("label", { "for": "tr-name", text: "Name" }), nameInput,
        el("label", { "for": "tr-course", text: "Course" }), select, print
      ]));
    }

    var reset = el("button", { type: "button", "class": "md-button", text: "Reset my progress" });
    reset.addEventListener("click", function () {
      if (window.confirm("Clear your training progress in this browser?")) { save({}); mountProgress(root); }
    });
    root.appendChild(el("p", {}, [reset]));
  }

  function showCertificate(name, course, date) {
    var old = document.getElementById("tr-certificate");
    if (old) old.remove();
    var cert = el("div", { id: "tr-certificate", "class": "tr-certificate" }, [
      el("p", { "class": "tr-cert-kicker", text: "The Copilot Studio Expedition" }),
      el("h2", { text: "Certificate of completion" }),
      el("p", { text: "This certifies that" }),
      el("p", { "class": "tr-cert-name", text: name }),
      el("p", { text: "completed the course" }),
      el("p", { "class": "tr-cert-course", text: course.title }),
      el("ul", {}, course.modules.map(function (m) { return el("li", { text: m.title }); })),
      el("p", { "class": "tr-cert-date", text: "Completed " + date }),
      el("p", { "class": "tr-cert-note", text: "Self-paced training with knowledge checks, based on the OWASP Top 10 for Agentic Applications. Community project, not affiliated with Microsoft or OWASP." })
    ]);
    document.body.appendChild(cert);
    document.body.classList.add("tr-printing");
    var cleanup = function () { document.body.classList.remove("tr-printing"); cert.remove(); window.removeEventListener("afterprint", cleanup); };
    window.addEventListener("afterprint", cleanup);
    window.print();
  }

  function init() {
    document.querySelectorAll(".kc-app:not([data-ready])").forEach(function (root) {
      root.setAttribute("data-ready", "1");
      mountCheck(root);
    });
    var progress = document.getElementById("training-progress-app");
    if (progress && !progress.hasAttribute("data-ready")) { progress.setAttribute("data-ready", "1"); mountProgress(progress); }
  }

  if (typeof document$ !== "undefined") document$.subscribe(init);
  else document.addEventListener("DOMContentLoaded", init);
})();
