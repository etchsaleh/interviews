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

  // -------------------------------------------------------------- switcher
  var workspace = document.querySelector(".workspace");
  var switcher = document.querySelector(".mobile-switch");

  var viewKey = "view:" + location.pathname;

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

  if (switcher) {
    switcher.addEventListener("click", function (e) {
      var b = e.target.closest("button[data-view]");
      if (b) show(b.dataset.view);
    });
    var saved = null;
    try { saved = sessionStorage.getItem(viewKey); } catch (e) { /* private mode */ }
    show(saved === "code" ? "code" : "question");  // results are stale after a reload
    MQ.addEventListener("change", function () { window.dispatchEvent(new Event("practice:editor-visible")); });
  }

  return { show: show, showResults: showResults, isSmall: function () { return MQ.matches; } };
})();
