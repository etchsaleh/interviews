import textwrap

import pytest

from complexity import analyze
from problems import BY_ID


def est(code, entry=None, mode="function"):
    r = analyze(textwrap.dedent(code), entry, mode)
    return r["time"], r["space"]


# (description, code, expected time, expected space)
CASES = [
    ("hash map lookups", """
        def two_sum(nums, target):
            seen = {}
            for i, n in enumerate(nums):
                if target - n in seen:
                    return [seen[target - n], i]
                seen[n] = i
        """, "O(n)", "O(n)"),
    ("nested loops", """
        def two_sum(nums, target):
            for i in range(len(nums)):
                for j in range(i + 1, len(nums)):
                    if nums[i] + nums[j] == target:
                        return [i, j]
        """, "O(n²)", "O(1)"),
    ("`in` on a list inside a loop", """
        def dedupe(items: list):
            out = []
            for x in items:
                if x not in out:
                    out.append(x)
            return out
        """, "O(n²)", "O(n)"),
    ("pop(0) in a BFS", """
        def bfs(graph, start):
            queue = [start]
            seen = {start}
            while queue:
                node = queue.pop(0)
                for nb in graph[node]:
                    if nb not in seen:
                        seen.add(nb)
                        queue.append(nb)
        """, "O(n²)", "O(n)"),
    ("deque BFS", """
        from collections import deque
        def bfs(graph, start):
            queue = deque([start])
            seen = {start}
            while queue:
                node = queue.popleft()
                for nb in graph[node]:
                    if nb not in seen:
                        seen.add(nb)
                        queue.append(nb)
        """, "O(n)", "O(n)"),
    ("string += in a loop", """
        def build(words):
            s = ""
            for w in words:
                s += w
            return s
        """, "O(n²)", "O(n)"),
    ("sorting inside a loop", """
        def f(nums):
            for x in nums:
                y = sorted(nums)
        """, "O(n² log n)", "O(n)"),
    ("binary search", """
        def search(nums, target):
            lo, hi = 0, len(nums) - 1
            while lo <= hi:
                mid = (lo + hi) // 2
                if nums[mid] == target:
                    return mid
                if nums[mid] < target:
                    lo = mid + 1
                else:
                    hi = mid - 1
            return -1
        """, "O(log n)", "O(1)"),
    ("naive recursion", """
        def fib(n):
            if n < 2:
                return n
            return fib(n - 1) + fib(n - 2)
        """, "O(2ⁿ)", "O(n)"),
    ("memoized with lru_cache", """
        from functools import lru_cache
        @lru_cache(maxsize=None)
        def fib(n):
            if n < 2:
                return n
            return fib(n - 1) + fib(n - 2)
        """, "O(n)", "O(n)"),
    ("memoized with a dict", """
        memo = {}
        def fib(n):
            if n in memo:
                return memo[n]
            memo[n] = n if n < 2 else fib(n - 1) + fib(n - 2)
            return memo[n]
        """, "O(n)", "O(n)"),
    ("merge sort", """
        def merge_sort(xs):
            if len(xs) <= 1:
                return xs
            mid = len(xs) // 2
            left, right = merge_sort(xs[:mid]), merge_sort(xs[mid:])
            out = []
            i = j = 0
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    out.append(left[i]); i += 1
                else:
                    out.append(right[j]); j += 1
            return out + left[i:] + right[j:]
        """, "O(n log n)", "O(n)"),
    ("tree recursion", """
        def depth(node):
            if node is None:
                return 0
            return 1 + max(depth(node.left), depth(node.right))
        """, "O(n)", "O(n)"),
    ("all pairs comprehension", """
        def pairs(xs):
            return [(a, b) for a in xs for b in xs]
        """, "O(n²)", "O(n²)"),
    ("constant-size inner loop", """
        def neighbours(grid):
            total = 0
            for row in range(len(grid)):
                for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    total += dr + dc
            return total
        """, "O(n)", "O(1)"),
    ("max of two values is O(1)", """
        def best(nums):
            cur = best = nums[0]
            for x in nums[1:]:
                cur = max(x, cur + x)
                best = max(best, cur)
            return best
        """, "O(n)", "O(n)"),
]


@pytest.mark.parametrize("desc,code,time,space", CASES, ids=[c[0] for c in CASES])
def test_estimates(desc, code, time, space):
    assert est(code) == (time, space)


def test_reasons_point_at_the_slow_line():
    r = analyze("def f(items: list):\n    for x in items:\n        if x in items:\n            pass\n")
    lines = {n["line"]: n["text"] for n in r["functions"][0]["notes"]}
    assert "`in` on a list" in lines[3]


def test_classes_report_each_method():
    r = analyze(BY_ID["lru-cache"]["solution"], "LRUCache", "class")
    assert r["time"] == "O(1)" and {f["name"] for f in r["functions"]} == {"LRUCache.get", "LRUCache.put"}


# The reference solutions of the classic problems match their editorial's stated complexity.
REFERENCE = {
    "two-sum": "O(n)", "valid-anagram": "O(n)", "valid-palindrome": "O(n)", "valid-parentheses": "O(n)",
    "binary-search": "O(log n)", "max-subarray": "O(n)", "group-anagrams": "O(n·k log k)", "product-except-self": "O(n)",
    "longest-substring": "O(n)", "merge-intervals": "O(n log n)", "climbing-stairs": "O(n)",
    "number-of-islands": "O(n·k)", "fewest-hops": "O(n)", "team-groups": "O(n)", "cache-hit-rate": "O(n)",
    "lru-cache": "O(1)", "ticket-queue": "O(log n)", "rate-limiter": "O(1)", "moving-average": "O(1)", "bank-accounts": "O(1)",
}


@pytest.mark.parametrize("pid,time", REFERENCE.items())
def test_reference_solutions_match_their_editorials(pid, time):
    p = BY_ID[pid]
    assert analyze(p["solution"], p["entry"], p.get("mode", "function"))["time"] == time


def test_every_reference_solution_analyzes_without_errors():
    for p in BY_ID.values():
        r = analyze(p["solution"], p["entry"], p.get("mode", "function"))
        assert "error" not in r, (p["id"], r)
        if "backtracking" not in p["tags"]:  # enumerating subsets is exponential by nature
            assert r["time"] != "O(2ⁿ)", p["id"]


def test_bad_code_is_reported_not_raised():
    assert "error" in analyze("def f(:\n")
