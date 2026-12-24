"""Build the static, in-browser version of the app (no server: Python runs via Pyodide).

    python tools/build_static.py --pyodide PATH/TO/pyodide/package --tzdata PATH/TO/tzdata.whl \
        --codemirror-css PATH/TO/codemirror.css --wheels PATH/TO/wheels [--out build/static]

`--pyodide` is the unpacked `pyodide` npm package (`npm pack pyodide@0.26.4`), and `--tzdata`
a tzdata wheel (`pip download tzdata --no-deps`). `--wheels` is a folder of pure-Python wheels
for the Bug Squash kits' in-browser pytest (see WHEELS below for the list and how to get them). Every page is rendered by the Flask app
itself, so the static build looks and behaves like the server version. Problems that call an
HTTP API (the mock server) can be read but not run in this build.

Output: index.html (the page body; a host may wrap it in its own <html> skeleton), worker.js,
data/*.json and pyodide/*. Serve the folder over HTTP to try it locally.
"""
import argparse
import base64
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote_plus

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import app  # noqa: E402
from drills import DRILLS, SECTIONS  # noqa: E402
from problems import ALL_PROBLEMS  # noqa: E402
import kits  # noqa: E402

PYODIDE_FILES = ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide-lock.json"]
PYTHON_FILES = ["harness.py", "runner.py", "debugger.py", "export.py", "pythonic.py", "complexity.py", "practice_helpers.py", "web/web_runner.py"]
EDITOR_VIEWPORT = "width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover"
CDN_SCRIPTS = [
    "https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/codemirror.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/mode/python/python.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/addon/edit/matchbrackets.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/addon/edit/closebrackets.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/addon/selection/active-line.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/addon/hint/show-hint.min.js",
]
GLOBAL_JS = ["static/highlight.js", "static/timer.js", "static/progress.js", "static/pydocs.js", "static/pycomplete.js", "static/debugger.js", "static/editor.js", "static/kits.js",
             "static/mobile.js", "web/local.js", "web/spa.js"]
PAGE_JS = ["drills.js", "dashboard.js", "track.js", "core.js"]  # page scripts, run each time their page is shown

ROUTE_NAMES = {"/": "problems", "/track": "track", "/core": "core", "/drills": "drills", "/quiz": "quiz", "/progress": "progress", "/plan": "plan", "/google": "google", "/stripe": "stripe", "/bloomberg": "bloomberg",
               "/system-design": "system-design", "/fde": "role-prep", "/reference": "reference",
               "/python-interview": "python-qa", "/playground": "playground", "/kits": "kits", "/debugging": "debugging"}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def has_big_int(value):
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return abs(value) > 2 ** 53
    if isinstance(value, dict):
        return any(has_big_int(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return any(has_big_int(v) for v in value)
    return False


def server_only(problem):
    return bool(problem.get("needs_base_url") or "validator" in problem)


def rewrite_links(html):
    """Server URLs -> in-page routes."""
    def href(m):
        url = m.group(2)
        path, _, anchor = url.partition("#")
        if path == "/drills?track=fast":
            new = "#drills-fast"
        elif path.startswith("/drills?section="):
            new = "#drills-" + slug(unquote_plus(path[len("/drills?section="):]))
        elif path in ("", "/reference", "/python-interview", "/plan", "/google", "/stripe", "/bloomberg", "/system-design", "/fde", "/core", "/kits", "/debugging") and anchor:
            new = "#" + anchor
        elif path.startswith("/kit/"):
            new = "#kit-" + path[len("/kit/"):]
        elif path.startswith("/problem/"):
            new = "#p-" + path[len("/problem/"):]
        elif path == "/guide":
            new = "#24-syntax-for-java-developers"
        elif path in ROUTE_NAMES:
            new = "#" + ROUTE_NAMES[path]
        else:
            return m.group(0)
        return f'{m.group(1)}"{new}"'
    return re.sub(r'(href=)"([^"]*)"', href, html)


def capture(client, url):
    """Render a Flask page and split it into what the static shell needs."""
    html = client.get(url).get_data(as_text=True)
    title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
    main = re.search(r'<main class="([^"]*)">(.*)</main>', html, re.S)
    after = html[main.end():]
    scripts = []
    for attrs, code in re.findall(r"<script([^>]*)>(.*?)</script>", after, re.S):
        src = re.search(r'src="[^"]*/([\w.]+)"', attrs)
        if src:
            if src.group(1) in PAGE_JS:
                scripts.append({"src": src.group(1)})
        elif code.strip():
            scripts.append({"code": code})
    viewport = re.search(r'<meta name="viewport" content="([^"]*)"', html).group(1)
    return {"title": title, "main_class": main.group(1), "html": rewrite_links(main.group(2)),
            "scripts": scripts, "viewport": viewport if viewport == EDITOR_VIEWPORT else None}, html


def theme_css(css):
    """Follow the host's explicit light/dark choice as well as the OS setting."""
    m = re.search(r"@media \(prefers-color-scheme: dark\) \{\s*:root \{(.*?)\n  \}\n\}", css, re.S)
    tokens = m.group(1)
    replacement = ('@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]) {' + tokens +
                   '\n  }\n}\n:root[data-theme="dark"] {' + tokens + "\n}")
    return css[:m.start()] + replacement + css[m.end():]


STATIC_CSS = """
/* static build */
.topbar { top: env(safe-area-inset-top, 0px); }
body::before { content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 25; background: var(--bg); }
.py-status {
  position: fixed; z-index: 40; left: 50%; bottom: calc(16px + env(safe-area-inset-bottom, 0px)); transform: translateX(-50%);
  max-width: calc(100% - 32px); padding: 9px 14px; border-radius: 999px; font: 500 13px var(--sans);
  color: var(--text); background: var(--bg-raised); border: 1px solid var(--border); box-shadow: var(--shadow-md);
}
.server-tag { color: var(--muted); border-style: dashed; }
.server-note { margin: 0 0 16px; padding: 10px 14px; border-radius: var(--radius); background: var(--warn-soft); color: var(--text-2); font-size: 13px; }
"""

# Pure-Python wheels the kits need in the browser (Python 3.12, the Pyodide 0.26 interpreter):
#   pip download --no-deps --only-binary :all: --python-version 3.12 --platform any \
#       pytest==8.3.3 pluggy==1.5.0 iniconfig==2.0.0 packaging==24.1 translationstring==1.4 iso8601==2.1.0
# MarkupSafe (Mako) has no pure wheel on PyPI: zip markupsafe/__init__.py, _native.py and py.typed
# from its 3.0.2 sdist into markupsafe-3.0.2-py3-none-any.whl (it falls back to _native without
# the C speedups).
WHEELS = ["pytest", "pluggy", "iniconfig", "packaging", "translationstring", "iso8601", "markupsafe"]

SERVER_NOTE = ('<p class="server-note">This problem calls an HTTP API, so it only runs in the full app '
               '(<code>python app.py</code> on your machine). You can still read it, its tests and the editorial here.</p>')


def build(pyodide_dir, tzdata_wheel, out, codemirror_css, wheels_dir):
    out.mkdir(parents=True, exist_ok=True)
    (out / "data").mkdir(exist_ok=True)
    (out / "pyodide").mkdir(exist_ok=True)
    client = app.test_client()

    routes, anchors = {}, {}
    nav = {"track": "track", "core": "core", "problems": "problems", "quiz": "quiz", "progress": "progress", "plan": "plan", "google": "google", "stripe": "stripe", "bloomberg": "bloomberg",
           "system-design": "system-design", "role-prep": "role-prep", "reference": "reference",
           "python-qa": "python-qa", "playground": "playground", "drills": "drills", "kits": "kits", "debugging": "kits"}
    shell_html = None
    for url, name in ROUTE_NAMES.items():
        page, html = capture(client, url)
        page["nav"] = nav[name]
        routes[name] = page
        if name == "problems":
            shell_html = html
    for problem in ALL_PROBLEMS:
        page, _ = capture(client, f"/problem/{problem['id']}")
        page["nav"] = "problems"
        if server_only(problem):
            page["html"] = page["html"].replace('<div class="tabs"', SERVER_NOTE + '<div class="tabs"', 1)
        routes["p-" + problem["id"]] = page
    for kit in kits.KITS:
        if kit["browser"]:
            page, _ = capture(client, f"/kit/{kit['id']}")
            page["nav"] = "kits"
            routes["kit-" + kit["id"]] = page
    for section in SECTIONS:
        routes["drills-" + slug(section)] = {"same_as": "drills", "section": section}
    routes["drills-fast"] = {"same_as": "drills", "track": "fast", "nav": "drills"}

    # Server-only problems are labelled in the list.
    def label(m):
        return m.group(0) + ' <span class="tag server-tag">full app</span>'
    for problem in ALL_PROBLEMS:
        if server_only(problem):
            routes["problems"]["html"] = re.sub(
                r'(<tr data-id="%s".*?</a>)' % re.escape(problem["id"]), label, routes["problems"]["html"], count=1, flags=re.S)

    for name in ("reference", "python-qa", "plan", "google", "stripe", "bloomberg", "system-design", "role-prep", "core", "kits", "debugging"):
        for anchor in re.findall(r'id="([^"]+)"', routes[name]["html"]):
            anchors.setdefault(anchor, name)

    page_js = {name: (ROOT / "static" / name).read_text() for name in PAGE_JS}
    (out / "data" / "pages.json").write_text(json.dumps({"routes": routes, "anchors": anchors, "scripts": page_js}))

    keys = ("id", "entry", "mode", "tests", "parts", "starter", "solution", "steps", "compare", "structures")
    items = {p["id"]: {k: p[k] for k in keys if k in p} for p in ALL_PROBLEMS if not server_only(p)}
    items.update({d["id"]: {k: d[k] for k in keys if k in d} for d in DRILLS})
    (out / "data" / "content.json").write_text(json.dumps({"items": items}))

    # The problem text, only for "Download for your IDE" (export.py), loaded when first needed.
    meta_keys = ("title", "difficulty", "category", "stage", "tags", "description", "followups", "java_tip",
                 "editorial", "discussion", "discussion_answers", "needs_base_url")
    meta = {p["id"]: {k: p[k] for k in meta_keys if p.get(k) is not None} for p in ALL_PROBLEMS if not server_only(p)}
    for p in ALL_PROBLEMS:
        if p["id"] in meta and p.get("parts"):
            meta[p["id"]]["parts"] = [{"title": part.get("title", ""), "description": part.get("description", "")}
                                      for part in p["parts"]]
    # JavaScript numbers lose integers past 2**53, so tests holding one ship as an exact JSON string.
    for p in ALL_PROBLEMS:
        if p["id"] in meta and has_big_int(p["tests"]):
            meta[p["id"]]["tests_json"] = json.dumps(p["tests"])
    (out / "data" / "meta.json").write_text(json.dumps({"items": meta}))

    # Onsite kits: a .zip of each to download, and the files the in-browser workspace needs.
    (out / "data" / "kits").mkdir(exist_ok=True)
    for kit in kits.KITS:
        bundle = kits.browser_files(kit) if kit["browser"] else {"text": {}, "binary": {}}
        bundle["zip"] = base64.b64encode(kits.kit_zip(kit)).decode()
        (out / "data" / "kits" / f"{kit['id']}.json").write_text(json.dumps(bundle))
    found = {}
    for whl in sorted(Path(wheels_dir).glob("*.whl")):
        name = whl.name.split("-")[0].lower()
        if name in WHEELS:
            found[name] = base64.b64encode(whl.read_bytes()).decode()
    missing = [w for w in WHEELS if w not in found]
    if missing:
        sys.exit(f"--wheels is missing: {', '.join(missing)} (see WHEELS in {Path(__file__).name})")
    (out / "data" / "wheels.json").write_text(json.dumps(found))

    files = {Path(f).name: (ROOT / f).read_text() for f in PYTHON_FILES}
    tz = base64.b64encode(Path(tzdata_wheel).read_bytes()).decode()
    (out / "data" / "python.json").write_text(json.dumps({"files": files, "tzdata": tz}))

    for f in PYODIDE_FILES:
        shutil.copy(Path(pyodide_dir) / f, out / "pyodide" / f)
    # Hosts may not serve .zip files, so the standard library ships base64-encoded in JSON.
    stdlib = base64.b64encode((Path(pyodide_dir) / "python_stdlib.zip").read_bytes()).decode()
    (out / "pyodide" / "python_stdlib.json").write_text(json.dumps({"zip": stdlib}))
    shutil.copy(ROOT / "web" / "worker.js", out / "worker.js")

    header = rewrite_links(re.search(r'<header class="topbar">.*?</header>', shell_html, re.S).group(0))
    css = Path(codemirror_css).read_text() + theme_css((ROOT / "static" / "style.css").read_text()) + STATIC_CSS
    js = "\n".join(f"<script>\n{(ROOT / f).read_text()}\n</script>" for f in GLOBAL_JS)
    cdn = "\n".join(f'<script src="{u}"></script>' for u in CDN_SCRIPTS)
    fonts = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
             "&family=JetBrains+Mono:wght@400;500;600&display=swap")
    (out / "index.html").write_text(f"""<meta charset="utf-8">
<title>PyPractice</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{fonts}">
<style>
{css}
</style>
{header}
<main id="view" class="page"></main>
{cdn}
{js}
""")
    sizes = {p.relative_to(out).as_posix(): p.stat().st_size for p in out.rglob("*") if p.is_file()}
    total = sum(sizes.values())
    print(f"{len(routes)} pages, {len(items)} runnable items, {total / 1e6:.1f} MB in {out}")
    for name, size in sorted(sizes.items(), key=lambda kv: -kv[1])[:6]:
        print(f"  {size / 1e6:6.2f} MB  {name}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pyodide", required=True, help="unpacked pyodide npm package directory")
    ap.add_argument("--tzdata", required=True, help="tzdata wheel file")
    ap.add_argument("--codemirror-css", required=True, help="codemirror.css (lib/codemirror.css from the npm package)")
    ap.add_argument("--wheels", required=True, help="folder with the WHEELS listed in this file")
    ap.add_argument("--out", default=str(ROOT / "build" / "static"))
    args = ap.parse_args()
    build(args.pyodide, args.tzdata, Path(args.out), args.codemirror_css, args.wheels)
