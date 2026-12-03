import re
from pathlib import Path

import markdown
import pytest

from drills import DRILLS, QUIZ, SECTIONS
from problems import BY_ID
from runner import run_solution
from tools.check_content import check_drill, check_quiz

ROOT = Path(__file__).resolve().parent.parent
ANCHORS = set(re.findall(r'<h\d id="([^"]+)"', markdown.markdown(
    (ROOT / "PYTHON_REFERENCE.md").read_text(), extensions=["fenced_code", "tables", "toc", "md_in_html"])))


@pytest.mark.parametrize("drill", DRILLS, ids=lambda d: d["id"])
def test_drill(drill):
    assert check_drill(drill) == []
    assert drill["ref"] in ANCHORS, drill["ref"]


@pytest.mark.parametrize("item", QUIZ, ids=lambda q: q["id"])
def test_quiz_item(item):
    assert check_quiz(item) == []


def test_every_section_has_drills_and_links_to_the_reference():
    assert {d["section"] for d in DRILLS} == set(SECTIONS)
    assert set(SECTIONS.values()) <= ANCHORS
    assert len(DRILLS) >= 120 and len(QUIZ) >= 60


def test_pages(client):
    assert client.get("/guide").status_code == 302
    for path in ["/drills", "/quiz", "/progress"]:
        assert client.get(path).status_code == 200, path
    page = client.get("/drills").get_data(as_text=True)
    assert DRILLS[0]["title"] in page and DRILLS[0]["solution"] not in page


# ------------------------------------------------------------- interview mode
def test_examples_only_runs_just_the_examples():
    problem = BY_ID["rw-reconcile"]
    report = run_solution(problem, problem["solution"], upto=3, examples_only=True)
    assert report["passed"] == report["total"] == 6  # two per part
    assert all(c["time_limit_ms"] is None for c in report["cases"])


def test_user_tests_run_against_the_solution():
    problem = BY_ID["two-sum"]
    ok = run_solution(problem, problem["solution"], user_tests="assert two_sum([1, 2], 3) == [0, 1]\n")["user_tests"]
    assert ok["error"] is None and ok["asserts"] == 1
    assert ok["cases"] == [{"line": 1, "source": "assert two_sum([1, 2], 3) == [0, 1]", "kind": "assert",
                            "passed": True, "got": "[0, 1]", "expected": "[0, 1]"}]
    bad = run_solution(problem, problem["solution"], user_tests="print('hi')\nassert two_sum([1, 2], 3) == [1, 0], 'order'\n")
    bad = bad["user_tests"]
    assert bad["error"].startswith("line 2:") and bad["stdout"] == "hi\n"
    assert bad["cases"][0]["got"] == "[0, 1]" and bad["cases"][0]["passed"] is False
    loop = run_solution(problem, problem["solution"], user_tests="while True: pass\n")
    assert "longer than" in loop["user_tests"]["error"]


def test_user_tests_show_bare_expressions_and_errors():
    problem = BY_ID["two-sum"]
    report = run_solution(problem, problem["solution"], user_tests="two_sum([3, 3], 6)\nx = 1 / 0\n")["user_tests"]
    expr, crash = report["cases"]
    assert expr["kind"] == "expr" and expr["got"] == "[0, 1]"
    assert crash["kind"] == "stmt" and crash["passed"] is False and "ZeroDivisionError" in report["error"]


def test_structures_convert_lists_and_trees():
    reverse = BY_ID["reverse-linked-list"]
    report = run_solution(reverse, reverse["solution"],
                          user_tests="assert to_list(reverse_list(build_list([1, 2, 3]))) == [3, 2, 1]\n")
    assert report["passed"] == report["total"] and report["user_tests"]["error"] is None
    lca = BY_ID["lowest-common-ancestor"]
    assert run_solution(lca, lca["solution"])["passed"] == len(lca["tests"])
    cycle = BY_ID["linked-list-cycle"]
    report = run_solution(cycle, cycle["solution"], user_tests="assert has_cycle(build_list([1, 2], pos=0))\n")
    assert report["passed"] == report["total"] and report["user_tests"]["error"] is None


def test_run_report_includes_pythonic_hints():
    code = "def two_sum(nums, target):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n" \
           "            if nums[i] + nums[j] == target:\n                return [i, j]\n"
    report = run_solution(BY_ID["two-sum"], code)
    assert [h["rule"] for h in report["hints"]] == ["range-len"]  # range(i + 1, len(nums)) is fine
