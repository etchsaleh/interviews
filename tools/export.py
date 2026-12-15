"""Export problems as folders to open in PyCharm or VS Code (see export.py for what's inside).

    python tools/export.py two-sum lru-cache          # into ./exported/
    python tools/export.py --all --out ~/practice      # every problem, by category
    python tools/export.py --list                      # the problem ids

API problems (they call the app's mock server) are exported too: start `python app.py` before
running their tests. Two problems are graded by custom Python code and can't be exported.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import export  # noqa: E402
from problems import ALL_PROBLEMS, BY_ID  # noqa: E402


def write(files, out):
    for rel, text in files.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="problem ids (see --list)")
    ap.add_argument("--all", action="store_true", help="export every problem")
    ap.add_argument("--list", action="store_true", help="print the problem ids and exit")
    ap.add_argument("--out", default="exported", help="output folder (default: ./exported)")
    args = ap.parse_args()
    if args.list:
        for p in ALL_PROBLEMS:
            note = "" if export.exportable(p) else "   (not exportable: custom grader)"
            print(f"{p['id']:40} {p['category']}{note}")
        return
    harness_src = (ROOT / "harness.py").read_text(encoding="utf-8")
    helpers_src = (ROOT / "practice_helpers.py").read_text(encoding="utf-8")
    out = Path(args.out).expanduser()
    if args.all:
        files = export.all_files(ALL_PROBLEMS, None, harness_src, helpers_src)
        write(files, out)
        print(f"Exported {len([f for f in files if f.endswith('/solution.py')])} problems to {out / 'pypractice-problems'}")
        return
    if not args.ids:
        ap.error("give problem ids, or --all")
    for pid in args.ids:
        problem = BY_ID.get(pid)
        if problem is None:
            sys.exit(f"Unknown problem id: {pid} (see --list)")
        if not export.exportable(problem):
            print(f"Skipped {pid}: it's graded by custom Python code, so it only runs in the app.")
            continue
        folder = out / export.folder_name(problem)
        if (folder / "solution.py").exists():
            print(f"Skipped {pid}: {folder} already exists (your solution.py would be overwritten).")
            continue
        write(export.problem_files(problem, None, harness_src, helpers_src), folder)
        print(f"Exported {pid} to {folder}")


if __name__ == "__main__":
    main()
