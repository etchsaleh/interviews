/* In-browser replacement for the server's /api/run and /api/solution (static build).
   A worker runs Python (Pyodide); this file drives it one test at a time and kills it when a
   test overruns its limit, then resumes on a fresh worker at the next test. */
var PracticeLocal = (function () {
  "use strict";
  var SLACK_MS = 3000;          // grace on top of a test's (scaled) limit before the worker is killed
  var AFTER_TLE_MS = 1250;      // once something timed out, don't wait long on the rest
  var LOAD_MS = 15000;          // loading the code itself (catches an infinite loop at module level)
  var STARTUP_MS = 90000;       // first start downloads and compiles Python

  var worker = null, booting = null, seq = 0, pending = {};
  var contentPromise = null;
  var status = document.createElement("div");
  status.className = "py-status";
  status.hidden = true;
  document.body.appendChild(status);

  function setStatus(text) { status.textContent = text || ""; status.hidden = !text; }

  function content() {
    if (!contentPromise) contentPromise = fetch("data/content.json").then(function (r) { return r.json(); });
    return contentPromise;
  }

  function spawn() {
    worker = new Worker("worker.js");
    worker.onmessage = function (e) {
      var p = pending[e.data.id];
      if (!p) return;
      delete pending[e.data.id];
      clearTimeout(p.timer);
      if (e.data.ok) p.resolve(e.data.value);
      else p.reject(new Error(e.data.error));
    };
    booting = call({ cmd: "init" }, STARTUP_MS).then(function (r) {
      if (r && r.timeout) throw new Error("Python took too long to start.");
    });
    return booting;
  }

  function kill() {
    if (worker) worker.terminate();
    worker = null;
    booting = null;
    Object.keys(pending).forEach(function (id) { clearTimeout(pending[id].timer); delete pending[id]; });
  }

  // Resolves with the worker's answer, or {timeout: true} after `ms` (the worker is then killed).
  function call(msg, ms) {
    return new Promise(function (resolve, reject) {
      msg.id = ++seq;
      var timer = setTimeout(function () {
        delete pending[msg.id];
        kill();
        resolve({ timeout: true });
      }, ms);
      pending[msg.id] = { resolve: resolve, reject: reject, timer: timer };
      worker.postMessage(msg);
    });
  }

  function ready() {
    if (worker && booting) return booting;
    setStatus("Starting Python… (the first run downloads about 13 MB)");
    return spawn().finally(function () { setStatus(""); });
  }

  // Warm the worker up in the background so the first Run is quick.
  function warm() { ready().catch(function () { /* reported on the first run */ }); }

  async function runProblem(problem, code, options) {
    var results = [], userTests = null, i = 0, n = null, tled = 0, prep = null;
    while (true) {
      await ready();
      prep = await call({ cmd: "prepare", problem: problem, code: code, options: options }, LOAD_MS);
      if (prep.timeout) return { ok: false, error: "Time limit exceeded while loading your code. Look for an infinite loop at module level." };
      if (prep.load_error) return { ok: false, error: prep.load_error, stdout: prep.stdout };
      n = prep.tests;
      var killed = false;
      for (; i < n; i++) {
        if (tled >= 2) {  // two timeouts in a row: the rest would time out too
          results[i] = { actual: null, stdout: "", ms: 0, error: "Not run: earlier tests hit the time limit." };
          continue;
        }
        var limit = tled ? AFTER_TLE_MS : prep.limits[i] + SLACK_MS;
        var r = await call({ cmd: "test", i: i }, limit);
        if (r.timeout) {
          tled += 1;
          results[i] = { actual: null, stdout: "", ms: limit, error: "Time limit exceeded: stopped after " + limit +
            " ms. Look for an infinite loop, or an algorithm that's too slow for this input size (e.g. O(n²) where O(n) is needed)." };
          i++;
          killed = true;
          break;
        }
        results[i] = r;
        tled = 0;
      }
      if (killed) continue;  // fresh worker, reload the code, carry on at the next test
      break;
    }
    if (options.user_tests) {
      userTests = await call({ cmd: "user_tests" }, 2000 * 2.5 + SLACK_MS);
      if (userTests.timeout) {
        userTests = { error: "Your tests took too long.", stdout: "" };
        await ready();
        await call({ cmd: "prepare", problem: problem, code: code, options: Object.assign({}, options, { user_tests: options.user_tests }) }, LOAD_MS);
      }
    }
    return call({ cmd: "finish", results: results, userTests: userTests }, LOAD_MS);
  }

  var DEBUG_MS = 30000;          // recording one test, including the untraced rest of the run

  async function debug(body) {
    var all = await content();
    var problem = all.items[body.id];
    if (!problem) return { ok: false, error: "This problem needs the server version of the app (it calls an HTTP API)." };
    await ready();
    var out = await call({ cmd: "debug", problem: problem, code: body.code, index: body.index,
                           options: { breakpoints: body.breakpoints || {}, watches: body.watches || [], custom: body.custom || null } }, DEBUG_MS);
    return out.timeout ? { ok: false, error: "Stopped after " + DEBUG_MS / 1000 + " s. Look for an infinite loop." } : out;
  }

  // ---- "Download for your IDE": problems as pytest folders (export.py, run in the worker)
  var metaPromise = null;
  function meta() {
    if (!metaPromise) {
      metaPromise = fetch("data/meta.json").then(function (r) { return r.json(); });
      metaPromise.catch(function () { metaPromise = null; });
    }
    return metaPromise;
  }
  var EXPORT_MS = 60000;
  async function exportZip(body) {
    var all = await content(), text = await meta();
    function item(id) { return Object.assign({}, text.items[id], all.items[id]); }
    var ids = body.all ? Object.keys(text.items) : [body.id];
    if (!body.all && !text.items[body.id]) {
      return { ok: false, error: "This problem calls an HTTP API, so it downloads from the full app (python app.py) only." };
    }
    var codes = body.all ? (body.codes || {}) : {};
    if (!body.all && typeof body.code === "string") codes[body.id] = body.code;
    await ready();
    var out = await call({ cmd: "export", items: ids.map(item), codes: codes, all: !!body.all }, EXPORT_MS);
    return out.timeout ? { ok: false, error: "Building the .zip took too long." } : out;
  }

  // ---- Bug Squash kits: pytest and the step debugger on the kit's files, in the worker.
  // A kit's files are written into the worker once; a fresh worker (after a kill) loads them again.
  var loadedKits = {}, kitWorker = null;
  var KIT_LOAD_MS = 120000, KIT_RUN_MS = 180000;
  async function kit(body) {
    await ready();
    if (kitWorker !== worker) { loadedKits = {}; kitWorker = worker; }
    if (!loadedKits[body.kit]) {
      setStatus("Loading the kit and pytest…");
      try {
        var loaded = await call({ cmd: "kit_load", kit: body.info }, KIT_LOAD_MS);
        if (loaded.timeout) return { ok: false, error: "Loading the kit took too long." };
        loadedKits[body.kit] = true;
      } finally { setStatus(""); }
    }
    var out = body.cmd === "debug"
      ? await call({ cmd: "kit_debug", kit: body.kit, edits: body.edits || {}, nodeid: body.nodeid,
                     options: { breakpoints: body.breakpoints || {}, watches: body.watches || [] } }, KIT_RUN_MS)
      : await call({ cmd: "kit_run", kit: body.kit, edits: body.edits || {}, args: body.args || [] }, KIT_RUN_MS);
    return out.timeout ? { ok: false, error: "Stopped after " + KIT_RUN_MS / 1000 + " s. Look for an infinite loop." } : out;
  }

  async function post(url, body) {
    if (url === "/api/debug" || url === "/api/export" || url === "/api/kit") {
      try {
        if (url === "/api/debug") return await debug(body);
        if (url === "/api/export") return await exportZip(body);
        return await kit(body);
      } catch (err) { kill(); return { ok: false, error: "Python couldn't run in this browser: " + err.message }; }
    }
    if (url !== "/api/run") throw new Error("Not available in the browser version: " + url);
    try {
      if (body.id === "playground") {
        await ready();
        var out = await call({ cmd: "playground", code: body.code }, 10000);
        return out.timeout ? { ok: false, error: "Time limit exceeded (10 s). Look for an infinite loop." } : out;
      }
      var all = await content();
      var problem = all.items[body.id];
      if (!problem) return { ok: false, error: "This problem needs the server version of the app (it calls an HTTP API)." };
      return await runProblem(problem, body.code, {
        upto: body.upto, examples_only: !!body.examples_only, user_tests: body.user_tests || null
      });
    } catch (err) {
      kill();
      return { ok: false, error: "Python couldn't run in this browser: " + err.message };
    }
  }

  function solution(id) {
    return content().then(function (all) {
      var item = all.items[id] || {};
      return item.steps ? { solution: item.solution || "", steps: item.steps } : { solution: item.solution || "" };
    });
  }

  return { post: post, solution: solution, warm: warm };
})();
