import pytest

from problems import ALL_PROBLEMS
from pythonic import review

# (rule, Java-style code that must be flagged, idiomatic code that must not be)
CASES = [
    ("range-len", "for i in range(len(xs)):\n    print(xs[i])\n", "for i, x in enumerate(xs):\n    print(i, x)\n"),
    ("dict-keys", "for k in d.keys():\n    print(k)\n", "for k in d:\n    print(k)\n"),
    ("dict-keys", "ok = k in d.keys()\n", "ok = k in d\n"),
    ("while-index", "i = 0\nwhile i < len(xs):\n    print(xs[i])\n    i += 1\n",
     "i = 0\nwhile i < len(xs):\n    i += step\n"),
    ("append-loop", "def f(xs):\n    out = []\n    for x in xs:\n        if x > 0:\n            out.append(x * 2)\n    return out\n",
     "def f(xs):\n    out = []\n    for x in xs:\n        out.append(x)\n        print(x)\n    return out\n"),
    ("mutable-default", "def f(items=[]):\n    return items\n", "def f(items=None):\n    return items or []\n"),
    ("mutable-default", "def f(seen=set()):\n    return seen\n", "def f(seen=frozenset()):\n    return seen\n"),
    ("camel-case", "def totalPrice(items):\n    return 0\n", "def total_price(items):\n    return 0\n"),
    ("camel-case", "maxValue = 3\n", "max_value = 3\n"),
    ("return-bool", "def f(x):\n    if x > 3:\n        return True\n    else:\n        return False\n",
     "def f(x):\n    return x > 3\n"),
    ("bool-ternary", "ok = True if x else False\n", "ok = bool(x)\n"),
    ("manual-count", "if k in d:\n    d[k] += 1\nelse:\n    d[k] = 1\n", "d[k] = d.get(k, 0) + 1\n"),
    ("len-test", "if len(xs) == 0:\n    pass\n", "if not xs:\n    pass\n"),
    ("none-compare", "if x == None:\n    pass\n", "if x is None:\n    pass\n"),
    ("bool-compare", "if done == True:\n    pass\n", "if done:\n    pass\n"),
    ("type-compare", "if type(x) == int:\n    pass\n", "if isinstance(x, int):\n    pass\n"),
    ("not-in", "if not k in d:\n    pass\n", "if k not in d:\n    pass\n"),
    ("str-concat-loop", "def f(ws):\n    s = ''\n    for w in ws:\n        s += w\n    return s\n",
     "def f(ws):\n    n = 0\n    for w in ws:\n        n += len(w)\n    return n\n"),
    ("str-plus", "msg = 'total: ' + str(n)\n", "msg = f'total: {n}'\n"),
    ("open-without-with", "data = open('f.txt').read()\n", "with open('f.txt') as f:\n    data = f.read()\n"),
    ("sorted-index", "low = sorted(xs)[0]\n", "low = min(xs)\n"),
    ("bare-except", "try:\n    x = 1\nexcept:\n    x = 2\n", "try:\n    x = 1\nexcept ValueError:\n    x = 2\n"),
    ("silent-except", "try:\n    x = 1\nexcept ValueError:\n    pass\n", "try:\n    x = 1\nexcept ValueError:\n    x = 0\n"),
    ("temp-swap", "t = a\na = b\nb = t\n", "a, b = b, a\n"),
    ("semicolon", "x = 1;\n", "x = 1\n"),
    ("paren-condition", "if (x > 1):\n    pass\n", "if x > 1:\n    pass\n"),
    ("paren-condition", "while (x > 1):\n    x -= 1\n", "while (x - 1) * 2 > 0:\n    x -= 1\n"),
    ("paren-condition", "if (a > 1):\n    pass\n", "if (a > 1\n        and b > 2):\n    pass\n"),
    ("getter-setter", "class A:\n    def get_name(self):\n        return self._name\n",
     "class A:\n    def label(self):\n        return self._name.title()\n"),
]


@pytest.mark.parametrize("rule,bad,good", CASES, ids=[f"{c[0]}-{i}" for i, c in enumerate(CASES)])
def test_rule_flags_java_style_and_accepts_idiomatic(rule, bad, good):
    assert rule in {h["rule"] for h in review(bad)}, review(bad)
    assert rule not in {h["rule"] for h in review(good)}, review(good)


def test_hints_have_line_numbers_and_suggestions():
    hints = review("x = 1\nfor i in range(len(xs)):\n    pass\n")
    assert hints[0]["line"] == 2 and hints[0]["suggestion"]


def test_names_from_the_starter_are_not_flagged():
    starter = "class Node:\n    def receiveMessage(self, fromNodeId, message):\n        pass\n"
    assert review(starter + "\n", starter=starter) == []


def test_long_lived_file_handles_on_objects_are_fine():
    code = "class Log:\n    def __init__(self, p):\n        self.f = open(p, 'a')\n"
    assert review(code) == []


def test_syntax_errors_give_no_hints():
    assert review("def f(:\n") == []


@pytest.mark.parametrize("problem", ALL_PROBLEMS, ids=lambda p: p["id"])
def test_reference_solutions_are_pythonic(problem):
    assert review(problem["solution"], problem["starter"]) == []
