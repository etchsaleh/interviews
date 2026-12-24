/* Static build: one document, pages swapped in by the URL hash (#problems, #p-two-sum, #drills…).
   Each page is the Flask app's own rendered <main>, captured at build time. */
(function () {
  "use strict";
  var main = document.getElementById("view");
  var viewport = document.querySelector('meta[name="viewport"]');
  var baseViewport = viewport ? viewport.content : "";
  var PAGES = null, current = null;

  // Page links handled here instead of the server's URLs.
  PracticeProgress.url.problem = function (id) { return "#p-" + id; };
  PracticeProgress.url.progress = function () { return "#progress"; };
  PracticeProgress.url.drillSection = function (section) { return "#drills-" + slug(section); };
  PracticeProgress.url.page = function (name) { return "#" + name; };

  function slug(text) { return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }

  function runScripts(page) {
    page.scripts.forEach(function (s) {
      var el = document.createElement("script");
      el.textContent = s.code || PAGES.scripts[s.src];
      document.body.appendChild(el);
      el.remove();
    });
  }

  function render(name, anchor) {
    var page = PAGES.routes[name];
    if (page.same_as) page = Object.assign({}, PAGES.routes[page.same_as], { section: page.section, track: page.track });
    current = name;
    document.body.className = "";
    main.className = page.main_class;
    main.innerHTML = page.html;
    document.title = page.title;
    if (viewport) viewport.content = page.viewport || baseViewport;
    document.querySelectorAll(".topbar nav a").forEach(function (a) {
      a.classList.toggle("active", a.getAttribute("href") === "#" + page.nav);
    });
    PracticeMobile.syncNav();
    window.PRACTICE_SECTION = page.section || null;
    window.PRACTICE_TRACK = page.track || null;
    runScripts(page);
    PracticeHighlight.init();
    PracticeMobile.bind();
    var target = anchor && document.getElementById(anchor);
    if (target) target.scrollIntoView();
    else window.scrollTo(0, 0);
  }

  function go() {
    var hash = decodeURIComponent(location.hash.slice(1)) || "problems";
    document.body.classList.remove("nav-open");
    if (PAGES.routes[hash]) return render(hash);
    var owner = PAGES.anchors[hash];
    if (owner && owner === current) {
      var el = document.getElementById(hash);
      if (el) el.scrollIntoView();
      return;
    }
    render(owner || "problems", owner ? hash : null);
  }

  fetch("data/pages.json").then(function (r) { return r.json(); }).then(function (pages) {
    PAGES = pages;
    window.addEventListener("hashchange", go);
    go();
    PracticeLocal.warm();
  }).catch(function (err) {
    main.innerHTML = "<section class='page'><h1>Couldn't load the app</h1><p class='muted'>" + String(err) + "</p></section>";
  });
})();
