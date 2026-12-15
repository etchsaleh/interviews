/* Python worker for the static build: loads Pyodide from the files published beside the page
   and answers one command at a time. The page terminates this worker when a test runs too
   long, which is how infinite loops and too-slow solutions are stopped. */
"use strict";
var BASE = new URL("./", self.location.href).href;
var py = null;
var ready = null;

function start() {
  if (ready) return ready;
  ready = (async function () {
    importScripts(BASE + "pyodide/pyodide.js");
    // The standard library zip is published base64-encoded in JSON (hosts may not serve .zip files).
    var stdlib = await (await fetch(BASE + "pyodide/python_stdlib.json")).json();
    var zip = Uint8Array.from(atob(stdlib.zip), function (c) { return c.charCodeAt(0); });
    var stdLibURL = URL.createObjectURL(new Blob([zip], { type: "application/zip" }));
    py = await loadPyodide({ indexURL: BASE + "pyodide/", stdLibURL: stdLibURL });
    var bundle = await (await fetch(BASE + "data/python.json")).json();
    py.FS.mkdirTree("/home/pyodide");
    Object.keys(bundle.files).forEach(function (name) {
      py.FS.writeFile("/home/pyodide/" + name, bundle.files[name]);
    });
    // zoneinfo needs the IANA database, which Pyodide ships as a separate wheel
    var wheel = Uint8Array.from(atob(bundle.tzdata), function (c) { return c.charCodeAt(0); });
    py.unpackArchive(wheel, "wheel");
    py.runPython("import os, sys; os.chdir('/home/pyodide'); sys.path.insert(0, '/home/pyodide'); import web_runner");
    return py.pyimport("web_runner");
  })();
  return ready;
}

var wheels = null;
// pytest and the kits' dependencies (pure-Python wheels), unpacked on first use.
function loadWheels() {
  if (wheels) return wheels;
  wheels = (async function () {
    var bundle = await (await fetch(BASE + "data/wheels.json")).json();
    Object.keys(bundle).forEach(function (name) {
      py.unpackArchive(Uint8Array.from(atob(bundle[name]), function (c) { return c.charCodeAt(0); }), "wheel");
    });
  })();
  return wheels;
}

self.onmessage = async function (e) {
  var msg = e.data;
  try {
    var W = await start();
    var out;
    if (msg.cmd === "init") out = "{}";
    else if (msg.cmd === "prepare") out = W.prepare(JSON.stringify(msg.problem), msg.code, JSON.stringify(msg.options));
    else if (msg.cmd === "test") out = W.run_test(msg.i);
    else if (msg.cmd === "user_tests") out = W.run_user_tests();
    else if (msg.cmd === "finish") out = W.finish(JSON.stringify(msg.results), JSON.stringify(msg.userTests || null));
    else if (msg.cmd === "playground") out = W.run_playground(msg.code);
    else if (msg.cmd === "debug") out = W.debug(JSON.stringify(msg.problem), msg.code, msg.index, JSON.stringify(msg.options));
    else if (msg.cmd === "export") out = W.export_zip(JSON.stringify(msg.items), JSON.stringify(msg.codes || {}), !!msg.all);
    else if (msg.cmd === "kit_load") {
      await loadWheels();
      var bundle = await (await fetch(BASE + "data/kits/" + msg.kit.id + ".json")).text();
      out = W.kit_load(JSON.stringify(msg.kit), bundle);
    }
    else if (msg.cmd === "kit_run") out = W.kit_run(msg.kit, JSON.stringify(msg.edits), JSON.stringify(msg.args || []));
    else if (msg.cmd === "kit_debug") out = W.kit_debug(msg.kit, JSON.stringify(msg.edits), msg.nodeid, JSON.stringify(msg.options));
    self.postMessage({ id: msg.id, ok: true, value: JSON.parse(out) });
  } catch (err) {
    self.postMessage({ id: msg.id, ok: false, error: String(err && err.message || err) });
  }
};
