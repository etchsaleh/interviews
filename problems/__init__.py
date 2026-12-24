from problems.algorithms import PROBLEMS as ALGORITHMS
from problems.applied_ai import PROBLEMS as APPLIED_AI
from problems.editorials import EDITORIALS
from problems.editorials_applied_ai import PART_EDITORIALS as AI_EDITORIALS
from problems.editorials_multipart import PART_EDITORIALS as MP_EDITORIALS
from problems.editorials_realworld import PART_EDITORIALS as RW_EDITORIALS
from problems.editorial_extras_a import EXTRAS as EXTRAS_A
from problems.editorial_extras_b import EXTRAS as EXTRAS_B
from problems.editorial_extras_c import EXTRAS as EXTRAS_C
from problems.discussion_answers import DISCUSSION_ANSWERS
from problems.extra_tests import EXTRA_TESTS
from problems.steps import STEPS as PART_STEPS
from problems.api import PROBLEMS as API_PROBLEMS
from problems.focus import PROBLEMS as FOCUS
from problems.google_a import PROBLEMS as GOOGLE_A
from problems.google_b import PROBLEMS as GOOGLE_B
from problems.google_c import PROBLEMS as GOOGLE_C
from problems.google_d import PROBLEMS as GOOGLE_D
from problems.google_e import PROBLEMS as GOOGLE_E
from problems.google_f import PROBLEMS as GOOGLE_F
from problems.google_g import PROBLEMS as GOOGLE_G
from problems.google_h import PROBLEMS as GOOGLE_H
from problems.google_screen import PROBLEMS as GOOGLE_SCREEN
from problems.stripe_a import PROBLEMS as STRIPE_A
from problems.stripe_b import PROBLEMS as STRIPE_B
from problems.stripe_d import PROBLEMS as STRIPE_D
from problems.stripe_e import PROBLEMS as STRIPE_E
from problems.bloomberg import PROBLEMS as BLOOMBERG
from problems.bloomberg_b import PROBLEMS as BLOOMBERG_B
from problems.bloomberg_c import PROBLEMS as BLOOMBERG_C
from problems.bloomberg_d import PROBLEMS as BLOOMBERG_D
from problems.debug_tutorial import PROBLEMS as DEBUG_TUTORIAL
from problems.stripe_c import PROBLEMS as STRIPE_C
from problems.multipart import PROBLEMS as MULTIPART
from problems.patterns_a import PROBLEMS as PATTERNS_A
from problems.patterns_b import PROBLEMS as PATTERNS_B
from problems.patterns_c import PROBLEMS as PATTERNS_C
from problems.product import PROBLEMS as PRODUCT
from problems.levels_a import PROBLEMS as LEVELS_A
from problems.levels_b import PROBLEMS as LEVELS_B
from problems.realworld import PROBLEMS as REALWORLD
from problems.realworld_data import PROBLEMS as REALWORLD_DATA

# Display order: grounded, real-world work first (what practical coding rounds test), then classic DSA.
CATEGORY_ORDER = ["Real-world", "Multi-level", "Product Engineering", "Applied AI", "Multi-part", "Google L4", "Google Screen", "Stripe", "Bloomberg", "Patterns", "Graphs", "Queues", "Caching", "Python OOP", "Fundamentals", "APIs"]
CATEGORY_NOTES = {
    "Real-world": "grounded tasks from deployments: messy logs, CSV, nested JSON, configs, scheduling, inventory rules (start here)",
    "Multi-level": "one system extended over 4 levels in ~90 minutes, the progressive format many practical rounds use",
    "Product Engineering": "build a real product backend in stages: API, workflow, search, persistence, then an AI feature",
    "Applied AI": "LLM APIs, agents, RAG + evals and messy field data, as FDE / applied-AI rounds test them (multi-part)",
    "Stripe": "online-assessment style: a whole program that reads commands on stdin and prints results, built up over timed parts (HackerRank format), plus the live phone-screen questions and onsite practice problems (onsite coding, AI-assisted round, Integration round)",
    "Bloomberg": "phone-screen and onsite questions from 2025-2026 reports: classic LeetCode-style problems, often two in one slot, small class designs (caches, todo lists, grep), and follow-ups on streams, scale, rules left open, and optimal time and space",
    "Google L4": "45-minute algorithm rounds where follow-ups unlock as parts: design-a-structure, graphs, trees, DP, binary search on the answer",
    "Google Screen": "30-minute phone-screen questions reported in 2026: one well-defined function each, with an O(n) or O(n log n) target",
    "Patterns": "one classic problem per interview pattern (linked lists, trees, stacks, two pointers, binary search, backtracking, tries, design, DP), each with a detailed editorial",
    "Multi-part": "real question-bank prompts; each part unlocks when the previous one passes",
    "Graphs": "warm-up DSA: BFS/DFS, topological sort, Dijkstra, union-find",
    "Queues": "warm-up DSA: deque, heaps, sliding windows, simulations",
    "Caching": "warm-up DSA: LRU, TTL, memoizing slow calls",
    "Python OOP": "a class with a few methods — usually all you need",
    "Fundamentals": "warm-ups for Python fluency: dicts, strings, sorting, DP",
    "APIs": "refresher — GET/POST, params, reading JSON. Don't over-index here",
}

ALL_PROBLEMS = sorted(REALWORLD + REALWORLD_DATA + LEVELS_A + LEVELS_B + PRODUCT + APPLIED_AI + MULTIPART + GOOGLE_A + GOOGLE_B + GOOGLE_C + GOOGLE_D + GOOGLE_E + GOOGLE_F + GOOGLE_G + GOOGLE_H + GOOGLE_SCREEN + STRIPE_A + STRIPE_B + STRIPE_C + STRIPE_D + STRIPE_E + BLOOMBERG + BLOOMBERG_B + BLOOMBERG_C + BLOOMBERG_D + PATTERNS_A + PATTERNS_B + PATTERNS_C + ALGORITHMS + FOCUS + DEBUG_TUTORIAL + API_PROBLEMS, key=lambda p: CATEGORY_ORDER.index(p["category"]))
BY_ID = {p["id"]: p for p in ALL_PROBLEMS}
for problem_id, editorial in {**EDITORIALS, **AI_EDITORIALS, **MP_EDITORIALS, **RW_EDITORIALS}.items():
    BY_ID[problem_id]["editorial"] = editorial  # a string, or one string per part for multi-part problems


def _with_extras(editorial, extra):
    """Add How to spot it / Brute force (before the Idea), a Walkthrough (before the Steps) and
    Follow-ups (at the end). A multi-part editorial gets the first three in part 1."""
    parts = [editorial] if isinstance(editorial, str) else list(editorial)
    first = parts[0].lstrip("\n")
    first = f"**How to spot it:** {extra['spot']}\n\n**Brute force:** {extra['brute']}\n\n{first}"
    walk = f"**Walkthrough** {extra['walk']}\n\n"
    at = next((first.find(m) for m in ("**Steps:**", "**Complexity:**") if m in first), -1)
    first = first[:at] + walk + first[at:] if at >= 0 else f"{first.rstrip()}\n\n{walk}"
    parts[0] = first
    parts[-1] = f"{parts[-1].rstrip()}\n\n**Follow-ups:** {extra['follow']}\n"
    return parts[0] if isinstance(editorial, str) else parts


for problem_id, extra in {**EXTRAS_A, **EXTRAS_B, **EXTRAS_C}.items():
    BY_ID[problem_id]["editorial"] = _with_extras(BY_ID[problem_id]["editorial"], extra)
for problem_id, tests in EXTRA_TESTS.items():
    BY_ID[problem_id]["tests"].extend(tests)
for problem_id, answers in DISCUSSION_ANSWERS.items():
    assert len(answers) == len(BY_ID[problem_id]["discussion"]), problem_id
    BY_ID[problem_id]["discussion_answers"] = answers


for problem_id, steps in PART_STEPS.items():
    problem = BY_ID[problem_id]
    assert len(steps) == len(problem["parts"]), problem_id
    assert steps[-1][0] is None, f"{problem_id}: the last part's code is the final solution"
    problem["steps"] = [{"code": code if code is not None else problem["solution"], "note": note}
                        for code, note in steps]


assert len(BY_ID) == len(ALL_PROBLEMS), "duplicate problem ids"
