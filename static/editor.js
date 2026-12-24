/* Editor + runner UI shared by the problem page and the playground. */
var PracticeEditor = (function () {
  "use strict";

  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, value);
    } catch (e) { /* storage unavailable: work without persistence */ }
    return null;
  }

  // Wraps CodeMirror if it loaded from the CDN, otherwise a plain textarea.
  function createEditor(textarea, onRun) {
    if (window.CodeMirror) {
      var cm = CodeMirror.fromTextArea(textarea, {
        mode: "python", lineNumbers: true, indentUnit: 4, tabSize: 4,
        matchBrackets: true, autoCloseBrackets: true, styleActiveLine: true, viewportMargin: Infinity,
        extraKeys: {
          "Tab": function (cm) {
            if (cm.somethingSelected()) cm.indentSelection("add");
            else cm.replaceSelection("    ", "end");
          },
          "Shift-Tab": function (cm) { cm.indentSelection("subtract"); },
          "Ctrl-Enter": onRun, "Cmd-Enter": onRun,
          "Ctrl-/": "toggleComment", "Cmd-/": "toggleComment"
        }
      });
      if (window.PracticeComplete) PracticeComplete.attach(cm);
      return {
        cm: cm,
        get: function () { return cm.getValue(); },
        set: function (v) { cm.setValue(v); },
        onChange: function (fn) { cm.on("change", fn); },
        refresh: function () { cm.refresh(); },  // after the editor's container is shown or resized
        // Insert at the cursor and leave it `back` characters before the end (between a pair).
        insert: function (text, back) {
          cm.replaceSelection(text);
          if (back) {
            var c = cm.getCursor();
            cm.setCursor({ line: c.line, ch: c.ch - back });
          }
          cm.focus();
        },
        undo: function () { cm.undo(); cm.focus(); }
      };
    }
    textarea.classList.add("plain-editor");
    textarea.addEventListener("keydown", function (e) {
      if (e.key === "Tab") {
        e.preventDefault();
        var s = textarea.selectionStart;
        textarea.setRangeText("    ", s, textarea.selectionEnd, "end");
      } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        onRun();
      }
    });
    return {
      get: function () { return textarea.value; },
      set: function (v) { textarea.value = v; },
      onChange: function (fn) { textarea.addEventListener("input", fn); },
      refresh: function () {},
      insert: function (text, back) {
        var s = textarea.selectionStart;
        textarea.setRangeText(text, s, textarea.selectionEnd, "end");
        if (back) textarea.selectionStart = textarea.selectionEnd = textarea.selectionStart - back;
        textarea.focus();
        textarea.dispatchEvent(new Event("input"));
      },
      undo: function () { document.execCommand("undo"); }
    };
  }

  // Phones: a row of symbols that are slow to reach on a touch keyboard. [label, text, cursor back]
  var KEYS = [["⇥", "    "], ["( )", "()", 1], ["[ ]", "[]", 1], ["{ }", "{}", 1], [":", ":"], ["=", " = "],
              ['" "', '""', 1], ["' '", "''", 1], ["_", "_"], [".", "."], [",", ", "], ["#", "# "],
              ["->", " -> "], ["==", " == "], ["!=", " != "], ["↶", null]];

  function attachKeybar(bar, editor) {
    if (!bar) return;
    KEYS.forEach(function (k) {
      var b = el("button", "key", k[0]);
      b.type = "button";
      b.setAttribute("aria-label", k[1] === null ? "Undo" : "Insert " + k[1].trim());
      // mousedown/touchstart default would blur the editor and close the phone keyboard
      b.addEventListener("mousedown", function (e) { e.preventDefault(); });
      b.addEventListener("click", function () {
        if (k[1] === null) editor.undo();
        else editor.insert(k[1], k[2]);
      });
      bar.appendChild(b);
    });
  }

  // Refresh editors when a small-screen view switch reveals them.
  function refreshOnReveal(editors) {
    function refreshAll() { editors.forEach(function (e) { if (e) e.refresh(); }); }
    window.addEventListener("practice:editor-visible", refreshAll);
    // The static build injects the page before it's laid out (and fonts change line heights),
    // so CodeMirror's first measurement can be empty: measure again once it's on screen.
    if (window.requestAnimationFrame) requestAnimationFrame(refreshAll);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(refreshAll);
  }

  function mobileResults(passed, total) {
    if (window.PracticeMobile) PracticeMobile.showResults(passed, total);
  }

  // Render JSON values the way Python would print them (None/True/False, 'str').
  function shortRepr(v) {
    var text = pyRepr(v);
    return text.length > 600 ? text.slice(0, 600) + " … (" + (text.length - 600) + " more characters)" : text;
  }

  function pyRepr(v) {
    if (v === null || v === undefined) return "None";
    if (v === true) return "True";
    if (v === false) return "False";
    if (typeof v === "string") return JSON.stringify(v);
    if (typeof v === "number") return String(v);
    if (Array.isArray(v)) return "[" + v.map(pyRepr).join(", ") + "]";
    return "{" + Object.keys(v).map(function (k) { return JSON.stringify(k) + ": " + pyRepr(v[k]); }).join(", ") + "}";
  }

  function getSolution(id) {
    if (window.PracticeLocal) return window.PracticeLocal.solution(id);
    return fetch("/api/solution/" + id).then(function (r) { return r.json(); });
  }

  // Two-step confirmation inside the page. Browsers and embedded panes can suppress
  // native confirm dialogs, which made buttons silently do nothing.
  function confirmClick(button, question, action) {
    var label = button.textContent, timer = null;
    button.addEventListener("click", function () {
      if (button.classList.contains("confirming")) {
        clearTimeout(timer);
        button.classList.remove("confirming");
        button.textContent = label;
        action();
        return;
      }
      button.classList.add("confirming");
      button.textContent = question;
      button.title = "Click again within 4 seconds to confirm";
      timer = setTimeout(function () {
        button.classList.remove("confirming");
        button.textContent = label;
      }, 4000);
    });
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  var CODE_LABELS = { test: true, call: true };

  function codePre(cls, text) {
    var pre = el("pre", cls);
    if (window.PracticeHighlight) PracticeHighlight.python(pre, text);
    else pre.textContent = text;
    return pre;
  }

  function block(label, text, cls) {
    var wrap = el("div", "kv");
    wrap.appendChild(el("span", "k", label));
    wrap.appendChild(CODE_LABELS[label] ? codePre("v " + (cls || ""), text) : el("pre", "v " + (cls || ""), text));
    return wrap;
  }

  function callText(entry, input, needsBaseUrl) {
    var args = input.map(pyRepr);
    if (needsBaseUrl) args.unshift("base_url");
    return entry + "(" + args.join(", ") + ")";
  }

  // The static (in-browser) build installs window.PracticeLocal to run code without a server.
  function post(url, body) {
    if (window.PracticeLocal) return window.PracticeLocal.post(url, body);
    return fetch(url, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body)
    }).then(function (r) {
      if (!r.ok) throw new Error("Server returned " + r.status);
      return r.json();
    });
  }

  function setupTabs() {
    document.querySelectorAll(".tab").forEach(function (tab) {
      tab.addEventListener("click", function () {
        document.querySelectorAll(".tab").forEach(function (t) { t.classList.toggle("active", t === tab); });
        document.querySelectorAll(".tab-panel").forEach(function (p) {
          p.hidden = p.id !== "tab-" + tab.dataset.tab;
        });
      });
    });
  }

  // "NameError: name 'Counter' is not defined" -> the import, with a button that adds it.
  var importEditor = null;
  function importHelp(container, errorText) {
    var m = /NameError: name '(\w+)' is not defined/.exec(errorText || "");
    var line = m && window.PracticeComplete && PracticeComplete.importFor(m[1]);
    if (!line) return;
    var box = el("div", "import-help");
    box.appendChild(el("span", "", m[1] + " needs an import: "));
    box.appendChild(el("code", "", line));
    if (importEditor && importEditor.cm) {
      var b = el("button", "ghost small-btn", "Add it");
      b.type = "button";
      b.addEventListener("click", function () {
        PracticeComplete.insertStatement(importEditor.cm, line);
        b.textContent = "Added ✓ — run again";
        b.disabled = true;
      });
      box.appendChild(b);
    }
    container.appendChild(box);
  }

  function renderError(results, report) {
    results.innerHTML = "";
    results.appendChild(el("div", "summary fail", "Your code did not run"));
    results.appendChild(el("pre", "error", report.error));
    importHelp(results, report.error);
    if (report.stdout) results.appendChild(block("stdout", report.stdout));
  }

  // Pythonic review hints (advice from pythonic.py, never a test failure).
  function renderHints(container, hints) {
    if (!hints || !hints.length) return;
    var box = el("div", "hints");
    box.appendChild(el("div", "hints-title", "Pythonic review · " + hints.length + (hints.length === 1 ? " note" : " notes")));
    var ul = el("ul");
    hints.forEach(function (h) {
      var li = el("li");
      li.appendChild(el("span", "muted small", "line " + h.line + " · "));
      li.appendChild(el("span", "", h.message + " "));
      li.appendChild(el("span", "hint-fix", h.suggestion));
      ul.appendChild(li);
    });
    box.appendChild(ul);
    container.appendChild(box);
  }

  // Rough growth order of "O(...)" text, for comparing with the editorial's target; null if unclear.
  function growth(text) {
    var m = /O\(([^)]*)\)/.exec(text || "");
    if (!m) return null;
    var o = m[1].replace(/\s+/g, "");
    if (/2ⁿ|2\^n/.test(o)) return 100;
    if (/[k×*·]|rows|cols|V|E|α/.test(o)) return null;  // several sizes: don't guess
    var log = /log/.test(o) ? 1 : 0;
    o = o.replace(/log²?n/g, "");
    var power = /n³/.test(o) ? 3 : /n²/.test(o) ? 2 : /n/.test(o) ? 1 : 0;
    return power * 2 + log;
  }

  // Estimated time/space from complexity.py, with its reasons and the editorial's target.
  function renderComplexity(container, cx, target) {
    if (!cx || cx.error) return;
    var box = el("div", "complexity");
    var head = el("div", "cx-head");
    head.appendChild(el("span", "cx-title", "Complexity"));
    var time = el("span", "cx-pill");
    time.appendChild(el("span", "", "Time "));
    time.appendChild(el("b", "", cx.time));
    var space = el("span", "cx-pill");
    space.appendChild(el("span", "", "Space "));
    space.appendChild(el("b", "", cx.space));
    head.appendChild(time);
    head.appendChild(space);
    if (cx.scope && cx.scope.indexOf("per call") === 0) head.appendChild(el("span", "muted small", cx.scope));
    box.appendChild(head);
    if (target) {
      var mine = growth(cx.time), goal = growth(target);
      var slower = mine !== null && goal !== null && mine > goal;
      var t = el("div", "cx-target" + (slower ? " cx-warn" : ""));
      t.appendChild(el("span", "", (slower ? "Slower than the editorial's target: " : "Editorial target: ") + target));
      if (slower) t.appendChild(el("span", "", " The reasons below show which lines cost the most."));
      box.appendChild(t);
    }
    var why = el("details", "cx-why");
    why.appendChild(el("summary", "", "Why"));
    cx.functions.forEach(function (f) {
      var block = el("div", "cx-fn");
      var title = el("div", "cx-fn-title");
      title.appendChild(el("code", "", f.name + "()"));
      title.appendChild(el("span", "muted small", " time " + f.time + " · space " + f.space));
      block.appendChild(title);
      if (!f.notes.length) block.appendChild(el("div", "muted small", "No loops or costly calls: constant work."));
      var ul = el("ul");
      f.notes.forEach(function (n) {
        var li = el("li");
        li.appendChild(el("span", "cx-line", "line " + n.line));
        li.appendChild(el("span", "", n.text));
        li.appendChild(el("span", "cx-cost", n.cost));
        ul.appendChild(li);
      });
      block.appendChild(ul);
      why.appendChild(block);
    });
    why.appendChild(el("p", "muted small cx-note",
      "Estimated from the code's structure: n is the input size, k the size of one item (a word, a row). " +
      "It can be off for unusual code, so check it against your own reasoning."));
    box.appendChild(why);
    container.appendChild(box);
  }

  var SELF_CHECKS = [
    "Asked clarifying questions before coding",
    "Stated the approach and its complexity before coding",
    "Talked through the code while writing it",
    "Tested edge cases myself before submitting",
    "Handled the follow-up parts without restarting"
  ];

  function initProblemPage(problem) {
    var results = document.getElementById("results");
    var runBtn = document.getElementById("btn-run");
    var submitBtn = document.getElementById("btn-submit");
    var key = "code:" + problem.id;
    var entry = (problem.starter.match(/^(?:def|class)\s+(\w+)/m) || [])[1] || "solve";
    var isClass = problem.mode === "class";
    var isScript = problem.mode === "script";
    var nParts = problem.parts.length;
    var progressEl = document.getElementById("part-progress");
    var allParts = !!(progressEl && progressEl.dataset.allParts);
    var unlockKey = "unlocked:" + problem.id;
    var peekKey = "peeked:" + problem.id;
    var roundKey = "round:" + problem.id;
    var interview = store("interview-mode") === "1";
    var runLabel = interview ? "Run examples" : "Run tests";

    document.body.classList.toggle("interview", interview);
    runBtn.textContent = runLabel;
    if (interview) runBtn.className = "ghost";  // Submit is the main action in interview mode
    var toggle = document.getElementById("interview-toggle");
    toggle.checked = interview;
    toggle.addEventListener("change", function () {
      store("interview-mode", toggle.checked ? "1" : null);
      location.reload();
    });
    // Doc mode (interview mode only): a plain shared doc like Google's coding rounds.
    var docMode = interview && store("doc-mode") === "1";
    document.body.classList.toggle("doc-mode", docMode);
    var docToggle = document.getElementById("doc-toggle");
    if (docToggle) {
      docToggle.checked = docMode;
      docToggle.addEventListener("change", function () {
        store("doc-mode", docToggle.checked ? "1" : null);
        location.reload();
      });
    }

    function unlocked() {
      return nParts ? Math.min(Math.max(+store(unlockKey) || 1, 1), nParts + 1) : 0;
    }
    function currentPart() { return Math.min(unlocked(), nParts); }

    function inputText(input) {
      if (input && input.generated) return "# generated input\n" + input.generated.trim();
      if (isScript) return input[0];
      if (isClass) return pyRepr(input[0]) + "\n" + pyRepr(input[1]);
      return callText(entry, input, problem.needs_base_url);
    }
    function caseTitle(c, i) {
      var parts = [(nParts ? "Part " + c.part + " · " : "") + "Case " + (i + 1)];
      if (c.label) parts.push(c.label);
      if (c.time_limit_ms) parts.push("⏱ " + c.time_limit_ms + " ms limit");
      return parts.join(" · ");
    }

    // Tests tab (multi-part problems only list the parts unlocked so far; interview mode only the examples)
    function renderTestList() {
      var preview = document.getElementById("test-preview");
      preview.innerHTML = "";
      var hidden = 0;
      problem.tests.forEach(function (t, i) {
        if (nParts && t.part > currentPart()) return;
        if (interview && !t.example) { hidden++; return; }
        var li = el("li", "test-card");
        li.appendChild(el("div", "test-title", caseTitle(t, i)));
        li.appendChild(codePre("test-code", inputText(t.input)));
        var exp = el("div", "test-expected");
        exp.appendChild(el("span", "k", "Expected"));
        exp.appendChild(el("code", "", t.expected_label || (t.expected === null && t.input && t.input.generated ? "computed with the generated input" : shortRepr(t.expected))));
        li.appendChild(exp);
        preview.appendChild(li);
      });
      if (hidden) {
        preview.appendChild(el("li", "muted small hidden-note",
          "+ " + hidden + " hidden test" + (hidden === 1 ? "" : "s") + " (edge cases, scale) run when you Submit. Think about what they check."));
      }
    }

    // Multi-part: show the parts unlocked so far (plus discussion once everything passes)
    function renderParts() {
      if (!nParts) return;
      var level = unlocked();
      document.querySelectorAll(".part").forEach(function (section) {
        var n = +section.dataset.part;
        // OA-style problems show every part's statement up front; editorials and discussion still unlock.
        var statement = allParts && n <= nParts && !!section.closest("#tab-desc");
        section.hidden = n > level && !statement;
        var status = section.querySelector(".part-status");
        if (status) {
          var split = store("split:" + problem.id + ":" + n);
          status.textContent = n < level ? "✓" + (split ? " " + PracticeTimer.format(+split) : "")
            : allParts && n === level ? "· tests running now" : "";
        }
      });
      var done = level > nParts;
      var locked = document.getElementById("part-locked");
      locked.hidden = done;
      if (allParts) locked.textContent = "All parts are shown up front, as in the OA. Each part's tests run once every earlier test passes.";
      document.getElementById("part-progress").textContent = done
        ? "All " + nParts + " parts complete"
        : "Part " + level + " of " + nParts + (level > 1 ? " · earlier parts' tests keep running" : "");
    }
    renderTestList();
    renderParts();
    setupTabs();

    // Doc mode dry run: before Submit, predict by hand what your code returns for one example.
    // Submit then compares the prediction with what the code really returned.
    var dryRun = null;
    function dryRunTest() {
      var pool = problem.tests.filter(function (t) {
        return t.example && !(t.input && t.input.generated) && (!nParts || t.part === currentPart());
      });
      // The shortest example traces best (examples with a brute-force helper are long).
      pool.sort(function (a, b) { return inputText(a.input).length - inputText(b.input).length; });
      return pool[0] || null;
    }
    function normalizeRepr(text) {
      return String(text).replace(/\s+/g, "").replace(/'/g, '"').replace(/\(/g, "[").replace(/\)/g, "]").replace(/,\]/g, "]");
    }
    function renderDryRun() {
      if (!docMode) return;
      var t = dryRunTest();
      var box = document.getElementById("dry-run");
      if (!box) {
        box = el("div", "dry-run");
        box.id = "dry-run";
        var res = document.getElementById("results");
        res.parentNode.insertBefore(box, res);
      }
      box.innerHTML = "";
      if (!t) { box.hidden = true; return; }
      box.hidden = false;
      var slot = "dryrun:" + problem.id + ":" + (nParts ? currentPart() : 0);
      box.appendChild(el("div", "dry-run-head", "Dry run before you Submit"));
      box.appendChild(el("p", "muted small", "Trace your own code line by line on this example (not the answer you expect: what your code does) and write what it " +
        (isScript ? "leaves in result" : "returns") + ". Submit checks your trace."));
      box.appendChild(codePre("test-code", inputText(t.input)));
      var input = document.createElement("input");
      input.type = "text";
      input.className = "dry-run-input";
      input.placeholder = "Your prediction, as a Python value";
      input.spellcheck = false;
      input.value = store(slot) || "";
      input.addEventListener("input", function () { store(slot, input.value || null); });
      box.appendChild(input);
      var kinds = problem.structures ? [].concat(problem.structures.args || [], problem.structures.result || []) : [];
      var classes = [];
      if (kinds.some(function (k) { return k === "list" || k === "cycle"; })) classes.push("ListNode");
      if (kinds.some(function (k) { return /tree|node/.test(k); })) classes.push("TreeNode");
      if (classes.length) {
        box.appendChild(el("p", "muted small", "In Google's doc nothing is predefined: be ready to write the " +
          classes.join(" and ") + " class yourself (fields and constructor) at the top."));
      }
      dryRun = { test: t, input: input };
    }
    renderDryRun();
    function reportDryRun(report) {
      if (!dryRun) return null;
      var key = JSON.stringify(dryRun.test.input);
      var c = report.cases.filter(function (x) { return JSON.stringify(x.input) === key; })[0];
      if (!c) return null;
      var guess = dryRun.input.value.trim();
      var actual = c.error ? null : pyRepr(c.actual);
      var box = el("div", "dry-run-result");
      if (!guess) {
        box.className += " miss";
        box.textContent = "No dry-run prediction written. In the real round, trace one example by hand before you say you're done.";
      } else if (actual !== null && normalizeRepr(guess) === normalizeRepr(actual)) {
        box.className += " hit";
        box.textContent = "Dry run ✓ You predicted " + guess + " and your code returned exactly that.";
      } else {
        box.className += " miss";
        box.textContent = "Dry run ✗ You predicted " + guess + ", but your code " +
          (c.error ? "raised an error" : "returned " + shortRepr(c.actual)) +
          ". Your mental model of the code and the code disagree: re-trace it line by line and find the first line where they part.";
      }
      return box;
    }

    var editor = createEditor(document.getElementById("code"), run);
    editor.set(store(key) || problem.starter);
    if (docMode && editor.cm) {
      ["lineNumbers", "matchBrackets", "autoCloseBrackets", "styleActiveLine"].forEach(function (o) { editor.cm.setOption(o, false); });
      editor.cm.setOption("mode", "text/plain");
    }
    importEditor = editor;
    if (window.PracticeComplete) PracticeComplete.bindControls(function () { return editor.cm; });
    attachKeybar(document.querySelector('.keybar[data-for="code"]'), editor);
    // Custom tests: your own asserts and calls, run with every Run and Submit while the panel is open.
    var testsKey = key + ":tests";
    var testsStarter = "# Your own test cases. They run against your code on every Run and Submit.\n" + starterTests();
    // A first example as code: an assert, plus a bare call that shows its result.
    function starterTests() {
      var t = problem.tests.filter(function (x) { return Array.isArray(x.input) && x.expected !== undefined && x.expected !== null; })[0];
      var generic = "# assert ... == ...   checks a case;  a bare expression shows its value\n";
      if (isScript || !t) return generic;
      if (problem.mode === "class") {
        var ops = t.input[0], args = t.input[1], lines = ["obj = " + ops[0] + "(" + args[0].map(pyRepr).join(", ") + ")"];
        for (var i = 1; i < ops.length && i < 8; i++) {
          var call = "obj." + ops[i] + "(" + args[i].map(pyRepr).join(", ") + ")";
          lines.push(t.expected[i] === null || t.expected[i] === undefined ? call : "assert " + call + " == " + pyRepr(t.expected[i]));
        }
        return lines.join("\n") + "\n";
      }
      var s = problem.structures || {}, kinds = s.args || [];
      // Node arguments are values looked up in the first tree argument, so that tree gets a name.
      var hasNodes = kinds.indexOf("node") >= 0, setup = "";
      var argText = t.input.map(function (a, i) {
        if (kinds[i] === "list") return "build_list(" + pyRepr(a) + ")";
        if (kinds[i] === "cycle") return "build_list(" + pyRepr(a[0]) + ", pos=" + a[1] + ")";
        if (kinds[i] === "tree" && hasNodes && !setup) { setup = "root = build_tree(" + pyRepr(a) + ")\n"; return "root"; }
        if (kinds[i] === "tree") return "build_tree(" + pyRepr(a) + ")";
        if (kinds[i] === "node") return "find_node(root, " + pyRepr(a) + ")";
        return pyRepr(a);
      }).join(", ");
      var call = entry + "(" + argText + ")";
      if (s.result === "list") call = "to_list(" + call + ")";
      if (s.result === "tree") call = "to_tree(" + call + ")";
      if (s.result === "node") call = call + ".val";
      return setup + "assert " + call + " == " + pyRepr(t.expected) + "\n" + call + "   # a bare call shows what it returns\n";
    }
    var testsPanel = document.getElementById("user-tests-panel");
    var testsToggle = document.getElementById("user-tests-toggle");
    var userTests = createEditor(document.getElementById("user-tests"), run);
    userTests.set(store(testsKey) || testsStarter);
    userTests.onChange(function () { store(testsKey, userTests.get()); });
    function testsOpen() { return !testsPanel.hidden && (interview || testsPanel.classList.contains("open")); }
    function setTestsOpen(open) {
      testsPanel.classList.toggle("open", open);
      testsToggle.setAttribute("aria-expanded", String(open));
      try { localStorage.setItem("user-tests-open", open ? "1" : "0"); } catch (err) { /* no storage */ }
      if (open) setTimeout(function () { userTests.refresh(); }, 0);
    }
    testsToggle.addEventListener("click", function () { if (!interview) setTestsOpen(!testsPanel.classList.contains("open")); });
    setTestsOpen(store("user-tests-open") === "1");
    function userTestCode() {
      var code = userTests.get();
      return testsOpen() && /^\s*[^#\s]/m.test(code) ? code : null;
    }
    refreshOnReveal([editor, userTests]);

    // ---- Test case board: a pill per case, the inputs by parameter name, Output next to Expected.
    // "+" copies the selected case into an editable custom case that runs with every Run and Submit.
    var casesKey = key + ":cases";
    var params = paramNames();
    // "+" covers custom cases on every problem, so the code panel stays out of the way behind a link
    // in the test case panel. Interview mode keeps it. A panel that already holds tests stays shown.
    var codeTestsKey = key + ":code-tests";
    function codeTestsOptional() { return !interview; }
    function panelHasTests() { var t = store(testsKey) || ""; return t !== testsStarter && /^\s*[^#\s]/m.test(t); }
    function showCodeTests(show) {
      testsPanel.hidden = !show;
      if (codeTestsOptional()) store(codeTestsKey, show ? "1" : null);
      if (show) setTestsOpen(true);
    }
    testsPanel.hidden = codeTestsOptional() && store(codeTestsKey) !== "1" && !panelHasTests();
    var board = { selected: 0, report: null, custom: loadCustom() };

    // Parameter names from the starter's `def entry(...)`: the labels above each input.
    function paramNames() {
      if (isScript || isClass) return null;
      var m = new RegExp("def\\s+" + entry + "\\s*\\(").exec(problem.starter);
      if (!m) return null;
      var src = problem.starter, depth = 0, cur = "", out = [];
      for (var i = m.index + m[0].length; i < src.length; i++) {
        var ch = src[i];
        if ("([{".indexOf(ch) >= 0) depth++;
        else if (")]}".indexOf(ch) >= 0) { if (depth === 0) break; depth--; }
        if (ch === "," && depth === 0) { out.push(cur); cur = ""; continue; }
        cur += ch;
      }
      out.push(cur);
      var names = out.map(function (p) { return p.split(/[:=]/)[0].replace(/^\s*\*+/, "").trim(); })
        .filter(function (n) { return n && n !== "self" && n !== "/"; });
      if (problem.needs_base_url && names[0] === "base_url") names.shift();
      return names;
    }
    function loadCustom() {
      try {
        return JSON.parse(store(casesKey) || "[]").filter(function (c) {
          return c && (params ? Array.isArray(c.values) : typeof c.code === "string");
        });
      }
      catch (err) { return []; }
    }
    function saveCustom() {
      store(casesKey, board.custom.length ? JSON.stringify(board.custom.map(function (c) {
        return isCodeCase(c) ? { code: c.code } : { values: c.values, expected: c.expected || "" };
      })) : null);
    }
    function isCodeCase(c) { return typeof c.code === "string"; }
    // A class or script case as editable code: the selected case's calls, then its check.
    function caseAsCode(t) {
      if (!t || !t.input || t.input.generated) {  // generated inputs are too big to edit: use the first literal one
        t = problem.tests.filter(function (x) { return x.input && !x.input.generated && (!nParts || x.part <= currentPart()); })[0];
      }
      if (!t) return "";
      if (isClass) {
        var ops = t.input[0], args = t.input[1], lines = ["obj = " + ops[0] + "(" + args[0].map(pyRepr).join(", ") + ")"];
        for (var i = 1; i < ops.length; i++) {
          var call = "obj." + ops[i] + "(" + args[i].map(pyRepr).join(", ") + ")";
          var want = t.expected ? t.expected[i] : null;
          lines.push(want === null || want === undefined ? call : "assert " + call + " == " + pyRepr(want));
        }
        return lines.join("\n");
      }
      var code = String(t.input[0]).replace(/\s+$/, "");
      var want = t.expected === null || t.expected === undefined ? null : pyRepr(t.expected);
      return code + "\n" + (want !== null && want.length <= 300 ? "assert result == " + want : "result   # a bare expression shows its value");
    }
    // Grids read better one row per line, as in the problem statements.
    function prettyRepr(v, whole) {
      var flat = pyRepr(v);
      if (Array.isArray(v) && v.length > 1 && flat.length > 36 && v.every(function (r) {
        return Array.isArray(r) && r.every(function (x) { return x === null || typeof x !== "object"; });
      })) {
        flat = "[" + v.map(pyRepr).join(",\n ") + "]";
      }
      return whole || flat.length <= 2400 ? flat : flat.slice(0, 2400) + " … (" + (flat.length - 2400) + " more characters)";
    }
    function splitInput(input) {
      return !isScript && !isClass && Array.isArray(input) && params && params.length === input.length;
    }
    function visibleTests() {
      return problem.tests.map(function (t, i) { return { test: t, index: i }; }).filter(function (x) {
        return !(nParts && x.test.part > currentPart()) && !(interview && !x.test.example);
      });
    }
    function builtinCases() {
      if (board.report) return board.report.cases.map(function (c, i) { return { test: c, index: i, result: c, orig: board.ranIndices[i] }; });
      return visibleTests().map(function (x) { return { test: x.test, index: x.index, result: null, orig: x.index }; });
    }
    // One line of test code per custom case: `assert CALL == EXPECTED`, or a bare CALL to see its result.
    function customCall(c) {
      var s = problem.structures || {}, kinds = s.args || [];
      var hasNodes = kinds.indexOf("node") >= 0, named = false;
      var args = c.values.map(function (raw, i) {
        var v = String(raw).replace(/\s*\n\s*/g, " ").trim() || "None";
        if (kinds[i] === "list") return "build_list(" + v + ")";
        if (kinds[i] === "cycle") return "build_list(*" + v + ")";
        if (kinds[i] === "tree" && hasNodes && !named) { named = true; return "(root := build_tree(" + v + "))"; }
        if (kinds[i] === "tree") return "build_tree(" + v + ")";
        if (kinds[i] === "node") return "find_node(root, " + v + ")";
        return v;
      });
      if (problem.needs_base_url) args.unshift("base_url");
      var call = entry + "(" + args.join(", ") + ")";
      if (s.result === "list") call = "to_list(" + call + ")";
      if (s.result === "tree") call = "to_tree(" + call + ")";
      if (s.result === "node") call = "(" + call + ").val";
      var expected = String(c.expected || "").replace(/\s*\n\s*/g, " ").trim();
      return { call: call, expected: expected };
    }
    function customLine(c) {
      if (isCodeCase(c)) return c.code.replace(/\s+$/, "") || "pass";
      var x = customCall(c);
      return x.expected ? "assert " + x.call + " == " + x.expected : x.call;
    }
    function addCustomCase() {
      var builtin = builtinCases(), values;
      if (!params) {  // classes and scripts: the case as a few lines of code
        var from = board.selected >= builtin.length ? board.custom[board.selected - builtin.length] : null;
        var picked = builtin[board.selected];
        var code = from ? from.code : caseAsCode(picked && (problem.tests[picked.orig] || picked.test));
        board.custom.push({ code: code });
        saveCustom();
        board.selected = builtin.length + board.custom.length - 1;
        renderBoard();
        var area = document.querySelector("#case-board textarea.io-val");
        if (area) { area.focus(); area.setSelectionRange(0, 0); area.scrollLeft = 0; area.scrollTop = 0; }
        return;
      }
      if (board.selected >= builtin.length) {  // copying a custom case
        var other = board.custom[board.selected - builtin.length];
        values = other ? other.values.slice() : [];
      } else {
        var sel = builtin[board.selected];
        var source = sel && splitInput(sel.test.input) ? sel.test.input : null;
        if (!source) {  // a generated input is too big to edit: start from the first literal example
          var lit = problem.tests.filter(function (t) { return splitInput(t.input); })[0];
          source = lit ? lit.input : params.map(function () { return null; });
        }
        values = source.map(function (v) { return prettyRepr(v, true); });
      }
      board.custom.push({ values: values, expected: "" });
      saveCustom();
      board.selected = builtin.length + board.custom.length - 1;
      renderBoard();
    }

    function statusOf(result) { return !result ? "idle" : result.passed ? "pass" : "fail"; }

    function valueBox(label, text, cls) {
      var box = el("div", "io " + (cls || ""));
      box.appendChild(el("div", "io-label", label));
      box.appendChild(el("pre", "io-val", text));
      return box;
    }
    function inputBoxes(container, input) {
      if (input && input.generated) { container.appendChild(valueBox("generated input", input.generated.trim())); return; }
      if (isScript) { container.appendChild(valueBox("test", input[0])); return; }
      if (isClass) { container.appendChild(valueBox("calls", pyRepr(input[0]) + "\n" + pyRepr(input[1]))); return; }
      if (!splitInput(input)) { container.appendChild(valueBox("call", inputText(input))); return; }
      input.forEach(function (v, i) { container.appendChild(valueBox(params[i] + " =", prettyRepr(v))); });
    }
    function autoGrow(area) {
      area.style.height = "auto";
      area.style.height = Math.min(area.scrollHeight + 2, 220) + "px";
    }
    function editBox(label, value, placeholder, onInput) {
      var box = el("label", "io edit");
      box.appendChild(el("span", "io-label", label));
      var area = document.createElement("textarea");
      area.className = "io-val";
      area.spellcheck = false;
      area.rows = 1;
      area.value = value;
      area.placeholder = placeholder || "";
      area.addEventListener("input", function () { onInput(area.value); autoGrow(area); });
      area.addEventListener("keydown", function (e) {
        if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); run(false); }
      });
      box.appendChild(area);
      return box;
    }

    function renderBoard() {
      var old = document.getElementById("case-board");
      var builtin = builtinCases();
      var custom = board.custom.map(function (c, i) { return { custom: c, index: i, result: c.result || null }; });
      var all = builtin.concat(custom);
      if (board.selected >= all.length) board.selected = Math.max(0, all.length - 1);

      var card = el("div", "case-board");
      card.id = "case-board";
      var head = el("div", "case-head");
      head.appendChild(el("span", "case-heading", "Test cases"));
      var ran = all.filter(function (c) {
        if (!c.result || !c.custom) return !!c.result;
        if (isCodeCase(c.custom)) return !c.result.passed || c.result.cases.some(function (x) { return x.kind === "assert"; });
        return !!c.custom.expected;
      });
      if (ran.length) {
        head.appendChild(el("span", "case-count", ran.filter(function (c) { return c.result.passed; }).length + " / " + ran.length + " passed"));
      } else if (!board.report) {
        head.appendChild(el("span", "case-count muted", "not run yet"));
      }
      card.appendChild(head);

      var tabs = el("div", "case-tabs" + (all.length > 10 ? " compact" : ""));
      tabs.setAttribute("role", "tablist");
      all.forEach(function (c, i) {
        var st = c.custom && c.result && c.result.passed && (isCodeCase(c.custom)
          ? !c.result.cases.some(function (x) { return x.kind === "assert"; }) : !c.custom.expected) ? "shown" : statusOf(c.result);
        var b = el("button", "case-tab " + st + (c.custom ? " custom" : "") + (i === board.selected ? " active" : ""));
        b.type = "button";
        b.setAttribute("role", "tab");
        b.setAttribute("aria-selected", String(i === board.selected));
        b.appendChild(el("span", "dot"));
        var name = c.custom ? "Custom " + (c.index + 1) : "Case " + (c.index + 1);
        // Many cases: number-only pills so they fit in two rows (custom ones keep a "C" prefix).
        b.appendChild(document.createTextNode(all.length > 10 ? (c.custom ? "C" : "") + (c.index + 1) : name));
        b.setAttribute("aria-label", name);
        b.title = c.custom ? name + " (yours)" : caseTitle(c.test, c.index);
        b.addEventListener("click", function () { board.selected = i; renderBoard(); });
        tabs.appendChild(b);
      });
      var add = el("button", "case-add", "+");
      add.type = "button";
      add.title = params ? "Add a test case (copies the selected case's inputs)" : "Add a test case (copies the selected case as code you can edit)";
      add.setAttribute("aria-label", "Add a test case");
      add.addEventListener("click", addCustomCase);
      tabs.appendChild(add);
      card.appendChild(tabs);

      var sel = all[board.selected];
      var body = el("div", "case-body");
      if (!sel) {
        body.appendChild(el("p", "muted small", "No test cases to show yet."));
      } else if (sel.custom) {
        renderCustomBody(body, sel);
      } else {
        var t = sel.test, r = sel.result;
        var meta = ["Case " + (sel.index + 1)];
        if (nParts) meta.push("Part " + t.part);
        if (t.label) meta.push(t.label);
        if (t.time_limit_ms) meta.push("⏱ " + t.time_limit_ms + " ms limit");
        if (r && r.ms !== undefined) meta.push(r.ms + " ms");
        if (meta.length) {
          var metaRow = el("div", "case-meta", meta.join(" · "));
          if (!docMode) metaRow.appendChild(debugCaseButton(sel));
          body.appendChild(metaRow);
        }
        inputBoxes(body, t.input);
        var pair = el("div", "io-pair");
        if (!r) pair.appendChild(valueBox("Output", "—", "idle"));
        else if (r.error) pair.appendChild(valueBox("Output", r.error, "error"));
        else pair.appendChild(valueBox("Output", prettyRepr(r.actual), r.passed ? "pass" : "fail"));
        var expected = t.expected_label || (t.expected === null && t.input && t.input.generated
          ? "computed with the generated input" : prettyRepr(t.expected));
        pair.appendChild(valueBox("Expected", expected));
        body.appendChild(pair);
        if (r && r.error) importHelp(body, r.error);
        if (r && r.stdout) body.appendChild(valueBox("stdout", r.stdout));
      }
      card.appendChild(body);
      if (codeTestsOptional()) {
        var foot = el("div", "case-foot");
        var link = el("button", "link-btn", testsPanel.hidden ? "Write tests as code instead" : "Hide the code tests");
        link.type = "button";
        link.title = "Asserts, loops and setup in a small editor under your code";
        link.addEventListener("click", function () {
          showCodeTests(testsPanel.hidden);
          renderBoard();
          if (!testsPanel.hidden && userTests.cm) userTests.cm.focus();
        });
        foot.appendChild(link);
        card.appendChild(foot);
      }

      if (old) old.parentNode.replaceChild(card, old);
      else {
        var anchor = results.querySelector(".ut-block, .hints, .complexity, pre.error");
        results.insertBefore(card, anchor && anchor.parentNode === results ? anchor : null);
      }
      Array.prototype.forEach.call(card.querySelectorAll("textarea.io-val"), autoGrow);  // needs the card in the page
      var active = tabs.querySelector(".case-tab.active");
      if (active && active.scrollIntoView && tabs.scrollWidth > tabs.clientWidth) active.scrollIntoView({ block: "nearest", inline: "nearest" });
    }

    function renderCustomBody(body, sel) {
      var c = sel.custom, r = sel.result;
      var bar = el("div", "case-meta");
      bar.appendChild(document.createTextNode("Custom " + (sel.index + 1) + " · yours: runs with every Run and Submit · Ctrl/⌘+Enter runs"));
      var remove = el("button", "ghost small-btn case-remove", "Remove");
      remove.type = "button";
      remove.addEventListener("click", function () {
        board.custom.splice(sel.index, 1);
        saveCustom();
        board.selected = Math.max(0, board.selected - 1);
        renderBoard();
      });
      bar.appendChild(remove);
      if (!docMode && !isCodeCase(c)) bar.appendChild(debugCaseButton(sel));
      body.appendChild(bar);
      if (isCodeCase(c)) return renderCodeCaseBody(body, c, r);
      params.forEach(function (name, i) {
        body.appendChild(editBox(name + " =", c.values[i] === undefined ? "" : c.values[i], "a Python value", function (v) {
          c.values[i] = v; c.result = null; saveCustom();
        }));
      });
      var pair = el("div", "io-pair");
      if (!r) pair.appendChild(valueBox("Output", "Run to see what your code returns", "idle"));
      else if (r.error) pair.appendChild(valueBox("Output", r.error, "error"));
      else pair.appendChild(valueBox("Output", r.got, !c.expected ? "" : r.passed ? "pass" : "fail"));
      pair.appendChild(editBox("Expected", c.expected || "", "optional: leave empty to just see the output", function (v) {
        c.expected = v; c.result = null; saveCustom();
      }));
      body.appendChild(pair);
    }
    // A code case: the code, then one line per assert or bare expression it ran.
    function renderCodeCaseBody(body, c, r) {
      var box = editBox("code", c.code, "obj = ...\nassert ... == ...   checks a case;  a bare expression shows its value", function (v) {
        c.code = v; c.result = null; saveCustom();
      });
      box.classList.add("code-case");
      box.querySelector("textarea").addEventListener("keydown", function (e) {  // Tab indents, as in the editor
        if (e.key !== "Tab" || e.shiftKey || e.ctrlKey || e.metaKey || e.altKey) return;
        e.preventDefault();
        var a = e.target, at = a.selectionStart;
        a.value = a.value.slice(0, at) + "    " + a.value.slice(a.selectionEnd);
        a.selectionStart = a.selectionEnd = at + 4;
        a.dispatchEvent(new Event("input"));
      });
      body.appendChild(box);
      var out = el("div", "io");
      out.appendChild(el("div", "io-label", "Output"));
      var list = el("div", "io-val code-case-out" + (!r ? " idle" : ""));
      if (!r) list.textContent = "Run to see each assert and expression";
      else if (r.error && !(r.cases || []).length) list.appendChild(el("pre", "error-text", r.error));
      else if (!(r.cases || []).length) list.textContent = "Ran: no asserts or bare expressions to report.";
      // Calls like obj.push(1) return None: listing them would bury the values that matter.
      var shown = (r && r.cases || []).filter(function (x) { return !(x.kind === "expr" && x.passed && x.got === "None"); });
      if (r && !shown.length && (r.cases || []).length) list.textContent = "Ran: no asserts, and every bare expression returned None.";
      shown.forEach(function (x) {
        var row = el("div", "ut-case " + (x.kind === "expr" && x.passed ? "expr" : x.passed ? "pass" : "fail"));
        row.appendChild(el("span", "mark", x.kind === "expr" && x.passed ? "›" : x.passed ? "✓" : "✗"));
        row.appendChild(el("span", "src", x.source));
        if (x.kind === "expr" && x.passed) { row.appendChild(el("span", "muted", "→")); row.appendChild(el("span", "val", x.got)); }
        list.appendChild(row);
        if (!x.passed) {
          var detail = el("div", "ut-detail");
          if (x.error) detail.appendChild(block("error", x.error, "error"));
          else if (x.got !== undefined) { detail.appendChild(block("got", x.got)); detail.appendChild(block("expected", x.expected)); }
          else if (x.message) detail.appendChild(block("message", x.message));
          list.appendChild(detail);
        }
      });
      if (r && r.error && (r.cases || []).length && /took longer/.test(r.error)) list.appendChild(block("error", r.error, "error"));
      out.appendChild(list);
      body.appendChild(out);
    }

    // Split the user-tests report: the first lines are the custom cases, the rest is the free-form panel.
    // `spans[i]` is [first, last] line of custom case i (a code case can span several lines).
    function caseSpans(lines) {
      var at = 1;
      return lines.map(function (text) { var n = text.split("\n").length, span = [at, at + n - 1]; at += n; return span; });
    }
    function caseAtLine(spans, line) {
      for (var i = 0; i < spans.length; i++) if (line >= spans[i][0] && line <= spans[i][1]) return i;
      return -1;
    }
    function applyCustomResults(ut, spans) {
      board.custom.forEach(function (c) { c.result = null; });
      var nLines = spans.length ? spans[spans.length - 1][1] : 0;
      if (!ut || !nLines) return ut;
      var cases = ut.cases || [];
      board.custom.forEach(function (c) { if (isCodeCase(c)) c.result = { cases: [], passed: true }; });
      cases.forEach(function (c) {
        var i = caseAtLine(spans, c.line), cc = board.custom[i];
        if (!cc) return;
        if (!isCodeCase(cc)) { cc.result = c; return; }
        var local = Object.assign({}, c, { line: c.line - spans[i][0] + 1 });
        cc.result.cases.push(local);
        if (!c.passed) cc.result.passed = false;
      });
      var m = !cases.length && ut.error && /line (\d+)/.exec(ut.error);
      var badCase = m ? caseAtLine(spans, +m[1]) : -1;
      if (m) {  // a syntax error stops every test from running
        board.custom.forEach(function (c, i) {
          var msg = i === badCase ? ut.error.replace(/line (\d+)/, function (_, n) { return "line " + (n - spans[i][0] + 1); })
            : "Not run: fix the syntax error in " + (badCase >= 0 ? "Custom " + (badCase + 1) : "Custom tests") + " first.";
          c.result = { passed: false, error: msg, cases: [] };
        });
      } else if (ut.error && /took longer/.test(ut.error)) {
        board.custom.forEach(function (c) { if (isCodeCase(c)) { c.result.error = ut.error; c.result.passed = false; } });
      }
      var rest = cases.filter(function (c) { return c.line > nLines; }).map(function (c) {
        return Object.assign({}, c, { line: c.line - nLines });
      });
      var error = ut.error;
      if (m && badCase >= 0) error = "Not run: fix the syntax error in Custom " + (badCase + 1) + " first.";
      else if (m) error = ut.error.replace(/line (\d+)/, function (_, n) { return "line " + (n - nLines); });
      else if (error && /^line \d+:/.test(error)) {
        var failed = rest.filter(function (c) { return !c.passed; })[0];
        error = failed ? "line " + failed.line + ": " + (failed.error || failed.source + " failed").trim().split("\n").pop() : null;
      }
      return { cases: rest, error: error, stdout: ut.stdout, asserts: ut.asserts };
    }
    function firstFailing() {
      var all = builtinCases().concat(board.custom.map(function (c) { return { result: c.result || null, custom: c }; }));
      for (var i = 0; i < all.length; i++) {
        var r = all[i].result;
        if (r && !r.passed && !(all[i].custom && !isCodeCase(all[i].custom) && !all[i].custom.expected && !r.error)) return i;
      }
      return -1;
    }
    function resetBoard(message) {
      board.report = null;
      board.custom.forEach(function (c) { c.result = null; });
      results.innerHTML = "";
      if (message) results.appendChild(el("p", "muted", message));
      renderBoard();
    }
    resetBoard();

    // Timer: starts on the first edit, stops when every test (of the last part) passes.
    var bestKey = "best:" + problem.id;
    var bestEl = document.getElementById("timer-best");
    var timer = PracticeTimer.create({
      key: "timer:" + problem.id,
      clock: document.getElementById("timer-clock"),
      toggle: document.getElementById("timer-toggle"),
      reset: document.getElementById("timer-reset"),
      targetSeconds: problem.target_minutes * 60
    });
    function showBest() {
      var best = store(bestKey);
      bestEl.textContent = best ? "· best " + PracticeTimer.format(+best) : "";
    }
    showBest();
    editor.onChange(function () {
      store(key, editor.get());
      timer.start();
    });

    function round() { return PracticeProgress.read(roundKey, null) || { submits: 0, failed: 0 }; }

    function resetParts() {
      for (var n = 1; n <= nParts + 1; n++) store("split:" + problem.id + ":" + n, null);
      store(unlockKey, null);
      renderParts();
      renderTestList();
    }

    confirmClick(document.getElementById("btn-reset"), "Reset code? Click again", function () {
      editor.set(problem.starter);
      store(key, null);
      store(peekKey, null);
      store(roundKey, null);
      timer.reset();
      resetParts();
      resetBoard("Reset to the starter code.");
    });
    // Multi-part problems with per-part solutions: "Show solution" opens the walkthrough instead.
    var walkTab = document.querySelector('.tab[data-tab="solution"]');
    if (problem.has_steps && walkTab) {
      document.getElementById("btn-solution").addEventListener("click", function () {
        walkTab.click();
        startWalk();
      });
    }
    function lineDiff(a, b) {
      // Longest common subsequence over lines; returns [{op: " " | "+" | "-", text}] in order.
      var n = a.length, m = b.length, i, j, dp = [];
      for (i = 0; i <= n; i++) { dp.push(new Uint16Array(m + 1)); }
      for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--)
        dp[i][j] = a[i].trimEnd() === b[j].trimEnd() ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
      var out = []; i = 0; j = 0;
      while (i < n && j < m) {
        if (a[i].trimEnd() === b[j].trimEnd()) { out.push({ op: " ", text: b[j] }); i++; j++; }
        else if (dp[i + 1][j] >= dp[i][j + 1]) { out.push({ op: "-", text: a[i] }); i++; }
        else { out.push({ op: "+", text: b[j] }); j++; }
      }
      while (i < n) out.push({ op: "-", text: a[i++] });
      while (j < m) out.push({ op: "+", text: b[j++] });
      return out;
    }
    function codeLine(text) {
      var span = document.createElement("span");
      span.className = "walk-src";
      if (window.hljs && text.trim()) span.innerHTML = window.hljs.highlight(text, { language: "python", ignoreIllegals: true }).value;
      else span.textContent = text || " ";
      return span;
    }
    function lineRow(r) {
      var line = document.createElement("div");
      line.className = "walk-line" + (r.op === "+" ? " add" : r.op === "-" ? " del" : "");
      var no = document.createElement("span"); no.className = "walk-no"; no.textContent = r.no || "";
      var mark = document.createElement("span"); mark.className = "walk-mark";
      mark.textContent = r.op === "+" ? "+" : r.op === "-" ? "\u2212" : "";
      line.appendChild(no); line.appendChild(mark); line.appendChild(codeLine(r.text));
      return line;
    }
    function renderLines(box, rows, collapse) {
      // rows: [{op, text, no}]. With `collapse`, long unchanged runs fold into a clickable row.
      box.textContent = "";
      var CONTEXT = 3, k = 0;
      while (k < rows.length) {
        if (!collapse || rows[k].op !== " ") { box.appendChild(lineRow(rows[k])); k++; continue; }
        var end = k;
        while (end < rows.length && rows[end].op === " ") end++;
        var head = k === 0 ? 0 : CONTEXT, tail = end === rows.length ? 0 : CONTEXT;
        if (end - k <= head + tail + 2) { for (; k < end; k++) box.appendChild(lineRow(rows[k])); continue; }
        for (var h = 0; h < head; h++) box.appendChild(lineRow(rows[k + h]));
        var hidden = rows.slice(k + head, end - tail);
        var fold = document.createElement("button");
        fold.type = "button"; fold.className = "walk-fold";
        fold.textContent = "\u22ef " + hidden.length + " unchanged line" + (hidden.length === 1 ? "" : "s");
        fold.addEventListener("click", (function (fold, hidden) {
          return function () {
            var frag = document.createDocumentFragment();
            hidden.forEach(function (r) { frag.appendChild(lineRow(r)); });
            fold.replaceWith(frag);
          };
        })(fold, hidden));
        box.appendChild(fold);
        for (var t = end - tail; t < end; t++) box.appendChild(lineRow(rows[t]));
        k = end;
      }
    }
    var walkData = null, walkKey = "walk:" + problem.id;
    function revealed() { return Math.max(1, Math.min(+(store(walkKey) || 1), problem.parts.length)); }
    function renderWalk() {
      var box = document.getElementById("walk"), steps = walkData.steps, shown = revealed();
      box.textContent = "";
      steps.slice(0, shown).forEach(function (step, idx) {
        var prev = idx ? steps[idx - 1].code.split("\n") : null, cur = step.code.split("\n");
        var sec = document.createElement("section");
        sec.className = "walk-step";
        var head = document.createElement("div"); head.className = "walk-head";
        var h = document.createElement("h3");
        h.innerHTML = '<span class="walk-num"></span><span class="walk-title"></span>';
        h.querySelector(".walk-num").textContent = "Part " + (idx + 1);
        h.querySelector(".walk-title").textContent = problem.parts[idx].title;
        head.appendChild(h);
        var rows, added = 0, removed = 0;
        if (prev) {
          var no = 0;
          rows = lineDiff(prev, cur).map(function (r) {
            if (r.op !== "-") no++;
            if (r.op === "+") added++; else if (r.op === "-") removed++;
            return { op: r.op, text: r.text, no: r.op === "-" ? "" : no };
          });
          var stat = document.createElement("span"); stat.className = "walk-stat";
          stat.innerHTML = '<b class="add"></b> <b class="del"></b>';
          stat.querySelector(".add").textContent = "+" + added;
          stat.querySelector(".del").textContent = "\u2212" + removed;
          head.appendChild(stat);
        }
        var full = cur.map(function (t, n) { return { op: " ", text: t, no: n + 1 }; });
        var seg = document.createElement("div"); seg.className = "walk-seg";
        var code = document.createElement("div"); code.className = "walk-code";
        function view(which) {
          seg.querySelectorAll("button").forEach(function (b) { b.classList.toggle("active", b.dataset.view === which); });
          if (which === "diff") renderLines(code, rows, true); else renderLines(code, full, false);
        }
        if (prev) {
          [["diff", "Changes"], ["full", "Full code"]].forEach(function (v) {
            var b = document.createElement("button"); b.type = "button"; b.dataset.view = v[0]; b.textContent = v[1];
            b.addEventListener("click", function () { view(v[0]); });
            seg.appendChild(b);
          });
          head.appendChild(seg);
        }
        var loadBtn = document.createElement("button");
        loadBtn.type = "button"; loadBtn.className = "ghost small-btn walk-load";
        loadBtn.textContent = "Load into editor";
        confirmClick(loadBtn, "Replace your code? Click again", function () {
          store(peekKey, "1");
          editor.set(step.code);
          if (nParts && unlocked() < idx + 1) { store(unlockKey, String(idx + 1)); renderParts(); renderTestList(); }
        });
        head.appendChild(loadBtn);
        sec.appendChild(head);
        var note = document.createElement("div"); note.className = "walk-note prose";
        note.textContent = step.note;
        sec.appendChild(note);
        sec.appendChild(code);
        box.appendChild(sec);
        view(prev ? "diff" : "full");
      });
      if (shown < steps.length) {
        var more = document.createElement("button");
        more.type = "button"; more.className = "primary walk-more";
        more.textContent = "Reveal part " + (shown + 1) + ": " + problem.parts[shown].title + " \u2192";
        more.addEventListener("click", function () {
          store(walkKey, String(shown + 1));
          renderWalk();
          var last = box.querySelectorAll(".walk-step")[shown];
          if (last) last.scrollIntoView({ block: "start", behavior: "smooth" });
        });
        box.appendChild(more);
      } else {
        var done = document.createElement("p"); done.className = "muted small walk-done";
        done.textContent = "That's the final solution. Reset the code and rebuild it from part 1 without looking.";
        box.appendChild(done);
      }
    }
    function startWalk() {
      if (!problem.has_steps) return;
      getSolution(problem.id).then(function (data) {
        if (!data.steps) return;
        walkData = data;
        store(peekKey, "1");
        if (!store(walkKey)) store(walkKey, "1");
        document.getElementById("walk-gate").hidden = true;
        document.getElementById("walk").hidden = false;
        renderWalk();
      });
    }
    var walkStart = document.getElementById("walk-start");
    if (walkStart) {
      walkStart.addEventListener("click", startWalk);
      if (store(walkKey)) startWalk();   // already revealed on an earlier visit
    }

    if (!problem.has_steps) confirmClick(document.getElementById("btn-solution"), "Replace your code? Click again", function () {
      getSolution(problem.id).then(function (data) {
        store(peekKey, "1");
        editor.set(data.solution);
        if (nParts) {
          store(unlockKey, String(nParts));
          renderParts();
          renderTestList();
        }
      });
    });

    function showTab(name) {
      var tab = document.querySelector('.tab[data-tab="' + name + '"]');
      if (tab) tab.click();
    }

    function finishProblem(summary, report) {
      store("solved:" + problem.id, "1");
      timer.stop();
      var secs = Math.round(timer.elapsed());
      var peeked = store(peekKey) === "1";
      var target = problem.target_minutes * 60;
      if (!peeked && secs > 0) {
        var best = store(bestKey);
        if (!best || secs < +best) store(bestKey, String(secs));
        showBest();
      }
      PracticeProgress.log({ kind: "solve", id: problem.id, secs: secs, target: target, peeked: peeked,
                             interview: interview, hints: (report.hints || []).length });
      summary.textContent += peeked ? " (solution shown — time not recorded)"
        : " in " + PracticeTimer.format(secs) + (secs <= target ? " — under target" : " — over target, redo it later");
      if (interview) showScorecard(secs, target, report);
    }

    function showScorecard(secs, target, report) {
      var r = round();
      var card = el("div", "scorecard");
      card.appendChild(el("h3", "", "Round complete"));
      var dl = el("dl");
      function row(k, v) { dl.appendChild(el("dt", "", k)); dl.appendChild(el("dd", "", v)); }
      row("Time", PracticeTimer.format(secs) + " / target " + PracticeTimer.format(target) + (secs <= target ? " ✓" : " (over)"));
      if (nParts) {
        var splits = [];
        for (var n = 1; n <= nParts; n++) {
          var s = +store("split:" + problem.id + ":" + n) || 0;
          splits.push("P" + n + " " + PracticeTimer.format(s));
        }
        row("Cumulative time per part", splits.join(" · "));
      }
      row("Submissions", r.submits + (r.failed ? " (" + r.failed + " failed)" : " (none failed)"));
      var asserts = report.user_tests ? report.user_tests.asserts : 0;
      row("Your own asserts", asserts ? String(asserts) : "none: interviewers notice when you don't test");
      row("Pythonic review notes", String((report.hints || []).length));
      if (report.complexity && !report.complexity.error) {
        row("Estimated complexity", "time " + report.complexity.time + " · space " + report.complexity.space +
            " (did you say the same before coding?)");
      }
      card.appendChild(dl);
      var fs = el("fieldset");
      fs.appendChild(el("legend", "", "Be honest: did you…"));
      SELF_CHECKS.forEach(function (text) {
        var label = el("label");
        var box = el("input");
        box.type = "checkbox";
        label.appendChild(box);
        label.appendChild(document.createTextNode(" " + text));
        fs.appendChild(label);
      });
      card.appendChild(fs);
      var save = el("button", "primary", "Save round");
      save.type = "button";
      save.addEventListener("click", function () {
        var checks = fs.querySelectorAll("input:checked").length;
        PracticeProgress.log({ kind: "round", id: problem.id, secs: secs, target: target, submits: r.submits,
                               failed: r.failed, asserts: asserts, hints: (report.hints || []).length,
                               checks: checks, of: SELF_CHECKS.length, peeked: store(peekKey) === "1" });
        store(roundKey, null);
        save.disabled = true;
        save.textContent = "Saved to your progress";
      });
      card.appendChild(save);
      results.insertBefore(card, results.firstChild.nextSibling);
    }

    function renderUserTests(ut) {
      var count = document.getElementById("user-tests-count");
      if (!ut) { count.textContent = ""; return; }
      var cases = ut.cases || [];
      var checks = cases.filter(function (c) { return c.kind !== "expr"; });
      var passed = checks.filter(function (c) { return c.passed; }).length;
      var ok = !ut.error && passed === checks.length;
      count.textContent = checks.length ? passed + " / " + checks.length + " pass" : cases.length ? "ran" : "";
      var d = el("details", "case ut-block " + (ok ? "pass" : "fail"));
      d.open = true;
      d.appendChild(el("summary", "", (ok ? "✓ " : "✗ ") + "Custom tests" +
        (checks.length ? " · " + passed + " of " + checks.length + " pass" : "")));
      if (!cases.length && ut.error) d.appendChild(block("error", ut.error, "error"));
      cases.forEach(function (c) {
        var row = el("div", "ut-case " + (c.kind === "expr" && c.passed ? "expr" : c.passed ? "pass" : "fail"));
        row.appendChild(el("span", "mark", c.kind === "expr" && c.passed ? "›" : c.passed ? "✓" : "✗"));
        row.appendChild(el("span", "src", c.source));
        if (c.kind === "expr" && c.passed) { row.appendChild(el("span", "muted", "→")); row.appendChild(el("span", "val", c.got)); }
        d.appendChild(row);
        if (!c.passed) {
          var detail = el("div", "ut-detail");
          if (c.error) detail.appendChild(block("error", c.error, "error"));
          else if (c.got !== undefined) { detail.appendChild(block("got", c.got)); detail.appendChild(block("expected", c.expected)); }
          else if (c.message) detail.appendChild(block("message", c.message));
          d.appendChild(detail);
        }
      });
      if (ut.error && cases.length && /took longer/.test(ut.error)) d.appendChild(block("error", ut.error, "error"));
      if (ut.stdout) d.appendChild(block("stdout", ut.stdout));
      results.appendChild(d);
    }

    function setBusy(busy) {
      runBtn.disabled = busy;
      if (submitBtn) submitBtn.disabled = busy;
      runBtn.textContent = busy ? "Running…" : runLabel;
    }

    function run(submit) {
      submit = submit === true;
      if (docMode && !submit) {
        results.innerHTML = "<p class='muted'>Doc mode: nothing runs until you Submit. Trace a small example by hand first, like in Google's shared doc.</p>";
        renderBoard();
        return;
      }
      setBusy(true);
      results.innerHTML = "<p class='muted'>Running…</p>";
      dock.summary("Running…");
      renderBoard();
      var part = currentPart();
      var customLines = board.custom.map(customLine);
      var panelCode = userTestCode();
      var testCode = customLines.concat(panelCode ? [panelCode] : []).join("\n") || null;
      post("/api/run", {
        id: problem.id, code: editor.get(), upto: part,
        examples_only: interview && !submit,
        user_tests: testCode
      }).then(function (report) {
        if (!report.ok) {
          board.report = null;
          PracticeProgress.log({ kind: "run", id: problem.id, passed: 0, total: 0, part: part, interview: interview, submit: submit, error: true });
          mobileResults(0, 0);
          dock.summary("Error: open the panel for details", "fail");
          return renderError(results, report);
        }
        results.innerHTML = "";
        var allPassed = report.passed === report.total;
        mobileResults(report.passed, report.total);
        PracticeProgress.log({ kind: "run", id: problem.id, passed: report.passed, total: report.total, part: part,
                               interview: interview, submit: submit });
        if (interview && submit) {
          var r = round();
          r.submits += 1;
          if (!allPassed) r.failed += 1;
          PracticeProgress.write(roundKey, r);
        }
        var label = nParts ? "Part " + part + " — " : "";
        var what = interview && !submit ? "examples " : "";
        var summary = el("div", "summary " + (allPassed ? "pass" : "fail"),
          label + what + (allPassed ? "all passed " : "passed ") + report.passed + " / " + report.total);
        results.appendChild(summary);
        if (interview && !submit && allPassed) summary.textContent += ". Submit to run the hidden tests.";

        var counts = !interview || submit;
        if (counts && allPassed && nParts && unlocked() <= nParts) {
          store("split:" + problem.id + ":" + part, String(Math.round(timer.elapsed())));
          store(unlockKey, String(part + 1));
          if (part < nParts) {
            summary.textContent += allParts ? " — Part " + (part + 1) + "'s tests now run too."
              : " — Part " + (part + 1) + " unlocked. Read it in the Description tab.";
          } else {
            finishProblem(summary, report);
            summary.textContent += ". Discussion follow-ups unlocked.";
          }
          renderParts();
          renderTestList();
          showTab("desc");
          var next = document.querySelector('.part[data-part="' + (part + 1) + '"]');
          if (next && part < nParts) next.scrollIntoView({ behavior: "smooth", block: "start" });
        } else if (counts && allPassed) {
          finishProblem(summary, report);
        }
        if (docMode && submit) {
          var dry = reportDryRun(report);
          if (dry) results.appendChild(dry);
          renderDryRun();  // the next part may have its own example
        }
        if (report.stdout) results.appendChild(block("stdout (module level)", report.stdout));
        dock.summary(summary.textContent, allPassed ? "pass" : "fail");
        board.report = report;
        board.ranIndices = problem.tests.map(function (t, i) { return i; }).filter(function (i) {
          var t = problem.tests[i];
          return (!nParts || t.part <= part) && (!(interview && !submit) || t.example);
        });
        var panelReport = applyCustomResults(report.user_tests, caseSpans(customLines));
        var failing = firstFailing();
        if (failing >= 0) board.selected = failing;
        renderBoard();
        renderUserTests(panelCode ? panelReport : null);
        renderHints(results, report.hints);
        // Interview mode: state the complexity yourself first; the estimate appears after a submit.
        // The editorial's target is a hint, so it only shows once every test passes (never in interview mode).
        if (!interview || submit) {
          renderComplexity(results, report.complexity, !interview && allPassed ? problem.target_complexity : null);
        }
        if (report.stderr) results.appendChild(block("stderr", report.stderr, "error"));
      }).catch(function (err) {
        results.innerHTML = "";
        results.appendChild(el("pre", "error", String(err)));
      }).finally(function () {
        setBusy(false);
      });
    }
    runBtn.addEventListener("click", function () { run(false); });
    if (submitBtn) submitBtn.addEventListener("click", function () { run(true); });

    // ---- Step debugger: breakpoints in the gutter, then step through one case.
    // The test panel under the editor: hide it (Ctrl/⌘+J) for more room to code, or drag its bar.
    var dock = (function () {
      var box = document.getElementById("results-dock"), bar = document.getElementById("dock-bar");
      var toggle = document.getElementById("dock-toggle"), summaryEl = document.getElementById("dock-summary");
      if (!box || !bar) return { expand: function () {}, summary: function () {} };
      function setCollapsed(c) {
        box.classList.toggle("collapsed", c);
        toggle.setAttribute("aria-expanded", String(!c));
        store("dock-collapsed", c ? "1" : null);
        refreshAll();
      }
      function refreshAll() { setTimeout(function () { editor.refresh(); if (!testsPanel.hidden) userTests.refresh(); }, 0); }
      function setHeight(h) {
        var pane = box.parentNode.getBoundingClientRect().height;
        h = Math.max(90, Math.min(h, pane - 160));
        box.style.height = h + "px";
        box.classList.add("sized");
        return h;
      }
      var saved = +store("dock-height");
      if (saved) setHeight(saved);
      if (store("dock-collapsed") === "1") setCollapsed(true);
      toggle.addEventListener("click", function () { setCollapsed(!box.classList.contains("collapsed")); });
      document.addEventListener("keydown", function (e) {
        if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && (e.key === "j" || e.key === "J")) {
          e.preventDefault();
          setCollapsed(!box.classList.contains("collapsed"));
        }
      }, true);
      bar.addEventListener("mousedown", function (e) {
        if (e.button !== 0 || box.classList.contains("collapsed") || e.target.closest("button")) return;
        e.preventDefault();
        var startY = e.clientY, startH = box.getBoundingClientRect().height, h = startH;
        document.body.classList.add("dock-dragging");
        function move(ev) { h = setHeight(startH + (startY - ev.clientY)); editor.refresh(); }
        function up() {
          document.removeEventListener("mousemove", move);
          document.removeEventListener("mouseup", up);
          document.body.classList.remove("dock-dragging");
          store("dock-height", String(Math.round(h)));
          refreshAll();
        }
        document.addEventListener("mousemove", move);
        document.addEventListener("mouseup", up);
      });
      bar.addEventListener("dblclick", function (e) {  // double-click the bar: back to the automatic height
        if (e.target.closest("button")) return;
        box.style.height = ""; box.classList.remove("sized"); store("dock-height", null); refreshAll();
      });
      return {
        expand: function () { if (box.classList.contains("collapsed")) setCollapsed(false); },
        summary: function (text, state) { summaryEl.textContent = text || ""; summaryEl.className = "dock-summary" + (state ? " " + state : ""); }
      };
    })();

    var debugTarget = null;   // {index} for a built-in case, {custom: case} for one of yours
    var debugHost = el("div", "debug-host");
    results.parentNode.insertBefore(debugHost, results);
    var dbg = window.PracticeDebugger && PracticeDebugger.create({
      host: debugHost,
      storeKey: "dbg:" + problem.id,
      currentFile: function () { return "solution.py"; },
      editorFor: function () { return editor.cm || null; },
      docFor: function () { return editor.cm ? editor.cm.getDoc() : null; },
      onClose: function () { document.body.classList.remove("debugging"); },
      title: function () {
        if (!debugTarget) return "Debugger";
        if (debugTarget.custom) return "Debugging Custom " + (board.custom.indexOf(debugTarget.custom) + 1);
        var t = problem.tests[debugTarget.index];
        return "Debugging " + caseTitle(t, debugTarget.index);
      },
      verdict: function (r) {
        if (r.custom && r.passed === null) return r.error ? "✗ raised an error" : "ran";
        return r.passed ? "✓ passes" : r.error ? "✗ raises an error" : "✗ wrong answer";
      },
      note: "Time limits and memory checks don't apply here: recording slows your code down and uses memory.",
      result: function (r) {
        var box = el("div", "dbg-result");
        if (r.error) box.appendChild(block("error", r.error, "error"));
        else box.appendChild(block("returned", prettyRepr(r.actual)));
        if (r.custom ? r.expected !== null : true) {
          box.appendChild(block("expected", r.expected_label || (r.expected === null && !r.custom ? "computed with the generated input" : prettyRepr(r.expected))));
        }
        return box;
      },
      record: function (o) {
        var body = { id: problem.id, code: editor.get(), breakpoints: o.breakpoints["solution.py"] || {}, watches: o.watches };
        if (debugTarget.custom) {
          var x = customCall(debugTarget.custom);
          body.custom = { call: x.call, expected: x.expected };
          body.index = 0;
        } else {
          body.index = debugTarget.index;
        }
        return post("/api/debug", body);
      }
    });
    if (dbg && editor.cm && !docMode) dbg.attach(editor.cm);
    function debugCase(sel) {
      if (!dbg) return;
      if (sel && sel.custom) debugTarget = { custom: sel.custom };
      else if (sel) debugTarget = { index: sel.orig };
      else return;
      if (window.PracticeMobile && PracticeMobile.isSmall()) PracticeMobile.show("results");
      dock.expand();
      document.body.classList.add("debugging");
      dbg.start();
    }
    function debugCaseButton(sel) {
      var b = el("button", "ghost small-btn case-debug", "Debug");
      b.type = "button";
      b.title = "Step through your code on this case (breakpoints: click a line number)";
      b.addEventListener("click", function () { debugCase(sel); });
      return b;
    }
    var debugBtn = document.getElementById("btn-debug");
    if (debugBtn) {
      debugBtn.hidden = docMode || !dbg;
      debugBtn.addEventListener("click", function () {
        var all = builtinCases().concat(board.custom.map(function (c) { return { custom: c }; }));
        var pick = all[board.selected];
        debugCase(pick && pick.custom && isCodeCase(pick.custom) ? all[0] : pick || all[0]);
      });
    }
    // Download for your IDE: this problem as a pytest folder, with the code in the editor.
    var downloadBtn = document.getElementById("btn-download");
    if (downloadBtn) {
      downloadBtn.hidden = docMode || !window.PracticeKits;
      downloadBtn.addEventListener("click", function () {
        PracticeKits.download(downloadBtn, document.getElementById("download-status"), function () {
          return PracticeKits.exportProblem(problem.id, editor.get());
        });
      });
    }
  }

  function initPlayground(baseUrl) {
    var starter = [
      "import requests",
      "",
      "BASE_URL = " + JSON.stringify(baseUrl),
      "",
      "nums = [5, 3, 8, 1]",
      "print(sorted(nums), sum(nums), max(nums))",
      "",
      "resp = requests.get(f\"{BASE_URL}/users\", params={\"team\": \"platform\"}, timeout=5)",
      "print(resp.status_code)",
      "for user in resp.json():",
      "    print(user[\"name\"], user[\"email\"])",
      ""
    ].join("\n");
    var key = "code:playground";
    var results = document.getElementById("results");
    var runBtn = document.getElementById("btn-run");
    var editor = createEditor(document.getElementById("code"), run);
    editor.set(store(key) || starter);
    editor.onChange(function () { store(key, editor.get()); });
    importEditor = editor;
    if (window.PracticeComplete) PracticeComplete.bindControls(function () { return editor.cm; });
    attachKeybar(document.querySelector('.keybar[data-for="code"]'), editor);
    refreshOnReveal([editor]);
    confirmClick(document.getElementById("btn-reset"), "Reset? Click again", function () {
      editor.set(starter);
      store(key, null);
      results.innerHTML = "<p class='muted'>Output appears here.</p>";
    });

    function run() {
      runBtn.disabled = true;
      results.innerHTML = "<p class='muted'>Running…</p>";
      post("/api/run", { id: "playground", code: editor.get() }).then(function (report) {
        mobileResults();
        if (!report.ok) return renderError(results, report);
        results.innerHTML = "";
        results.appendChild(block("output", report.stdout || "(no output — use print())"));
        if (report.stderr) results.appendChild(block("stderr", report.stderr, "error"));
      }).catch(function (err) {
        results.innerHTML = "";
        results.appendChild(el("pre", "error", String(err)));
      }).finally(function () { runBtn.disabled = false; });
    }
    runBtn.addEventListener("click", run);
  }

  return {
    initProblemPage: initProblemPage, initPlayground: initPlayground,
    // shared with the drills page
    createEditor: createEditor, attachKeybar: attachKeybar, post: post, getSolution: getSolution,
    importHelp: function (container, text, ed) { importEditor = ed || importEditor; importHelp(container, text); }, el: el, block: block, store: store, shortRepr: shortRepr,
    pyRepr: pyRepr, renderError: renderError, renderHints: renderHints, confirmClick: confirmClick
  };
})();
