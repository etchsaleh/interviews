/* Fast track: build a day-by-day plan from the days left and the minutes per day.

   1. Daily problem budget = minutes − drills − review.
   2. Take problems in priority order while their total time fits the days (a mock day is
      kept at the end when there are 5+ days).
   3. Order the chosen ones by phase (fundamentals → patterns → interview-length → real-world),
      then pack them into days without going over the daily budget.
   4. Days left over become redo-and-mock days. */
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("track-data").textContent);
  var BY_ID = {};
  D.problems.forEach(function (p) { BY_ID[p.id] = p; });
  var $ = function (id) { return document.getElementById(id); };

  function load(key, fallback) { try { return +localStorage.getItem(key) || fallback; } catch (e) { return fallback; } }
  function save(key, value) { try { localStorage.setItem(key, String(value)); } catch (e) { /* no storage */ } }
  function solved(id) { try { return localStorage.getItem("solved:" + id) === "1"; } catch (e) { return false; } }

  var days = load("track-days", 14), minutes = load("track-minutes", 75);

  function routine(mins) {
    var drills = mins <= 45 ? 5 : mins <= 75 ? 10 : 15;
    var drillMin = Math.round(drills * 1.5);
    var review = mins <= 45 ? 0 : mins <= 75 ? 20 : 25;
    return { drills: drills, drillMin: drillMin, review: review, budget: mins - drillMin - review };
  }

  function cost(p, budget) { return Math.max(15, Math.min(p.minutes, budget)); }

  function build(nDays, mins) {
    var r = routine(mins);
    var mockDay = nDays >= 5;
    var workDays = mockDay ? nDays - 1 : nDays;
    var mockId = mins >= 75 && nDays >= 10 ? D.mock : D.short_mock;
    var pool = D.priority.filter(function (id) { return !(mockDay && id === mockId); });

    // pick by priority until the time runs out, then pack; drop the lowest priority if packing overflows
    var capacity = workDays * r.budget, used = 0, chosen = [];
    pool.forEach(function (id) {
      var c = cost(BY_ID[id], r.budget);
      if (used + c <= capacity) { chosen.push(id); used += c; }
    });
    var packed;
    while (true) {
      var ordered = chosen.slice().sort(function (a, b) {
        return BY_ID[a].phase - BY_ID[b].phase || BY_ID[a].rank - BY_ID[b].rank;
      });
      packed = [];
      var day = [], load_ = 0;
      ordered.forEach(function (id) {
        var c = cost(BY_ID[id], r.budget);
        if (day.length && load_ + c > r.budget) { packed.push(day); day = []; load_ = 0; }
        day.push(id);
        load_ += c;
      });
      if (day.length) packed.push(day);
      if (packed.length <= workDays || !chosen.length) break;
      chosen.pop();  // the lowest-priority pick (chosen is in priority order)
    }
    var plan = packed.map(function (ids) { return { kind: "problems", ids: ids }; });
    while (plan.length < workDays) plan.push({ kind: "redo", ids: [] });
    if (mockDay) plan.push({ kind: "mock", ids: [mockId] });
    return { routine: r, plan: plan, count: chosen.length + (mockDay ? 1 : 0) };
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function focusOf(ids) {
    var seen = [];
    ids.forEach(function (id) { if (seen.indexOf(BY_ID[id].focus) < 0) seen.push(BY_ID[id].focus); });
    var text = seen.join(", ");
    return text.charAt(0).toUpperCase() + text.slice(1);
  }

  function render() {
    document.querySelectorAll("[data-days]").forEach(function (c) { c.classList.toggle("active", +c.dataset.days === days); });
    document.querySelectorAll("[data-minutes]").forEach(function (c) { c.classList.toggle("active", +c.dataset.minutes === minutes); });
    var built = build(days, minutes), r = built.routine;
    save("track-drills", r.drills);

    var rows = $("track-routine");
    rows.innerHTML = "";
    [["Drills", r.drillMin + " min", r.drills + " from the fast-track queue: built-ins, strings, lists, dicts, collections, sorting, heaps, fix-the-bug."],
     ["Problems, timed", r.budget + " min", "Today's card below. Say the approach and its complexity before you code."]]
      .concat(r.review ? [["Review and redo", r.review + " min", "Fix every Pythonic note, read the editorial, redo yesterday's slowest problem from a blank editor."]] : [])
      .concat([["Quiz", "5 min, anytime", "Five questions on your phone."]])
      .forEach(function (row) {
        var tr = el("tr");
        tr.appendChild(el("td")).appendChild(el("strong", "", row[0]));
        tr.appendChild(el("td", "muted small nowrap", row[1]));
        tr.appendChild(el("td", "", row[2]));
        rows.appendChild(tr);
      });

    var grid = $("track-days");
    grid.innerHTML = "";
    var done = 0, total = 0, today = null, interviewFrom = null;
    built.plan.forEach(function (d, i) {
      var card = el("div", "track-day" + (d.kind !== "problems" ? " track-" + d.kind : ""));
      var head = el("div", "track-day-head");
      head.appendChild(el("span", "track-label", "Day " + (i + 1)));
      head.appendChild(el("span", "track-focus", d.kind === "mock" ? "Mock round" : d.kind === "redo" ? "Redo and review" : focusOf(d.ids)));
      var state = el("span", "track-state muted small");
      head.appendChild(state);
      card.appendChild(head);
      var ul = el("ul"), dayDone = 0;
      d.ids.forEach(function (id) {
        var p = BY_ID[id], li = el("li");
        total++;
        if (solved(id)) { li.className = "solved"; dayDone++; done++; }
        li.appendChild(el("span", "status"));
        var a = el("a", "", p.title);
        // the in-browser build routes pages itself (PracticeProgress.url); the server uses real URLs
        a.href = window.PracticeProgress && PracticeProgress.url ? PracticeProgress.url.problem(id) : D.url.replace("__ID__", id);
        li.appendChild(a);
        li.appendChild(el("span", "badge " + p.difficulty.toLowerCase(), p.difficulty));
        ul.appendChild(li);
        if (p.phase >= 3 && interviewFrom === null && days >= 7) interviewFrom = i;
      });
      card.appendChild(ul);
      var note = "";
      if (i === 0) note = "Read §1 and the §24 gotchas first.";
      if (i === interviewFrom) note = "From today: Interview mode on (add Doc mode for Google-style loops).";
      if (d.kind === "redo") note = "Redo the top of your redo queue (Progress page) from a blank editor, then a quiz.";
      if (d.kind === "mock") note = (d.ids[0] === D.mock ? "A 90-minute multi-level round" : "A 45-minute round") +
        " in Interview mode. Do at least one mock interview with a person this week.";
      if (note) card.appendChild(el("p", "muted small track-note", note));
      var complete = d.ids.length && dayDone === d.ids.length;
      if (complete) { card.classList.add("complete"); state.textContent = "done"; }
      else if (dayDone) state.textContent = dayDone + " / " + d.ids.length;
      if (!complete && d.kind === "problems" && !today) { today = card; }
      grid.appendChild(card);
    });
    if (today) { today.classList.add("today"); today.querySelector(".track-state").textContent = "today"; }

    $("track-summary").textContent = days + " days × " + minutes + " min: " + built.count + " problems, " +
      r.drills + " drills a day · " + done + " of " + total + " done";
    var short = days <= 5;
    document.querySelectorAll("[data-essential]").forEach(function (a) { a.hidden = short && a.dataset.essential !== "1"; });
  }

  document.querySelectorAll("[data-days]").forEach(function (c) {
    c.addEventListener("click", function () { days = +c.dataset.days; save("track-days", days); render(); });
  });
  document.querySelectorAll("[data-minutes]").forEach(function (c) {
    c.addEventListener("click", function () { minutes = +c.dataset.minutes; save("track-minutes", minutes); render(); });
  });
  render();
})();
