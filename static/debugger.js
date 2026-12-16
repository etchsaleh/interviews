/* Step debugger UI: breakpoints in the editor gutter, then step through a recorded run.

   The run is recorded by debugger.py (in the browser's Python worker, or on the server): every
   line, call, return and exception in your files, with variables, the call stack and output.
   This file steps through that recording, forwards and backwards. Changing breakpoints or
   watches records the run again and keeps your place.

   PracticeDebugger.create({
     host: element the panel goes in,
     storeKey: prefix for saved breakpoints and watches,
     currentFile() -> the file the editor shows,
     editorFor(file) -> CodeMirror showing that file (the kit workspace swaps documents),
     docFor(file) -> that file's CodeMirror.Doc, or null if it hasn't been opened yet,
     record({breakpoints, watches}) -> Promise<report>,   // report: see runner.debug_report
     title(), verdict(report), result(report), note, multiFile, onClose
   }) -> { start(), close(), attach(cm), fileShown(file), isOpen() }
*/
var PracticeDebugger = (function () {
  "use strict";

  var GUTTER = "dbg-gutter";

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }
  function button(label, title, onClick, cls) {
    var b = el("button", "ghost small-btn " + (cls || ""), label);
    b.type = "button";
    if (title) { b.title = title; b.setAttribute("aria-label", title); }
    b.addEventListener("click", onClick);
    return b;
  }
  function load(key, fallback) {
    try { var v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch (e) { return fallback; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* no storage: keep in memory */ }
  }

  function create(opts) {
    var editorCm = null;
    var applied = {};          // files whose saved breakpoints are on their document already
    var bpKey = opts.storeKey + ":breakpoints", watchKey = opts.storeKey + ":watches";
    var saved = load(bpKey, {}); // file -> {line: condition}, used until the file's editor is attached
    var watches = load(watchKey, []);
    var stopOnExc = load(opts.storeKey + ":stop-on-exc", false);
    // PyCharm rules (the default): only what PyCharm shows. No stepping back, no step count, no
    // pass/fail until the run ends; a session starts at the first breakpoint (or exception, if
    // ticked) and, with none, runs to the end. Off: the recording's extras.
    var strict = load("debugger:pycharm-rules", true);
    var ended = false;
    var report = null, steps = [], pos = 0, frameView = null;  // frameView: fid of a selected stack frame
    var open = false, stale = false, busy = false, rerecordTimer = null;
    var marked = null;         // {cm, line} with the current-line class

    // ------------------------------------------------------------------ breakpoints
    function marker(cond) {
      var m = el("span", "dbg-bp" + (cond ? " cond" : ""));
      m.textContent = "●";
      m.title = cond ? "Breakpoint if " + cond : "Breakpoint (click to remove)";
      m.dataset.cond = cond || "";
      return m;
    }
    // Breakpoints live on the document's lines (so they move with edits); saved ones are put on a
    // file's document the first time it's shown.
    function fileShown(file) {
      if (!file || applied[file] || !editorCm) return;
      applied[file] = true;
      var lines = saved[file] || {};
      Object.keys(lines).forEach(function (line) {
        var n = +line - 1;
        if (n >= 0 && n < editorCm.lineCount()) editorCm.setGutterMarker(n, GUTTER, marker(lines[line]));
      });
    }
    function attach(cm) {
      editorCm = cm;
      var gutters = cm.getOption("gutters") || [];
      if (gutters.indexOf(GUTTER) < 0) cm.setOption("gutters", [GUTTER].concat(gutters));
      fileShown(opts.currentFile());
      cm.on("gutterClick", function (cm, n, gutter) {
        if (gutter !== GUTTER && gutter !== "CodeMirror-linenumbers") return;
        var info = cm.lineInfo(n);
        var has = info.gutterMarkers && info.gutterMarkers[GUTTER];
        cm.setGutterMarker(n, GUTTER, has ? null : marker(""));
        breakpointsChanged();
      });
      var t = null;
      cm.on("change", function () {
        clearTimeout(t);
        t = setTimeout(function () { persistBreakpoints(); }, 400);  // markers move with the text
        if (open && report) { stale = true; renderStatus(); }
      });
    }
    function breakpointsOf(file) {
      var doc = applied[file] && opts.docFor(file);
      if (!doc) return Object.assign({}, saved[file] || {});
      var out = {};
      doc.eachLine(function (h) {
        var m = h.gutterMarkers && h.gutterMarkers[GUTTER];
        if (m) out[doc.getLineNumber(h) + 1] = m.dataset.cond || "";
      });
      return out;
    }
    function allBreakpoints() {
      var out = {};
      Object.keys(saved).concat(Object.keys(applied)).forEach(function (f) {
        var b = breakpointsOf(f);
        if (Object.keys(b).length) out[f] = b;
      });
      return out;
    }
    function persistBreakpoints() {
      saved = allBreakpoints();
      save(bpKey, saved);
    }
    function setCondition(file, line, cond) {
      var cm = opts.editorFor(file);
      if (!cm) return;
      fileShown(file);
      cm.setGutterMarker(line - 1, GUTTER, marker(cond));
      breakpointsChanged();
    }
    function removeBreakpoint(file, line) {
      var cm = opts.editorFor(file);
      if (cm) { fileShown(file); cm.setGutterMarker(line - 1, GUTTER, null); }
      else if (saved[file]) delete saved[file][line];
      breakpointsChanged();
    }
    function breakpointsChanged() {
      persistBreakpoints();
      if (open) { renderBreakpoints(); scheduleRecord(); }
    }

    // ------------------------------------------------------------------ recording
    function scheduleRecord() {
      clearTimeout(rerecordTimer);
      rerecordTimer = setTimeout(function () { record(true); }, 350);
    }
    function record(keepPlace) {
      if (busy) { scheduleRecord(); return Promise.resolve(); }
      busy = true;
      var before = keepPlace && steps[pos] ? steps[pos].n : null;
      var wasStale = stale, wasEnded = ended;
      status.textContent = "Recording the run…";
      return opts.record({ breakpoints: allBreakpoints(), watches: watches.slice() }).then(function (r) {
        report = r;
        stale = false;
        if (strict && keepPlace && r && r.ok && r.recording) {
          // PyCharm rules: an edit needs a new session; a breakpoint or watch change keeps it.
          steps = r.recording.steps;
          indexFrames();
          if (wasStale || before === null) { rerun(); return; }
          if (wasEnded) { endSession(); return; }
        }
        steps = r && r.ok && r.recording ? r.recording.steps : [];
        indexFrames();
        pos = 0;
        if (before !== null) {
          for (var i = 0; i < steps.length; i++) if (steps[i].n >= before) { pos = i; break; }
        }
        frameView = null;
        render();
      }).catch(function (err) {
        report = { ok: false, error: String(err) };
        steps = [];
        render();
      }).finally(function () { busy = false; });
    }

    // Variables arrive as changes per frame ("v" set, "u" removed); rebuild a frame's view at a step.
    var frameSteps = {};
    function indexFrames() {
      frameSteps = {};
      steps.forEach(function (s, i) { (frameSteps[s.fid] = frameSteps[s.fid] || []).push(i); });
    }
    function localsAt(fid, upto) {
      var vars = {}, last = -1;
      (frameSteps[fid] || []).some(function (i) {
        if (i > upto) return true;
        var s = steps[i];
        if (s.u) s.u.forEach(function (k) { delete vars[k]; });
        if (s.v) Object.keys(s.v).forEach(function (k) { vars[k] = s.v[k]; });
        last = i;
        return false;
      });
      return { vars: vars, last: last };
    }

    // ------------------------------------------------------------------ stepping
    function go(i) {
      pos = Math.max(0, Math.min(steps.length - 1, i));
      frameView = null;
      ended = false;
      render();
    }
    // A "return" right after an exception in the same frame is the exception leaving the function.
    function raisedBefore(i) {
      var s = steps[i], p = steps[i - 1];
      return s && p && s.e === "r" && p.e === "x" && p.fid === s.fid ? p.x : null;
    }
    // Like PyCharm's exception breakpoint: stop where an exception is raised, once (not again in
    // each caller it passes through), and never for the StopIteration that ends a generator.
    var CONTROL_FLOW = /^(StopIteration|StopAsyncIteration|GeneratorExit)\b/;
    function isStop(s, i) {
      if (s.b) return true;
      if (!stopOnExc || s.e !== "x" || CONTROL_FLOW.test(s.x || "")) return false;
      return !(i > 0 && raisedBefore(i - 1) === s.x);
    }
    // Where a fresh session pauses: the first breakpoint (or exception) hit, else nowhere.
    function firstStop() {
      if (steps.length && isStop(steps[0], 0)) return 0;
      return find(0, isStop);
    }
    function endSession() {
      pos = steps.length - 1; frameView = null; ended = true;
      render();
    }
    function find(from, test) {
      for (var j = from + 1; j < steps.length; j++) if (test(steps[j], j)) return j;
      return -1;
    }
    function finish(j) {
      if (j < 0) {
        if (strict) { endSession(); return; }
        pos = steps.length - 1; frameView = null; render(); showEnd();
      }
      else go(j);
    }
    function rerun() {
      if (!strict) { go(0); return; }
      var j = firstStop();
      if (j < 0) endSession(); else go(j);
    }
    var actions = {
      restart: function () { rerun(); },
      back: function () { if (!strict) go(pos - 1); },
      into: function () { finish(pos + 1 < steps.length ? pos + 1 : -1); },
      over: function () { var d = steps[pos].d; finish(find(pos, function (s) { return s.d <= d; })); },
      out: function () { var d = steps[pos].d; finish(find(pos, function (s) { return s.d < d; })); },
      resume: function () { finish(find(pos, isStop)); }
    };
    function act(name) {
      if (!open || busy || !steps.length) return;
      if (stale) { record(true); return; }
      if (ended && name !== "restart") return;   // the session is over: Rerun to start again
      actions[name]();
    }
    function onKey(e) {
      if (!open) return;
      var name = e.key === "F7" ? "into" : e.key === "F8" ? (e.shiftKey ? "out" : "over") : e.key === "F9" ? "resume" : null;
      if (!name) return;
      e.preventDefault();
      act(name);
    }
    document.addEventListener("keydown", onKey);

    // ------------------------------------------------------------------ panel
    var panel = el("section", "dbg-panel");
    panel.hidden = true;
    var head = el("div", "dbg-head");
    var title = el("strong", "", "Debugger");
    var verdict = el("span", "dbg-verdict");
    var helpKey = "debugger:help-seen";
    var helpBtn = button("? How to use", "Show or hide the quick guide", function () { toggleHelp(); }, "dbg-help-btn");
    var closeBtn = button("✕", "Close the debugger", close, "dbg-close");
    head.appendChild(title);
    head.appendChild(verdict);
    head.appendChild(helpBtn);
    head.appendChild(closeBtn);
    var help = buildHelp();
    help.hidden = !!load(helpKey, false);   // open the first time, then only on request
    helpBtn.setAttribute("aria-expanded", String(!help.hidden));
    function toggleHelp() {
      help.hidden = !help.hidden;
      helpBtn.setAttribute("aria-expanded", String(!help.hidden));
      save(helpKey, true);
    }
    function buildHelp() {
      var box = el("div", "dbg-help");
      function para(cls, parts) {
        var p = el(cls === "li" ? "li" : "p", cls === "li" ? "" : cls);
        parts.forEach(function (x) {
          if (typeof x === "string") p.appendChild(document.createTextNode(x));
          else p.appendChild(el(x[0], "", x[1]));
        });
        return p;
      }
      box.appendChild(el("div", "dbg-box-title", "Quick guide"));
      var ol = el("ol");
      [
        [["strong", "Pick a test case"], " (Run tests selects the first failing one), set a breakpoint by clicking a line number (●), and click ", ["strong", "Debug"], ". As in PyCharm, the run pauses at the first breakpoint hit; with none, it runs to the end."],
        [["strong", "Conditions:"], " under Breakpoints, type a condition such as ", ["code", "i == 3"], " to stop only when it's true (PyCharm: right-click the ●)."],
        [["strong", "Move:"], " ▶ Resume (F9) runs to the next breakpoint; Step over (F8) runs the line; Step into (F7) follows a call; Step out (Shift+F8) finishes the function; ⟳ Rerun (PyCharm: Ctrl+F5) starts again."],
        [["strong", "Read:"], " the highlighted line is about to run (red: it raised). Watches take any expression, like ", ["code", "len(stack)"], " or ", ["code", "a == b"], ". Click a Call stack frame to see the caller's variables."],
        [["strong", "Exceptions:"], " tick ", ["em", "Stop on exceptions"], " to pause on the line that raises, like PyCharm's exception breakpoint."],
        [["strong", "PyCharm rules"], " (on by default) shows only what PyCharm would: no stepping back, no step count, and pass/fail only when the run ends. Turn it off for the recording's extras."]
      ].forEach(function (parts) { ol.appendChild(para("li", parts)); });
      box.appendChild(ol);
      box.appendChild(para("small", [["strong", "The method: "], "predict the value before each step. The first step where Variables disagree with your prediction is where the bug is. Fix there, then run every test."]));
      var links = el("p", "small dbg-help-links");
      var tut = el("a", "", "Try the 20-minute tutorial (three planted bugs)");
      var u = window.PracticeProgress && PracticeProgress.url;
      tut.href = u ? u.problem("debugger-tutorial") : "/problem/debugger-tutorial";
      var guide = el("a", "", "Debugging Python for Java developers");
      guide.href = u && u.page ? u.page("debugging") : "/debugging";
      links.appendChild(tut);
      links.appendChild(document.createTextNode(" · "));
      links.appendChild(guide);
      box.appendChild(links);
      return box;
    }
    var bar = el("div", "dbg-bar");
    [["restart", "⏮", "Restart: back to the first step"], ["back", "◀", "Step back: the previous step (not in PyCharm)"],
     ["resume", "▶ Resume", "Resume to the next breakpoint (F9)"], ["over", "Step over", "Run this line, stay in this function (F8)"],
     ["into", "Step into", "Follow the call into the function (F7)"], ["out", "Step out", "Finish this function, back to the caller (Shift+F8)"]
    ].forEach(function (a) { bar.appendChild(button(a[1], a[2], function () { act(a[0]); }, "dbg-" + a[0])); });
    var excLabel = el("label", "toggle dbg-exc");
    var excBox = el("input");
    excBox.type = "checkbox";
    excBox.checked = !!stopOnExc;
    excBox.addEventListener("change", function () { stopOnExc = excBox.checked; save(opts.storeKey + ":stop-on-exc", stopOnExc); });
    excLabel.appendChild(excBox);
    excLabel.appendChild(document.createTextNode(" Stop on exceptions"));
    excLabel.title = "Like PyCharm's exception breakpoint: the session also stops where an exception is raised";
    bar.appendChild(excLabel);
    var strictLabel = el("label", "toggle dbg-strict");
    var strictBox = el("input");
    strictBox.type = "checkbox";
    strictBox.checked = !!strict;
    strictBox.addEventListener("change", function () {
      strict = strictBox.checked;
      save("debugger:pycharm-rules", strict);
      applyStrict();
      if (open && steps.length) rerun();
    });
    strictLabel.appendChild(strictBox);
    strictLabel.appendChild(document.createTextNode(" PyCharm rules"));
    strictLabel.title = "On: only what PyCharm shows (no stepping back, no step count, pass/fail only when the run ends; " +
      "with no breakpoint the run doesn't stop). Off: the recording's extras.";
    bar.appendChild(strictLabel);
    function applyStrict() {
      var back = bar.querySelector(".dbg-back"), restart = bar.querySelector(".dbg-restart");
      back.hidden = strict;
      restart.textContent = strict ? "⟳ Rerun" : "⏮";
      restart.title = strict ? "Rerun: start the session again, to the first breakpoint (PyCharm: Ctrl+F5)" : "Restart: back to the first step";
      restart.setAttribute("aria-label", restart.title);
    }
    applyStrict();
    var status = el("div", "dbg-status");
    var noteEl = el("p", "dbg-note muted small");
    var grid = el("div", "dbg-grid");
    var varsBox = el("div", "dbg-box dbg-vars");
    var watchBox = el("div", "dbg-box dbg-watches");
    var stackBox = el("div", "dbg-box dbg-stack");
    var bpBox = el("div", "dbg-box dbg-bps");
    var outBox = el("div", "dbg-box dbg-out");
    [varsBox, watchBox, stackBox, bpBox, outBox].forEach(function (b) { grid.appendChild(b); });
    [head, help, bar, status, noteEl, grid].forEach(function (x) { panel.appendChild(x); });
    opts.host.appendChild(panel);

    function boxTitle(box, text, extra) {
      box.innerHTML = "";
      var h = el("div", "dbg-box-title", text);
      if (extra) h.appendChild(extra);
      box.appendChild(h);
    }
    function row(name, value, cls) {
      var r = el("div", "dbg-row " + (cls || ""));
      r.appendChild(el("span", "dbg-name", name));
      r.appendChild(el("span", "dbg-val", value));
      return r;
    }

    function clearMark() {
      if (marked) {
        marked.doc.removeLineClass(marked.handle, "background", "dbg-current");
        marked.doc.removeLineClass(marked.handle, "background", "dbg-raise");
        marked = null;
      }
    }
    function markLine(file, line, cls) {
      clearMark();
      var cm = opts.editorFor(file);
      if (!cm) return;
      fileShown(file);
      var n = line - 1;
      if (n < 0 || n >= cm.lineCount()) return;
      var doc = cm.getDoc();
      marked = { doc: doc, handle: doc.addLineClass(n, "background", cls) };
      cm.scrollIntoView({ line: n, ch: 0 }, 60);
    }

    function renderStatus() {
      status.innerHTML = "";
      if (stale) {
        status.appendChild(el("span", "dbg-stale", "Your code changed since this recording. "));
        status.appendChild(button("Record again", "Run the test again with your edits", function () { record(true); }));
        return;
      }
      var s = steps[pos];
      if (!s) return;
      var unwinding = raisedBefore(pos);
      var what = s.e === "c" ? "called " + s.func : unwinding ? s.func + " exits with " + unwinding
        : s.e === "r" ? s.func + " returns " + s.r
        : s.e === "x" ? "exception in " + s.func + ": " + s.x : "line " + s.line + " in " + s.func;
      if (!strict) status.appendChild(el("span", "dbg-step", "Step " + (pos + 1) + " of " + steps.length + (report.recording.truncated ? "+" : "")));
      status.appendChild(el("span", "dbg-what " + (s.e === "x" ? "exc" : ""), (opts.multiFile ? s.file + ":" + s.line + " · " : "") + what));
    }

    function render() {
      panel.hidden = !open;
      if (!open) return;
      title.textContent = opts.title ? opts.title() : "Debugger";
      verdict.textContent = "";
      verdict.className = "dbg-verdict";
      noteEl.textContent = "";
      if (!report) { status.textContent = "Recording the run…"; return; }
      if (!report.ok) {
        clearMark();
        status.innerHTML = "";
        status.appendChild(el("pre", "error", report.error || "The run failed."));
        [varsBox, watchBox, stackBox, outBox].forEach(function (b) { b.innerHTML = ""; });
        renderBreakpoints();
        return;
      }
      var rec = report.recording;
      if (!strict || ended) {
        verdict.className = "dbg-verdict " + (report.passed ? "pass" : "fail");
        verdict.textContent = opts.verdict ? opts.verdict(report) : (report.passed ? "✓ passes" : "✗ fails");
      } else {
        verdict.textContent = "paused";
      }
      var notes = [];
      if (strict && ended) {
        clearMark();
        status.innerHTML = "";
        status.appendChild(el("span", "dbg-end", "Debug session ended: the run finished" +
          (steps.length && firstStop() < 0 ? " without stopping (no breakpoint was hit)." : ".")));
        status.appendChild(button("⟳ Rerun", "Start the session again (PyCharm: Ctrl+F5)", function () { act("restart"); }));
        noteEl.textContent = firstStop() < 0 ? "As in PyCharm: click a line number to set a breakpoint, or tick Stop on exceptions, then Rerun." : "";
        [varsBox, watchBox, stackBox].forEach(function (b) { b.innerHTML = ""; });
        renderBreakpoints();
        renderOutput();
        return;
      }
      if (!rec.started && !strict) notes.push("No breakpoint was hit (or its condition was never true), so nothing was recorded. Remove the breakpoints to record from the start.");
      if (rec.truncated && !strict) notes.push("Recorded the first " + rec.max_steps + " steps" + (Object.keys(allBreakpoints()).length ? " from the first breakpoint hit" : "") +
        "; the run then finished without recording. Put a breakpoint later on to see further.");
      Object.keys(rec.condition_errors || {}).forEach(function (k) {
        notes.push("Breakpoint condition at " + k + " failed (" + rec.condition_errors[k] + "), so it stops there every time.");
      });
      if (opts.note) notes.push(opts.note);
      noteEl.textContent = notes.join(" ");
      renderStatus();
      if (!steps.length) { clearMark(); [varsBox, watchBox, stackBox].forEach(function (b) { b.innerHTML = ""; }); renderBreakpoints(); renderOutput(); return; }
      var s = steps[pos];
      var stack = (rec.stacks[s.s] || []).slice();
      var current = { file: s.file, func: s.func, line: s.line, fid: s.fid, top: true };
      var shown = current;
      if (frameView !== null) stack.forEach(function (f) { if (f.fid === frameView) shown = f; });
      markLine(shown.file, shown.line, shown.top && s.e === "x" ? "dbg-raise" : "dbg-current");

      // Variables of the shown frame
      var loc = localsAt(shown.fid, pos);
      var names = Object.keys(loc.vars);
      boxTitle(varsBox, "Variables" + (shown.top ? "" : " · " + shown.func));
      if (!shown.top) {
        varsBox.appendChild(el("p", "muted small", loc.last < 0 ? "Not recorded: this frame started before the recording did."
          : "As of line " + shown.line + ", when it made the call below it. Objects changed since then show their old value."));
      }
      var unwinding = shown.top && raisedBefore(pos);
      if (unwinding) varsBox.appendChild(row("raising", unwinding, "exc"));
      else if (shown.top && s.e === "r") varsBox.appendChild(row("return", s.r, "ret"));
      if (shown.top && s.e === "x") varsBox.appendChild(row("raised", s.x, "exc"));
      names.forEach(function (n) {
        var changed = shown.top && s.v && Object.prototype.hasOwnProperty.call(s.v, n) && s.e !== "c";
        varsBox.appendChild(row(n, loc.vars[n], changed ? "changed" : ""));
      });
      if (!names.length && loc.last >= 0) varsBox.appendChild(el("p", "muted small", "No local variables yet."));

      renderWatches(s);

      // Call stack, innermost first
      boxTitle(stackBox, "Call stack");
      var frames = [current].concat(stack.slice().reverse());
      frames.forEach(function (f) {
        var r = el("button", "dbg-frame" + (f === shown ? " active" : ""));
        r.type = "button";
        r.textContent = f.func + "  " + (opts.multiFile ? f.file + ":" : "line ") + f.line;
        r.addEventListener("click", function () { frameView = f.top ? null : f.fid; render(); });
        stackBox.appendChild(r);
      });
      renderBreakpoints();
      renderOutput();
    }

    function renderWatches(s) {
      var input = el("input", "dbg-watch-input");
      input.placeholder = "Add a watch: any expression, e.g. len(stack)";
      input.spellcheck = false;
      input.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && input.value.trim()) {
          watches.push(input.value.trim());
          save(watchKey, watches);
          record(true);
        }
      });
      boxTitle(watchBox, "Watches");
      watches.forEach(function (w, i) {
        var value = s && s.w ? s.w[i] : "(records on the next run)";
        var r = row(w, value === undefined ? "" : value, value && value.charAt(0) === "⚠" ? "exc" : "");
        var x = button("✕", "Remove this watch", function () { watches.splice(i, 1); save(watchKey, watches); record(true); }, "dbg-x");
        r.appendChild(x);
        watchBox.appendChild(r);
      });
      watchBox.appendChild(input);
    }

    function renderBreakpoints() {
      boxTitle(bpBox, "Breakpoints");
      var all = allBreakpoints();
      var files = Object.keys(all);
      if (!files.length) {
        bpBox.appendChild(el("p", "muted small", "Click a line number to add one. With none, the run is recorded from the start."));
        return;
      }
      files.forEach(function (file) {
        Object.keys(all[file]).sort(function (a, b) { return a - b; }).forEach(function (line) {
          var r = el("div", "dbg-row dbg-bp-row");
          var jump = el("button", "link-btn", (opts.multiFile ? file + ":" : "line ") + line);
          jump.type = "button";
          jump.addEventListener("click", function () { var cm = opts.editorFor(file); if (cm) { fileShown(file); cm.scrollIntoView({ line: +line - 1, ch: 0 }, 60); } });
          r.appendChild(jump);
          var cond = el("input", "dbg-cond");
          cond.placeholder = "condition (optional), e.g. i == 3";
          cond.value = all[file][line];
          cond.spellcheck = false;
          cond.addEventListener("change", function () { setCondition(file, +line, cond.value.trim()); });
          r.appendChild(cond);
          r.appendChild(button("✕", "Remove this breakpoint", function () { removeBreakpoint(file, +line); }, "dbg-x"));
          bpBox.appendChild(r);
        });
      });
    }

    function renderOutput() {
      boxTitle(outBox, "Output");
      var s = steps[pos];
      var text = report.stdout || "";
      if (s && s.o !== undefined) text = text.slice(0, s.o);
      outBox.appendChild(el("pre", "dbg-pre", text || "(nothing printed yet)"));
      if (opts.result) {
        var res = opts.result(report);
        if (res) outBox.appendChild(res);
      }
    }

    function showEnd() {
      status.appendChild(el("span", "dbg-end", report.recording.truncated ? " · end of the recording" : " · end of the run"));
    }

    function start() {
      open = true;
      report = null;
      steps = [];
      render();
      panel.scrollIntoView({ block: "nearest" });
      ended = false;
      return record(false).then(function () {
        // Like an IDE: pause at the first breakpoint hit; under PyCharm rules, with none, run to the end.
        if (strict && steps.length) rerun();
        else render();
      });
    }
    function close() {
      open = false;
      clearMark();
      render();
      if (opts.onClose) opts.onClose();
    }

    return { start: start, close: close, attach: attach, fileShown: fileShown, isOpen: function () { return open; },
             breakpoints: allBreakpoints };
  }

  return { create: create };
})();
