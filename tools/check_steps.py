"""Check every per-part solution: step k must pass all tests of parts 1..k.

    python tools/check_steps.py [problem_id ...]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from problems import ALL_PROBLEMS  # noqa: E402
from runner import run_solution  # noqa: E402


def check(problem, base_url=None):
    """Failure messages for a problem's steps. base_url: the app's /mock root, for API problems."""
    failures = []
    for k, step in enumerate(problem["steps"], 1):
        report = run_solution(problem, step["code"], base_url=base_url, upto=k)
        cases = report.get("cases", [])
        bad = [c for c in cases if not c.get("passed")]
        if not report.get("ok") or bad or not cases or report.get("passed") != report.get("total"):
            detail = (({k: bad[0].get(k) for k in ("input", "expected", "actual", "error")} if bad else None)
                      or report.get("stderr") or "no cases")
            failures.append(f"{problem['id']} part {k}: {str(detail)[:300]}")
    return failures


if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    todo = [p for p in ALL_PROBLEMS if "steps" in p and (not wanted or p["id"] in wanted)]
    base_url = None
    if any(p.get("needs_base_url") for p in todo):       # serve the mock APIs, as the tests do
        import logging
        import threading
        from werkzeug.serving import make_server
        logging.getLogger("werkzeug").setLevel(logging.ERROR)
        from app import app
        server = make_server("127.0.0.1", 0, app, threaded=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base_url = f"http://127.0.0.1:{server.server_port}/mock"
    failures = [f for p in todo for f in check(p, base_url)]
    print(f"{len(todo)} problems, {sum(len(p['steps']) for p in todo)} steps, {len(failures)} failures")
    print("\n".join(failures))
    sys.exit(1 if failures else 0)
