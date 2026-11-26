/* Progress dashboard: everything is computed from this browser's log and SRS state. */
(function () {
  "use strict";
  var P = PracticeProgress;
  var D = JSON.parse(document.getElementById("dash-data").textContent);
  var BY_ID = {};
  D.problems.forEach(function (p) { BY_ID[p.id] = p; });
  var runs = P.entries("run"), solves = P.entries("solve"), rounds = P.entries("round");
  var DAY = 86400000;

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function row(tbody, cells) {
    var tr = el("tr");
    cells.forEach(function (c) {
      var td = el("td");
      if (c instanceof Node) td.appendChild(c);
      else td.textContent = c;
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
    return tr;
  }
  function link(p) {
    var a = el("a", "", p.title);
    a.href = "/problem/" + p.id;
    return a;
  }
  function pct(n, d) { return d ? Math.round(100 * n / d) + "%" : "–"; }
  function fmt(s) { return PracticeTimer.format(s); }
  function store(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }

  // ----------------------------------------------------------------- tiles
  function tiles() {
    var solved = D.problems.filter(function (p) { return store("solved:" + p.id) === "1"; }).length;
    var ds = P.stats("drill", D.drills), qs = P.stats("quiz", D.quiz);
    var days = {};
    P.entries().forEach(function (e) { days[P.dayOf(e.t)] = true; });
    var streak = 0, d = P.today();
    if (!days[d]) d--;  // today not started yet doesn't break the streak
    while (days[d]) { streak++; d--; }
    var recentQuiz = P.entries("quiz").slice(-100);
    var data = [
      [solved + " / " + D.problems.length, "problems solved"],
      [ds.mastered + " / " + ds.total, "drills mastered"],
      [ds.due + qs.due, "drills + quiz due today"],
      [pct(recentQuiz.filter(function (e) { return e.ok; }).length, recentQuiz.length), "quiz accuracy (last 100)"],
      [rounds.length, "interview rounds"],
      [streak + (streak === 1 ? " day" : " days"), "current streak"]
    ];
    var box = $("tiles");
    data.forEach(function (t) {
      var tile = el("div", "tile");
      tile.appendChild(el("div", "tile-value", String(t[0])));
      tile.appendChild(el("div", "tile-label muted small", t[1]));
      box.appendChild(tile);
    });
  }

  // --------------------------------------------------------------- heatmap
  function heatmap() {
    var counts = {}, today = P.today(), max = 0;
    P.entries().forEach(function (e) {
      if (e.kind === "run" || e.kind === "drill" || e.kind === "quiz" || e.kind === "solve") {
        var d = P.dayOf(e.t);
        counts[d] = (counts[d] || 0) + 1;
        max = Math.max(max, counts[d]);
      }
    });
    var box = $("heatmap");
    for (var d = today - 83; d <= today; d++) {
      var n = counts[d] || 0;
      var level = !n ? 0 : n < max * 0.25 ? 1 : n < max * 0.5 ? 2 : n < max * 0.75 ? 3 : 4;
      var cell = el("span", "cell l" + level);
      cell.title = new Date(d * DAY + new Date().getTimezoneOffset() * 60000).toDateString() + ": " + n + " activities";
      box.appendChild(cell);
    }
  }

  // ------------------------------------------------------------ redo queue
  function redo() {
    var last = {}, failedRuns = {};
    solves.forEach(function (s) { last[s.id] = s; });
    runs.forEach(function (r) { if (r.passed < r.total || r.error) failedRuns[r.id] = (failedRuns[r.id] || 0) + 1; });
    var items = [];
    Object.keys(last).forEach(function (id) {
      var s = last[id], p = BY_ID[id];
      if (!p) return;
      var reasons = [];
      if (s.peeked) reasons.push("used the solution");
      else if (s.secs > s.target) reasons.push("over target (" + fmt(s.secs) + " / " + fmt(s.target) + ")");
      if ((failedRuns[id] || 0) >= 5 && !s.peeked) reasons.push(failedRuns[id] + " failed runs");
      var days = Math.floor((Date.now() - s.t) / DAY);
      if (reasons.length) items.push({ p: p, reasons: reasons, days: days, ready: days >= 2 });
    });
    // Attempted but never solved
    Object.keys(failedRuns).forEach(function (id) {
      if (!last[id] && BY_ID[id]) items.push({ p: BY_ID[id], reasons: ["started, not solved yet"], days: 0, ready: true });
    });
    items.sort(function (a, b) { return (b.ready - a.ready) || (b.days - a.days); });
    var tbody = $("redo").querySelector("tbody");
    if (!items.length) {
      row(tbody, ["Nothing to redo yet. Problems you solve over target, with the solution, or after many failed runs land here."]);
      return;
    }
    items.forEach(function (it) {
      row(tbody, [link(it.p), it.reasons.join(" · "),
        it.ready ? "redo now" : "redo in " + (2 - it.days) + "d (let it fade first)"]);
    });
  }

  // ------------------------------------------------------------ categories
  function categories() {
    var tbody = $("by-category").querySelector("tbody");
    var runStats = {};
    runs.forEach(function (r) {
      var p = BY_ID[r.id];
      if (!p) return;
      var s = runStats[p.category] = runStats[p.category] || { runs: 0, failed: 0 };
      s.runs++;
      if (r.passed < r.total || r.error) s.failed++;
    });
    D.categories.forEach(function (c) {
      var ps = D.problems.filter(function (p) { return p.category === c; });
      var solved = ps.filter(function (p) { return store("solved:" + p.id) === "1"; });
      var onTarget = ps.filter(function (p) { var b = store("best:" + p.id); return b && +b <= p.target; });
      var s = runStats[c] || { runs: 0, failed: 0 };
      row(tbody, [c, solved.length + " / " + ps.length, String(onTarget.length), pct(s.failed, s.runs)]);
    });
  }

  function weakTags() {
    var t = {};
    runs.forEach(function (r) {
      var p = BY_ID[r.id];
      if (!p) return;
      p.tags.forEach(function (tag) {
        var s = t[tag] = t[tag] || { runs: 0, failed: 0, over: 0 };
        s.runs++;
        if (r.passed < r.total || r.error) s.failed++;
      });
    });
    solves.forEach(function (s) {
      var p = BY_ID[s.id];
      if (p && s.secs > s.target) p.tags.forEach(function (tag) { if (t[tag]) t[tag].over++; });
    });
    var rows = Object.keys(t).filter(function (k) { return t[k].runs >= 3; })
      .sort(function (a, b) { return t[b].failed / t[b].runs - t[a].failed / t[a].runs; }).slice(0, 10);
    var tbody = $("weak-tags").querySelector("tbody");
    if (!rows.length) row(tbody, ["Run some problems first", "", "", ""]);
    rows.forEach(function (k) { row(tbody, [k, String(t[k].runs), pct(t[k].failed, t[k].runs), String(t[k].over)]); });
  }

  // --------------------------------------------------------- drills & quiz
  function drills() {
    var tbody = $("drill-sections").querySelector("tbody");
    D.sections.forEach(function (sec) {
      var items = D.drills.filter(function (d) { return d.section === sec; });
      if (!items.length) return;
      var s = P.stats("drill", items);
      var a = el("a", "small", "practise");
      a.href = "/drills?section=" + encodeURIComponent(sec);
      var bar = el("span", "meter");
      var fill = el("span", "meter-fill");
      fill.style.width = Math.round(100 * s.mastered / s.total) + "%";
      bar.appendChild(fill);
      var cell = el("span");
      cell.appendChild(bar);
      cell.appendChild(el("span", "small", " " + s.mastered + " / " + s.total));
      row(tbody, [sec, cell, String(s.due), a]);
    });
  }

  function quiz() {
    var tbody = $("quiz-topics").querySelector("tbody");
    var log = P.entries("quiz");
    D.topics.forEach(function (topic) {
      var items = D.quiz.filter(function (q) { return q.topic === topic; });
      var s = P.stats("quiz", items);
      var answers = log.filter(function (e) { return e.topic === topic; });
      row(tbody, [topic, s.seen + " / " + s.total, pct(answers.filter(function (e) { return e.ok; }).length, answers.length)]);
    });
  }

  function roundsTable() {
    var tbody = $("rounds").querySelector("tbody");
    if (!rounds.length) {
      row(tbody, ["Turn on Interview mode on a problem and finish it to save a scorecard.", "", "", "", "", "", ""]);
      return;
    }
    rounds.slice().reverse().forEach(function (r) {
      var p = BY_ID[r.id] || { id: r.id, title: r.id };
      row(tbody, [new Date(r.t).toLocaleDateString(), link(p),
        fmt(r.secs) + " / " + fmt(r.target) + (r.secs <= r.target ? " ✓" : ""),
        r.submits + (r.failed ? " (" + r.failed + " failed)" : ""), String(r.asserts), String(r.hints),
        r.checks + " / " + r.of]);
    });
  }

  // ---------------------------------------------------------------- backup
  $("btn-export").addEventListener("click", function () {
    var blob = new Blob([JSON.stringify(P.exportAll(), null, 1)], { type: "application/json" });
    var a = el("a");
    a.href = URL.createObjectURL(blob);
    a.download = "pypractice-progress-" + new Date().toISOString().slice(0, 10) + ".json";
    document.body.appendChild(a);
    a.click();
    a.remove();
  });
  $("import-file").addEventListener("change", function (e) {
    var file = e.target.files[0];
    if (!file) return;
    file.text().then(function (text) {
      var n = P.importAll(JSON.parse(text));
      $("backup-status").textContent = "Imported " + n + " entries. Reloading…";
      setTimeout(function () { location.reload(); }, 800);
    }).catch(function (err) { $("backup-status").textContent = "Import failed: " + err.message; });
  });

  tiles();
  heatmap();
  redo();
  categories();
  weakTags();
  drills();
  quiz();
  roundsTable();
})();
