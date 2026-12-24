import pytest
import requests

import re
from pathlib import Path

from problems import ALL_PROBLEMS, BY_ID
from runner import run_solution


@pytest.mark.parametrize("problem", ALL_PROBLEMS, ids=lambda p: p["id"])
def test_reference_solution_passes(problem, live_server):
    report = run_solution(problem, problem["solution"], base_url=f"{live_server}/mock")
    assert report["ok"], report.get("error")
    failed = [c for c in report["cases"] if not c["passed"]]
    assert not failed, failed


@pytest.mark.parametrize("problem", ALL_PROBLEMS, ids=lambda p: p["id"])
def test_starter_code_does_not_pass(problem, live_server):
    report = run_solution(problem, problem["starter"], base_url=f"{live_server}/mock")
    assert report["ok"], report.get("error")
    assert report["passed"] < report["total"]


def test_syntax_error_is_reported():
    problem = BY_ID["two-sum"]
    report = run_solution(problem, "def two_sum(nums, target)\n    return []\n")
    assert not report["ok"]
    assert "SyntaxError" in report["error"]


def test_runtime_error_shows_user_traceback():
    problem = BY_ID["two-sum"]
    report = run_solution(problem, "def two_sum(nums, target):\n    return nums[99]\n")
    assert report["ok"]
    assert report["passed"] == 0
    assert "IndexError" in report["cases"][0]["error"]
    assert "harness.py" not in report["cases"][0]["error"]


def test_print_output_is_captured():
    problem = BY_ID["two-sum"]
    code = "def two_sum(nums, target):\n    print('debug', target)\n    return [0, 1]\n"
    report = run_solution(problem, code)
    assert report["cases"][0]["stdout"] == "debug 9\n"
    assert report["cases"][0]["passed"]


def test_infinite_loop_times_out_per_test():
    import time
    started = time.perf_counter()
    report = run_solution(BY_ID["two-sum"], "def two_sum(nums, target):\n    while True: pass\n")
    assert report["ok"]
    assert all("Time limit exceeded" in c["error"] for c in report["cases"])
    assert time.perf_counter() - started < 8


def test_except_exception_cannot_swallow_the_time_limit():
    code = "def two_sum(nums, target):\n    try:\n        while True: pass\n    except Exception:\n        return [0, 1]\n"
    report = run_solution(BY_ID["two-sum"], code)
    assert "Time limit exceeded" in report["cases"][0]["error"]


def test_pages_render(client):
    for path in ["/", "/reference", "/python-interview", "/plan", "/google", "/stripe", "/bloomberg", "/system-design", "/fde", "/playground", "/problem/two-sum",
                 "/problem/api-retry", "/problem/ttl-cache", "/problem/ai-agent-loop"]:
        resp = client.get(path)
        assert resp.status_code == 200, path
    assert client.get("/problem/nope").status_code == 404
    # The reference solution must never leak into the page itself (the editorial may quote snippets).
    page = client.get("/problem/two-sum").get_data(as_text=True)
    assert "seen = {}  # value -> index" not in page


def test_run_endpoint(live_server):
    resp = requests.post(f"{live_server}/api/run", json={"id": "api-user-email",
                         "code": "import requests\ndef get_user_email(base_url, user_id):\n"
                                 "    r = requests.get(f'{base_url}/users/{user_id}')\n"
                                 "    return r.json()['email'] if r.ok else None\n"})
    body = resp.json()
    assert body["passed"] == body["total"] >= 3


def test_playground(live_server):
    resp = requests.post(f"{live_server}/api/run", json={"id": "playground", "code": "print(7 // 2)"})
    assert resp.json()["stdout"] == "3\n"


def test_study_plan_links_point_to_real_problems():
    plan = (Path(__file__).resolve().parent.parent / "STUDY_PLAN.md").read_text()
    linked = set(re.findall(r"\(/problem/([\w-]+)\)", plan))
    assert linked, "plan should link to problems"
    assert linked <= set(BY_ID), linked - set(BY_ID)


def test_uncached_price_lookups_fail(live_server):
    naive = (
        "import requests\n"
        "def get_prices(base_url, skus, client_id):\n"
        "    return [requests.get(f'{base_url}/price/{s}', params={'client': client_id}).json()['price'] for s in skus]\n"
    )
    report = run_solution(BY_ID["cached-prices"], naive, base_url=f"{live_server}/mock")
    passed = [c["passed"] for c in report["cases"]]
    assert passed == [False, False, True]  # right prices but too many calls; empty list is trivially fine


def test_mock_index_lists_endpoints(client):
    for path in ["/mock", "/mock/"]:
        body = client.get(path).get_json()
        assert any(e["path"] == "/users" for e in body["endpoints"]), path


# ----------------------------------------------------------------- multi-part
MULTIPART = [p for p in ALL_PROBLEMS if p.get("parts")]


@pytest.mark.parametrize("problem", MULTIPART, ids=lambda p: p["id"])
def test_multipart_tests_are_numbered_by_part(problem):
    parts = {t["part"] for t in problem["tests"]}
    assert parts == set(range(1, len(problem["parts"]) + 1)), "every part needs tests"


def test_upto_runs_only_unlocked_parts():
    problem = BY_ID["mp-ip-iterator"]
    report = run_solution(problem, problem["solution"], upto=2)
    assert {c["part"] for c in report["cases"]} == {1, 2}
    assert report["passed"] == report["total"]


def test_counting_replies_by_number_fails_only_part_3():
    counting = """
class Node:
    def __init__(self, node_id, children, parent):
        self.node_id, self.children, self.parent = node_id, children, parent
        self.total = self.waiting = 0

    def sendAsyncMessage(self, node_id, message):
        pass

    def receiveMessage(self, fromNodeId, message):
        if message in ("count", "COUNT"):
            if not self.children:
                return self._done("1")
            self.total, self.waiting = 1, len(self.children)
            for c in self.children:
                self.sendAsyncMessage(c, "COUNT")
        else:
            self.total += int(message)
            self.waiting -= 1
            if self.waiting == 0:
                self._done(str(self.total))

    def _done(self, answer):
        if self.parent is None:
            print(answer)
        else:
            self.sendAsyncMessage(self.parent, answer)
"""
    report = run_solution(BY_ID["mp-cluster-messages"], counting)
    failed_parts = {c["part"] for c in report["cases"] if not c["passed"]}
    assert all(c["passed"] for c in report["cases"] if c["part"] == 1)
    assert 3 in failed_parts


def test_gpu_reference_matches_brute_force():
    import random

    ns = {}
    exec(BY_ID["mp-gpu-credits"]["solution"], ns)

    class Naive:
        def __init__(self):
            self.events = []

        def add_credit(self, cid, amount, t, exp):
            self.events.append((t, "add", amount, t + exp))

        def subtract(self, amount, t):
            self.events.append((t, "sub", amount, None))

        def get_balance(self, t):
            grants, debt = [], 0
            for ts, kind, amount, end in sorted(e for e in self.events if e[0] <= t):
                if kind == "add":
                    paid = min(debt, amount)
                    debt -= paid
                    grants.append([ts, end, amount - paid])
                else:
                    for g in sorted((g for g in grants if g[0] <= ts <= g[1]), key=lambda g: g[1]):
                        used = min(g[2], amount)
                        g[2] -= used
                        amount -= used
                    debt += amount
            active = [g for g in grants if g[0] <= t <= g[1]]
            balance = sum(g[2] for g in active) - debt
            return None if not active or balance < 0 else balance

    rng = random.Random(7)
    for _ in range(500):
        ref, naive = ns["GPUCredit"](), Naive()
        for t in rng.sample(range(60), rng.randint(1, 10)):
            if rng.random() < 0.5:
                args = (f"g{t}", rng.randint(0, 10), t, rng.randint(0, 25))
                ref.add_credit(*args)
                naive.add_credit(*args)
            else:
                args = (rng.randint(0, 12), t)
                ref.subtract(*args)
                naive.subtract(*args)
            q = rng.randint(0, 70)
            assert ref.get_balance(q) == naive.get_balance(q)
        for q in range(75):
            assert ref.get_balance(q) == naive.get_balance(q)


# ------------------------------------------------------------------ mock LLM
def _llm(live_server, body, headers=None):
    h = {"x-api-key": "sk-test", "anthropic-version": "2023-06-01"}
    h.update(headers or {})
    return requests.post(f"{live_server}/mock/llm/v1/messages", json=body, headers=h)


def test_mock_llm_validates_like_the_real_api(live_server):
    ok = {"model": "m", "max_tokens": 10, "messages": [{"role": "user", "content": "hi"}]}
    assert _llm(live_server, ok).status_code == 200
    assert _llm(live_server, ok, {"x-api-key": ""}).status_code == 401
    bad_role = dict(ok, messages=[{"role": "system", "content": "x"}, {"role": "user", "content": "hi"}])
    assert "top-level" in _llm(live_server, bad_role).json()["error"]["message"]
    no_alternation = dict(ok, messages=[{"role": "user", "content": "a"}, {"role": "user", "content": "b"}])
    assert _llm(live_server, no_alternation).status_code == 400
    orphan_result = dict(ok, messages=[{"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_x", "content": "r"}]}])
    assert _llm(live_server, orphan_result).status_code == 400


def test_mock_llm_response_shape(live_server):
    body = _llm(live_server, {"model": "m", "max_tokens": 10, "system": "S",
                              "messages": [{"role": "user", "content": "hi"}]}).json()
    assert body["type"] == "message" and body["stop_reason"] == "end_turn"
    assert "".join(b["text"] for b in body["content"] if b["type"] == "text") == "(S) Echo: hi"
    assert set(body["usage"]) == {"input_tokens", "output_tokens"}


def test_study_plan_and_fde_links_resolve(client):
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    for doc in ("STUDY_PLAN.md", "FDE.md", "STRIPE.md", "BLOOMBERG.md"):
        for pid in re.findall(r"\(/problem/([\w-]+)\)", (root / doc).read_text()):
            assert pid in BY_ID, (doc, pid)


def test_every_editorial_has_the_detailed_sections():
    for p in ALL_PROBLEMS:
        parts = [p["editorial"]] if isinstance(p["editorial"], str) else p["editorial"]
        first, last = parts[0], parts[-1]
        for section in ("**How to spot it:**", "**Brute force:**", "**Walkthrough**"):
            assert section in first, (p["id"], section)
        assert "**Follow-ups:**" in last, p["id"]
        assert first.index("**Walkthrough**") < first.index("**Steps:**"), p["id"]


def test_every_problem_has_an_editorial(client):
    missing = [p["id"] for p in ALL_PROBLEMS if not p.get("editorial")]
    assert not missing, missing
    for p in MULTIPART:
        assert isinstance(p["editorial"], list) and len(p["editorial"]) == len(p["parts"]), p["id"]
    page = client.get("/problem/rw-log-triage").get_data(as_text=True)
    assert page.count('class="part" data-part=') == 2 * 3  # each part's editorial is gated like the part itself
    page = client.get("/problem/two-sum").get_data(as_text=True)
    assert "Reveal editorial" in page and "Kadane" not in page


def test_every_problem_has_a_known_difficulty():
    assert {p["difficulty"] for p in ALL_PROBLEMS} <= {"Easy", "Medium", "Hard"}


# ------------------------------------------------------------ performance tests
def test_generated_tests_have_time_limits():
    for p in ALL_PROBLEMS:
        for t in p["tests"]:
            if "gen" in t:
                assert t.get("time_limit_ms"), (p["id"], t.get("label"))


def test_brute_force_fails_only_the_performance_test():
    brute = (
        "def two_sum(nums, target):\n"
        "    for i in range(len(nums)):\n"
        "        for j in range(i + 1, len(nums)):\n"
        "            if nums[i] + nums[j] == target:\n"
        "                return [i, j]\n"
    )
    report = run_solution(BY_ID["two-sum"], brute)
    failed = [c for c in report["cases"] if not c["passed"]]
    assert len(failed) == 1 and failed[0]["time_limit_ms"]
    assert "Time limit exceeded" in failed[0]["error"]


def test_linear_scan_fails_the_log_n_probe():
    report = run_solution(BY_ID["binary-search"], "def search(nums, target):\n    return nums.index(target) if target in nums else -1\n")
    failed = [c for c in report["cases"] if not c["passed"]]
    assert failed and all("O(n)" in c["error"] for c in failed)


def test_python_reference_examples_all_run():
    import subprocess, sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    proc = subprocess.run([sys.executable, "tools/check_reference.py"], cwd=root, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout[-2000:]


def test_python_interview_examples_all_run(client):
    import subprocess, sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    proc = subprocess.run([sys.executable, "tools/check_reference.py", "PYTHON_INTERVIEW.md"], cwd=root,
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout[-2000:]
    page = client.get("/python-interview").get_data(as_text=True)
    text = (root / "PYTHON_INTERVIEW.md").read_text(encoding="utf-8")
    assert page.count('<details class="qa">') == text.count('<details class="qa"') == 78
    assert "py-cheats-flask-fastapi-and-django" in page


def test_fast_track_page_and_ids(client):
    import fast_track
    from drills import SECTIONS
    assert set(fast_track.DRILL_SECTIONS) <= set(SECTIONS)
    for loop, track in fast_track.TRACKS.items():
        ids = fast_track.problem_ids(loop)
        assert set(ids) <= set(BY_ID) and track["short_mock"] in BY_ID
        assert len(set(ids)) == len(ids), loop
        assert {phase for _, phase, _ in track["priority"]} == {1, 2, 3, 4}
    page = client.get("/track").get_data(as_text=True)
    assert "Fast track" in page and "track-data" in page and "?track=fast" in page
    assert 'data-loop="practical"' in page and 'data-loop="algorithm"' in page


def test_every_discussion_question_has_a_sample_answer(client):
    for p in ALL_PROBLEMS:
        if p.get("discussion"):
            assert len(p["discussion_answers"]) == len(p["discussion"]), p["id"]
            assert all("```" in a or len(a.strip()) > 250 for a in p["discussion_answers"]), p["id"]
            assert not any("Look up:" in a or "://" in a for a in p["discussion_answers"]), p["id"]
    page = client.get("/problem/stripe-ledger").get_data(as_text=True)
    assert page.count('class="model-answer"') == 4
    page = client.get("/problem/g-course-plan").get_data(as_text=True)
    assert page.count('class="model-answer"') == 4


def test_system_design_hub_has_tabs_designs_and_prompt_anchors(client):
    from sd_designs import DESIGNS
    from system_design import PROMPTS
    html = client.get("/system-design").get_data(as_text=True)
    for stage in ("round", "cheat", "designs", "practice"):
        assert f'id="stage-{stage}"' in html
    for d in DESIGNS:
        assert f'id="design-{d["id"]}"' in html
        assert f'id="sd-arrow-{d["id"]}"' in html          # every design draws its diagram
        if d["prompt"]:
            assert any(p["id"] == d["prompt"] for p in PROMPTS)
    for p in PROMPTS:                                       # Bloomberg and others link to these
        assert f'id="sd-{p["id"]}"' in html
    ids = set(re.findall(r'id="([^"]+)"', html))
    for doc in ("BLOOMBERG.md", "GOOGLE.md"):
        text = (Path(__file__).parent.parent / doc).read_text(encoding="utf-8")
        for anchor in re.findall(r"\(/system-design#([\w-]+)\)", text):
            assert anchor in ids, (doc, anchor)


def test_system_design_diagrams_reference_known_nodes_and_fit():
    import sd_diagram
    from sd_designs import DESIGNS
    for d in DESIGNS:
        spec = d["diagram"]
        names = {n[0] for n in spec["nodes"]}
        for e in spec["edges"]:
            assert e[0] in names and e[1] in names, (d["id"], e)
        for _, _, _, kind, col, row in spec["nodes"]:
            assert kind in sd_diagram.KINDS
            cx, cy = sd_diagram._center(col, row)              # the whole box is inside the canvas
            w = sd_diagram.PAD * 2 + spec["cols"] * sd_diagram.CELL_W
            h = sd_diagram.PAD * 2 + spec["rows"] * sd_diagram.CELL_H
            assert sd_diagram.BOX_W / 2 <= cx <= w - sd_diagram.BOX_W / 2, (d["id"], col)
            assert sd_diagram.BOX_H / 2 <= cy <= h - sd_diagram.BOX_H / 2 - 7, (d["id"], row)
        steps = {e[2] for e in spec["edges"] if e[2]}
        covered = set()
        for num, _, _ in d["flows"]:                        # "1–4" covers 1, 2, 3 and 4
            lo, _, hi = num.partition("–")
            covered |= {str(i) for i in range(int(lo), int(hi or lo) + 1)}
        assert steps <= covered, (d["id"], steps - covered)  # each badge is explained below the diagram


def test_part_steps_pass_their_parts(live_server):
    """Each per-part solution passes every test up to its part (see problems/steps)."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
    import check_steps
    with_steps = [p for p in ALL_PROBLEMS if "steps" in p]
    assert with_steps
    failures = [f for p in with_steps for f in check_steps.check(p, f"{live_server}/mock")]
    assert not failures, failures
    for p in with_steps:
        assert len(p["steps"]) == len(p["parts"]) and p["steps"][-1]["code"] == p["solution"]
        assert all(s["note"].strip() for s in p["steps"])


def test_every_multi_part_problem_has_steps():
    """Revealing a multi-part solution walks through it part by part (the debugger tutorial is a
    guided exercise, not a solution build-up)."""
    missing = [p["id"] for p in ALL_PROBLEMS
               if len(p.get("parts") or []) > 1 and "steps" not in p and p["id"] != "debugger-tutorial"]
    assert not missing, missing


def test_solution_api_returns_steps(client):
    data = client.get("/api/solution/bb-cache-eviction").get_json()
    assert len(data["steps"]) == 3 and data["steps"][-1]["code"] == data["solution"]
    assert "steps" not in client.get("/api/solution/two-sum").get_json()
    html = client.get("/problem/bb-cache-eviction").get_data(as_text=True)
    assert 'data-tab="solution"' in html and "def _touch" not in html   # code only via the API
