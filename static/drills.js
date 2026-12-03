/* Drills page: a daily spaced-repetition queue of micro-exercises, plus a browse view. */
(function () {
  "use strict";
  var E = PracticeEditor, P = PracticeProgress;
  var DRILLS = JSON.parse(document.getElementById("drill-data").textContent);
  var BY_ID = {};
  DRILLS.forEach(function (d) { BY_ID[d.id] = d; });
  var NS = "drill", DAILY = 10, MAX_NEW = 8;

  var $ = function (id) { return document.getElementById(id); };
  var results = $("results"), runBtn = $("btn-run"), nextBtn = $("btn-next");
  var editor = E.createEditor($("code"), onKey);
  if (window.PracticeComplete) PracticeComplete.bindControls(function () { return editor.cm; });
  E.attachKeybar(document.querySelector('.keybar[data-for="code"]'), editor);
  var queue = [], pos = 0, current = null, startedAt = 0, ticker = null;
  var state = {};  // per current drill: {peeked, passed, graded}
  var session = { done: 0, fast: 0, slow: 0, missed: 0 };

  function fmt(s) { return PracticeTimer.format(s); }
  function elapsed() { return (Date.now() - startedAt) / 1000; }

  function renderStats() {
    var s = P.stats(NS, DRILLS);
    $("drill-stats").textContent = s.mastered + " mastered · " + s.seen + " started · " + s.total + " drills · " +
      s.due + " due for review today";
  }

  function boxDots(c) {
    var n = c ? c.box : 0, out = "";
    for (var i = 1; i <= 6; i++) out += i <= n ? "●" : "○";
    return out;
  }

  function renderBrowse() {
    var today = P.today();
    document.querySelectorAll("tr[data-drill]").forEach(function (row) {
      var c = P.card(NS, row.dataset.drill);
      row.querySelector(".box-cell").textContent = c ? boxDots(c) : "new";
      row.querySelector(".due-cell").textContent = !c ? "" : c.due <= today ? "due" : "in " + (c.due - today) + "d";
    });
  }

  function showView(name) {
    document.querySelectorAll(".segmented .chip").forEach(function (c) { c.classList.toggle("active", c.dataset.view === name); });
    $("view-today").hidden = name !== "today";
    $("view-browse").hidden = name !== "browse";
    if (name === "browse") renderBrowse();
  }

  function startQueue(items, label) {
    queue = items;
    pos = 0;
    session = { done: 0, fast: 0, slow: 0, missed: 0, label: label };
    showView("today");
    showDrill();
  }

  function showDrill() {
    clearInterval(ticker);
    if (pos >= queue.length) return finish();
    current = queue[pos];
    state = { peeked: false, passed: false, graded: false };
    $("drill-done").hidden = true;
    $("drill-card").hidden = false;
    $("drill-count").textContent = (session.label ? session.label + " · " : "") + (pos + 1) + " / " + queue.length;
    $("drill-section").textContent = current.section;
    $("drill-kind").hidden = current.kind !== "fix";
    $("drill-ref").href = "/reference#" + current.ref;
    $("drill-title").textContent = current.title;
    $("drill-prompt").innerHTML = current.prompt;
    if (window.PracticeHighlight) PracticeHighlight.within($("drill-prompt"));
    $("drill-target").textContent = fmt(current.target_s);
    $("drill-answer").hidden = true;
    results.innerHTML = "";
    runBtn.hidden = false;
    nextBtn.hidden = true;
    $("btn-answer").disabled = false;
    editor.set(current.starter);
    editor.refresh();
    startedAt = Date.now();
    var clock = $("timer-clock");
    ticker = setInterval(function () {
      clock.textContent = fmt(elapsed());
      clock.classList.toggle("over", elapsed() > current.target_s);
    }, 500);
    clock.textContent = "00:00";
    clock.classList.remove("over");
  }

  function grade(ok, fast, secs) {
    if (state.graded) return;
    state.graded = true;
    P.grade(NS, current.id, ok, fast);
    P.log({ kind: "drill", id: current.id, section: current.section, ok: ok, fast: fast, secs: Math.round(secs) });
    session.done++;
    if (!ok) session.missed++;
    else if (fast) session.fast++;
    else session.slow++;
    renderStats();
  }

  function showAnswer() {
    return E.getSolution(current.id).then(function (data) {
      if (window.PracticeHighlight) PracticeHighlight.python($("drill-solution"), data.solution);
      else $("drill-solution").textContent = data.solution;
      $("drill-answer").hidden = false;
    });
  }

  function run() {
    if (!current) return;
    var secs = elapsed();
    runBtn.disabled = true;
    results.innerHTML = "<p class='muted'>Running…</p>";
    E.post("/api/run", { id: current.id, code: editor.get() }).then(function (report) {
      if (!report.ok) return E.renderError(results, report);
      results.innerHTML = "";
      var passed = report.passed === report.total;
      var summary = E.el("div", "summary " + (passed ? "pass" : "fail"));
      results.appendChild(summary);
      if (passed && !state.passed) {
        state.passed = true;
        clearInterval(ticker);
        var fast = !state.peeked && secs <= current.target_s;
        grade(true, fast, secs);
        summary.textContent = "✓ Passed in " + fmt(secs) + (state.peeked ? " (after seeing the answer)" :
          fast ? " — on target, back in a few days" : " — over the " + fmt(current.target_s) + " target, back tomorrow");
        runBtn.hidden = true;
        nextBtn.hidden = false;
        nextBtn.focus();
        showAnswer();
      } else {
        summary.textContent = passed ? "✓ All tests pass" : "passed " + report.passed + " / " + report.total;
      }
      report.cases.forEach(function (c) {
        if (c.passed) return;
        var d = E.el("details", "case fail");
        d.open = true;
        d.appendChild(E.el("summary", "", "✗ " + (c.label || "test")));
        d.appendChild(E.block("call", current.entry + "(" + c.input.map(E.pyRepr).join(", ") + ")"));
        d.appendChild(E.block("expected", E.shortRepr(c.expected)));
        if (c.error) { d.appendChild(E.block("error", c.error, "error")); E.importHelp(d, c.error, editor); }
        else d.appendChild(E.block("returned", E.shortRepr(c.actual)));
        if (c.stdout) d.appendChild(E.block("stdout", c.stdout));
        results.appendChild(d);
      });
      E.renderHints(results, report.hints);
    }).catch(function (err) {
      results.innerHTML = "";
      results.appendChild(E.el("pre", "error", String(err)));
    }).finally(function () { runBtn.disabled = false; });
  }

  function next() { pos++; showDrill(); }

  function onKey() {
    if (state.passed) next();
    else run();
  }

  function finish() {
    clearInterval(ticker);
    current = null;
    $("drill-card").hidden = true;
    var done = $("drill-done");
    done.hidden = false;
    var s = P.stats(NS, DRILLS);
    done.innerHTML = "";
    done.appendChild(E.el("h2", "", session.done ? "Session done" : "Nothing due right now"));
    if (session.done) {
      done.appendChild(E.el("p", "", session.done + " drills: " + session.fast + " on target, " + session.slow +
        " over target, " + session.missed + " missed. The slow and missed ones come back tomorrow."));
    } else {
      done.appendChild(E.el("p", "", "You've cleared today's reviews. Come back tomorrow, or browse and practise a section."));
    }
    done.appendChild(E.el("p", "muted", s.mastered + " of " + s.total + " drills mastered."));
    var more = E.el("button", "primary", DAILY + " more");
    more.type = "button";
    more.addEventListener("click", function () {
      var extra = P.queue(NS, DRILLS, function (d) { return d.section; }, DAILY, DAILY);
      if (!extra.length) extra = shuffled(DRILLS).slice(0, DAILY);
      startQueue(extra, "Extra");
    });
    done.appendChild(more);
  }

  function shuffled(items) {
    var a = items.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), t = a[i];
      a[i] = a[j];
      a[j] = t;
    }
    return a;
  }

  // ------------------------------------------------------------------ wiring
  runBtn.addEventListener("click", run);
  nextBtn.addEventListener("click", next);
  $("btn-skip").addEventListener("click", function () {
    if (!state.passed) queue.push(queue.splice(pos, 1)[0]);
    else pos++;
    showDrill();
  });
  $("btn-answer").addEventListener("click", function () {
    if (!state.passed && !state.peeked) {
      state.peeked = true;
      grade(false, false, elapsed());
    }
    $("btn-answer").disabled = true;
    showAnswer();
  });
  document.querySelectorAll(".segmented .chip").forEach(function (chip) {
    chip.addEventListener("click", function () { showView(chip.dataset.view); });
  });
  document.querySelectorAll(".open-drill").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      startQueue([BY_ID[a.dataset.id]], "Single drill");
    });
  });
  document.querySelectorAll(".practise-section").forEach(function (b) {
    b.addEventListener("click", function () {
      var section = DRILLS.filter(function (d) { return d.section === b.dataset.section; });
      var due = P.queue(NS, section, function () { return "x"; }, section.length, section.length);
      startQueue(due.length ? due : section, b.dataset.section);
    });
  });

  renderStats();
  var section = new URLSearchParams(location.search).get("section") || window.PRACTICE_SECTION;
  if (section) {
    var btn = document.querySelector('.practise-section[data-section="' + section + '"]');
    if (btn) { btn.click(); return; }
  }
  // Fast track: a shorter daily queue limited to the highest-yield sections.
  var track = new URLSearchParams(location.search).get("track") || window.PRACTICE_TRACK;
  var fastEl = document.getElementById("fast-track-data");
  if (track === "fast" && fastEl) {
    var fast = JSON.parse(fastEl.textContent);
    var pool = DRILLS.filter(function (d) { return fast.sections.indexOf(d.section) >= 0; });
    var perDay = +P.read("track-drills", 0) || fast.per_day;  // set by the fast-track page from your time per day
    startQueue(P.queue(NS, pool, function (d) { return d.section; }, perDay, perDay), "Fast track");
    return;
  }
  startQueue(P.queue(NS, DRILLS, function (d) { return d.section; }, DAILY, MAX_NEW), "Today");
})();
