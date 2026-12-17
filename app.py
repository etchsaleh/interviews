"""Python interview practice app.

Run:  python app.py   then open http://127.0.0.1:5000
"""
import re
import sys
from pathlib import Path

if sys.version_info < (3, 10):
    sys.exit(
        f"Python 3.10+ is required (you're running {sys.version.split()[0]}).\n"
        "On macOS the built-in python3 is 3.9. Install a newer one, e.g.:\n"
        "  brew install python@3.12\n"
        "  rm -rf .venv && python3.12 -m venv .venv && source .venv/bin/activate\n"
        "  pip install -r requirements.txt && python app.py"
    )

import markdown
from flask import Flask, abort, jsonify, redirect, render_template, request, url_for
from markupsafe import Markup

import mock_api
import mock_llm
from drills import DRILL_BY_ID, DRILLS, QUIZ, QUIZ_TOPICS, SECTIONS
from problems import ALL_PROBLEMS, BY_ID, CATEGORY_NOTES, CATEGORY_ORDER
from docfmt import example_tables
from runner import debug_solution, example_indices, run_solution
import export
import kits
import fast_track
import fde
from system_design import PROMPTS as DESIGN_PROMPTS
import core_patterns
import topics

app = Flask(__name__)
app.register_blueprint(mock_api.bp)
app.register_blueprint(mock_llm.bp)

HERE = Path(__file__).parent
# Minutes to aim for per difficulty - the real risk in the coding round is running out of time.
TARGET_MINUTES = {"Easy": 10, "Medium": 20, "Hard": 30}
PLAYGROUND = {"id": "playground", "entry": "", "tests": []}


@app.template_filter("md")
def render_markdown(text):
    return Markup(markdown.markdown(text, extensions=["fenced_code", "tables", "toc", "md_in_html"]))


def target_complexity(problem):
    """The editorial's stated complexity ("O(n) time, O(n) space."), for comparison."""
    editorial = problem.get("editorial")
    m = re.search(r"\*\*Complexity:\*\*\s*(.+?)(?:\n\s*\n|$)", editorial, re.S) if isinstance(editorial, str) else None
    return " ".join(m.group(1).replace("`", "").split()) if m else None


def mock_base_url():
    return request.host_url.rstrip("/") + "/mock"


def public_view(problem):
    """The parts of a problem the browser needs (no solution, no validator)."""
    examples = example_indices(problem)
    return {
        "id": problem["id"],
        "title": problem["title"],
        "difficulty": problem["difficulty"],
        "category": problem["category"],
        "stage": problem.get("stage"),
        "tags": problem["tags"],
        "description": problem["description"],
        "needs_base_url": problem.get("needs_base_url", False),
        "java_tip": problem["java_tip"],
        "starter": problem["starter"],
        "followups": problem.get("followups", []),
        "editorial": problem.get("editorial"),
        "target_minutes": problem.get("target_minutes", TARGET_MINUTES[problem["difficulty"]]),
        "target_complexity": target_complexity(problem),
        "mode": problem.get("mode", "function"),
        "parts": problem.get("parts", []),
        "discussion": problem.get("discussion", []),
        "discussion_answers": problem.get("discussion_answers", []),
        "structures": problem.get("structures"),
        "tests": [
            {"input": {"generated": t["gen"]} if "gen" in t else t["args"],
             "expected": t.get("expected"), "expected_label": t.get("expected_label"),
             "part": t.get("part", 1), "label": t.get("label"), "time_limit_ms": t.get("time_limit_ms"),
             "example": i in examples}
            for i, t in enumerate(problem["tests"])
        ],
    }


@app.get("/")
def index():
    categories = {c: [p for p in ALL_PROBLEMS if p["category"] == c] for c in CATEGORY_ORDER}
    problem_topics = {p["id"]: topics.problem_topics(p) for p in ALL_PROBLEMS}
    topic_list = topics.view(lambda pid: url_for("core_page") + "#core-" + pid)
    counts = {t["id"]: sum(t["id"] in ts for ts in problem_topics.values()) for t in topic_list}
    return render_template("index.html", categories=categories, notes=CATEGORY_NOTES, targets=TARGET_MINUTES,
                           problem_topics=problem_topics, topics=topic_list, topic_counts=counts,
                           http_href=url_for("reference") + "#25-http-with-requests")


@app.get("/problem/<problem_id>")
def problem_page(problem_id):
    problem = BY_ID.get(problem_id) or abort(404)
    ids = [p["id"] for p in ALL_PROBLEMS]
    idx = ids.index(problem_id)
    return render_template(
        "problem.html",
        problem=public_view(problem),
        prev_id=ids[idx - 1] if idx > 0 else None,
        next_id=ids[idx + 1] if idx + 1 < len(ids) else None,
        base_url=mock_base_url(),
    )


def problem_meta(problem):
    return {"id": problem["id"], "title": problem["title"], "category": problem["category"],
            "tags": problem["tags"], "difficulty": problem["difficulty"], "parts": len(problem.get("parts", [])),
            "target": problem.get("target_minutes", TARGET_MINUTES[problem["difficulty"]]) * 60}


# A prompt's example line, "`call(...)` → `result`", shown as a code block instead.
EXAMPLE_LINE = re.compile(r"^`([^`\n]+)`\s*(?:\n\s*)?→\s*`([^`\n]+)`\s*$", re.M)


def drill_view(drill):
    """A drill without its solution, prompt pre-rendered."""
    prompt = EXAMPLE_LINE.sub(lambda m: f"```python\n{m[1]}\n# → {m[2]}\n```", drill["prompt"])
    return {"id": drill["id"], "section": drill["section"], "ref": drill["ref"], "title": drill["title"],
            "prompt": str(render_markdown(prompt)), "starter": drill["starter"], "entry": drill["entry"],
            "target_s": drill["target_s"], "kind": drill["kind"]}


@app.get("/drills")
def drills_page():
    return render_template("drills.html", drills=[drill_view(d) for d in DRILLS], sections=SECTIONS,
                           fast_sections=fast_track.DRILL_SECTIONS, fast_per_day=fast_track.DRILLS_PER_DAY)


@app.get("/quiz")
def quiz_page():
    items = [{**q, "explain": str(render_markdown(q["explain"]))} for q in QUIZ]
    return render_template("quiz.html", quiz=items, topics=QUIZ_TOPICS)


@app.get("/progress")
def progress_page():
    return render_template(
        "progress.html",
        problems=[problem_meta(p) for p in ALL_PROBLEMS], categories=CATEGORY_ORDER,
        drills=[{"id": d["id"], "title": d["title"], "section": d["section"]} for d in DRILLS],
        sections=list(SECTIONS), quiz=[{"id": q["id"], "topic": q["topic"]} for q in QUIZ], topics=QUIZ_TOPICS,
    )


@app.get("/guide")
def guide():
    return redirect(url_for("reference") + "#24-syntax-for-java-developers")


@app.get("/reference")
def reference():
    reference_md = example_tables((HERE / "PYTHON_REFERENCE.md").read_text(encoding="utf-8"))
    return render_template("guide.html", guide_md=reference_md, page_title="Python Reference")


@app.get("/debugging")
def debugging_page():
    return render_template("guide.html", guide_md=(HERE / "DEBUGGING.md").read_text(encoding="utf-8"),
                           page_title="Debugging Python")


@app.get("/track")
def track_page():
    def minutes(pid):
        return BY_ID[pid].get("target_minutes", TARGET_MINUTES[BY_ID[pid]["difficulty"]])
    tracks, used = {}, set()
    for loop, track in fast_track.TRACKS.items():
        ranked = list(track["priority"]) + [(track["mock"], 5, "mock round"), (track["short_mock"], 5, "mock round")]
        info = {}
        for rank, (pid, phase, focus) in enumerate(ranked):
            info.setdefault(pid, {"phase": phase, "focus": focus, "rank": rank})
            used.add(pid)
        tracks[loop] = {"priority": [pid for pid, _, _ in track["priority"]], "info": info,
                        "mock": track["mock"], "short_mock": track["short_mock"], "label": fast_track.LOOPS[loop]}
    problems = {pid: {"title": BY_ID[pid]["title"], "difficulty": BY_ID[pid]["difficulty"], "minutes": minutes(pid)}
                for pid in sorted(used)}
    data = {"problems": problems, "tracks": tracks, "url": url_for("problem_page", problem_id="__ID__")}
    return render_template("track.html", data=data, reading=fast_track.READING, loops=fast_track.LOOPS,
                           days_choices=fast_track.DAYS_CHOICES, minutes_choices=fast_track.MINUTES_CHOICES)


@app.get("/core")
def core_page():
    patterns = []
    for p in core_patterns.PATTERNS:
        problems = [{"id": pid, "title": BY_ID[pid]["title"], "role": "anchor" if i == 0 else "transfer"}
                    for i, pid in enumerate([p["anchor"], *p["transfer"]])]
        patterns.append({**p, "problems": problems,
                         "template_html": str(render_markdown("```python\n" + p["template"].strip() + "\n```")),
                         "signals_html": [str(render_markdown(x)) for x in p["signals"]],
                         "gotcha_html": str(render_markdown(p["gotcha"])),
                         "intuition_html": str(render_markdown(p["intuition"])),
                         "recipe_html": [str(render_markdown(x)) for x in p["recipe"]]})
    names = {p["id"]: p["name"] for p in core_patterns.PATTERNS}
    data = {"patterns": [{"id": p["id"], "tier": p["tier"], "anchor": p["anchor"], "transfer": p["transfer"]}
                         for p in core_patterns.PATTERNS],
            "names": names, "spot": core_patterns.SPOT}
    topic_list = [t for t in topics.view(lambda pid: "#core-" + pid) if t["guide"]]
    return render_template("core.html", patterns=patterns, tiers=core_patterns.TIERS, data=data, topics=topic_list,
                           total_solves=sum(len(p["solves"]) for p in core_patterns.PATTERNS))


@app.get("/plan")
def plan():
    return render_template(
        "plan.html",
        plan_md=(HERE / "STUDY_PLAN.md").read_text(encoding="utf-8"),
        categories={c: [p["id"] for p in ALL_PROBLEMS if p["category"] == c] for c in CATEGORY_ORDER},
    )


STRIPE_STAGES = [
    {"id": "oa", "title": "Online assessment", "meta": "HackerRank · about 60 minutes · one problem in 3–4 parts",
     "blurb": "Scored by hidden tests. Every part's statement is visible from the start.",
     "has": lambda p: not p.get("stage")},
    {"id": "phone", "title": "Phone screen", "meta": "Live · 45–60 minutes · parts revealed one at a time",
     "blurb": "No test runner: you test on the examples while the interviewer watches.",
     "has": lambda p: p.get("stage", "").startswith("Phone")},
    {"id": "onsite", "title": "Virtual onsite", "meta": "About 5 hours · five rounds, on your own machine",
     "blurb": "Design, Bug Squash, AI-enabled programming, Integration, Experience & goals.",
     "has": lambda p: p.get("stage", "").startswith("Onsite")},
]


def stripe_stages():
    """STRIPE.md is split into stages by <!-- stage: id --> markers; each gets its problems and contents."""
    text = (HERE / "STRIPE.md").read_text(encoding="utf-8")
    chunks = dict(re.findall(r"<!-- stage: (\w+) -->\n(.*?)(?=<!-- stage: |\Z)", text, re.S))
    stripe = [p for p in ALL_PROBLEMS if p["category"] == "Stripe"]
    stages = []
    for stage in STRIPE_STAGES:
        body = chunks[stage["id"]]
        md = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "md_in_html"])
        html = md.convert(body)
        ids = [p["id"] for p in stripe if stage["has"](p)]
        order = {pid: i for i, pid in enumerate(dict.fromkeys(re.findall(r"\(/problem/([\w-]+)\)", body)))}
        ids.sort(key=lambda pid: order.get(pid, len(order)))
        stages.append({
            **{k: v for k, v in stage.items() if k != "has"},
            "html": Markup(html),
            "toc": [(t["id"], t["name"]) for t in md.toc_tokens],
            "problems": [BY_ID[pid] for pid in ids],
        })
    return stages


@app.get("/stripe")
def stripe_page():
    return render_template("stripe.html", stages=stripe_stages())


@app.get("/google")
def google_page():
    return render_template(
        "google.html",
        guide_md=(HERE / "GOOGLE.md").read_text(encoding="utf-8"),
        sets=[(label, [p["id"] for p in ALL_PROBLEMS if p["category"] == category])
              for label, category in (("Google Screen problems solved", "Google Screen"),
                                      ("Google L4 problems solved", "Google L4"))],
    )


@app.get("/system-design")
def system_design():
    return render_template(
        "system_design.html",
        guide_md=(HERE / "SYSTEM_DESIGN.md").read_text(encoding="utf-8"),
        prompts=DESIGN_PROMPTS,
        page_title="System Design",
        prompts_heading="8. Practice prompts",
        store_prefix="sd-",
        labels={
            "minutes": 45,
            "clarify": "Clarifying questions to ask",
            "requirements": "Requirements a good candidate would land on",
            "design": "One reasonable design",
            "tradeoffs": "Trade-offs to discuss",
            "placeholder": "Your clarifying questions, assumptions, requirements, components, trade-offs… (saved in this browser)",
        },
    )


@app.get("/fde")
def fde_page():
    return render_template(
        "system_design.html",
        guide_md=(HERE / "FDE.md").read_text(encoding="utf-8"),
        prompts=fde.SCENARIOS,
        page_title="Role Prep",
        prompts_heading=None,
        store_prefix="fde-",
        labels={**fde.LABELS, "placeholder": "What you'd say: questions, plan, recommendation… (saved in this browser)"},
    )


@app.get("/playground")
def playground():
    return render_template("playground.html", base_url=mock_base_url())


@app.post("/api/run")
def api_run():
    body = request.get_json(force=True)
    code = body.get("code", "")
    if body.get("id") == "playground":
        return jsonify(run_solution(PLAYGROUND, code))
    problem = BY_ID.get(body.get("id")) or DRILL_BY_ID.get(body.get("id")) or abort(404)
    upto = body.get("upto") if problem.get("parts") else None
    return jsonify(run_solution(problem, code, base_url=mock_base_url(), upto=upto,
                                examples_only=bool(body.get("examples_only")),
                                user_tests=body.get("user_tests") or None))


@app.post("/api/debug")
def api_debug():
    """Record one test for the step debugger (see debugger.py)."""
    body = request.get_json(force=True)
    problem = BY_ID.get(body.get("id")) or DRILL_BY_ID.get(body.get("id")) or abort(404)
    return jsonify(debug_solution(problem, body.get("code", ""), int(body.get("index", 0)),
                                  body.get("breakpoints") or {}, body.get("watches") or [], mock_base_url(),
                                  body.get("custom")))


@app.get("/api/solution/<problem_id>")
def api_solution(problem_id):
    problem = BY_ID.get(problem_id) or DRILL_BY_ID.get(problem_id) or abort(404)
    return jsonify({"solution": problem["solution"]})


@app.get("/kits")
def kits_page():
    return render_template("kits.html", kits=[kits.public(k) for k in kits.KITS])


@app.get("/kit/<kit_id>")
def kit_page(kit_id):
    kit = kits.BY_ID.get(kit_id) or abort(404)
    if not kit["browser"]:
        abort(404)
    docs = []
    for name in reversed(kit["open_first"]):  # the issue (or spec) first, then the README
        path = kits.kit_dir(kit) / name
        if path.exists():
            docs.append((name, path.read_text(encoding="utf-8")))
    return render_template("kit.html", kit=kits.public(kit), docs=docs)


@app.get("/api/kit/<kit_id>/bundle")
def api_kit_bundle(kit_id):
    """The kit's files for the workspace, and the whole kit as a base64 .zip."""
    import base64

    kit = kits.BY_ID.get(kit_id) or abort(404)
    bundle = kits.browser_files(kit) if kit["browser"] else {"text": {}, "binary": {}}
    bundle["zip"] = base64.b64encode(kits.kit_zip(kit)).decode()
    return jsonify(bundle)


@app.post("/api/kit")
def api_kit():
    """pytest on a kit with your edits ({"cmd": "run", "args": [...]}), or record one test for the
    step debugger ({"cmd": "debug", "nodeid": ...})."""
    body = request.get_json(force=True)
    kit = kits.BY_ID.get(body.get("kit")) or abort(404)
    edits = body.get("edits") or {}
    if body.get("cmd") == "debug":
        spec = {"kind": "pytest_debug", "nodeid": body.get("nodeid", ""),
                "breakpoints": body.get("breakpoints") or {}, "watches": body.get("watches") or []}
    else:
        spec = {"kind": "pytest", "args": ["-q", "-rN", *(body.get("args") or kit["tests"])]}
    return jsonify(kits.run(kit, edits, spec))


@app.post("/api/export")
def api_export():
    """A problem (with your code), or every problem, as pytest folders for your IDE (export.py)."""
    import base64

    body = request.get_json(force=True)
    root = Path(__file__).resolve().parent
    harness_src = (root / "harness.py").read_text()
    helpers_src = (root / "practice_helpers.py").read_text()
    if body.get("all"):
        data = export.zip_bytes(export.all_files(ALL_PROBLEMS, body.get("codes") or {}, harness_src, helpers_src))
        name = "pypractice-problems.zip"
    else:
        problem = BY_ID.get(body.get("id")) or abort(404)
        if not export.exportable(problem):
            return jsonify({"ok": False, "error": "This problem is graded by custom code and can't be exported."})
        data = export.one_zip(problem, body.get("code"), harness_src, helpers_src)
        name = export.folder_name(problem) + ".zip"
    return jsonify({"ok": True, "name": name, "zip": base64.b64encode(data).decode()})


if __name__ == "__main__":
    # threaded=True matters: API problems call back into this same server while /api/run waits.
    app.run(host="127.0.0.1", port=5000, debug=True, threaded=True)
