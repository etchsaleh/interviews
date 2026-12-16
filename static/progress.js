/* Progress kept in this browser: an activity log and spaced-repetition state.
   Shared by the problem pages, drills, quiz and the progress dashboard. */
var PracticeProgress = (function () {
  "use strict";

  var LOG_KEY = "log:v1";
  var LOG_CAP = 5000;
  // Leitner boxes: a correct, on-time answer moves an item up a box; days until it's due again.
  var INTERVALS = [0, 1, 2, 4, 8, 16, 32];
  var MASTERED_BOX = 4;

  function read(key, fallback) {
    try {
      var raw = localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (e) { return fallback; }
  }
  function write(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* storage full or blocked */ }
  }

  function today() {  // local calendar day number
    var d = new Date();
    return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000);
  }
  function dayOf(ms) {
    var d = new Date(ms);
    return Math.floor((ms - d.getTimezoneOffset() * 60000) / 86400000);
  }

  // ------------------------------------------------------------------ log
  function log(entry) {
    var all = read(LOG_KEY, []);
    entry.t = Date.now();
    all.push(entry);
    if (all.length > LOG_CAP) all = all.slice(all.length - LOG_CAP);
    write(LOG_KEY, all);
  }
  function entries(kind) {
    var all = read(LOG_KEY, []);
    return kind ? all.filter(function (e) { return e.kind === kind; }) : all;
  }

  // ------------------------------------------------------------------ SRS
  function srsKey(ns, id) { return "srs:" + ns + ":" + id; }
  function card(ns, id) { return read(srsKey(ns, id), null); }

  /* ok: answered correctly; fast: within the target time without help. */
  function grade(ns, id, ok, fast) {
    var c = card(ns, id) || { box: 0, seen: 0, right: 0 };
    c.seen += 1;
    if (ok) c.right += 1;
    if (ok && fast) c.box = Math.min(c.box + 1, INTERVALS.length - 1);
    else if (ok) c.box = Math.max(c.box, 1);  // right but slow: see it again soon
    else c.box = 0;
    c.due = today() + INTERVALS[c.box];
    c.last = Date.now();
    write(srsKey(ns, id), c);
    return c;
  }

  /* Today's queue: due reviews first (lowest box first), then new items round-robin across
     groups so a session mixes topics. */
  function queue(ns, items, groupOf, size, maxNew) {
    var now = today(), due = [], fresh = {}, order = [];
    items.forEach(function (it) {
      var c = card(ns, it.id);
      if (c) {
        if (c.due <= now) due.push({ it: it, c: c });
      } else {
        var g = groupOf(it);
        if (!fresh[g]) { fresh[g] = []; order.push(g); }
        fresh[g].push(it);
      }
    });
    due.sort(function (a, b) { return a.c.box - b.c.box || a.c.due - b.c.due; });
    var out = due.slice(0, size).map(function (x) { return x.it; });
    var added = 0;
    while (out.length < size && added < maxNew) {
      var any = false;
      for (var i = 0; i < order.length && out.length < size && added < maxNew; i++) {
        var next = fresh[order[i]].shift();
        if (next) { out.push(next); added++; any = true; }
      }
      if (!any) break;
    }
    return out;
  }

  function stats(ns, items) {
    var s = { total: items.length, seen: 0, mastered: 0, due: 0 }, now = today();
    items.forEach(function (it) {
      var c = card(ns, it.id);
      if (!c) return;
      s.seen++;
      if (c.box >= MASTERED_BOX) s.mastered++;
      if (c.due <= now) s.due++;
    });
    return s;
  }

  // ------------------------------------------------------- backup/restore
  var PREFIXES = ["log:", "srs:", "solved:", "best:", "peeked:", "code:", "unlocked:", "split:", "timer:",
                  "round:", "track-", "interview-mode", "difficulty-filter", "sd-", "fde-"];
  function exportAll() {
    var data = {};
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (PREFIXES.some(function (p) { return k.indexOf(p) === 0; })) data[k] = localStorage.getItem(k);
      }
    } catch (e) { /* nothing to export */ }
    return { app: "pypractice", version: 1, exported: new Date().toISOString(), data: data };
  }
  function importAll(dump) {
    if (!dump || dump.app !== "pypractice" || typeof dump.data !== "object") throw new Error("Not a pypractice backup file");
    Object.keys(dump.data).forEach(function (k) { localStorage.setItem(k, dump.data[k]); });
    return Object.keys(dump.data).length;
  }

  // Links between pages; the static build replaces these with in-page routes.
  var url = {
    problem: function (id) { return "/problem/" + id; },
    progress: function () { return "/progress"; },
    drillSection: function (section) { return "/drills?section=" + encodeURIComponent(section); },
    page: function (name) { return "/" + name; }
  };

  return {
    url: url,
    read: read, write: write, today: today, dayOf: dayOf,
    log: log, entries: entries,
    card: card, grade: grade, queue: queue, stats: stats, MASTERED_BOX: MASTERED_BOX,
    exportAll: exportAll, importAll: importAll
  };
})();
