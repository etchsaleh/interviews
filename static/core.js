/* 80/20 pattern map: mastery from solved problems, "next up", and the spot-the-pattern drill. */
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("core-data").textContent);
  function get(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function set(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* no storage */ } }
  function solved(id) { return get("solved:" + id) === "1"; }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function problemHref(id) {
    var a = document.querySelector('.core-problem[data-id="' + id + '"] a');
    return a ? a.getAttribute("href") : "#";
  }

  // ---- mastery per pattern
  function status(p) {
    var anchor = solved(p.anchor), transfer = p.transfer.some(solved);
    if (anchor && transfer) return "mastered";
    if (anchor || transfer) return "learning";
    return "new";
  }
  var LABEL = { mastered: "✓ Mastered", learning: "In progress", "new": "Not started" };
  var counts = { mastered: 0, learning: 0, "new": 0 }, tierDone = {}, tierAll = {}, next = null;
  D.patterns.forEach(function (p) {
    var s = status(p);
    counts[s]++;
    tierAll[p.tier] = (tierAll[p.tier] || 0) + 1;
    if (s === "mastered") tierDone[p.tier] = (tierDone[p.tier] || 0) + 1;
    if (!next && s !== "mastered") next = p;
    var card = document.getElementById("core-" + p.id);
    if (!card) return;
    var badge = card.querySelector("[data-status]");
    badge.textContent = LABEL[s];
    badge.className = "core-status " + s;
    card.querySelectorAll(".core-problem").forEach(function (li) {
      li.classList.toggle("solved", solved(li.dataset.id));
    });
  });

  var summary = document.getElementById("core-summary");
  var total = D.patterns.length;
  var line = el("p", "", counts.mastered + " of " + total + " patterns mastered");
  line.className = "core-count";
  summary.appendChild(line);
  var bar = el("div", "bar");
  var fill = el("span");
  fill.style.width = Math.round(100 * counts.mastered / total) + "%";
  bar.appendChild(fill);
  summary.appendChild(bar);
  var tiers = el("p", "muted small", Object.keys(tierAll).map(function (t) {
    return "Tier " + t + ": " + (tierDone[t] || 0) + "/" + tierAll[t];
  }).join(" · ") + " · " + counts.learning + " in progress");
  summary.appendChild(tiers);
  if (next) {
    var todo = [next.anchor].concat(next.transfer).filter(function (id) { return !solved(id); });
    // Anchor first; after it, one transfer is enough.
    var pick = solved(next.anchor) ? todo[0] : next.anchor;
    var nextP = el("p", "core-next");
    nextP.appendChild(document.createTextNode("Next up: "));
    var link = el("a", "", D.names[next.id]);
    link.href = "#core-" + next.id;
    link.addEventListener("click", function (e) {
      e.preventDefault();
      var card = document.getElementById("core-" + next.id);
      if (card) card.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    nextP.appendChild(link);
    nextP.appendChild(document.createTextNode(" → solve "));
    var prob = el("a", "", document.querySelector('.core-problem[data-id="' + pick + '"] a').textContent);
    prob.href = problemHref(pick);
    nextP.appendChild(prob);
    summary.appendChild(nextP);
  } else {
    summary.appendChild(el("p", "core-next", "Every pattern mastered. Keep them warm with the spot drill and mock rounds."));
  }

  // ---- spot the pattern
  var ids = D.patterns.map(function (p) { return p.id; });
  var stats = JSON.parse(get("core-spot") || "{}");   // prompt index -> [right, wrong]
  var score = JSON.parse(get("core-spot-score") || '{"right":0,"total":0}');
  var current = -1, answered = false;
  var $prompt = document.getElementById("spot-prompt"), $opts = document.getElementById("spot-options");
  var $fb = document.getElementById("spot-feedback"), $score = document.getElementById("spot-score");

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  // Unseen and missed prompts come up more often than ones you keep getting right.
  function weight(i) {
    var s = stats[i] || [0, 0];
    return 1 + 3 * s[1] + (s[0] + s[1] === 0 ? 2 : 0) - Math.min(s[0], 3) * 0.25;
  }
  function pickPrompt() {
    var weights = D.spot.map(function (_, i) { return i === current ? 0 : Math.max(0.1, weight(i)); });
    var sum = weights.reduce(function (a, b) { return a + b; }, 0), r = Math.random() * sum;
    for (var i = 0; i < weights.length; i++) { r -= weights[i]; if (r <= 0) return i; }
    return 0;
  }
  function showScore() {
    $score.textContent = score.total ? score.right + " / " + score.total + " right" : "Pick the pattern you'd reach for first.";
  }
  function ask() {
    current = pickPrompt();
    answered = false;
    var item = D.spot[current];
    $prompt.textContent = item.prompt;
    $fb.hidden = true;
    var others = shuffle(ids.filter(function (id) { return id !== item.answer && item.also.indexOf(id) < 0; })).slice(0, 3);
    $opts.innerHTML = "";
    shuffle([item.answer].concat(others)).forEach(function (id) {
      var b = el("button", "chip core-option", D.names[id]);
      b.type = "button";
      b.dataset.id = id;
      b.addEventListener("click", function () { choose(id); });
      $opts.appendChild(b);
    });
    showScore();
  }
  function choose(id) {
    if (answered) return;
    answered = true;
    var item = D.spot[current], ok = id === item.answer;
    var s = stats[current] || [0, 0];
    s[ok ? 0 : 1]++;
    stats[current] = s;
    score.total++;
    if (ok) score.right++;
    set("core-spot", JSON.stringify(stats));
    set("core-spot-score", JSON.stringify(score));
    $opts.querySelectorAll("button").forEach(function (b) {
      if (b.dataset.id === item.answer) b.classList.add("right");
      else if (b.dataset.id === id) b.classList.add("wrong");
      b.disabled = true;
    });
    $fb.hidden = false;
    $fb.className = "core-spot-feedback " + (ok ? "right" : "wrong");
    $fb.innerHTML = "";
    $fb.appendChild(document.createTextNode((ok ? "Right: " : "It's ") + D.names[item.answer] + ". "));
    var go = el("a", "", "See its signals");
    go.href = "#core-" + item.answer;
    go.addEventListener("click", function (e) {
      e.preventDefault();
      var card = document.getElementById("core-" + item.answer);
      if (card) card.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    $fb.appendChild(go);
    if (item.also.length) {
      $fb.appendChild(document.createTextNode(" (" + item.also.map(function (a) { return D.names[a]; }).join(", ") + " also works.)"));
    }
    showScore();
  }
  document.getElementById("spot-next").addEventListener("click", ask);
  ask();
})();
