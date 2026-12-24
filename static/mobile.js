/* Small-screen behaviour: the menu button, and the Question / Code / Results switcher that
   turns a two-pane workspace into one full-height view at a time (as LeetCode does on phones). */
var PracticeMobile = (function () {
  "use strict";
  var MQ = window.matchMedia("(max-width: 1000px)");

  // ------------------------------------------------------------------ menu
  var menuBtn = document.getElementById("menu-btn");
  if (menuBtn) {
    menuBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = document.body.classList.toggle("nav-open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("click", function (e) {
      if (document.body.classList.contains("nav-open") && !e.target.closest(".topbar")) {
        document.body.classList.remove("nav-open");
        menuBtn.setAttribute("aria-expanded", "false");
      }
    });
  }

  // ------------------------------------------------------------- nav menus
  // Click a heading to open its menu; while one is open, hovering another heading switches to it
  // (as in a desktop menu bar). Escape, a click outside or picking an item closes it.
  var groups = Array.prototype.slice.call(document.querySelectorAll(".topbar .nav-group"));
  function closeMenus(except) {
    groups.forEach(function (g) {
      if (g === except) return;
      g.classList.remove("open");
      g.querySelector(".nav-top").setAttribute("aria-expanded", "false");
    });
  }
  function openMenu(g) {
    closeMenus(g);
    g.classList.add("open");
    g.querySelector(".nav-top").setAttribute("aria-expanded", "true");
    var menu = g.querySelector(".nav-menu");
    menu.classList.remove("flip");
    if (menu.getBoundingClientRect().right > window.innerWidth - 8) menu.classList.add("flip");
  }
  groups.forEach(function (g) {
    var top = g.querySelector(".nav-top");
    top.addEventListener("click", function (e) {
      e.stopPropagation();
      if (g.classList.contains("open")) closeMenus(); else openMenu(g);
    });
    top.addEventListener("mouseenter", function () {
      if (!g.classList.contains("open") && groups.some(function (o) { return o.classList.contains("open"); })) openMenu(g);
    });
    top.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); openMenu(g); var first = g.querySelector(".nav-item"); if (first) first.focus(); }
    });
    g.querySelector(".nav-menu").addEventListener("keydown", function (e) {
      var items = Array.prototype.slice.call(g.querySelectorAll(".nav-item")), i = items.indexOf(document.activeElement);
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        items[(i + (e.key === "ArrowDown" ? 1 : items.length - 1)) % items.length].focus();
      }
    });
    g.querySelectorAll(".nav-item").forEach(function (a) { a.addEventListener("click", function () { closeMenus(); }); });
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".nav-group")) closeMenus(); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var open = groups.filter(function (g) { return g.classList.contains("open"); })[0];
    closeMenus();
    if (open) open.querySelector(".nav-top").focus();
  });
  // The single-page build swaps pages without reloading: mark the heading that holds the current page.
  function syncNav() {
    groups.forEach(function (g) { g.classList.toggle("active", !!g.querySelector(".nav-item.active")); });
  }

  // -------------------------------------------------------------- switcher
  var workspace = null, switcher = null, viewKey = "";

  function show(view) {
    if (!workspace || !switcher) return;
    workspace.dataset.view = view;
    try { sessionStorage.setItem(viewKey, view); } catch (e) { /* private mode */ }
    switcher.querySelectorAll("button[data-view]").forEach(function (b) {
      b.classList.toggle("active", b.dataset.view === view);
      b.setAttribute("aria-selected", String(b.dataset.view === view));
    });
    // CodeMirror measures itself wrong while hidden; editors listen for this and refresh.
    if (view === "code") window.dispatchEvent(new Event("practice:editor-visible"));
  }

  // After a run on a phone, jump to the results and badge the tab with the score.
  function showResults(passed, total) {
    if (!switcher) return;
    var badge = switcher.querySelector(".count");
    if (badge) {
      badge.hidden = total === undefined;
      badge.textContent = total === undefined ? "" : passed + "/" + total;
      badge.className = "count " + (passed === total ? "pass" : "fail");
    }
    if (MQ.matches) show("results");
  }

  // -------------------------------------------------------------- splitter
  // Desktop: drag the divider between question and code (remembered; double-click resets).
  var SPLIT_KEY = "workspace-split", MIN = 25, MAX = 75;

  function setSplit(pct, save) {
    pct = Math.min(MAX, Math.max(MIN, pct));
    workspace.style.setProperty("--split", pct + "%");
    var bar = workspace.querySelector(".splitter");
    if (bar) bar.setAttribute("aria-valuenow", String(Math.round(pct)));
    if (save) { try { localStorage.setItem(SPLIT_KEY, String(pct)); } catch (e) { /* no storage */ } }
  }

  function refreshEditors() { window.dispatchEvent(new Event("practice:editor-visible")); }

  function addSplitter() {
    var right = workspace.querySelector(":scope > .right");
    if (!right || workspace.querySelector(".splitter")) return;
    var bar = document.createElement("div");
    bar.className = "splitter";
    bar.tabIndex = 0;
    bar.title = "Drag to resize · double-click to reset";
    bar.setAttribute("role", "separator");
    bar.setAttribute("aria-orientation", "vertical");
    bar.setAttribute("aria-label", "Resize the question and code panes");
    bar.setAttribute("aria-valuemin", String(MIN));
    bar.setAttribute("aria-valuemax", String(MAX));
    workspace.insertBefore(bar, right);
    var saved = null;
    try { saved = parseFloat(localStorage.getItem(SPLIT_KEY)); } catch (e) { /* no storage */ }
    if (saved) setSplit(saved, false);

    var frame = null;
    bar.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      e.preventDefault();
      bar.setPointerCapture(e.pointerId);
      document.body.classList.add("resizing");
    });
    bar.addEventListener("pointermove", function (e) {
      if (!bar.hasPointerCapture(e.pointerId)) return;
      var box = workspace.getBoundingClientRect();
      setSplit(100 * (e.clientX - box.left) / box.width, false);
      if (!frame) frame = requestAnimationFrame(function () { frame = null; refreshEditors(); });
    });
    function end(e) {
      if (!bar.hasPointerCapture(e.pointerId)) return;
      bar.releasePointerCapture(e.pointerId);
      document.body.classList.remove("resizing");
      setSplit(parseFloat(workspace.style.getPropertyValue("--split")) || 46, true);
      refreshEditors();
    }
    bar.addEventListener("pointerup", end);
    bar.addEventListener("pointercancel", end);
    bar.addEventListener("dblclick", function () {
      workspace.style.removeProperty("--split");
      try { localStorage.removeItem(SPLIT_KEY); } catch (e) { /* no storage */ }
      refreshEditors();
    });
    bar.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      var now = parseFloat(workspace.style.getPropertyValue("--split")) ||
        100 * workspace.querySelector(":scope > .left").getBoundingClientRect().width / workspace.getBoundingClientRect().width;
      setSplit(now + (e.key === "ArrowLeft" ? -2 : 2), true);
      refreshEditors();
    });
  }

  // Find the workspace on the page (again, after the static build swaps pages in place).
  function bind() {
    workspace = document.querySelector(".workspace");
    switcher = document.querySelector(".mobile-switch");
    if (workspace) addSplitter();
    if (!workspace || !switcher) return;
    viewKey = "view:" + location.pathname + location.hash;
    switcher.addEventListener("click", function (e) {
      var b = e.target.closest("button[data-view]");
      if (b) show(b.dataset.view);
    });
    var saved = null;
    try { saved = sessionStorage.getItem(viewKey); } catch (e) { /* private mode */ }
    show(saved === "code" ? "code" : "question");  // results are stale after a reload
  }

  bind();
  MQ.addEventListener("change", function () { window.dispatchEvent(new Event("practice:editor-visible")); });

  return { show: show, showResults: showResults, bind: bind, syncNav: syncNav, isSmall: function () { return MQ.matches; } };
})();
