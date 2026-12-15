/* Kits page, the in-app Bug Squash workspace, and downloads for your own IDE.

   Downloads: inside claude.ai the page asks the viewer through the `downloads` capability;
   anywhere else (the Flask app, a plain static host) it uses a normal browser download.
   The workspace runs pytest and the step debugger in the browser (Pyodide) in the static build,
   or on the server in the Flask app; either way through post("/api/kit", ...). */
var PracticeKits = (function () {
  "use strict";

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }
  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, value);
    } catch (e) { /* no storage */ }
    return null;
  }
  function post(url, body) {
    if (window.PracticeLocal) return window.PracticeLocal.post(url, body);
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); });
  }
  function bytesOf(b64) {
    var bin = atob(b64), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  // ------------------------------------------------------------------ downloads
  var downloadsApi = null;
  function downloads() {
    if (!downloadsApi) {
      downloadsApi = window.claude && typeof window.claude.use === "function"
        ? Promise.resolve(window.claude.use("downloads")).catch(function () { return null; })
        : Promise.resolve(null);
    }
    return downloadsApi;
  }
  downloads();  // ask early: the answer can take a moment
  function within(promise, ms) {
    return Promise.race([promise, new Promise(function (resolve) { setTimeout(function () { resolve(null); }, ms); })]);
  }
  // Resolves with a short message for the page ("" when saved).
  function saveFile(name, bytes) {
    // Inside claude.ai the capability can take a few seconds to answer; elsewhere it's null at once.
    return within(downloads(), window.claude ? 8000 : 1500).then(function (api) {
      if (api) {
        return api.save({ filename: name, data: bytes }).then(function () { return ""; }, function (err) {
          var code = err && err.code;
          if (code === "declined") return "Download cancelled.";
          if (code === "host_unavailable") return "This app can't save files here: open the page in a browser or on a computer.";
          if (code === "rate_limited") return "A download is already waiting for your answer.";
          return (err && err.message) || "The download didn't start.";
        });
      }
      var url = URL.createObjectURL(new Blob([bytes], { type: "application/zip" }));
      var a = el("a");
      a.href = url;
      a.download = name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
      return "";
    });
  }
  // Runs `make` (a promise of {ok, name, zip}) and saves the result; reports into `status`.
  function download(button, status, make) {
    var label = button.textContent;
    button.disabled = true;
    button.textContent = "Preparing…";
    if (status) status.textContent = "";
    return Promise.resolve().then(make).then(function (r) {
      if (!r || !r.ok) throw new Error((r && r.error) || "Couldn't build the .zip.");
      return saveFile(r.name, bytesOf(r.zip));
    }).then(function (msg) {
      if (status) status.textContent = msg;
    }).catch(function (err) {
      if (status) status.textContent = String(err.message || err);
    }).finally(function () {
      button.disabled = false;
      button.textContent = label;
    });
  }

  var bundles = {}, refreshListener = null;
  function bundle(id) {
    if (!bundles[id]) {
      var url = window.PracticeLocal ? "data/kits/" + id + ".json" : "/api/kit/" + id + "/bundle";
      bundles[id] = fetch(url).then(function (r) {
        if (!r.ok) throw new Error("Couldn't load the kit (" + r.status + ").");
        return r.json();
      });
      bundles[id].catch(function () { delete bundles[id]; });
    }
    return bundles[id];
  }

  function savedCodes() {
    var codes = {};
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        var m = /^code:([^:]+)$/.exec(k);
        if (m && m[1] !== "playground") codes[m[1]] = localStorage.getItem(k);
      }
    } catch (e) { /* no storage: starters only */ }
    return codes;
  }

  function exportProblem(id, code) { return post("/api/export", { id: id, code: code }); }
  function exportAll() { return post("/api/export", { all: true, codes: savedCodes() }); }

  // ------------------------------------------------------------------ kits list
  function initList() {
    document.querySelectorAll("[data-download-kit]").forEach(function (b) {
      var status = el("span", "muted small kit-status");
      b.parentNode.appendChild(status);
      b.addEventListener("click", function () {
        download(b, status, function () {
          return bundle(b.dataset.downloadKit).then(function (data) {
            return { ok: true, name: b.dataset.dir + ".zip", zip: data.zip };
          });
        });
      });
    });
    var all = document.getElementById("download-all");
    if (all) all.addEventListener("click", function () { download(all, document.getElementById("download-all-status"), exportAll); });
  }

  // ------------------------------------------------------------------ workspace
  function initWorkspace(kit) {
    var key = "kit:" + kit.id;
    var results = document.getElementById("results");
    var fileLabel = document.getElementById("kit-file");
    var fileState = document.getElementById("kit-file-state");
    var fileReset = document.getElementById("kit-file-reset");
    var tree = document.getElementById("kit-tree");
    var runBtn = document.getElementById("kit-run"), failedBtn = document.getElementById("kit-run-failed");
    var original = {}, docs = {}, current = null, lastFailed = [], data = null;
    var editedPaths = JSON.parse(store(key + ":edited") || "[]");

    if (!window.CodeMirror) {
      results.innerHTML = "";
      results.appendChild(el("pre", "error", "The code editor couldn't load (it comes from cdnjs.cloudflare.com). Download the kit instead."));
      return;
    }
    var cm = CodeMirror.fromTextArea(document.getElementById("code"), {
      mode: "python", lineNumbers: true, indentUnit: 4, tabSize: 4, matchBrackets: true,
      styleActiveLine: true, viewportMargin: Infinity,
      extraKeys: {
        "Tab": function (c) { if (c.somethingSelected()) c.indentSelection("add"); else c.replaceSelection("    ", "end"); },
        "Shift-Tab": function (c) { c.indentSelection("subtract"); },
        "Ctrl-Enter": function () { run([]); }, "Cmd-Enter": function () { run([]); },
        "Ctrl-/": "toggleComment", "Cmd-/": "toggleComment"
      }
    });
    // CodeMirror measures itself wrong while hidden (the phone layout shows one view at a time).
    if (refreshListener) window.removeEventListener("practice:editor-visible", refreshListener);
    refreshListener = function () { cm.refresh(); };
    window.addEventListener("practice:editor-visible", refreshListener);
    var timer = PracticeTimer.create({
      key: "timer:" + key, clock: document.getElementById("timer-clock"),
      toggle: document.getElementById("timer-toggle"), reset: document.getElementById("timer-reset"), targetSeconds: 3600
    });

    function modeOf(path) { return /\.py$/.test(path) ? "python" : "text/plain"; }
    function saveEdited() {
      store(key + ":edited", editedPaths.length ? JSON.stringify(editedPaths) : null);
      var count = document.querySelector(".kit-edited-count");
      if (count) count.textContent = editedPaths.length ? editedPaths.length + " file" + (editedPaths.length === 1 ? "" : "s") + " changed." : "";
      tree.querySelectorAll("[data-path]").forEach(function (b) { b.classList.toggle("edited", editedPaths.indexOf(b.dataset.path) >= 0); });
      fileState.textContent = current && editedPaths.indexOf(current) >= 0 ? "· changed" : "";
      fileReset.hidden = !(current && editedPaths.indexOf(current) >= 0);
    }
    function docFor(path) {
      if (docs[path]) return docs[path];
      if (!Object.prototype.hasOwnProperty.call(original, path)) return null;
      var saved = store(key + ":file:" + path);
      var doc = CodeMirror.Doc(saved !== null ? saved : original[path], modeOf(path));
      var t = null;
      doc.on("change", function () {
        timer.start();
        clearTimeout(t);
        t = setTimeout(function () {
          var text = doc.getValue();
          var i = editedPaths.indexOf(path);
          if (text === original[path]) {
            store(key + ":file:" + path, null);
            if (i >= 0) editedPaths.splice(i, 1);
          } else {
            store(key + ":file:" + path, text);
            if (i < 0) editedPaths.push(path);
          }
          saveEdited();
        }, 250);
      });
      docs[path] = doc;
      return doc;
    }
    function openFile(path, picked) {
      var doc = docFor(path);
      if (!doc) return null;
      if (current !== path) {
        cm.swapDoc(doc);
        cm.refresh();
        current = path;
        fileLabel.textContent = path;
        if (dbg) dbg.fileShown(path);
        tree.querySelectorAll("[data-path]").forEach(function (b) {
          var on = b.dataset.path === path;
          b.classList.toggle("active", on);
          if (on) {
            for (var d = b.parentNode; d && d !== tree; d = d.parentNode) if (d.tagName === "DETAILS") d.open = true;
          }
        });
        saveEdited();
      }
      if (picked && window.PracticeMobile && PracticeMobile.isSmall()) PracticeMobile.show("code");
      return cm;
    }
    function edits() {
      var out = {};
      editedPaths.forEach(function (p) {
        out[p] = docs[p] ? docs[p].getValue() : store(key + ":file:" + p);
        if (out[p] === null) delete out[p];
      });
      return out;
    }

    function buildTree() {
      tree.innerHTML = "";
      var root = { dirs: {}, files: [] };
      Object.keys(original).sort().forEach(function (p) {
        var parts = p.split("/"), node = root;
        for (var i = 0; i < parts.length - 1; i++) node = node.dirs[parts[i]] = node.dirs[parts[i]] || { dirs: {}, files: [] };
        node.files.push(p);
      });
      function render(node, container, depth) {
        Object.keys(node.dirs).sort().forEach(function (name) {
          var d = el("details", "kit-dir");
          var child = node.dirs[name];
          // Open the library's folders; tests, translations and the like stay closed.
          d.open = (depth === 0 && name === "src") ||
            (!/^(tests?|locale|docs?)$/.test(name) && child.files.some(function (f) { return /\.py$/.test(f); }));
          d.appendChild(el("summary", "", name + "/"));
          render(child, d, depth + 1);
          container.appendChild(d);
        });
        node.files.forEach(function (p) {
          var b = el("button", "kit-file", p.split("/").pop());
          b.type = "button";
          b.dataset.path = p;
          b.addEventListener("click", function () { openFile(p, true); });
          container.appendChild(b);
        });
      }
      render(root, tree, 0);
      saveEdited();
    }

    // Debugger: steps through the kit's files (library and tests); pytest's own code is skipped.
    var debugNode = null;
    var debugHost = el("div", "debug-host");
    results.parentNode.insertBefore(debugHost, results);
    var dbg = PracticeDebugger.create({
      host: debugHost,
      storeKey: "dbg:" + key,
      multiFile: true,
      currentFile: function () { return current; },
      editorFor: function (file) { return openFile(file); },
      docFor: function (file) { return docs[file] || null; },
      title: function () { return "Debugging " + (debugNode || ""); },
      verdict: function (r) {
        var t = (r.tests || []).filter(function (x) { return x.nodeid === debugNode; })[0] || (r.tests || [])[0];
        return !t ? "didn't run" : t.outcome === "passed" ? "✓ passes" : "✗ " + t.outcome;
      },
      note: "Steps cover this kit's files (the library and the tests); pytest's own code is skipped.",
      result: function (r) {
        var t = (r.tests || [])[0];
        var box = el("div", "dbg-result");
        if (t && t.longrepr) box.appendChild(pre("pytest says", t.longrepr));
        else if (!t && r.output) box.appendChild(pre("pytest output", r.output));
        return box;
      },
      record: function (o) {
        return post("/api/kit", { kit: kit.id, info: kit, cmd: "debug", nodeid: debugNode, edits: edits(),
                                  breakpoints: o.breakpoints, watches: o.watches }).then(function (r) {
          if (r && r.ok) r.passed = (r.tests || []).some(function (x) { return x.outcome === "passed"; });
          return r;
        });
      },
      onClose: function () { document.body.classList.remove("debugging"); }
    });
    dbg.attach(cm);
    function debugTest(nodeid) {
      debugNode = nodeid;
      document.body.classList.add("debugging");
      if (window.PracticeMobile && PracticeMobile.isSmall()) PracticeMobile.show("results");
      dbg.start();
    }

    function pre(label, text) {
      var wrap = el("div", "block");
      wrap.appendChild(el("div", "block-label", label));
      wrap.appendChild(el("pre", "kit-pre", text));
      return wrap;
    }
    function setBusy(busy) {
      runBtn.disabled = failedBtn.disabled = busy;
      runBtn.textContent = busy ? "Running…" : "Run tests";
    }
    function run(args) {
      setBusy(true);
      results.innerHTML = "";
      results.appendChild(el("p", "muted", args.length ? "Running " + args.length + " test" + (args.length === 1 ? "" : "s") + "…" : "Running the tests…"));
      return post("/api/kit", { kit: kit.id, info: kit, cmd: "run", edits: edits(), args: args }).then(function (r) {
        results.innerHTML = "";
        if (!r || !r.ok) {
          results.appendChild(el("pre", "error", (r && r.error) || "The run failed."));
          return;
        }
        renderRun(r, args);
      }).catch(function (err) {
        results.innerHTML = "";
        results.appendChild(el("pre", "error", String(err)));
      }).finally(function () { setBusy(false); });
    }
    function renderRun(r, args) {
      var tests = r.tests || [];
      var by = { passed: [], failed: [], error: [], skipped: [] };
      tests.forEach(function (t) { (by[t.outcome] = by[t.outcome] || []).push(t); });
      var bad = by.failed.concat(by.error);
      if (!args.length) lastFailed = bad.map(function (t) { return t.nodeid; });
      else lastFailed = lastFailed.filter(function (id) { return bad.some(function (t) { return t.nodeid === id; }) || args.indexOf(id) < 0; });
      var counts = [];
      if (by.failed.length) counts.push(by.failed.length + " failed");
      if (by.error.length) counts.push(by.error.length + " error" + (by.error.length === 1 ? "" : "s"));
      counts.push(by.passed.length + " passed");
      if (by.skipped.length) counts.push(by.skipped.length + " skipped");
      results.appendChild(el("div", "summary " + (bad.length ? "fail" : "pass"), (args.length ? "Rerun: " : "") + counts.join(", ")));
      if (window.PracticeMobile) PracticeMobile.showResults(by.passed.length, by.passed.length + bad.length);
      if (!tests.length) results.appendChild(pre("pytest output", r.output || "(no output)"));
      bad.forEach(function (t) {
        var d = el("details", "case fail kit-test");
        var s = el("summary");
        s.appendChild(el("span", "kit-outcome", t.outcome === "error" ? "ERROR" : "FAILED"));
        s.appendChild(el("span", "kit-nodeid", t.nodeid));
        var b = el("button", "ghost small-btn", "Debug");
        b.type = "button";
        b.title = "Step through this test (set breakpoints first by clicking line numbers)";
        b.addEventListener("click", function (e) { e.preventDefault(); debugTest(t.nodeid); });
        s.appendChild(b);
        d.appendChild(s);
        d.appendChild(el("pre", "kit-pre", t.longrepr || "(no details)"));
        results.appendChild(d);
      });
      if (by.passed.length || by.skipped.length) {
        var ok = el("details", "case kit-passed");
        ok.appendChild(el("summary", "", by.passed.length + " passed" + (by.skipped.length ? ", " + by.skipped.length + " skipped" : "") + " (click to list; any test can be debugged)"));
        by.passed.concat(by.skipped).forEach(function (t) {
          var row = el("div", "kit-row");
          row.appendChild(el("span", "kit-outcome " + t.outcome, t.outcome === "passed" ? "ok" : "skip"));
          row.appendChild(el("span", "kit-nodeid", t.nodeid));
          if (t.outcome === "passed") {
            var b = el("button", "link-btn", "Debug");
            b.type = "button";
            b.addEventListener("click", function () { debugTest(t.nodeid); });
            row.appendChild(b);
          } else if (t.longrepr) {
            row.title = t.longrepr;
          }
          ok.appendChild(row);
        });
        results.appendChild(ok);
      }
      var full = el("details", "case kit-output");
      full.appendChild(el("summary", "", "Full pytest output"));
      full.appendChild(el("pre", "kit-pre", r.output || ""));
      results.appendChild(full);
    }

    runBtn.addEventListener("click", function () { run([]); });
    failedBtn.addEventListener("click", function () { run(lastFailed.length ? lastFailed.slice() : []); });
    document.getElementById("kit-download").addEventListener("click", function () {
      var b = document.getElementById("kit-download");
      download(b, null, function () { return bundle(kit.id).then(function (d) { return { ok: true, name: kit.dir + ".zip", zip: d.zip }; }); });
    });
    var resetAll = document.getElementById("kit-reset");
    var armed = null;
    resetAll.addEventListener("click", function () {
      if (!armed) {
        resetAll.textContent = "Undo every edit? Click again";
        resetAll.classList.add("confirming");
        armed = setTimeout(function () { armed = null; resetAll.textContent = "Reset all"; resetAll.classList.remove("confirming"); }, 3000);
        return;
      }
      clearTimeout(armed);
      armed = null;
      resetAll.textContent = "Reset all";
      resetAll.classList.remove("confirming");
      editedPaths.slice().forEach(function (p) {
        store(key + ":file:" + p, null);
        if (docs[p]) docs[p].setValue(original[p]);
      });
      editedPaths = [];
      saveEdited();
    });
    fileReset.addEventListener("click", function () {
      if (current && docs[current]) docs[current].setValue(original[current]);
    });

    // Tabs on the left (Issue / Files / README)
    document.querySelectorAll(".tab").forEach(function (tab) {
      tab.addEventListener("click", function () {
        document.querySelectorAll(".tab").forEach(function (t) { t.classList.toggle("active", t === tab); });
        document.querySelectorAll(".tab-panel").forEach(function (p) { p.hidden = p.id !== "tab-" + tab.dataset.tab; });
      });
    });

    bundle(kit.id).then(function (b) {
      data = b;
      original = b.text;
      buildTree();
      var first = (kit.open_first || []).filter(function (p) { return Object.prototype.hasOwnProperty.call(original, p); });
      openFile(first[first.length - 1] || Object.keys(original)[0]);
    }).catch(function (err) {
      tree.innerHTML = "";
      tree.appendChild(el("pre", "error", String(err.message || err)));
    });
    if (window.PracticeLocal && PracticeLocal.warm) PracticeLocal.warm();
  }

  return { initList: initList, initWorkspace: initWorkspace, download: download, exportProblem: exportProblem,
           exportAll: exportAll, saveFile: saveFile };
})();
