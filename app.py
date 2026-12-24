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
from sd_designs import DESIGNS as SD_DESIGNS
import sd_diagram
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


@app.template_filter("mdi")
def render_markdown_inline(text):
    """Markdown for one line of text: no wrapping <p>."""
    html = markdown.markdown(text)
    if html.startswith("<p>") and html.endswith("</p>") and html.count("<p>") == 1:
        html = html[3:-4]
    return Markup(html)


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
        "has_steps": "steps" in problem,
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


def company_stages(doc, stage_defs, pool):
    """`doc` is split into stages by <!-- stage: id --> markers; each gets its problems and contents.
    A stage's problems are those in `pool` that its `has` test accepts (default: the ones its text
    links to), in the order its text first links them."""
    text = (HERE / doc).read_text(encoding="utf-8")
    chunks = dict(re.findall(r"<!-- stage: ([\w-]+) -->\n(.*?)(?=<!-- stage: |\Z)", text, re.S))
    stages = []
    for stage in stage_defs:
        body = chunks[stage["id"]]
        prefix = stage.get("id_prefix", "")
        md = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "md_in_html"], extension_configs={
            "toc": {"slugify": lambda value, sep: prefix + markdown.extensions.toc.slugify(value, sep)}})
        html = md.convert(body)
        order = {pid: i for i, pid in enumerate(dict.fromkeys(re.findall(r"\(/problem/([\w-]+)\)", body)))}
        has = stage.get("has", lambda p: p["id"] in order)
        ids = [p["id"] for p in pool if has(p)]
        ids.sort(key=lambda pid: order.get(pid, len(order)))
        stages.append({
            **{k: v for k, v in stage.items() if k not in ("has", "id_prefix")},
            "html": Markup(html),
            "toc": [(t["id"], t["name"]) for t in md.toc_tokens],
            "problems": [BY_ID[pid] for pid in ids],
        })
    return stages


def stripe_stages():
    stages = company_stages("STRIPE.md", STRIPE_STAGES, [p for p in ALL_PROBLEMS if p["category"] == "Stripe"])
    for st in stages:
        if st["id"] == "onsite":
            st["side_extra"] = Markup(
                f'<a href="{url_for("kits_page")}">Bug Squash kits</a> (Mako, Colander, streamjson, paykit, '
                f'requests) and the <a href="{url_for("problem_page", problem_id="debugger-tutorial")}">debugger '
                "tutorial</a>.")
    return stages


BLOOMBERG_STAGES = [
    {"id": "bb-phone", "id_prefix": "bb-phone-", "title": "Technical screen",
     "meta": "HackerRank · 90 minutes · 2 problems",
     "blurb": "Two open-ended coding problems with follow-ups: clarify, code, dry-run and test out loud; "
              "expect questions on concurrency, OOP, memory and your language too."},
    {"id": "bb-design", "id_prefix": "bb-design-", "title": "System design",
     "meta": "Day 2 · 60 minutes · HackerRank whiteboard",
     "blurb": "A design you built, then an open-ended problem about scale and reliability.",
     "card_note": "Design prompts, no coding problems"},
    {"id": "bb-leadership", "id_prefix": "bb-leadership-", "title": "Leadership & HR",
     "meta": "Day 3 · team lead, manager, HR · 30–45 minutes each",
     "blurb": "Technical and behavioural questions, STAR stories, why Bloomberg, then logistics.",
     "card_note": "Stories and questions to prepare"},
]


def bloomberg_stages():
    stages = company_stages("BLOOMBERG.md", BLOOMBERG_STAGES, ALL_PROBLEMS)
    design = url_for("system_design")
    for st in stages:
        if st["id"] == "bb-design":
            st["side_extra"] = Markup(
                f'Practise on the <a href="{design}">System Design</a> page: the two Bloomberg-style prompts '
                f'(<a href="{design}#sd-bb-market-data">live prices</a>, '
                f'<a href="{design}#sd-bb-price-alerts">price alerts</a>) and the ones listed in this tab.')
        elif st["id"] == "bb-leadership":
            st["side_extra"] = Markup(
                f'STAR stories and questions to ask: <a href="{url_for("fde_page")}">Role Prep</a>.')
    return stages


@app.get("/stripe")
def stripe_page():
    return render_template(
        "company.html", company="Stripe", storage_key="stripe:stage", stages=stripe_stages(),
        intro="Depending on the role and the recruiter, the first step is an online assessment, a phone "
              "screen, or both; then comes the virtual onsite. Each stage has its own format, its own "
              "reported questions and its own practice problems. Pick a stage.")


@app.get("/bloomberg")
def bloomberg_page():
    return render_template(
        "company.html", company="Bloomberg", storage_key="bloomberg:stage",
        stages=bloomberg_stages(),
        intro="Bloomberg's process: a recruiter call, then a 90-minute technical screen with two coding "
              "problems (the candidate guide splits the coding into a day-1 screen and a day-2 round; "
              "here they're one session), a system design round, and team lead, manager and HR "
              "interviews. Each stage below combines the guide with the questions reported in 2025 and "
              "2026. Pick a stage.")


PY_STAGES = [
    {"id": "py-discuss", "id_prefix": "py-discuss-", "title": "Technical discussion",
     "meta": "78 questions · answers hidden until you click",
     "blurb": "Fundamentals, collections, functions, OOP, generators, decorators, closures, the GIL and "
              "concurrency, DSA, practical Python, APIs, databases, testing, Git and backend.",
     "card_note": "Say the answer out loud, then compare"},
    {"id": "py-cheats", "id_prefix": "py-cheats-", "title": "Cheatsheets",
     "meta": "One screen per topic · for the night before",
     "blurb": "Basics, collections, functions, OOP, advanced Python, DSA, practical Python, GIL, threading, "
              "multiprocessing, async/await, APIs, and Flask / FastAPI / Django side by side.",
     "card_note": "Quick revision"},
]


@app.get("/python-interview")
def python_interview():
    stages = company_stages("PYTHON_INTERVIEW.md", PY_STAGES, [])
    for st in stages:
        st["side_extra"] = Markup(
            f'Longer treatment of each built-in: <a href="{url_for("reference")}">Python Reference</a>. '
            f'Bloomberg\'s language questions: <a href="{url_for("bloomberg_page")}'
            '#bb-phone-language-questions-to-have-answers-for">Bloomberg tab</a>.')
    return render_template(
        "company.html", company="Python Q&A", storage_key="pyqa:stage", stages=stages,
        intro="For the part of an interview that's a conversation, not code: Bloomberg's coding round asks "
              "about concurrency, OOP, memory and your language, and backend loops add APIs, databases, "
              "testing and Git. Practise answers in the first tab; revise from the second.")


@app.get("/google")
def google_page():
    return render_template(
        "google.html",
        guide_md=(HERE / "GOOGLE.md").read_text(encoding="utf-8"),
        sets=[(label, [p["id"] for p in ALL_PROBLEMS if p["category"] == category])
              for label, category in (("Google Screen problems solved", "Google Screen"),
                                      ("Google L4 problems solved", "Google L4"))],
    )


PROMPT_TITLES = {p["id"]: p["title"] for p in DESIGN_PROMPTS}


@app.get("/system-design")
def system_design():
    guide = company_stages("SYSTEM_DESIGN.md", [
        {"id": "round", "title": "The round", "meta": "Framework · 45 min",
         "blurb": "The five-step delivery framework, timings, what you're scored on, common mistakes.",
         "has": lambda p: False},
        {"id": "cheat", "title": "Cheat sheet", "meta": "Numbers · concepts · tech",
         "blurb": "Latency and capacity numbers, core concepts, key technologies, patterns, reliability, security, observability.",
         "has": lambda p: False},
    ], [])
    designs = [{**d, "svg": sd_diagram.render(d["diagram"], d["title"] + " architecture", d["id"]),
                "legend": sd_diagram.legend(d["diagram"]),
                "prompt_title": PROMPT_TITLES.get(d["prompt"])} for d in SD_DESIGNS]
    stages = guide + [
        {"id": "designs", "title": "Worked designs", "meta": f"{len(designs)} systems",
         "blurb": "Full answers: requirements, estimates, API, an architecture diagram, request flows, deep dives.",
         "toc": [("design-" + d["id"], d["title"]) for d in designs], "problems": []},
        {"id": "practice", "title": "Practice prompts", "meta": f"{len(DESIGN_PROMPTS)} timed mocks",
         "blurb": "Vague briefs on a 45-minute timer, with notes and reveals to compare against.",
         "toc": [("sd-" + p["id"], p["title"]) for p in DESIGN_PROMPTS], "problems": []},
    ]
    return render_template(
        "system_design_hub.html",
        stages=stages,
        designs=designs,
        prompts=DESIGN_PROMPTS,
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
    return jsonify({"solution": problem["solution"], **({"steps": problem["steps"]} if "steps" in problem else {})})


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
