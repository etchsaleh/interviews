"""Fluency drills (1–3 minute micro-exercises) and predict-the-output quiz items.

Drills are tiny function-mode problems, so the normal runner grades them. Each module in
this package defines `DRILLS` and/or `QUIZ`; this file collects them.

Drill:  {"id", "section", "ref" (Python Reference anchor), "title", "prompt" (markdown),
         "entry", "starter", "solution", "tests": [{"args", "expected", "label"?}],
         "target_s" (60 | 120 | 180: a floor for drills that need more thought than typing),
         "kind" ("write" | "fix"), optional "compare" / "mode"}
         The target a drill is timed against is worked out from its size (see `realistic_target`);
         the hand-set value survives as "effort_s".
         A "fix" drill's starter is buggy code to repair; its prompt says what it should do.
Quiz:   {"id", "topic", "code", "output" (exact stdout, checked by running the code),
         "distractors": [3 plausible wrong outputs], "explain" (markdown)}
"""
import difflib
import importlib
import pkgutil
import re

# Drill sections, in display order, each with the Python Reference section it practises.
SECTIONS = {
    "Built-ins & comprehensions": "2-built-in-functions-youll-use-constantly",
    "Strings": "3-strings",
    "Lists & tuples": "4-lists",
    "Dicts": "6-dictionaries",
    "Sets": "7-sets",
    "collections": "8-collections-the-upgraded-containers",
    "Sorting": "4-lists",
    "heapq & bisect": "9-heapq-always-get-the-smallest-next",
    "itertools & functools": "11-itertools-loops-you-dont-have-to-write",
    "Classes & dataclasses": "13-dataclasses-enum-and-type-hints",
    "Generators": "20-iterators-and-generators",
    "Dates & times": "16-dates-and-times-datetime",
    "Regex": "17-regular-expressions-re",
    "Files, CSV & JSON": "15-csv-and-json",
    "Numbers & Decimal": "18-numbers-math-statistics-decimal-random",
    "Errors & context managers": "19-errors-and-context-managers",
    "Fix the bug": "23-idioms-checklist",
    "Stripe OA speed": "sorting-real-records",
}
TARGETS = (60, 120, 180)

DRILLS, QUIZ = [], []
for info in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
    module = importlib.import_module(f"{__name__}.{info.name}")
    DRILLS += getattr(module, "DRILLS", [])
    QUIZ += getattr(module, "QUIZ", [])



def realistic_target(drill):
    """Seconds a fluent (not superhuman) candidate needs: read the prompt, think, type the answer.

    The clock starts when the drill appears, so reading counts: prose at ~210 words a minute,
    and for a fix drill the buggy code at ~15 characters a second. Typing is only what the
    answer adds to the starter, at ~2 characters a second (code typed while thinking). Rounded
    up to 30 s, at least 90 s and the drill's hand-set floor, at most 5 minutes.
    """
    words = len(re.sub(r"<[^>]+>", " ", drill["prompt"]).split())
    starter, solution = drill["starter"].splitlines(), drill["solution"].splitlines()
    ops = difflib.SequenceMatcher(None, starter, solution).get_opcodes()
    typed = sum(len(line.strip()) for tag, _, _, j1, j2 in ops if tag != "equal" for line in solution[j1:j2])
    fix = drill["kind"] == "fix"
    secs = words / 3.5 + (len(drill["starter"]) / 15 if fix else 0) + (30 if fix else 20) + max(typed, 20) / 2
    return int(min(300, max(90, drill["target_s"], 30 * -(-secs // 30))))


for _drill in DRILLS:
    _drill["effort_s"] = _drill["target_s"]
    _drill["target_s"] = realistic_target(_drill)

DRILLS.sort(key=lambda d: list(SECTIONS).index(d["section"]))
DRILL_BY_ID = {d["id"]: d for d in DRILLS}
QUIZ_BY_ID = {q["id"]: q for q in QUIZ}
QUIZ_TOPICS = sorted({q["topic"] for q in QUIZ})
assert len(DRILL_BY_ID) == len(DRILLS), "duplicate drill ids"
assert len(QUIZ_BY_ID) == len(QUIZ), "duplicate quiz ids"
