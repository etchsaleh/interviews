/* Syntax-highlights fenced code in rendered markdown, and exposes a helper for code the
   page builds itself (test inputs, quiz snippets). Without highlight.js it does nothing. */
var PracticeHighlight = (function () {
  "use strict";

  function ready() { return typeof window.hljs !== "undefined"; }

  // Highlight <pre><code class="language-x"> blocks inside `root` (unlabelled blocks are
  // usually sample output, so they stay plain).
  function within(root) {
    if (!ready()) return;
    (root || document).querySelectorAll('pre code[class*="language-"]:not(.hljs)').forEach(function (el) {
      window.hljs.highlightElement(el);
    });
  }

  // Fill `pre` with highlighted Python source.
  function python(pre, text) {
    pre.textContent = text;
    if (!ready() || !text) return pre;
    pre.innerHTML = window.hljs.highlight(text, { language: "python", ignoreIllegals: true }).value;
    pre.classList.add("hljs");
    return pre;
  }

  // "On this page" sidebar: mark the section currently in view.
  function scrollSpy() {
    var toc = document.querySelector(".guide > .toc");
    if (!toc || !("IntersectionObserver" in window)) return;
    var links = {};
    toc.querySelectorAll("a[href^='#']").forEach(function (a) { links[decodeURIComponent(a.hash.slice(1))] = a; });
    var current = null;
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting || !links[e.target.id]) return;
        if (current) current.classList.remove("current");
        current = links[e.target.id];
        current.classList.add("current");
      });
    }, { rootMargin: "-70px 0px -70% 0px" });
    document.querySelectorAll(".guide h2[id], .guide h3[id]").forEach(function (h) { observer.observe(h); });
  }

  function init() { within(); scrollSpy(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
  return { within: within, python: python, init: init };
})();
