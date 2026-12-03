/* Fast track: build a day-by-day plan from the loop type, the days left and the minutes per day.

   1. Daily problem budget = minutes − drills − review.
   2. Leave out problems solved before today (they live in the redo queue) and rounds longer
      than a whole day. Problems solved today stay on today's card.
   3. Take problems in priority order while their total time fits the days (a mock day is
      kept at the end when there are 5+ days).
   4. Order the chosen ones by phase (fundamentals → patterns → the loop's main rounds → the
      other kind), then pack them into days. A round longer than the budget gets a day of its
      own and borrows the time from drills or review.
   5. Fill each day's spare time with a short problem that wasn't chosen, or a redo.
   6. Days left over become redo-and-mock days.

   The days count down from the day you picked them, so the plan always starts today. */
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("track-data").textContent);
  var P = window.PracticeProgress;
  var $ = function (id) { return document.getElementById(id); };

  function load(key, fallback) { try { return +localStorage.getItem(key) || fallback; } catch (e) { return fallback; } }
  function loadStr(key, fallback) { try { return localStorage.getItem(key) || fallback; } catch (e) { return fallback; } }
  function save(key, value) { try { localStorage.setItem(key, String(value)); } catch (e) { /* no storage */ } }
  function solved(id) { try { return localStorage.getItem("solved:" + id) === "1"; } catch (e) { return false; } }

  var today = P ? P.today() : Math.floor(Date.now() / 86400000);
  var loop = loadStr("track-loop", "algorithm");
  if (!D.tracks[loop]) loop = "algorithm";
  var days = load("track-days", 14), minutes = load("track-minutes", 75);
  var start = load("track-start", 0);
  if (!start) { start = today; save("track-start", start); }

  // The day each problem was first solved (from the progress log); solved without a log entry = earlier.
  var firstSolve = {};
  (P && P.entries ? P.entries("solve") : []).forEach(function (e) {
    var d = P.dayOf(e.t);
    if (!(e.id in firstSolve) || d < firstSolve[e.id]) firstSolve[e.id] = d;
  });
  function solvedEarlier(id) { return solved(id) && (firstSolve[id] === undefined || firstSolve[id] < today); }
  function solvedToday(id) { return solved(id) && firstSolve[id] === today; }

  function routine(mins) {
    // a drill takes ~1.5–2 minutes with its target, the run and a glance at the answer
    var drills = mins <= 45 ? 5 : mins <= 75 ? 8 : 12;
    var drillMin = drills * 2;
    var review = mins <= 45 ? 0 : mins <= 75 ? 20 : 25;
    return { drills: drills, drillMin: drillMin, review: review, budget: mins - drillMin - review };
  }

  function build(T, nDays, mins) {
    var r = routine(mins);
    var item = function (id) { var p = D.problems[id], i = T.info[id]; return { id: id, minutes: p.minutes, phase: i.phase, rank: i.rank }; };
    var isLong = function (id) { return D.problems[id].minutes > r.budget; };
    // the time a problem takes out of the plan: a long round takes a whole day
    var slot = function (id) { return isLong(id) ? r.budget : Math.max(15, D.problems[id].minutes); };

    var mockDay = nDays >= 5;
    var workDays = mockDay ? nDays - 1 : nDays;
    var mockId = mins >= 75 && nDays >= 10 ? T.mock : T.short_mock;
    var left = { earlier: 0, tooLong: 0 };
    var pool = T.priority.filter(function (id) {
      if (mockDay && id === mockId) return false;
      if (solvedEarlier(id)) { left.earlier++; return false; }
      if (D.problems[id].minutes > mins) { left.tooLong++; return false; }
      return true;
    });

    // today's solved problems are kept (they're today's work); the rest are picked by priority
    var pinned = pool.filter(solvedToday);
    var capacity = workDays * r.budget, used = 0, chosen = pinned.slice();
    pinned.forEach(function (id) { used += slot(id); });
    pool.forEach(function (id) {
      if (pinned.indexOf(id) >= 0) return;
      if (used + slot(id) <= capacity) { chosen.push(id); used += slot(id); }
    });

    var byPhase = function (a, b) { var x = item(a), y = item(b); return x.phase - y.phase || x.rank - y.rank; };
    var packed;
    while (true) {
      var ordered = pinned.slice().sort(byPhase).concat(
        chosen.filter(function (id) { return pinned.indexOf(id) < 0; }).sort(byPhase));
      packed = [];
      var day = null;
      ordered.forEach(function (id) {
        if (isLong(id)) {
          if (day && day.ids.length) packed.push(day);
          packed.push({ kind: "problems", ids: [id], load: r.budget, long: true });
          day = null;
          return;
        }
        if (!day || (day.ids.length && day.load + slot(id) > r.budget)) {
          if (day) packed.push(day);
          day = { kind: "problems", ids: [], load: 0 };
        }
        day.ids.push(id);
        day.load += slot(id);
      });
      if (day && day.ids.length) packed.push(day);
      if (packed.length <= workDays || chosen.length <= pinned.length) break;
      chosen.pop();  // the lowest-priority pick (chosen is pinned, then priority order)
    }

    // spare time: a short problem that didn't make the cut (no later phase than the day's), else a redo
    var spare = pool.filter(function (id) { return chosen.indexOf(id) < 0 && !isLong(id); });
    var extra = 0;
    packed.forEach(function (d) {
      if (d.long) return;
      var phase = Math.max.apply(null, d.ids.map(function (id) { return item(id).phase; }));
      for (var i = 0; i < spare.length && r.budget - d.load >= 15; i++) {
        var id = spare[i];
        if (item(id).phase <= phase && d.load + slot(id) <= r.budget) {
          d.ids.push(id);
          d.load += slot(id);
          spare.splice(i--, 1);
          extra++;
        }
      }
      if (r.budget - d.load >= 15) d.redo = r.budget - d.load;
    });

    var plan = packed.slice();
    while (plan.length < workDays) plan.push({ kind: "redo", ids: [] });
    if (mockDay) plan.push({ kind: "mock", ids: [mockId] });
    return { routine: r, plan: plan, count: chosen.length + extra + (mockDay ? 1 : 0), left: left, mockId: mockId };
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function focusOf(T, ids) {
    var seen = [];
    ids.forEach(function (id) { var f = T.info[id].focus; if (seen.indexOf(f) < 0) seen.push(f); });
    var text = seen.join(", ");
    return text.charAt(0).toUpperCase() + text.slice(1);
  }

  function problemUrl(id) {
    // the in-browser build routes pages itself (PracticeProgress.url); the server uses real URLs
    return P && P.url ? P.url.problem(id) : D.url.replace("__ID__", id);
  }

  function longNote(r, id) {
    var mins = D.problems[id].minutes, over = mins - r.budget;
    if (over <= r.review) return "This round runs " + mins + " min: take it from review today.";
    if (over <= r.review + r.drillMin) return "This round runs " + mins + " min: skip the drills" + (r.review ? " and review" : "") + " today.";
    return "This round runs " + mins + " min: use the whole session.";
  }

  function render() {
    document.querySelectorAll("[data-loop]").forEach(function (c) { c.classList.toggle("active", c.dataset.loop === loop); });
    document.querySelectorAll("[data-days]").forEach(function (c) { c.classList.toggle("active", +c.dataset.days === days); });
    document.querySelectorAll("[data-minutes]").forEach(function (c) { c.classList.toggle("active", +c.dataset.minutes === minutes); });
    var T = D.tracks[loop];
    var daysLeft = Math.max(1, days - Math.max(0, today - start));
    var built = build(T, daysLeft, minutes), r = built.routine;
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
    var done = 0, total = 0, current = null, interviewFrom = null;
    built.plan.forEach(function (d, i) {
      var card = el("div", "track-day" + (d.kind !== "problems" ? " track-" + d.kind : ""));
      var head = el("div", "track-day-head");
      head.appendChild(el("span", "track-label", i === 0 ? "Today" : "Day " + (i + 1)));
      head.appendChild(el("span", "track-focus", d.kind === "mock" ? "Mock round" : d.kind === "redo" ? "Redo and review" : focusOf(T, d.ids)));
      var state = el("span", "track-state muted small");
      head.appendChild(state);
      card.appendChild(head);
      var ul = el("ul"), dayDone = 0;
      d.ids.forEach(function (id) {
        var p = D.problems[id], li = el("li");
        total++;
        if (solved(id)) { li.className = "solved"; dayDone++; done++; }
        li.appendChild(el("span", "status"));
        var a = el("a", "", p.title);
        a.href = problemUrl(id);
        li.appendChild(a);
        li.appendChild(el("span", "badge " + p.difficulty.toLowerCase(), p.difficulty));
        ul.appendChild(li);
        if (T.info[id].phase >= 3 && interviewFrom === null && daysLeft >= 7 && d.kind === "problems") interviewFrom = i;
      });
      if (d.redo) {
        var li = el("li", "track-redo-item");
        li.appendChild(el("span", "status"));
        var a = el("a", "", "Redo one from your redo queue");
        a.href = P && P.url && P.url.progress ? P.url.progress() : "/progress";
        li.appendChild(a);
        li.appendChild(el("span", "muted small nowrap", d.redo + " min"));
        ul.appendChild(li);
      }
      card.appendChild(ul);
      var notes = [];
      if (i === 0 && days - daysLeft === 0) notes.push("Read §1 and the §24 gotchas first.");
      if (i === interviewFrom) notes.push("From here: Interview mode on (add Doc mode for Google-style loops).");
      if (d.long) notes.push(longNote(r, d.ids[0]));
      if (d.kind === "redo") notes.push("Redo the top of your redo queue (Progress page) from a blank editor, then a quiz.");
      if (d.kind === "mock") notes.push((D.problems[d.ids[0]].minutes >= 90 ? "A 90-minute multi-level round" : "A " + D.problems[d.ids[0]].minutes + "-minute round") +
        " in Interview mode. Do at least one mock interview with a person this week.");
      notes.forEach(function (n) { card.appendChild(el("p", "muted small track-note", n)); });
      var complete = d.ids.length && dayDone === d.ids.length;
      if (complete) { card.classList.add("complete"); state.textContent = "done"; }
      else if (dayDone) state.textContent = dayDone + " / " + d.ids.length;
      if (!complete && d.kind === "problems" && !current) current = { card: card, first: i === 0 };
      grid.appendChild(card);
    });
    if (current) {
      current.card.classList.add("today");
      if (!current.first) current.card.querySelector(".track-state").textContent = "next";
    }

    var parts = [T.label + ", " + (daysLeft < days ? daysLeft + " of " + days + " days left" : days + " days") + " × " +
                 minutes + " min: " + built.count + " problems, " + r.drills + " drills a day · " + done + " of " + total + " done"];
    if (built.left.earlier) parts.push(built.left.earlier + " solved before today left out (they're in your redo queue)");
    if (built.left.tooLong) parts.push(built.left.tooLong + " longer than a day's session left out");
    $("track-summary").textContent = parts.join(" · ");
    var short = daysLeft <= 5;
    document.querySelectorAll("[data-essential]").forEach(function (a) { a.hidden = short && a.dataset.essential !== "1"; });
  }

  document.querySelectorAll("[data-loop]").forEach(function (c) {
    c.addEventListener("click", function () { loop = c.dataset.loop; save("track-loop", loop); render(); });
  });
  document.querySelectorAll("[data-days]").forEach(function (c) {
    // picking the days restarts the countdown from today
    c.addEventListener("click", function () { days = +c.dataset.days; start = today; save("track-days", days); save("track-start", start); render(); });
  });
  document.querySelectorAll("[data-minutes]").forEach(function (c) {
    c.addEventListener("click", function () { minutes = +c.dataset.minutes; save("track-minutes", minutes); render(); });
  });
  render();
})();
