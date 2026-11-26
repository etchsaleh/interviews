"""Predict-the-output quiz items, set B: strings, dicts & sets, iterators,
numbers, classes, sorting. Each traps a habit carried over from Java."""

QUIZ = [
    # ---------------------------------------------------- Strings & slicing
    {
        "id": "qb-negative-step-slice",
        "topic": "Strings & slicing",
        "code": 's = "python"\nprint(s[-1], s[-3:])\nprint(s[::-2])',
        "output": "n hon\nnhy",
        "distractors": ["n hon\nnoh", "o hon\nnhy", "n tho\nnhy"],
        "explain": "`s[-1]` is the last char and `s[-3:]` the last three. A negative "
                   "step starts at the end: `s[::-2]` takes indices 5, 3, 1. "
                   "`s[::-1]` is the idiomatic reverse.",
    },
    {
        "id": "qb-slice-out-of-range",
        "topic": "Strings & slicing",
        "code": 's = "abc"\nprint(repr(s[5:10]), s[1:100])\n'
                'try:\n    s[5]\nexcept IndexError as e:\n'
                '    print(type(e).__name__, e)',
        "output": "'' bc\nIndexError string index out of range",
        "distractors": [
            "IndexError string index out of range",
            "None bc\nIndexError string index out of range",
            "'' bc\n''",
        ],
        "explain": "Slices clamp to the bounds and never raise, so `s[5:10]` is `''`; "
                   "only single-index access raises. Handy for `s[:n]` truncation "
                   "without a length check.",
    },
    {
        "id": "qb-split-vs-split-space",
        "topic": "Strings & slicing",
        "code": 's = " a  b "\nprint(s.split())\nprint(s.split(" "))',
        "output": "['a', 'b']\n['', 'a', '', 'b', '']",
        "distractors": [
            "['a', 'b']\n['a', 'b']",
            "['', 'a', '', 'b', '']\n['a', 'b']",
            "['a', 'b']\n['a', '', 'b']",
        ],
        "explain": "`split()` with no argument splits on runs of whitespace and drops "
                   "empty edges; `split(\" \")` splits on every single space, like "
                   "Java's `split(\" \", -1)`. Use bare `split()` for words.",
    },
    {
        "id": "qb-join-non-strings",
        "topic": "Strings & slicing",
        "code": 'nums = [1, 2, 3]\ntry:\n    print(",".join(nums))\n'
                'except TypeError as e:\n    print(type(e).__name__, e)\n'
                'print(",".join(map(str, nums)))',
        "output": "TypeError sequence item 0: expected str instance, int found\n1,2,3",
        "distractors": [
            "1,2,3\n1,2,3",
            "[1, 2, 3]\n1,2,3",
            "TypeError can only concatenate str (not \"int\") to str\n1,2,3",
        ],
        "explain": "`str.join` accepts only strings and never calls `str()` for you. "
                   "Convert first: `\",\".join(map(str, nums))`.",
    },
    {
        "id": "qb-str-times-int",
        "topic": "Strings & slicing",
        "code": 'print("ab" * 3, repr("x" * 0), repr("x" * -2))\n'
                'print("-" * 3 + "|")',
        "output": "ababab '' ''\n---|",
        "distractors": [
            "ababab '' ValueError",
            "TypeError: can't multiply sequence by int",
            "ab3 '' ''\n-3|",
        ],
        "explain": "Sequences repeat with `*`; zero or negative counts give an empty "
                   "string rather than an error. `\"-\" * 40` is the idiom for a "
                   "divider line.",
    },
    # --------------------------------------------------------- Dicts & sets
    {
        "id": "qb-dict-insertion-order",
        "topic": "Dicts & sets",
        "code": 'd = {"b": 1, "a": 2}\nd["c"] = 3\nd["b"] = 9\nprint(list(d))',
        "output": "['b', 'a', 'c']",
        "distractors": ["['a', 'b', 'c']", "['a', 'c', 'b']", "['c', 'b', 'a']"],
        "explain": "Dicts keep insertion order (guaranteed since 3.7), like Java's "
                   "`LinkedHashMap`, and reassigning an existing key keeps its "
                   "original position. Use `sorted(d)` when you need key order.",
    },
    {
        "id": "qb-dict-views-live",
        "topic": "Dicts & sets",
        "code": 'd = {"a": 1}\nks = d.keys()\nd["b"] = 2\nprint(ks)\nprint(len(ks))',
        "output": "dict_keys(['a', 'b'])\n2",
        "distractors": ["dict_keys(['a'])\n1", "['a', 'b']\n2", "['a']\n1"],
        "explain": "`keys()`, `values()` and `items()` are live views of the dict, not "
                   "copies, like Java's `keySet()`. Take a snapshot with `list(d)` "
                   "if you need one (e.g. before deleting while looping).",
    },
    {
        "id": "qb-unhashable-key",
        "topic": "Dicts & sets",
        "code": 'print(type({}).__name__)\ntry:\n    d = {[1, 2]: "x"}\n'
                'except TypeError as e:\n    print(type(e).__name__, e)\n'
                'print({(1, 2): "x"})',
        "output": "dict\nTypeError unhashable type: 'list'\n{(1, 2): 'x'}",
        "distractors": [
            "set\nTypeError unhashable type: 'list'\n{(1, 2): 'x'}",
            "dict\n{[1, 2]: 'x'}\n{(1, 2): 'x'}",
            "set\n{[1, 2]: 'x'}\n{(1, 2): 'x'}",
        ],
        "explain": "`{}` is an empty dict; write `set()` for an empty set. Keys must "
                   "be hashable, and mutable lists are not: use a tuple (or "
                   "`frozenset`) as a composite key.",
    },
    {
        "id": "qb-dict-merge-order",
        "topic": "Dicts & sets",
        "code": 'a = {"x": 1, "y": 2}\nb = {"y": 20, "z": 3}\n'
                'print(a | b)\nprint(b | a)',
        "output": "{'x': 1, 'y': 20, 'z': 3}\n{'y': 2, 'z': 3, 'x': 1}",
        "distractors": [
            "{'x': 1, 'y': 20, 'z': 3}\n{'x': 1, 'y': 2, 'z': 3}",
            "{'x': 1, 'y': 2, 'z': 3}\n{'y': 20, 'z': 3, 'x': 1}",
            "TypeError unsupported operand type(s) for |: 'dict' and 'dict'",
        ],
        "explain": "In `a | b` (3.9+) the right side wins on clashes, but each key "
                   "keeps the position where it first appeared. `a.update(b)` / "
                   "`a |= b` do the same in place.",
    },
    {
        "id": "qb-setdefault-returns",
        "topic": "Dicts & sets",
        "code": 'd = {}\nd.setdefault("k", []).append(1)\n'
                'print(d.setdefault("k", [9]))\nprint(d)',
        "output": "[1]\n{'k': [1]}",
        "distractors": ["[9]\n{'k': [9]}", "None\n{'k': [1]}", "[1, 9]\n{'k': [1, 9]}"],
        "explain": "`setdefault` inserts the default only if the key is missing and "
                   "always returns the stored value, like Java's "
                   "`computeIfAbsent`. For grouping, `defaultdict(list)` is cleaner.",
    },
    # ----------------------------------------------- Iterators & generators
    {
        "id": "qb-generator-exhausted",
        "topic": "Iterators & generators",
        "code": "g = (x * x for x in range(3))\nprint(sum(g))\nprint(list(g))",
        "output": "5\n[]",
        "distractors": ["5\n[0, 1, 4]", "[0, 1, 4]\n[]", "5\nStopIteration"],
        "explain": "A generator is a one-shot iterator: `sum` consumed it, so the "
                   "second pass gets nothing (silently). Use a list if you need to "
                   "iterate twice, or recreate the generator.",
    },
    {
        "id": "qb-map-is-lazy",
        "topic": "Iterators & generators",
        "code": "nums = [1, 2, 3]\nm = map(lambda x: x * 10, nums)\n"
                "nums.append(4)\nprint(list(m))\nprint(list(m))",
        "output": "[10, 20, 30, 40]\n[]",
        "distractors": ["[10, 20, 30]\n[]", "[10, 20, 30, 40]\n[10, 20, 30, 40]",
                        "[10, 20, 30]\n[10, 20, 30]"],
        "explain": "`map`, `filter` and `zip` are lazy iterators, like a Java Stream: "
                   "nothing runs until consumed, so the appended 4 is seen, and "
                   "they are spent after one pass. Prefer a list comprehension.",
    },
    {
        "id": "qb-zip-truncates",
        "topic": "Iterators & generators",
        "code": 'print(list(zip("abc", [1, 2])))\ntry:\n'
                '    list(zip("abc", [1, 2], strict=True))\n'
                'except ValueError as e:\n    print(type(e).__name__, e)',
        "output": "[('a', 1), ('b', 2)]\n"
                  "ValueError zip() argument 2 is shorter than argument 1",
        "distractors": [
            "[('a', 1), ('b', 2), ('c', None)]\n"
            "ValueError zip() argument 2 is shorter than argument 1",
            "ValueError zip() argument 2 is shorter than argument 1",
            "[('a', 1), ('b', 2)]\n[('a', 1), ('b', 2)]",
        ],
        "explain": "`zip` silently stops at the shortest input. Pass `strict=True` "
                   "(3.10+) to fail loudly, or use `itertools.zip_longest` to pad "
                   "with a fill value.",
    },
    {
        "id": "qb-enumerate-start",
        "topic": "Iterators & generators",
        "code": 'for i, c in enumerate("xyz", start=1):\n    pass\n'
                'print(i, c)\nprint(list(enumerate("ab", 10)))',
        "output": "3 z\n[(10, 'a'), (11, 'b')]",
        "distractors": ["2 z\n[(10, 'a'), (11, 'b')]",
                        "3 z\n[(0, 'a'), (1, 'b')]",
                        "NameError: name 'i' is not defined"],
        "explain": "`start` only changes the first number, not where iteration "
                   "begins. Loop variables also survive the loop (no block scope), "
                   "holding the last values.",
    },
    {
        "id": "qb-iter-dict",
        "topic": "Iterators & generators",
        "code": 'd = {"a": 1, "b": 2}\nprint(list(d), next(iter(d)))\n'
                'print("a" in d, 1 in d)',
        "output": "['a', 'b'] a\nTrue False",
        "distractors": ["[('a', 1), ('b', 2)] ('a', 1)\nTrue False",
                        "['a', 'b'] a\nTrue True",
                        "[1, 2] 1\nFalse True"],
        "explain": "Iterating a dict yields its keys, and `in` tests keys only. Use "
                   "`d.items()` for pairs and `d.values()` (or `1 in d.values()`) "
                   "for values.",
    },
    # -------------------------------------------------------------- Numbers
    {
        "id": "qb-floor-div-negative",
        "topic": "Numbers",
        "code": "print(-7 // 2, -7 % 2)\nprint(7 // -2, 7 % -2)",
        "output": "-4 1\n-4 -1",
        "distractors": ["-3 -1\n-3 1", "-4 1\n-3 1", "-3 1\n-3 -1"],
        "explain": "`//` floors toward negative infinity (Java truncates toward "
                   "zero), and `%` takes the sign of the divisor, so "
                   "`a == (a // b) * b + a % b` holds. Use `math.fmod` for Java-"
                   "style remainders.",
    },
    {
        "id": "qb-round-half-even",
        "topic": "Numbers",
        "code": "print(round(0.5), round(1.5), round(2.5))\n"
                "print(round(2.675, 2))",
        "output": "0 2 2\n2.67",
        "distractors": ["1 2 3\n2.68", "0 2 2\n2.68", "1 2 3\n2.67"],
        "explain": "`round` uses banker's rounding (ties to even), and 2.675 is "
                   "really 2.67499... in binary. For money use "
                   "`Decimal(...).quantize(..., ROUND_HALF_UP)`.",
    },
    {
        "id": "qb-true-division-bools",
        "topic": "Numbers",
        "code": "print(7 / 7, 7 // 2, type(6 / 3).__name__)\n"
                "print(True + True, sum([True, False, True]))",
        "output": "1.0 3 float\n2 2",
        "distractors": ["1 3 int\n2 2", "1.0 3.5 float\nTrue 2",
                        "1.0 3 float\nTypeError"],
        "explain": "`/` always returns a float, even for ints that divide evenly; "
                   "`//` is integer division. `bool` is a subclass of `int`, so "
                   "`sum(flags)` counts the `True`s.",
    },
    {
        "id": "qb-big-ints",
        "topic": "Numbers",
        "code": "print(10 ** 20 + 1)\nprint(2 ** 64 // 2 ** 62, 10 ** 20 / 10 ** 18)",
        "output": "100000000000000000001\n4 100.0",
        "distractors": ["1e+20\n4 100.0", "7766279631452241921\n4 100.0",
                        "OverflowError: int too large\n4 100"],
        "explain": "Python ints are arbitrary precision (like `BigInteger`), so "
                   "nothing overflows. `/` still converts to float, so keep big "
                   "values exact with `//`.",
    },
    {
        "id": "qb-nan-not-equal",
        "topic": "Numbers",
        "code": 'n = float("nan")\nprint(n == n, n != n)\nprint(n in [n])',
        "output": "False True\nTrue",
        "distractors": ["True False\nTrue", "False True\nFalse",
                        "ValueError: could not convert string to float: 'nan'"],
        "explain": "NaN is unequal to everything, itself included, but `in` checks "
                   "identity before `==`, so the same object is found. Test with "
                   "`math.isnan(x)`.",
    },
    # -------------------------------------------------------------- Classes
    {
        "id": "qb-class-attr-shared",
        "topic": "Classes",
        "code": "class C:\n    items = []\na, b = C(), C()\n"
                "a.items.append(1)\nprint(b.items)\n"
                "a.items = [9]\nprint(b.items, C.items)",
        "output": "[1]\n[1] [1]",
        "distractors": ["[]\n[] []", "[1]\n[9] [9]", "[1]\n[1] [9]"],
        "explain": "`items` is one class attribute shared by every instance (like a "
                   "Java `static`). Mutating it is visible everywhere; assigning "
                   "`a.items` creates a new instance attribute. Initialise per-"
                   "instance state in `__init__`.",
    },
    {
        "id": "qb-property-no-setter",
        "topic": "Classes",
        "code": "class T:\n    def __init__(self): self.c = 100\n"
                "    @property\n"
                "    def f(self): return self.c * 9 / 5 + 32\n"
                "t = T()\nprint(t.f)\ntry: t.f = 0\n"
                "except AttributeError as e: print(type(e).__name__)",
        "output": "212.0\nAttributeError",
        "distractors": ["<bound method T.f of T>\nAttributeError",
                        "212.0\n0", "212\nAttributeError"],
        "explain": "`@property` makes a method read like an attribute (no "
                   "parentheses) and, without a `@f.setter`, read-only. It replaces "
                   "Java getters: start with plain attributes, add a property later.",
    },
    {
        "id": "qb-repr-vs-str",
        "topic": "Classes",
        "code": 'class P:\n    def __repr__(self): return "R"\n'
                '    def __str__(self): return "S"\n'
                'p = P()\nprint(p)\nprint([p])\nprint(f"{p!r}{p}")',
        "output": "S\n[R]\nRS",
        "distractors": ["S\n[S]\nRS", "R\n[R]\nRR", "S\n[S]\nSS"],
        "explain": "`print` and f-strings use `__str__`, but containers show their "
                   "elements with `__repr__`. Always define `__repr__` (a dataclass "
                   "gives you one); `__str__` is optional.",
    },
    {
        "id": "qb-dataclass-eq-order",
        "topic": "Classes",
        "code": "from dataclasses import dataclass\n@dataclass\n"
                "class P:\n    x: int\n    y: int = 0\n"
                "print(P(1) == P(1, 0), P(1))\n"
                "try: P(1) < P(2)\n"
                "except TypeError as e: print(type(e).__name__)",
        "output": "True P(x=1, y=0)\nTypeError",
        "distractors": ["False P(x=1, y=0)\nTypeError", "True P(x=1, y=0)\nTrue",
                        "False <__main__.P object>\nTrue"],
        "explain": "`@dataclass` generates `__init__`, `__repr__` and field-wise "
                   "`__eq__`, but no ordering unless you ask: `@dataclass(order="
                   "True)` compares fields as a tuple.",
    },
    {
        "id": "qb-super-init-not-implicit",
        "topic": "Classes",
        "code": 'class A:\n    def __init__(self): print("A")\n'
                'class B(A):\n    def __init__(self): print("B")\n'
                'class C(A):\n    def __init__(self):\n'
                '        super().__init__(); print("C")\nB(); C()',
        "output": "B\nA\nC",
        "distractors": ["A\nB\nA\nC", "B\nC\nA", "A\nB\nC"],
        "explain": "Unlike Java constructors, Python never calls the parent "
                   "`__init__` for you: `B()` skips `A`. Call `super().__init__()` "
                   "explicitly, usually first.",
    },
    # ------------------------------------------------- Sorting & comparison
    {
        "id": "qb-sort-stable-reverse",
        "topic": "Sorting & comparison",
        "code": 'rows = [("bob", 2), ("amy", 1),\n'
                '        ("cal", 2), ("dan", 1)]\n'
                'by = lambda r: r[1]\n'
                'print([n for n, _ in sorted(rows, key=by)])\n'
                'print([n for n, _ in sorted(rows, key=by,\n'
                '                            reverse=True)])',
        "output": "['amy', 'dan', 'bob', 'cal']\n['bob', 'cal', 'amy', 'dan']",
        "distractors": [
            "['amy', 'dan', 'bob', 'cal']\n['cal', 'bob', 'dan', 'amy']",
            "['dan', 'amy', 'cal', 'bob']\n['bob', 'cal', 'amy', 'dan']",
            "['amy', 'dan', 'bob', 'cal']\n['dan', 'amy', 'cal', 'bob']",
        ],
        "explain": "`sorted` is stable, and `reverse=True` keeps ties in their "
                   "original order instead of reversing them. Stability lets you "
                   "sort by a secondary key first, then by the primary.",
    },
    {
        "id": "qb-key-len-ties",
        "topic": "Sorting & comparison",
        "code": 'words = ["ccc", "bb", "a", "aa", "b"]\n'
                'print(sorted(words, key=len))\n'
                'print(sorted(words, key=lambda w: (len(w), w)))',
        "output": "['a', 'b', 'bb', 'aa', 'ccc']\n['a', 'b', 'aa', 'bb', 'ccc']",
        "distractors": [
            "['a', 'b', 'aa', 'bb', 'ccc']\n['a', 'b', 'aa', 'bb', 'ccc']",
            "['b', 'a', 'bb', 'aa', 'ccc']\n['a', 'b', 'aa', 'bb', 'ccc']",
            "['a', 'b', 'bb', 'aa', 'ccc']\n['a', 'aa', 'b', 'bb', 'ccc']",
        ],
        "explain": "Equal keys keep their input order; they are not sorted further. "
                   "Return a tuple from `key` to break ties, like Java's "
                   "`comparing(...).thenComparing(...)`.",
    },
    {
        "id": "qb-sort-tuples",
        "topic": "Sorting & comparison",
        "code": 'pairs = [(2, "b"), (1, "z"), (2, "a")]\nprint(sorted(pairs))\n'
                'print((1, 99) < (2, 0), (1, 2) < (1, 2, 0))',
        "output": "[(1, 'z'), (2, 'a'), (2, 'b')]\nTrue True",
        "distractors": [
            "[(1, 'z'), (2, 'b'), (2, 'a')]\nTrue True",
            "[(1, 'z'), (2, 'a'), (2, 'b')]\nFalse False",
            "TypeError '<' not supported between instances of 'tuple' and 'tuple'",
        ],
        "explain": "Tuples compare element by element, left to right, and a shorter "
                   "prefix sorts first. That is why `key=lambda r: (r.dept, "
                   "-r.salary)` is the multi-key sort idiom.",
    },
    {
        "id": "qb-max-key-first-wins",
        "topic": "Sorting & comparison",
        "code": 'words = ["pear", "fig", "kiwi", "plum", "yam"]\n'
                'print(max(words, key=len), min(words, key=len))\n'
                'print(max(words))',
        "output": "pear fig\nyam",
        "distractors": ["plum yam\nyam", "pear fig\nplum", "plum fig\npear"],
        "explain": "On ties, `max` and `min` return the first item they met. Without "
                   "`key`, strings compare alphabetically, so `max(words)` is the "
                   "last in dictionary order.",
    },
    {
        "id": "qb-sort-mixed-types",
        "topic": "Sorting & comparison",
        "code": 'xs = [3, "a", 1]\ntry:\n    print(sorted(xs))\n'
                'except TypeError as e:\n    print(type(e).__name__, e)\n'
                'print(sorted(xs, key=str))',
        "output": "TypeError '<' not supported between instances of "
                  "'str' and 'int'\n[1, 3, 'a']",
        "distractors": [
            "[1, 3, 'a']\n[1, 3, 'a']",
            "['a', 1, 3]\n[1, 3, 'a']",
            "TypeError '<' not supported between instances of "
            "'int' and 'str'\n[1, 3, 'a']",
        ],
        "explain": "Python 3 refuses to order unrelated types (no implicit "
                   "`toString`). Normalise with a `key`, e.g. `key=str`, or clean "
                   "the data first.",
    },
]
