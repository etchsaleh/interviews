"""Predict-the-output quiz: functions, mutability, identity, scope."""

FC = "Functions & closures"
MC = "Mutability & copying"
IE = "Identity & equality"
SN = "Scope & names"

QUIZ = [
    # ---- Functions & closures ----
    {
        "id": "qa-mutable-default",
        "topic": FC,
        "code": ("def add(x, acc=[]):\n"
                 "    acc.append(x)\n"
                 "    return acc\n"
                 "add(1)\n"
                 "print(add(2))"),
        "output": "[1, 2]",
        "distractors": ["[2]", "[1]", "[2, 1]"],
        "explain": "Defaults are evaluated once, when `def` runs, so every call shares the same list. "
                   "Use `acc=None` and `if acc is None: acc = []` inside.",
    },
    {
        "id": "qa-default-snapshot",
        "topic": FC,
        "code": ("n = 5\n"
                 "def f(x=n):\n"
                 "    return x\n"
                 "n = 10\n"
                 "print(f())"),
        "output": "5",
        "distractors": ["10", "None", "NameError: name 'n' is not defined"],
        "explain": "The default value is computed once at definition time, when `n` was 5. "
                   "Rebinding `n` later doesn't touch it; read the global in the body if you want the live value.",
    },
    {
        "id": "qa-default-binds-loop-var",
        "topic": FC,
        "code": ("fns = [lambda x, i=i: x + i\n"
                 "       for i in range(3)]\n"
                 "print([f(10) for f in fns])"),
        "output": "[10, 11, 12]",
        "distractors": ["[12, 12, 12]", "[10, 10, 10]",
                        "TypeError: <lambda>() missing 1 required positional argument: 'i'"],
        "explain": "`i=i` copies the current loop value into a default at each lambda's creation, "
                   "so each closure keeps its own `i`. This is the standard fix for late binding "
                   "(or use `functools.partial`).",
    },
    {
        "id": "qa-args-kwargs-types",
        "topic": FC,
        "code": ("def f(*args, **kwargs):\n"
                 "    print(type(args).__name__, kwargs)\n"
                 "f(1, 2, a=3)"),
        "output": "tuple {'a': 3}",
        "distractors": ["list {'a': 3}", "list [('a', 3)]", "tuple (('a', 3),)"],
        "explain": "`*args` collects extra positionals into a tuple (not a list, unlike Java varargs arrays), "
                   "and `**kwargs` collects extra keywords into a dict.",
    },
    {
        "id": "qa-keyword-only",
        "topic": FC,
        "code": ("def f(a, *, b=0):\n"
                 "    return a + b\n"
                 "try:\n"
                 "    f(1, 2)\n"
                 "except TypeError as e:\n"
                 "    print(type(e).__name__)\n"
                 "print(f(1, b=2))"),
        "output": "TypeError\n3",
        "distractors": ["3\n3", "1\n3", "TypeError\nTypeError"],
        "explain": "Parameters after a bare `*` are keyword-only: `f(1, 2)` is a TypeError. "
                   "Use this for flags and options so call sites stay readable (`b=2`).",
    },
    {
        "id": "qa-nonlocal-counter",
        "topic": FC,
        "code": ("def make():\n"
                 "    n = 0\n"
                 "    def inc():\n"
                 "        nonlocal n\n"
                 "        n += 1\n"
                 "        return n\n"
                 "    return inc\n"
                 "c = make(); c()\n"
                 "print(c(), make()())"),
        "output": "2 1",
        "distractors": ["1 1", "2 2", "UnboundLocalError"],
        "explain": "`nonlocal` lets the inner function rebind the enclosing `n`, and each `make()` call creates "
                   "a fresh `n`. Without `nonlocal`, `n += 1` would raise UnboundLocalError.",
    },
    {
        "id": "qa-global-rebind",
        "topic": FC,
        "code": ("total = 1\n"
                 "def bump():\n"
                 "    global total\n"
                 "    total += 1\n"
                 "bump(); bump()\n"
                 "print(total)"),
        "output": "3",
        "distractors": ["1", "2", "UnboundLocalError"],
        "explain": "`global total` makes assignments inside the function rebind the module-level name. "
                   "Prefer returning a value (`total = bump(total)`) over mutating globals.",
    },
    {
        "id": "qa-kwargs-unpack",
        "topic": FC,
        "code": ("def f(a, b, c):\n"
                 "    return a, b, c\n"
                 "opts = {'c': 3, 'b': 2}\n"
                 "print(f(1, **opts))"),
        "output": "(1, 2, 3)",
        "distractors": ["(1, 3, 2)", "[1, 2, 3]", "TypeError: f() missing 1 required positional argument: 'c'"],
        "explain": "`**opts` passes dict entries as keyword arguments, matched by name, so dict order doesn't "
                   "matter. Returning `a, b, c` builds a tuple.",
    },
    # ---- Mutability & copying ----
    {
        "id": "qa-alias-append",
        "topic": MC,
        "code": ("a = [1, 2]\n"
                 "b = a\n"
                 "b.append(3)\n"
                 "print(a)"),
        "output": "[1, 2, 3]",
        "distractors": ["[1, 2]", "[3]", "[1, 2, [3]]"],
        "explain": "Assignment never copies: `a` and `b` name the same list. Copy explicitly with "
                   "`b = a.copy()` or `b = list(a)`.",
    },
    {
        "id": "qa-grid-multiply",
        "topic": MC,
        "code": ("grid = [[0] * 2] * 3\n"
                 "grid[0][0] = 1\n"
                 "print(grid)"),
        "output": "[[1, 0], [1, 0], [1, 0]]",
        "distractors": ["[[1, 0], [0, 0], [0, 0]]", "[[1, 1], [0, 0], [0, 0]]", "[[1, 1], [1, 1], [1, 1]]"],
        "explain": "`* 3` repeats a reference to the same inner list three times. "
                   "Build rows independently: `[[0] * 2 for _ in range(3)]`.",
    },
    {
        "id": "qa-copy-vs-deepcopy",
        "topic": MC,
        "code": ("import copy\n"
                 "a = [[1], [2]]\n"
                 "b = copy.copy(a)\n"
                 "c = copy.deepcopy(a)\n"
                 "a[0].append(9)\n"
                 "print(b, c)"),
        "output": "[[1, 9], [2]] [[1], [2]]",
        "distractors": ["[[1], [2]] [[1], [2]]", "[[1, 9], [2]] [[1, 9], [2]]", "[[1], [2]] [[1, 9], [2]]"],
        "explain": "A shallow copy makes a new outer list but shares the inner lists; `deepcopy` copies "
                   "recursively. Use `deepcopy` (or rebuild) for nested mutable data.",
    },
    {
        "id": "qa-iadd-vs-add",
        "topic": MC,
        "code": ("a = [1]\n"
                 "b = a\n"
                 "a += [2]\n"
                 "a = a + [3]\n"
                 "print(a, b)"),
        "output": "[1, 2, 3] [1, 2]",
        "distractors": ["[1, 2, 3] [1]", "[1, 2, 3] [1, 2, 3]", "[1, 3] [1, 2]"],
        "explain": "On a list, `+=` extends in place (so `b` sees it), while `a + [3]` builds a new list "
                   "and rebinds only `a`.",
    },
    {
        "id": "qa-tuple-iadd",
        "topic": MC,
        "code": ("t = ([1],)\n"
                 "try:\n"
                 "    t[0] += [2]\n"
                 "except TypeError as e:\n"
                 "    print(type(e).__name__, t)"),
        "output": "TypeError ([1, 2],)",
        "distractors": ["TypeError ([1],)", "([1, 2],)", "AttributeError ([1],)"],
        "explain": "`t[0] += [2]` first extends the list in place, then tries to assign back into the tuple "
                   "and fails, so you get both the mutation and the error. Use `t[0].append(2)` or `extend`.",
    },
    {
        "id": "qa-param-rebind",
        "topic": MC,
        "code": ("def f(xs):\n"
                 "    xs.append(0)\n"
                 "    xs = [9]\n"
                 "nums = [1]\n"
                 "f(nums)\n"
                 "print(nums)"),
        "output": "[1, 0]",
        "distractors": ["[1]", "[9]", "[9, 0]"],
        "explain": "The function gets a reference to the same list (like a Java object reference): mutating it "
                   "is visible to the caller, rebinding the parameter is not. Return the new value instead.",
    },
    {
        "id": "qa-str-method-returns",
        "topic": MC,
        "code": ("s = 'hello'\n"
                 "s.replace('h', 'j')\n"
                 "s.upper()\n"
                 "print(s)"),
        "output": "hello",
        "distractors": ["JELLO", "jello", "HELLO"],
        "explain": "Strings are immutable; `replace` and `upper` return new strings, which are discarded "
                   "here. Reassign: `s = s.replace('h', 'j').upper()`.",
    },
    {
        "id": "qa-fromkeys-shared",
        "topic": MC,
        "code": ("d = dict.fromkeys(['a', 'b'], [])\n"
                 "d['a'].append(1)\n"
                 "print(d)"),
        "output": "{'a': [1], 'b': [1]}",
        "distractors": ["{'a': [1], 'b': []}", "{'a': 1, 'b': []}", "{'a': [1]}"],
        "explain": "`fromkeys` uses the same value object for every key, so all keys share one list. "
                   "Use `{k: [] for k in keys}` or `defaultdict(list)`.",
    },
    # ---- Identity & equality ----
    {
        "id": "qa-is-vs-eq",
        "topic": IE,
        "code": ("a = [1, 2]\n"
                 "b = [1, 2]\n"
                 "print(a == b, a is b)"),
        "output": "True False",
        "distractors": ["False False", "True True", "False True"],
        "explain": "`==` compares values (like Java `equals`), `is` compares identity (like Java `==` on "
                   "references). Use `is` only for singletons like `None`.",
    },
    {
        "id": "qa-none-falsy-not-false",
        "topic": IE,
        "code": ("x = None\n"
                 "print(x is None, x == False, not x)"),
        "output": "True False True",
        "distractors": ["True True True", "True False False", "False False True"],
        "explain": "`None` is falsy but not equal to `False`. Test for it with `x is None`, not `== None` "
                   "or `not x` (which also catches 0, '' and []).",
    },
    {
        "id": "qa-float-sum",
        "topic": IE,
        "code": ("import math\n"
                 "s = 0.1 + 0.2\n"
                 "print(s == 0.3, math.isclose(s, 0.3))"),
        "output": "False True",
        "distractors": ["True True", "False False", "True False"],
        "explain": "Binary floats can't represent 0.1 exactly, so the sum is 0.30000000000000004. "
                   "Compare floats with `math.isclose`, or use `Decimal` for money.",
    },
    {
        "id": "qa-true-is-one",
        "topic": IE,
        "code": ("print(True == 1, True + True)\n"
                 "print({1: 'a', True: 'b'})"),
        "output": "True 2\n{1: 'b'}",
        "distractors": ["False 2\n{1: 'a', True: 'b'}", "True 2\n{1: 'a', True: 'b'}",
                        "TypeError: unsupported operand type(s) for +: 'bool' and 'bool'"],
        "explain": "`bool` is a subclass of `int`: `True == 1` and `hash(True) == hash(1)`, so they are the "
                   "same dict key (the first key is kept, the value updated). Don't mix bools and ints as keys.",
    },
    {
        "id": "qa-chained-comparison",
        "topic": IE,
        "code": ("x = 5\n"
                 "print(1 < x < 10, 10 > x > 6)\n"
                 "print(1 < 3 > 2)"),
        "output": "True False\nTrue",
        "distractors": ["True True\nFalse", "True False\nFalse",
                        "TypeError: '>' not supported between instances of 'bool' and 'int'"],
        "explain": "`a < b < c` means `a < b and b < c` (b evaluated once), not `(a < b) < c`. "
                   "Use it for range checks: `lo <= x < hi`.",
    },
    {
        "id": "qa-eq-without-hash",
        "topic": IE,
        "code": ("class P:\n"
                 "    def __init__(self, x): self.x = x\n"
                 "    def __eq__(self, o): return self.x == o.x\n"
                 "try:\n"
                 "    print({P(1)})\n"
                 "except TypeError as e:\n"
                 "    print(e)"),
        "output": "unhashable type: 'P'",
        "distractors": ["{P(1)}", "{<P object>}", "TypeError: P has no __hash__"],
        "explain": "Defining `__eq__` without `__hash__` sets `__hash__` to None, so instances can't go in "
                   "sets or be dict keys. Define `__hash__` too, or use `@dataclass(frozen=True)`.",
    },
    {
        "id": "qa-default-eq-identity",
        "topic": IE,
        "code": ("from dataclasses import dataclass\n"
                 "class A:\n"
                 "    def __init__(self, x): self.x = x\n"
                 "@dataclass\n"
                 "class D:\n"
                 "    x: int\n"
                 "print(A(1) == A(1), D(1) == D(1))"),
        "output": "False True",
        "distractors": ["True True", "False False", "True False"],
        "explain": "A plain class inherits identity-based `==` (like Java's default `equals`); `@dataclass` "
                   "generates a field-by-field `__eq__` for you.",
    },
    # ---- Scope & names ----
    {
        "id": "qa-unbound-local",
        "topic": SN,
        "code": ("count = 0\n"
                 "def bump():\n"
                 "    try:\n"
                 "        count += 1\n"
                 "    except NameError as e:\n"
                 "        print(type(e).__name__)\n"
                 "bump()\n"
                 "print(count)"),
        "output": "UnboundLocalError\n0",
        "distractors": ["1", "NameError\n0", "UnboundLocalError\n1"],
        "explain": "Assigning to `count` anywhere in the function makes it local for the whole body, so "
                   "reading it first fails (UnboundLocalError is a NameError subclass). Pass and return "
                   "the value, or declare `global`/`nonlocal`.",
    },
    {
        "id": "qa-comprehension-scope",
        "topic": SN,
        "code": ("x = 'outer'\n"
                 "ys = [x for x in range(3)]\n"
                 "print(x)"),
        "output": "outer",
        "distractors": ["2", "3", "[0, 1, 2]"],
        "explain": "Comprehensions have their own scope, so their loop variable doesn't leak "
                   "(it did in Python 2). A plain `for` loop, however, does rebind the outer name.",
    },
    {
        "id": "qa-loop-var-after-loop",
        "topic": SN,
        "code": ("for i in range(3):\n"
                 "    pass\n"
                 "print(i)"),
        "output": "2",
        "distractors": ["3", "NameError: name 'i' is not defined", "None"],
        "explain": "A `for` loop's variable lives on in the enclosing scope with its last value (no block "
                   "scope in Python), and there's no final increment past the end like in a Java `for`.",
    },
    {
        "id": "qa-for-else",
        "topic": SN,
        "code": ("for n in [1, 3, 5]:\n"
                 "    if n % 2 == 0:\n"
                 "        print('found', n)\n"
                 "        break\n"
                 "else:\n"
                 "    print('no even')"),
        "output": "no even",
        "distractors": ["found 1", "", "no even\nno even\nno even"],
        "explain": "A loop's `else` runs only when the loop finishes without `break`: think 'no break'. "
                   "It replaces a `found = False` flag; `next((n for n in xs if ...), None)` is another option.",
    },
    {
        "id": "qa-walrus",
        "topic": SN,
        "code": ("data = [4, 8, 15]\n"
                 "if (n := len(data)) > 2:\n"
                 "    print(f'{n} items')\n"
                 "print(n)"),
        "output": "3 items\n3",
        "distractors": ["True items\n3", "3 items\nNameError: name 'n' is not defined", "3 items\nTrue"],
        "explain": "`:=` assigns and returns the value, and the name stays bound in the enclosing scope. "
                   "Handy for `while (line := f.readline()):` or reusing a computed value in an `if`.",
    },
    {
        "id": "qa-shadow-builtin",
        "topic": SN,
        "code": ("list = [1, 2]\n"
                 "try:\n"
                 "    print(list('ab'))\n"
                 "except TypeError as e:\n"
                 "    print(e)"),
        "output": "'list' object is not callable",
        "distractors": ["['a', 'b']", "[1, 2]", "NameError: name 'list' is not defined"],
        "explain": "Builtins are just names, so assigning `list = ...` shadows the type for the rest of the "
                   "scope. Use names like `items`, `ids`, `max_len` instead of `list`, `id`, `max`.",
    },
    {
        "id": "qa-except-var-cleared",
        "topic": SN,
        "code": ("try:\n"
                 "    1 / 0\n"
                 "except ZeroDivisionError as e:\n"
                 "    pass\n"
                 "print('e' in globals())"),
        "output": "False",
        "distractors": ["True", "NameError: name 'e' is not defined", "division by zero"],
        "explain": "The `as e` name is deleted when the `except` block ends (to avoid reference cycles). "
                   "Assign it to another name inside the block if you need it later: `err = e`.",
    },
]
