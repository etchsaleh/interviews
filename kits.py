"""The onsite practice kits (onsite_kits/), for the app's Kits page.

Each kit can be downloaded as a .zip for your own IDE. The kits with "browser": True (the
Bug Squash kits except requests) can also be worked in the app: an editor for every file,
pytest, and the step debugger across the library's files. The browser build runs pytest in
Pyodide; the server build runs it in a subprocess on a temporary copy of the kit with your
edits applied.
"""
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "onsite_kits"
DEBUGGER = Path(__file__).with_name("debugger.py")

KITS = [
    {
        "id": "colander", "dir": "rep3_bug_squash_colander", "round": "Bug Squash",
        "title": "Colander: three user reports",
        "summary": "Colander 2.0, the validation and serialization library, with three planted bugs: "
                   "error aggregation, keys for nested list errors, serializing an empty list.",
        "sys_path": ["src"], "tests": ["tests"], "browser": True,
        "start": "19 failed, 500 passed", "browser_start": "19 failed, 500 passed",
        "browser_note": "",
        "open_first": ["README.md", "ISSUE.md"],
    },
    {
        "id": "streamjson", "dir": "rep4_bug_squash_streamjson", "round": "Bug Squash",
        "title": "streamjson: a Moshi-style JSON library",
        "summary": "A streaming JSON reader, writer and dataclass binder modelled on Moshi, with three "
                   "planted bugs: JSON paths after a nested object closes, leaving out null "
                   "properties, and dataclass defaults.",
        "sys_path": ["."], "tests": ["tests"], "browser": True,
        "start": "33 failed, 272 passed", "browser_start": "33 failed, 272 passed",
        "browser_note": "",
        "open_first": ["README.md", "ISSUE.md"],
    },
    {
        "id": "mako", "dir": "rep_bug_squash_mako_3bugs", "round": "Bug Squash",
        "title": "Mako: three user reports",
        "summary": "The Mako template engine with three bugs in unrelated subsystems: the def "
                   "compiler, template lookup and control lines.",
        "sys_path": ["."], "tests": ["test"], "browser": True,
        "browser_deselect": ["test/test_lru.py::LRUTest::testlru"],
        "start": "6 failed, 511 passed", "browser_start": "6 failed, 455 passed, 55 skipped",
        "browser_note": "55 tests are skipped in the browser: they need optional packages (Babel, "
                        "Beaker, dogpile.cache, lingua) that only the downloaded kit installs. The LRU "
                        "cache test doesn't run here either: it relies on a precise clock, which browsers "
                        "round. The 6 failing tests are the same.",
        "open_first": ["README.md", "ISSUE.md"],
    },
    {
        "id": "paykit", "dir": "rep2_bug_squash_paykit", "round": "Bug Squash",
        "title": "paykit: a payments toolkit with open issues",
        "summary": "A small payments library (HTTP client with retries, money and currency, webhooks, "
                   "ledger) with many failing tests. Choosing what to fix first is part of it.",
        "sys_path": ["."], "tests": ["tests"], "browser": True,
        "browser_ignore": ["tests/test_gateway.py"],
        "start": "10 failed, 9 passed", "browser_start": "7 failed, 7 passed",
        "browser_note": "The gateway client's tests (tests/test_gateway.py) start a local HTTP server, "
                        "which a browser can't, so they only run in the downloaded kit. The other "
                        "tests run here.",
        "open_first": ["README.md", "ISSUE.md"],
    },
    {
        "id": "requests", "dir": "rep5_bug_squash_requests", "round": "Bug Squash",
        "title": "requests: an upload that hangs after a redirect",
        "summary": "A copy of the requests HTTP library (2.34.2) with one planted bug: a POST whose "
                   "body is a file object hangs when the server answers 307. The test suite runs "
                   "offline against a local httpbin server.",
        "sys_path": ["src"], "tests": ["tests"], "browser": False,
        "start": "2 failed, 611 passed, 15 skipped, 4 deselected, 1 xfailed",
        "browser_note": "Its tests start a local HTTP server and the bug shows as a hanging request, "
                        "so it's download-only.",
        "open_first": ["README.md", "ISSUE.md"],
    },
    {
        "id": "bikemap", "dir": "int_m2_bikemap", "round": "Integration",
        "title": "BikeMap: ride to map integration",
        "summary": "Turn a GeoJSON ride into a rendered map and statistics through a local mock maps "
                   "API: 5 parts in SPEC.md, API reference in DOCS.md.",
        "sys_path": ["."], "tests": ["tests"], "browser": False,
        "start": "39 passed (part 1 is new code)",
        "browser_note": "Runs a local HTTP server, so it's download-only. The app's "
                        "BikeMap problem is the in-browser version.",
        "open_first": ["README.md", "SPEC.md"],
    },
]
BY_ID = {k["id"]: k for k in KITS}

SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".idea", "node_modules"}
BROWSER_SKIP_DIRS = SKIP_DIRS | {"doc", "docs", "examples", ".github"}
TEXT_LIMIT = 400_000  # bigger text files are kept as data, not opened in the editor


def kit_dir(kit):
    return ROOT / kit["dir"]


def _walk(base, skip_dirs):
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in skip_dirs and not d.endswith(".egg-info"))
        for name in sorted(filenames):
            if name == ".DS_Store" or name.endswith((".pyc", ".pyo")):
                continue
            path = Path(dirpath) / name
            yield path.relative_to(base).as_posix(), path


def kit_zip(kit):
    """The whole kit as a .zip (a folder named after the kit inside)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, path in _walk(kit_dir(kit), SKIP_DIRS):
            info = zipfile.ZipInfo(f"{kit['dir']}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if os.access(path, os.X_OK) else 0o644) << 16
            z.writestr(info, path.read_bytes())
    return buf.getvalue()


def browser_files(kit):
    """The files the in-app workspace needs: {"text": {path: str}, "binary": {path: base64}}."""
    text, binary = {}, {}
    for rel, path in _walk(kit_dir(kit), BROWSER_SKIP_DIRS):
        data = path.read_bytes()
        try:
            decoded = data.decode("utf-8")
        except UnicodeDecodeError:
            decoded = None
        if decoded is not None and len(data) <= TEXT_LIMIT and "\x00" not in decoded:
            text[rel] = decoded
        else:
            binary[rel] = base64.b64encode(data).decode()
    return {"text": text, "binary": binary}


def public(kit):
    """What the Kits page shows."""
    return {k: kit.get(k) for k in ("id", "dir", "round", "title", "summary", "browser", "start",
                                    "browser_start", "browser_note", "open_first", "tests", "sys_path",
                                    "browser_ignore", "browser_deselect")}


# --------------------------------------------------------------------------- server build
def _workdir(kit, edits):
    """A temporary copy of the kit with `edits` ({path: text}) applied. Returns (tmp, root)."""
    tmp = Path(tempfile.mkdtemp(prefix="practice_kit_"))
    root = tmp / kit["dir"]
    shutil.copytree(kit_dir(kit), root, ignore=shutil.ignore_patterns(*SKIP_DIRS, "*.pyc"))
    for rel, content in (edits or {}).items():
        target = (root / rel).resolve()
        if root.resolve() not in target.parents:
            continue  # only files inside the kit
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    shutil.copy(DEBUGGER, tmp / "debugger.py")
    return tmp, root


def run(kit, edits, spec, timeout=180):
    """Run debugger.py's `spec` (pytest run or debug) on a copy of the kit with `edits`."""
    import debugger

    tmp, root = _workdir(kit, edits)
    spec = {**spec, "root": str(root), "sys_path": kit["sys_path"]}
    try:
        proc = subprocess.run([sys.executable, "-I", "debugger.py"], input=json.dumps(spec), capture_output=True,
                              text=True, cwd=tmp, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Stopped after {timeout} s. Look for an infinite loop."}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(debugger.MARKER):
            return {"ok": True, **json.loads(line[len(debugger.MARKER):])}
    return {"ok": False, "error": (proc.stderr or proc.stdout or "pytest exited without results.").strip()[-4000:]}
