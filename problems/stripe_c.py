"""Stripe virtual onsite practice: the AI-assisted round and the Integration round.

Both are reported questions rebuilt as runnable practice. The parts unlock one at a time, as the
interviewer reveals them. Bug Squash needs a real repository, so it lives in STRIPE.md instead.
"""
import textwrap

from problems.multipart import T

CATEGORY = "Stripe"

# ============================================================ transaction rule parser
RULES_SOLUTION = '''import operator
import re

TOKEN = re.compile(r"""\\s*(?:
    (?P<string>"[^"]*")
  | (?P<number>-?\\d+(?:\\.\\d+)?)
  | (?P<op>>=|<=|!=|=|>|<)
  | (?P<paren>[()])
  | (?P<word>[A-Za-z_]\\w*)
)""", re.VERBOSE)

ORDER = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le}
MISSING = object()


def tokenize(text: str) -> list[tuple[str, object]]:
    tokens, pos, text = [], 0, text.strip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        pos = m.end()
        if m["string"] is not None:
            tokens.append(("literal", m["string"][1:-1]))       # quotes off; spaces, AND, OR kept
        elif m["number"] is not None:
            n = m["number"]
            tokens.append(("literal", float(n) if "." in n else int(n)))
        elif m["op"]:
            tokens.append(("op", m["op"]))
        elif m["paren"]:
            tokens.append((m["paren"], m["paren"]))
        elif m["word"].upper() in ("AND", "OR"):
            tokens.append((m["word"].upper(), None))
        else:
            tokens.append(("field", m["word"]))
    return tokens


class Parser:
    """expr := term (OR term)*    term := factor (AND factor)*
    factor := ( expr ) | operand op operand | field"""

    def __init__(self, tokens):
        self.tokens, self.i = tokens, 0

    def peek(self):
        return self.tokens[self.i][0] if self.i < len(self.tokens) else None

    def take(self):
        self.i += 1
        return self.tokens[self.i - 1]

    def expr(self):
        node = self.term()
        while self.peek() == "OR":
            self.take()
            node = ("or", node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.peek() == "AND":                 # AND binds tighter than OR
            self.take()
            node = ("and", node, self.factor())
        return node

    def factor(self):
        if self.peek() == "(":
            self.take()
            node = self.expr()
            self.take()                             # the matching ")"
            return node
        left = self.take()
        if self.peek() == "op":
            op = self.take()[1]
            return ("cmp", left, op, self.take())
        return ("flag", left[1])


def kind(value) -> str:
    if isinstance(value, bool):                     # bool is an int subclass: check it first
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    return "string" if isinstance(value, str) else "other"


def holds(node, txn: dict) -> bool:
    tag = node[0]
    if tag == "and":
        return holds(node[1], txn) and holds(node[2], txn)
    if tag == "or":
        return holds(node[1], txn) or holds(node[2], txn)
    if tag == "flag":
        return txn.get(node[1]) is True
    _, left, op, right = node
    a, b = (txn.get(v, MISSING) if k == "field" else v for k, v in (left, right))
    if a is MISSING or b is MISSING:
        return False                                # a missing field fails every comparison
    if op in ("=", "!="):
        equal = kind(a) == kind(b) and a == b
        return equal if op == "=" else not equal
    return kind(a) == kind(b) == "number" and ORDER[op](a, b)


def apply_rules(rules: list[str], transactions: list[dict]) -> list[str]:
    parsed = []
    for rule in rules:                              # parse once, not once per transaction
        action, _if, condition = rule.split(None, 2)
        parsed.append((action.lower(), Parser(tokenize(condition)).expr()))
    return [next((action for action, cond in parsed if holds(cond, txn)), "accept")
            for txn in transactions]
'''

RULES_BRUTE = """
import random as _random

def _b_tokens(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
        elif c == '"':
            j = s.index('"', i + 1); out.append(("L", s[i + 1:j])); i = j + 1
        elif c in "()":
            out.append((c, c)); i += 1
        elif c in "<>!=":
            two = s[i:i + 2]
            if two in (">=", "<=", "!="):
                out.append(("O", two)); i += 2
            else:
                out.append(("O", c)); i += 1
        elif c == "-" or c.isdigit():
            j = i + 1
            while j < len(s) and (s[j].isdigit() or s[j] == "."):
                j += 1
            t = s[i:j]; out.append(("L", float(t) if "." in t else int(t))); i = j
        else:
            j = i
            while j < len(s) and (s[j].isalnum() or s[j] == "_"):
                j += 1
            w = s[i:j]
            out.append((w.upper(), w) if w.upper() in ("AND", "OR") else ("F", w)); i = j
    return out

def _b_cmp(t, x, op, y):
    vals = []
    for k, v in (x, y):
        if k == "F":
            if v not in t:
                return False
            v = t[v]
        vals.append(v)
    a, b = vals
    def kind(v):
        return "b" if type(v) is bool else "n" if type(v) in (int, float) else "s" if type(v) is str else "o"
    if op == "=":
        return kind(a) == kind(b) and a == b
    if op == "!=":
        return not (kind(a) == kind(b) and a == b)
    if kind(a) != "n" or kind(b) != "n":
        return False
    return {">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b}[op]

def _b_cond(cond, t):
    # Translate to a Python expression: Python's `and` already binds tighter than `or`.
    toks, src, i = _b_tokens(cond), [], 0
    while i < len(toks):
        k, v = toks[i]
        if k in "()":
            src.append(k); i += 1
        elif k in ("AND", "OR"):
            src.append(" and " if k == "AND" else " or "); i += 1
        elif i + 1 < len(toks) and toks[i + 1][0] == "O":
            src.append(f"_b_cmp(t, {toks[i]!r}, {toks[i + 1][1]!r}, {toks[i + 2]!r})"); i += 3
        else:
            src.append(f"(t.get({v!r}) is True)"); i += 1
    return eval("".join(src), {"_b_cmp": _b_cmp, "t": t})

def _b_apply(rules, txns):
    out = []
    for t in txns:
        res = "accept"
        for r in rules:
            a, _, c = r.split(None, 2)
            if _b_cond(c, t):
                res = a.lower(); break
        out.append(res)
    return out

_MERCHANTS = ["Acme", "Black and Decker", "Or Else Ltd", "(paren) shop", "ANDOR"]

def _g_atom(rng):
    r = rng.random()
    if r < .3:
        return rng.choice(["fraud_flag", "trusted_partner", "new_card"])
    if r < .6:
        op = rng.choice([">", ">=", "<", "<=", "=", "!="])
        n = rng.choice([0, 50, 100, 100.5, 5000, -3])
        return f"amount {op} {n}" if rng.random() < .7 else f"{n} {op} amount"
    field = rng.choice(["merchant", "country"])
    lit = '"' + rng.choice(_MERCHANTS + ["US", "NL"]) + '"'
    op = rng.choice(["=", "!="])
    return f"{field} {op} {lit}" if rng.random() < .6 else f"{lit} {op} {field}"

def _g_cond(rng, depth, parens):
    parts = []
    for i in range(rng.randint(1, 3)):
        if parens and depth < 3 and rng.random() < .3:
            parts.append("(" + _g_cond(rng, depth + 1, parens) + ")")
        else:
            parts.append(_g_atom(rng))
        if i:
            parts.insert(-1, rng.choice(["AND", "OR", "and", "Or"]))
    return " ".join(parts)

def _g_txn(rng):
    t = {}
    for f, gen in [("fraud_flag", lambda: rng.choice([True, False, 1, "true"])),
                   ("trusted_partner", lambda: rng.choice([True, False])),
                   ("new_card", lambda: rng.choice([True, False])),
                   ("amount", lambda: rng.choice([0, 50, 99, 100, 100.5, 101, 5000, -3, "100"])),
                   ("merchant", lambda: rng.choice(_MERCHANTS)),
                   ("country", lambda: rng.choice(["US", "NL", "GB"]))]:
        if rng.random() < .75:
            t[f] = gen()
    return t
"""

RULES = {
    "id": "stripe-rule-parser",
    "title": "Transaction Rule Parser",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite: AI-assisted round",
    "tags": ["parsing", "tokenizer", "recursive descent", "expressions"],
    "entry": "apply_rules",
    "mode": "script",
    "target_minutes": 45,
    "timeout": 30,
    "description": """
*The question most often reported for Stripe's AI-assisted coding round (HackerRank with a
built-in assistant), and sometimes a tech screen. In the real round you drive the assistant;
here, practise the same way: plan the structure, have your editor's AI write a piece at a time,
review it, and test it against these parts. Reported versions differ in details, so this one
states every rule.*

A fraud team writes rules that decide whether to **accept** or **block** a transaction:

```python
def apply_rules(rules: list[str], transactions: list[dict]) -> list[str]: ...
```

Each rule is `ACTION if CONDITION`, where the action is `accept` or `block` (any letter case;
return it lower-case) and `if` is in any letter case. For each transaction, the rules are
checked **in order** and the **first rule whose condition holds** decides; later rules aren't
evaluated. If no rule matches, the result is `accept`. Return one result per transaction.

A transaction is a dict such as
`{"id": "tx_1", "amount": 12000, "country": "NL", "fraud_flag": True}`. Fields can be missing.
Input is always well-formed.

**Part 1: flags.** A condition is a single field name. It holds when the transaction has that
field and its value is exactly `True` (not `1`, not `"true"`).

```python
rules = ["BLOCK if fraud_flag", "ACCEPT if trusted_partner"]
txns = [{"fraud_flag": True}, {"trusted_partner": True},
        {"fraud_flag": True, "trusted_partner": True}, {"fraud_flag": False}]
apply_rules(rules, txns)  ->  ["block", "accept", "block", "accept"]
```

The third transaction matches both rules; the first one listed wins.
""",
    "parts": [
        {
            "title": "Flag rules",
            "description": """
Up to 300 rules and 3,000 transactions in one call.
""",
        },
        {
            "title": "Comparisons, AND and OR",
            "description": """
Conditions now also have **comparisons** `left OP right`, with `OP` one of
`=  !=  >  >=  <  <=`. Each side is a **field name**, a **number** (`10000`, `-3`, `99.5`) or a
**string** in double quotes (`"Black and Decker"`; strings have no `"` inside). The literal can
be on either side: `"NL" = country` and `10000 < amount` are fine.

- A comparison that names a **missing** field is false, whatever the operator (`!=` too).
- `=` holds when both values have the same type (number, string, or `True` / `False`) and are
  equal; `!=` is its opposite. So `amount = "100"` is false when `amount` is the number 100.
- `>`, `>=`, `<`, `<=` hold only between two numbers; with anything else they're false.

Conditions combine with **`AND`** and **`OR`** (any letter case). **`AND` binds tighter than
`OR`**: `a OR b AND c` means `a OR (b AND c)`. A bare field name is still a flag.

```python
rules = ['BLOCK if amount > 10000 AND country != "US"',
         'BLOCK if merchant = "Black and Decker" OR fraud_flag',
         'ACCEPT if trusted_partner OR amount <= 50 AND new_card']
txns = [{"amount": 20000, "country": "NL"},
        {"amount": 20000, "country": "US"},
        {"merchant": "Black and Decker", "amount": 5},
        {"amount": 40, "new_card": True, "fraud_flag": False}]
apply_rules(rules, txns)  ->  ["block", "accept", "block", "accept"]
```

*Ask about precedence in the interview: one reported session wanted `AND` / `OR` evaluated
**left to right** with no precedence. Here, `AND` comes first.*
""",
        },
        {
            "title": "Parentheses",
            "description": """
Conditions can now group with parentheses, nested to any depth: `(a OR b) AND c`. A string
literal can contain parentheses too (`merchant = "(paren) shop"`); they're part of the string.

```python
rules = ['BLOCK if (country = "NL" OR country = "GB") AND amount > 100',
         'BLOCK if country = "NL" OR country = "GB" AND amount > 100']
apply_rules(rules[:1], [{"country": "NL", "amount": 50}])  ->  ["accept"]
apply_rules(rules[1:], [{"country": "NL", "amount": 50}])  ->  ["block"]
```
""",
        },
    ],
    "discussion": [
        "The interviewer asks: 'How do you know this is correct?' What do you show them?",
        "The assistant's first version splits each condition on ' AND ' and ' OR '. What's wrong with that, and how do you steer it?",
        "Product wants rules to be added and changed by analysts without deploys, and to know which rule decided each transaction. What changes?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `re.compile(r"...", re.VERBOSE)` with named groups (`(?P<name>...)`), then
  `m = pattern.match(text, pos)` and `m["name"]`: a tokenizer in a few lines.
- `rule.split(None, 2)` splits on whitespace at most twice: action, `if`, the rest.
- `operator.gt`, `operator.le`, ... are the comparison functions, handy in a dict.
- `isinstance(True, int)` is `True`: check `bool` **before** numbers.
- `next((x for x in items if cond(x)), default)` is "first match, or a default".
- A tuple per node (`("and", left, right)`) is a fine tree; no classes needed.
""",
    "starter": '''def apply_rules(rules: list[str], transactions: list[dict]) -> list[str]:
    pass
''',
    "solution": RULES_SOLUTION,
    "tests": [
        T(1, '''
            rules = ["BLOCK if fraud_flag", "ACCEPT if trusted_partner"]
            txns = [{"fraud_flag": True}, {"trusted_partner": True},
                    {"fraud_flag": True, "trusted_partner": True}, {"fraud_flag": False}]
            result = apply_rules(rules, txns)
        ''', ["block", "accept", "block", "accept"], label="example from the statement"),
        T(1, '''
            txn = {"fraud_flag": True, "trusted_partner": True}
            result = [apply_rules(["ACCEPT if trusted_partner", "BLOCK if fraud_flag"], [txn]),
                      apply_rules([], [txn, {}]), apply_rules(["BLOCK if fraud_flag"], [])]
        ''', [["accept"], ["accept", "accept"], []], label="order decides; no rules means accept; no transactions"),
        T(1, '''
            rules = ["block IF fraud_flag", "Accept if vip", "BLOCK if risky"]
            txns = [{"fraud_flag": 1}, {"fraud_flag": "true"}, {"risky": True}, {"vip": True, "risky": True}, {}]
            result = apply_rules(rules, txns)
        ''', ["accept", "accept", "block", "accept", "accept"],
          label="only True counts; any letter case; output lower-case; missing flag"),
        T(1, textwrap.dedent('''
            rules = [f"BLOCK if flag_{i}" for i in range(300)]
            txns = [{f"flag_{i % 400}": True, "amount": i} for i in range(3000)]
            out = apply_rules(rules, txns)
            result = [out.count("block"), out[299], out[300], out[2799]]
        '''), [2300, "block", "accept", "accept"], label="300 rules x 3,000 transactions", time_limit_ms=4000),
        T(2, '''
            rules = ['BLOCK if amount > 10000 AND country != "US"',
                     'BLOCK if merchant = "Black and Decker" OR fraud_flag',
                     'ACCEPT if trusted_partner OR amount <= 50 AND new_card']
            txns = [{"amount": 20000, "country": "NL"},
                    {"amount": 20000, "country": "US"},
                    {"merchant": "Black and Decker", "amount": 5},
                    {"amount": 40, "new_card": True, "fraud_flag": False}]
            result = apply_rules(rules, txns)
        ''', ["block", "accept", "block", "accept"], label="example from the statement"),
        T(2, '''
            rules = ['BLOCK if "NL" = country', 'BLOCK if 10000 < amount', 'BLOCK if amount >= -3.5 AND amount <= -3']
            txns = [{"country": "NL"}, {"amount": 10001}, {"amount": 10000}, {"amount": -3}, {"amount": -3.6}]
            result = apply_rules(rules, txns)
        ''', ["block", "block", "accept", "block", "accept"], label="literal on the left; boundaries; negative and decimal numbers"),
        T(2, '''
            rules = ['BLOCK if merchant = "Or Else and Sons"', 'BLOCK if merchant = "ANDOR"', 'BLOCK if country = "or"']
            txns = [{"merchant": "Or Else and Sons"}, {"merchant": "Or Else"}, {"merchant": "ANDOR"}, {"country": "or"}]
            result = apply_rules(rules, txns)
        ''', ["block", "accept", "block", "block"], label="AND / OR inside strings and names are not operators"),
        T(2, '''
            rules = ['BLOCK if country != "US"', 'BLOCK if amount = "100"', 'BLOCK if amount > "50"', 'BLOCK if amount != "100"']
            txns = [{}, {"amount": 100}, {"amount": True}]
            more = apply_rules(['BLOCK if amount > 0', 'BLOCK if amount = 1'], [{"amount": True}, {"amount": 1.0}])
            result = [apply_rules(rules, txns), more]
        ''', [["accept", "block", "block"], ["accept", "block"]],
          label="missing fields fail even !=; types must match for =; ordering needs numbers; True is not a number"),
        T(2, '''
            rules = ['BLOCK if a OR b AND c', 'ACCEPT if x and y Or z']
            txns = [{"a": True}, {"b": True}, {"b": True, "c": True}, {"z": True, "b": True}]
            result = apply_rules(rules, txns)
        ''', ["block", "accept", "block", "accept"], label="AND binds tighter than OR; keywords in any case"),
        T(2, RULES_BRUTE + textwrap.dedent('''
            rng = _random.Random(4)
            bad = []
            for _ in range(200):
                rules = [rng.choice(["BLOCK", "accept"]) + " if " + _g_cond(rng, 0, False) for _ in range(rng.randint(1, 5))]
                txns = [_g_txn(rng) for _ in range(5)]
                if apply_rules(rules, txns) != _b_apply(rules, txns):
                    bad.append(rules)
            result = bad[:2]
        '''), [], label="randomized against an independent evaluator"),
        T(3, '''
            rules = ['BLOCK if (country = "NL" OR country = "GB") AND amount > 100',
                     'BLOCK if country = "NL" OR country = "GB" AND amount > 100']
            t = {"country": "NL", "amount": 50}
            result = [apply_rules(rules[:1], [t]), apply_rules(rules[1:], [t])]
        ''', [["accept"], ["block"]], label="example from the statement"),
        T(3, '''
            rules = ['BLOCK if ((a OR (b)) AND (c OR (d AND e)))', 'BLOCK if merchant = "(paren) shop" AND (amount < 0)']
            txns = [{"a": True, "c": True}, {"b": True, "d": True}, {"b": True, "d": True, "e": True},
                    {"merchant": "(paren) shop", "amount": -1}, {"merchant": "(paren) shop", "amount": 1}]
            result = apply_rules(rules, txns)
        ''', ["block", "accept", "block", "block", "accept"], label="nested groups; parentheses inside a string"),
        T(3, textwrap.dedent('''
            cond = "(" * 40 + "a" + " OR b)" * 40
            result = apply_rules(["BLOCK if " + cond], [{"b": True}, {}, {"a": True}])
        '''), ["block", "accept", "block"], label="40 levels of nesting"),
        T(3, RULES_BRUTE + textwrap.dedent('''
            rng = _random.Random(8)
            bad = []
            for _ in range(200):
                rules = [rng.choice(["BLOCK", "accept"]) + " if " + _g_cond(rng, 0, True) for _ in range(rng.randint(1, 5))]
                txns = [_g_txn(rng) for _ in range(5)]
                if apply_rules(rules, txns) != _b_apply(rules, txns):
                    bad.append(rules)
            result = bad[:2]
        '''), [], label="randomized with parentheses against an independent evaluator"),
    ],
}

RULES["editorial"] = [
    """
**What this part adds:** read `ACTION if FIELD` rules and, for each transaction, return the
action of the first rule whose flag is `True`, or `accept`.

**How to spot it:** **a tiny language: tokenize, parse, evaluate.** Part 1 is trivial on purpose;
parts 2 and 3 grow the grammar. Choose a structure in part 1 that later parts only extend:
parse each rule **once** into a condition, then a separate `holds(condition, txn)`.

**Brute force:** re-parse every rule for every transaction. It's correct, but slower, and it
mixes parsing into evaluation, which makes parts 2 and 3 messier.

**Idea:** `action, _if, condition = rule.split(None, 2)`; store `(action.lower(), condition)`.
A transaction's result is the first action whose `txn.get(field) is True`, else `accept`.

**Walkthrough** the statement's example:

```text
txn                                    BLOCK if fraud_flag   ACCEPT if trusted_partner   result
{fraud_flag: True}                     holds                 -                           block
{trusted_partner: True}                no                    holds                       accept
{fraud_flag: True, trusted_partner}    holds (first wins)    -                           block
{fraud_flag: False}                    no                    no                          accept (default)
```

**Steps:**

1. Parse each rule once into `(action, condition)`.
2. For each transaction, scan the rules in order and stop at the first that holds.
3. Default to `accept`.

**Complexity:** O(rules × transactions) evaluations, each O(condition size).

**Pitfalls:**

- `if txn.get(field):` treats `1` and `"true"` as set; the rule is `is True`.
- Returning the action in the rule's case (`BLOCK`) instead of lower-case.
- Evaluating every rule and taking the last match, or collecting all matches.
""",
    """
**What this part adds:** comparisons with a field, number or string on either side, combined
with `AND` / `OR`, `AND` first.

**Idea:** a **tokenizer** turns the text into tokens (string literal, number, operator, field,
`AND`, `OR`), so a quoted `"Black and Decker"` is one token and its `and` is never an operator.
Then a small **recursive-descent parser**, one function per precedence level:

```text
expr   := term (OR term)*          lowest precedence
term   := factor (AND factor)*     AND binds tighter
factor := operand OP operand | field
```

It builds a tree of tuples; `holds(node, txn)` walks it.

**Walkthrough** `trusted_partner OR amount <= 50 AND new_card` on
`{amount: 40, new_card: True, fraud_flag: False}`:

```text
tokens: field(trusted_partner) OR field(amount) op(<=) 50 AND field(new_card)
tree:   ("or", ("flag", trusted_partner),
               ("and", ("cmp", amount, "<=", 50), ("flag", new_card)))
eval:   trusted_partner missing -> False
        40 <= 50 -> True, new_card -> True, AND -> True
        OR -> True: ACCEPT
```

**Steps:**

1. Tokenize with one regular expression (or a hand-written scanner).
2. `expr` loops over `OR`, `term` over `AND`, `factor` reads an operand and, if an operator
   follows, a second operand.
3. In `holds`, look up field operands; missing field → false; apply the type rules for `=` and
   the ordering operators.

**Complexity:** parsing is O(length) per rule, once; evaluation O(tree size) per transaction.

**Pitfalls:**

- `condition.split(" AND ")`: breaks on strings containing ` AND `, on lower-case `and`, and
  can't express precedence once parentheses arrive.
- Evaluating `a OR b AND c` left to right as `(a OR b) AND c` (unless the interviewer asked for
  that).
- `isinstance(True, int)` is true: `True > 5` must be false here, so check `bool` first.
- `!=` on a missing field returning true; the rule says false.
- Comparing `100 = "100"` as equal by converting types.
""",
    """
**What this part adds:** parentheses, nested to any depth.

**Idea:** one more case in `factor`: on `(`, parse a whole `expr` and expect `)`. The
precedence rules don't change, and the tokenizer already emits `(` and `)` as tokens (while a
`(` inside a quoted string stays part of the string).

**Walkthrough** `(country = "NL" OR country = "GB") AND amount > 100` on
`{country: NL, amount: 50}`:

```text
factor sees "(" -> expr: country = "NL" OR country = "GB"  -> True
AND amount > 100                                           -> False
result: False, no rule matches -> accept

without parentheses: country = "NL" OR (country = "GB" AND amount > 100) -> True -> block
```

**Steps:**

1. In `factor`: if the next token is `(`, take it, `node = expr()`, take `)`, return `node`.
2. Nothing else changes.

**Complexity:** unchanged. Recursion depth grows with nesting, which is fine for rule-sized
inputs (a thousand levels would need an explicit stack).

**Pitfalls:**

- A regex or `split` approach that worked for part 2 can't handle nesting: this is where a
  real parser pays off.
- Treating parentheses inside a quoted string as grouping.
- Reviewing AI output: check it still parses `a OR b AND c` with `AND` first after adding
  parentheses; generated rewrites often flatten the precedence levels.

**Follow-ups:** in the real round, how you get here matters as much as the code: plan the
tokenize → parse → evaluate split before prompting, give the assistant one bounded piece at a
time, read every diff, and keep your own tests (these examples plus each edge case) to prove
correctness. Later parts reported: `NOT`, `IN (...)` lists, and reporting which rule matched.
""",
]

RULES["discussion_answers"] = [
    """
Show evidence, not confidence. Keep a table of cases and run it after every change:

```python
cases = [
    (["BLOCK if fraud_flag"], [{"fraud_flag": 1}], ["accept"]),                 # only True
    (['BLOCK if merchant = "Black and Decker"'], [{"merchant": "Black and Decker"}], ["block"]),
    (["BLOCK if a OR b AND c"], [{"b": True}], ["accept"]),                      # precedence
    (['BLOCK if country != "US"'], [{}], ["accept"]),                            # missing field
]
for rules, txns, want in cases:
    got = apply_rules(rules, txns)
    print("ok  " if got == want else "FAIL", rules, got)
```

Then walk them through the reasoning: each grammar rule maps to one function, each type rule
to one line of `holds`, and each case in the table pins down one rule from the README,
especially those where an AI is likely to guess (precedence, missing fields, case, `True`
versus `1`).
""",
    """
Splitting on `" AND "` breaks on a merchant named `"Black AND Decker"`, on lower-case `and`,
and can't handle precedence or parentheses. Name the problem specifically and ask for a
structure rather than a patch:

> "Replace the string splitting with a tokenizer that returns string literals, numbers,
> operators, parentheses, AND, OR and field names as tokens; then a recursive-descent parser
> with `expr` (OR), `term` (AND) and `factor`. Keep `apply_rules`'s signature. Don't add
> classes beyond the parser."

Then review the diff: check that quoted strings become one token, that `AND` is parsed below
`OR`, and that it didn't silently drop a comparison operator. Run your case table. Pushing back
with a concrete reason and a bounded request is exactly the "critical oversight" signal.
""",
    """
**Rules as data:** store rules in a table with an id, version, priority (the order), action,
condition text and who changed it. Parse and validate a rule when it's saved, and reject syntax
errors then, not at evaluation time. Load a versioned snapshot of the rule set into the
evaluator, so a deploy isn't needed and a bad change can be rolled back.

**Explainability:** return the rule that decided, not just the action:

```python
for rule_id, action, cond in parsed:
    if holds(cond, txn):
        return action, rule_id
return "accept", None
```

Log `(transaction id, rule id, rule version)` for every decision, so support can answer "why
was this blocked?" and analysts can see how often each rule fires. Before activating a new
rule, run it in **shadow mode** against recent traffic and compare outcomes, since a
too-broad `BLOCK` rule loses real revenue.
""",
]

PROBLEMS = [RULES]


# ============================================================ bikemap integration
BIKE_SOLUTION = '''import math
import time


class BikemapError(Exception):
    pass


class ApiError(BikemapError):
    def __init__(self, status: int, message: str | None = None):
        super().__init__(f"{status}: {message}" if message else str(status))
        self.status, self.message = status, message


class TransportError(BikemapError):
    pass


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


# ---- part 1
def load_ride(ride: dict) -> tuple[str, list[tuple[float, float]]]:
    feature = next(f for f in ride["features"] if f["geometry"]["type"] == "LineString")
    points = [(pos[1], pos[0]) for pos in feature["geometry"]["coordinates"]]   # [lon, lat(, ele)]
    return feature["properties"]["name"], points


def summary(ride: dict) -> str:
    name, points = load_ride(ride)
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    fmt = lambda lat, lon: f"{lat:.6f},{lon:.6f}"
    return "\\n".join([
        f"name: {name}",
        f"points: {len(points)}",
        f"start: {fmt(*points[0])}",
        f"end: {fmt(*points[-1])}",
        f"bbox: {fmt(min(lats), min(lons))},{fmt(max(lats), max(lons))}",
    ])


# ---- parts 2 and 3
RETRYABLE = {500, 502, 503, 504}
ATTEMPTS = 3


def call(client, method: str, path: str, api_key: str, **kwargs):
    """One API call with up to 3 attempts on 5xx or no response; never retries 4xx."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            response = getattr(client, method)(path, headers={"X-Api-Key": api_key}, timeout=5, **kwargs)
        except (ConnectionError, TimeoutError) as exc:
            if attempt == ATTEMPTS:
                raise TransportError(str(exc)) from exc
        else:
            if response.status_code == 200:
                return response
            if response.status_code not in RETRYABLE or attempt == ATTEMPTS:
                try:
                    message = response.json()["error"]["message"]
                except Exception:
                    message = None
                raise ApiError(response.status_code, message)
        time.sleep(0.05)                            # short backoff before the next attempt


def render_ride(client, ride: dict, api_key: str, *, width: int = 640, height: int = 480,
                annotate: bool = False) -> tuple[str, bytes]:
    _, points = load_ride(ride)
    positions = [[lat, lon] for lat, lon in points]
    path = {"points": positions}
    body = {"width": width, "height": height, "paths": [path]}
    if annotate:
        path["colors"] = ["#e4572e", "#2e86ab"]     # segment k gets colors[k % 2]
        body["markers"] = [{"at": positions[0], "kind": "start"}, {"at": positions[-1], "kind": "end"}]
    response = call(client, "post", "/v1/render", api_key, json=body)
    return response.headers["X-Render-Id"], response.content


# ---- part 4
def usable(record) -> bool:
    c = record.get("coordinates") if isinstance(record, dict) else None
    return (isinstance(record, dict)
            and isinstance(record.get("id"), str) and record["id"] != ""
            and isinstance(record.get("name"), str)
            and isinstance(c, list) and len(c) == 2
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in c)
            and -90 <= c[0] <= 90 and -180 <= c[1] <= 180)


def fetch_landmarks(client, api_key: str) -> list[dict]:
    landmarks, token = [], None
    while True:
        params = {"limit": 10} if token is None else {"limit": 10, "page_token": token}
        page = call(client, "get", "/v1/landmarks", api_key, params=params).json()
        landmarks += [r for r in page["data"] if usable(r)]
        token = page.get("next_page_token")
        if token is None:
            return landmarks


def nearest_landmarks(client, ride: dict, api_key: str) -> list[dict]:
    _, points = load_ride(ride)
    landmarks = fetch_landmarks(client, api_key)
    result = []
    for i, (lat, lon) in enumerate(points):
        dist, best = min((haversine_m(lat, lon, *lm["coordinates"]), lm["id"], lm) for lm in landmarks)[0::2]
        result.append({"point_index": i, "landmark_id": best["id"], "landmark_name": best["name"],
                       "distance_m": round(dist, 1)})
    return result
'''

BIKE_FAKES = """
import json as _json
import random as _random

class _Resp:
    def __init__(self, status=200, content=b"", headers=None, data=None):
        self.status_code, self.headers = status, headers or {}
        self.content = content if data is None else _json.dumps(data).encode()
    def json(self):
        return _json.loads(self.content)

class _Client:
    # `script` is a list consumed in order (a _Resp, or an exception to raise),
    # or a function (method, path, kwargs) -> _Resp.
    def __init__(self, script):
        self.script, self.calls = script, []
    def _go(self, method, path, kw):
        self.calls.append((method, path, kw))
        item = self.script(method, path, kw) if callable(self.script) else self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item
    def post(self, path, **kw):
        return self._go("post", path, kw)
    def get(self, path, **kw):
        return self._go("get", path, kw)

def _ride(name, coords):
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"name": name, "times": [None] * len(coords)},
         "geometry": {"type": "LineString", "coordinates": coords}}]}

_PNG = b"\\x89PNG\\r\\n\\x1a\\nfake"
_OK = lambda: _Resp(200, _PNG, {"X-Render-Id": "rnd_abc"})
_ERR = lambda status, msg="boom": _Resp(status, data={"error": {"type": "api_error", "message": msg}})

def _pages(records, size=10):
    def handler(method, path, kw):
        token = kw.get("params", {}).get("page_token")
        start = 0 if token is None else int(token[4:])
        chunk = records[start:start + size]
        nxt = f"lmp_{start + size}" if start + size < len(records) else None
        return _Resp(data={"data": chunk, "next_page_token": nxt})
    return handler
"""

BIKE = {
    "id": "stripe-bikemap",
    "title": "BikeMap: Ride to Map Integration",
    "difficulty": "Medium",
    "category": CATEGORY,
    "stage": "Onsite: integration round",
    "tags": ["HTTP", "JSON", "GeoJSON", "retries", "pagination", "haversine"],
    "entry": "nearest_landmarks",
    "mode": "script",
    "target_minutes": 60,
    "timeout": 30,
    "description": """
*The question most often reported for Stripe's Integration round, rebuilt as practice. In the
real round you clone a starter repository, read its docs, and call a live map API with
`requests`; most candidates finish 3 of 5 parts. Here, the HTTP client is passed in as
`client`, so the tests can check exactly what you send. It behaves like a `requests.Session`.*

Riders upload rides; you turn a ride into a map image and a few facts, using the
**Pathfinder** map API.

**The ride** is GeoJSON, already parsed into a dict:

```python
{"type": "FeatureCollection", "features": [{
    "type": "Feature",
    "properties": {"name": "Canal loop", "times": ["2026-05-03T07:42:10Z", ...]},
    "geometry": {"type": "LineString",
                 "coordinates": [[4.900061, 52.379185, 2.9], [4.897311, 52.378791], ...]}}]}
```

As in every GeoJSON file, each position is **`[longitude, latitude]`**, optionally followed by
an elevation. The track is the first feature whose geometry type is `LineString`. **The API is
the other way round: every position it takes or returns is `[latitude, longitude]`.**

**Part 1: load and summarise.**

```python
def load_ride(ride: dict) -> tuple[str, list[tuple[float, float]]]: ...   # name, [(lat, lon), ...]
def summary(ride: dict) -> str: ...
```

`summary` returns five lines joined with `"\\n"`, every coordinate with exactly 6 decimals:

```text
name: Morning spin
points: 3
start: 51.500000,-0.120000
end: 51.510000,-0.100000
bbox: 51.500000,-0.120000,51.510000,-0.100000      min_lat,min_lon,max_lat,max_lon
```

Rides have at least one point.
""",
    "parts": [
        {
            "title": "Load the ride",
            "description": """
Up to 100,000 points.
""",
        },
        {
            "title": "Render the route",
            "description": """
```python
class BikemapError(Exception): ...            # in the starter code
class ApiError(BikemapError): ...             # ApiError(status, message=None); has .status, .message
class TransportError(BikemapError): ...

def render_ride(client, ride, api_key, *, width=640, height=480) -> tuple[str, bytes]: ...
```

Send **one** request:

```python
client.post("/v1/render", json=body, headers={"X-Api-Key": api_key}, timeout=5)
```

with `body = {"width": width, "height": height, "paths": [{"points": [[lat, lon], ...]}]}`:
one path through every point in ride order, `[lat, lon]`, no color, no markers. The response
has `.status_code`, `.headers`, `.content` (bytes) and `.json()`.

- **200:** return `(response.headers["X-Render-Id"], response.content)`. (In the real round you
  write the bytes with `open(path, "wb")`, never `.text` or `.json()`.)
- **Any other status:** raise `ApiError(status, message)`, with the message from an error body
  `{"error": {"type": ..., "message": ...}}`, or `None` if the body isn't that.
- **No response** (the client raises `ConnectionError` or `TimeoutError`): raise
  `TransportError`.
""",
        },
        {
            "title": "Annotate and retry",
            "description": """
Add a keyword argument `annotate=False`. When it's set, the **same single request** also:

- colors the segments alternately: segment `k` (point `k` to point `k + 1`, from 0) is
  `#e4572e` when `k` is even and `#2e86ab` when `k` is odd. The API supports this directly:
  a path's `"colors": [c0, c1, ...]` gives segment `k` the color `colors[k % len(colors)]`;
- adds exactly two markers, `{"at": [lat, lon], "kind": "start"}` at the first point and
  `{"at": [lat, lon], "kind": "end"}` at the last.

Without `annotate`, the request is exactly part 2's.

**The renderer is sometimes busy.** Retry a request that gets `500`, `502`, `503` or `504`, or
no response, making **up to 3 attempts** in total, waiting at most 0.5 s between attempts.
**Never retry `4xx`.** When every attempt fails, raise as in part 2.
""",
        },
        {
            "title": "Nearest landmarks",
            "description": """
```python
def nearest_landmarks(client, ride, api_key) -> list[dict]: ...
```

Fetch **all** landmarks with `client.get("/v1/landmarks", params=..., headers=..., timeout=5)`.
Pages hold at most 10: send `{"limit": 10}`, then `{"limit": 10, "page_token": token}` with each
page's `next_page_token` until it's `None`. A page is
`{"data": [{"id": "lm_001", "name": "Bridge 12", "category": "bridge", "coordinates": [lat, lon]}, ...], "next_page_token": "lmp_10"}`.
Retry pages exactly as in part 3.

**Skip unusable records**: usable means `id` is a non-empty string, `name` is a string, and
`coordinates` is a list of exactly two numbers (`True` / `False` aren't numbers) with latitude
in [-90, 90] and longitude in [-180, 180]. At least one landmark is usable.

For every track point, in order, find the nearest landmark by `haversine_m` (in the starter
code: a sphere of radius 6,371,000 m). If two are exactly as far, the lower `id` wins. Return
one dict per point:

```python
{"point_index": 0, "landmark_id": "lm_001", "landmark_name": "Bridge 12", "distance_m": 140.2}
```

with `distance_m = round(d, 1)`.
""",
        },
    ],
    "discussion": [
        "The ride has 200,000 points and there are 50,000 landmarks. What's slow, and what would you do?",
        "How would you design this as a service that many riders use at once?",
        "How would you test this code without the real API, and what would you test?",
    ],
    "java_tip": """
*This tab names Python tools, which can hint at an approach.* See also [Python Reference](/reference).

- `requests.post(url, json=body)` serializes `body` and sets `Content-Type: application/json`.
  `data=body` form-encodes it; `json=json.dumps(body)` encodes it twice.
- `response.content` is `bytes`; `response.text` decodes them; write images with `"wb"`.
- `except (ConnectionError, TimeoutError) as exc:` catches either; with `requests`, catch
  `requests.ConnectionError` and `requests.Timeout`.
- `for attempt in range(1, 4):` with `try/except/else` keeps retry loops flat.
- `isinstance(True, int)` is `True`: exclude `bool` explicitly when validating numbers.
- `min((distance, id, record) for ...)` compares tuples: the distance first, then the id.
""",
    "starter": '''import math
import time


class BikemapError(Exception):
    pass


class ApiError(BikemapError):
    def __init__(self, status: int, message: str | None = None):
        super().__init__(f"{status}: {message}" if message else str(status))
        self.status, self.message = status, message


class TransportError(BikemapError):
    pass


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


def load_ride(ride: dict) -> tuple[str, list[tuple[float, float]]]:
    pass


def summary(ride: dict) -> str:
    pass
''',
    "solution": BIKE_SOLUTION,
    "tests": [
        T(1, BIKE_FAKES + textwrap.dedent('''
            ride = _ride("Morning spin", [[-0.12, 51.5, 3.0], [-0.11, 51.505], [-0.1, 51.51, 7.5]])
            name, pts = load_ride(ride)
            result = [summary(ride).split("\\n"), name, [list(p) for p in pts]]
        '''), [["name: Morning spin", "points: 3", "start: 51.500000,-0.120000", "end: 51.510000,-0.100000",
                "bbox: 51.500000,-0.120000,51.510000,-0.100000"],
               "Morning spin", [[51.5, -0.12], [51.505, -0.11], [51.51, -0.1]]],
          label="example: [lon, lat] swapped; elevation ignored"),
        T(1, BIKE_FAKES + textwrap.dedent('''
            ride = _ride("Loop", [[4.9, 52.37], [4.95, 52.30], [4.85, 52.40], [4.9, 52.37]])
            ride["features"].insert(0, {"type": "Feature", "properties": {"name": "start pin"},
                                        "geometry": {"type": "Point", "coordinates": [0.0, 0.0]}})
            result = summary(ride).split("\\n")
        '''), ["name: Loop", "points: 4", "start: 52.370000,4.900000", "end: 52.370000,4.900000",
               "bbox: 52.300000,4.850000,52.400000,4.950000"],
          label="the LineString is not always the first feature; bbox from all points"),
        T(1, BIKE_FAKES + textwrap.dedent('''
            result = summary(_ride("Solo", [[-122.31, 47.579]])).split("\\n")
        '''), ["name: Solo", "points: 1", "start: 47.579000,-122.310000", "end: 47.579000,-122.310000",
               "bbox: 47.579000,-122.310000,47.579000,-122.310000"], label="one point; negative longitude; padding"),
        T(1, BIKE_FAKES + textwrap.dedent('''
            rng = _random.Random(1)
            coords = [[round(rng.uniform(4.8, 5.0), 6), round(rng.uniform(52.3, 52.4), 6)] for _ in range(100_000)]
            lines = summary(_ride("Big", coords)).split("\\n")
            lats = [c[1] for c in coords]; lons = [c[0] for c in coords]
            want = f"bbox: {min(lats):.6f},{min(lons):.6f},{max(lats):.6f},{max(lons):.6f}"
            result = [lines[1], lines[4] == want]
        '''), ["points: 100000", True], label="100,000 points", time_limit_ms=3000),
        T(2, BIKE_FAKES + textwrap.dedent('''
            client = _Client([_OK()])
            out = render_ride(client, _ride("R", [[4.9, 52.37], [4.95, 52.30], [4.85, 52.40]]), "pk_test")
            (method, path, kw), = client.calls
            result = [out[0], out[1] == _PNG, method, path, kw.get("json"), "data" in kw, kw.get("headers")]
        '''), ["rnd_abc", True, "post", "/v1/render",
               {"width": 640, "height": 480, "paths": [{"points": [[52.37, 4.9], [52.3, 4.95], [52.4, 4.85]]}]},
               False, {"X-Api-Key": "pk_test"}],
          label="one POST with json=, [lat, lon], the key header; returns id and bytes"),
        T(2, BIKE_FAKES + textwrap.dedent('''
            client = _Client([_OK()])
            render_ride(client, _ride("R", [[4.9, 52.37], [4.95, 52.30]]), "k", width=300, height=200)
            result = [client.calls[0][2]["json"]["width"], client.calls[0][2]["json"]["height"]]
        '''), [300, 200], label="width and height"),
        T(2, BIKE_FAKES + textwrap.dedent('''
            out = []
            for item in [_ERR(400, "paths[0].points needs at least 2 positions"), _ERR(401, "bad key"),
                         _Resp(404, b"not json"), ConnectionError("refused"), TimeoutError("slow")]:
                try:
                    render_ride(_Client([item] * 3), _ride("R", [[4.9, 52.37], [4.95, 52.30]]), "k")
                    out.append("no error")
                except ApiError as e:
                    out.append(["ApiError", e.status, e.message])
                except TransportError:
                    out.append("TransportError")
            result = out
        '''), [["ApiError", 400, "paths[0].points needs at least 2 positions"], ["ApiError", 401, "bad key"],
               ["ApiError", 404, None], "TransportError", "TransportError"],
          label="error status -> ApiError with the message; no response -> TransportError"),
        T(3, BIKE_FAKES + textwrap.dedent('''
            client = _Client([_OK()])
            render_ride(client, _ride("R", [[4.9, 52.37], [4.95, 52.30], [4.85, 52.40]]), "k", annotate=True)
            body = client.calls[0][2]["json"]
            result = [len(client.calls), body["paths"], body["markers"]]
        '''), [1, [{"points": [[52.37, 4.9], [52.3, 4.95], [52.4, 4.85]], "colors": ["#e4572e", "#2e86ab"]}],
               [{"at": [52.37, 4.9], "kind": "start"}, {"at": [52.4, 4.85], "kind": "end"}]],
          label="annotate: alternating colors, start and end markers, still one request"),
        T(3, BIKE_FAKES + textwrap.dedent('''
            ride = _ride("R", [[4.9, 52.37], [4.95, 52.30]])
            c1 = _Client([_ERR(503), TimeoutError("slow"), _OK()])
            out1 = render_ride(c1, ride, "k", annotate=True)
            c2 = _Client([_ERR(500), _ERR(502), _ERR(504), _OK()])
            try:
                render_ride(c2, ride, "k"); out2 = "no error"
            except ApiError as e:
                out2 = e.status
            c3 = _Client([ConnectionError("x")] * 3 + [_OK()])
            try:
                render_ride(c3, ride, "k"); out3 = "no error"
            except TransportError:
                out3 = "TransportError"
            result = [out1[0], len(c1.calls), out2, len(c2.calls), out3, len(c3.calls)]
        '''), ["rnd_abc", 3, 504, 3, "TransportError", 3], label="retries 5xx and no response: 3 attempts at most"),
        T(3, BIKE_FAKES + textwrap.dedent('''
            out = []
            for status in [400, 401, 404, 413, 429]:
                c = _Client([_ERR(status), _OK()])
                try:
                    render_ride(c, _ride("R", [[4.9, 52.37], [4.95, 52.30]]), "k")
                except ApiError as e:
                    out.append([e.status, len(c.calls)])
            result = out
        '''), [[400, 1], [401, 1], [404, 1], [413, 1], [429, 1]], label="never retries 4xx"),
        T(3, BIKE_FAKES + textwrap.dedent('''
            c = _Client([_OK()])
            render_ride(c, _ride("R", [[4.9, 52.37], [4.95, 52.30]]), "k", annotate=False)
            result = sorted(c.calls[0][2]["json"])
        '''), ["height", "paths", "width"], label="without annotate the request is part 2's"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            lms = [{"id": "lm_002", "name": "Westerkerk", "category": "church", "coordinates": [52.3745, 4.8840]},
                   {"id": "lm_001", "name": "Pedestrian bridge 12", "category": "bridge", "coordinates": [52.3798, 4.8821]}]
            c = _Client(_pages(lms))
            ride = _ride("R", [[4.8821, 52.3798], [4.8840, 52.3746]])
            result = [nearest_landmarks(c, ride, "k"), c.calls[0][2]["params"], c.calls[0][2]["headers"]]
        '''), [[{"point_index": 0, "landmark_id": "lm_001", "landmark_name": "Pedestrian bridge 12", "distance_m": 0.0},
                {"point_index": 1, "landmark_id": "lm_002", "landmark_name": "Westerkerk", "distance_m": 11.1}],
               {"limit": 10}, {"X-Api-Key": "k"}],
          label="one page: nearest per point, rounded to 0.1 m"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            lms = [{"id": f"lm_{i:03d}", "name": f"L{i}", "coordinates": [52.0 + i / 1000, 4.9]} for i in range(25)]
            c = _Client(_pages(lms))
            out = nearest_landmarks(c, _ride("R", [[4.9, 52.0245]]), "k")
            result = [out[0]["landmark_id"], [kw["params"] for _, _, kw in c.calls]]
        '''), ["lm_024", [{"limit": 10}, {"limit": 10, "page_token": "lmp_10"}, {"limit": 10, "page_token": "lmp_20"}]],
          label="follows next_page_token through every page; the best is on the last page"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            bad = [{"id": "", "name": "empty id", "coordinates": [52.0, 4.9]},
                   {"id": "lm_b", "name": None, "coordinates": [52.0, 4.9]},
                   {"id": "lm_c", "name": "bools", "coordinates": [True, False]},
                   {"id": "lm_d", "name": "three", "coordinates": [52.0, 4.9, 1.0]},
                   {"id": "lm_e", "name": "lat out of range", "coordinates": [95.0, 4.9]},
                   {"id": "lm_f", "name": "lon out of range", "coordinates": [52.0, 190.0]},
                   {"id": "lm_g", "name": "string", "coordinates": ["52.0", "4.9"]},
                   {"id": "lm_h", "name": "no coordinates"}, "not a dict"]
            good = [{"id": "lm_z", "name": "far but valid", "coordinates": [53.0, 4.9]}]
            out = nearest_landmarks(_Client(_pages(bad + good)), _ride("R", [[4.9, 52.0]]), "k")
            result = [out[0]["landmark_id"], out[0]["distance_m"]]
        '''), ["lm_z", 111194.9], label="unusable records are skipped"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            a = nearest_landmarks(_Client(_pages([{"id": "lm_c", "name": "bools", "coordinates": [True, False]},
                                                  {"id": "lm_z", "name": "ok", "coordinates": [2.0, 0.0]}])),
                                  _ride("R", [[0.0, 1.0]]), "k")
            b = nearest_landmarks(_Client(_pages([{"id": "lm_e", "name": "lat 95", "coordinates": [95.0, 180.0]},
                                                  {"id": "lm_f", "name": "lon 190", "coordinates": [90.0, 190.0]},
                                                  {"id": "lm_z", "name": "ok", "coordinates": [80.0, 180.0]}])),
                                  _ride("R", [[180.0, 90.0]]), "k")
            result = [a[0]["landmark_id"], b[0]["landmark_id"], b[0]["distance_m"]]
        '''), ["lm_z", "lm_z", 1111949.3], label="bad records are skipped even when they'd be nearest"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            lms = [{"id": "lm_9", "name": "east", "coordinates": [0.0, 0.001]},
                   {"id": "lm_10", "name": "west", "coordinates": [0.0, -0.001]}]
            out = nearest_landmarks(_Client(_pages(lms)), _ride("R", [[0.0, 0.0]]), "k")
            result = out[0]["landmark_id"]
        '''), "lm_10", label="a tie goes to the lower id (string order: lm_10 < lm_9)"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            lms = [{"id": f"lm_{i:02d}", "name": "x", "coordinates": [52.0, 4.9 + i / 100]} for i in range(15)]
            pages = _pages(lms)
            seen = {"n": 0}
            def flaky(method, path, kw):
                seen["n"] += 1
                if seen["n"] in (2, 3):
                    return _ERR(503) if seen["n"] == 2 else TimeoutError("slow")
                return pages(method, path, kw)
            c = _Client(flaky)
            out = nearest_landmarks(c, _ride("R", [[4.9, 52.0]]), "k")
            c2 = _Client([_Resp(data={"data": lms[:10], "next_page_token": "lmp_10"}), _ERR(400, "invalid page_token")])
            try:
                nearest_landmarks(c2, _ride("R", [[4.9, 52.0]]), "k"); err = None
            except BikemapError as e:
                err = [type(e).__name__, e.status, len(c2.calls)]
            result = [out[0]["landmark_id"], len(c.calls), err]
        '''), ["lm_00", 4, ["ApiError", 400, 2]], label="a page is retried like a render; a 4xx page raises"),
        T(4, BIKE_FAKES + textwrap.dedent('''
            import math
            rng = _random.Random(6)
            lms = [{"id": f"lm_{i:03d}", "name": f"L{i}", "coordinates": [rng.uniform(52.3, 52.4), rng.uniform(4.8, 5.0)]}
                   for i in range(200)]
            coords = [[rng.uniform(4.8, 5.0), rng.uniform(52.3, 52.4)] for _ in range(2000)]
            out = nearest_landmarks(_Client(_pages(lms)), _ride("R", coords), "k")
            def hav(a, b, c, d):
                p1, p2 = math.radians(a), math.radians(c)
                x = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
                return 2 * 6371000 * math.asin(math.sqrt(x))
            ok = True
            for i, (lon, lat) in enumerate(coords):
                d, lid = min((hav(lat, lon, *lm["coordinates"]), lm["id"]) for lm in lms)
                ok = ok and out[i] == {"point_index": i, "landmark_id": lid, "landmark_name": "L" + str(int(lid[3:])),
                                       "distance_m": round(d, 1)}
            result = [len(out), ok]
        '''), [2000, True], label="2,000 points x 200 landmarks against a direct scan", time_limit_ms=8000),
    ],
}

BIKE["editorial"] = [
    """
**What this part adds:** read the track out of a GeoJSON ride, swap each position to
`(lat, lon)`, and print a five-line summary with 6 decimals.

**How to spot it:** **integration work: read the docs, then glue.** The algorithms are trivial;
the points come from reading the format exactly (coordinate order, optional elevation, which
feature), producing the exact output, and later handling a real API's errors, retries and
pages. Most candidates finish 3 of 5 parts in the real round, so fast, correct plumbing wins.

**Brute force:** there's nothing to speed up. The slow path is guessing the format; read the
docs once and write the coordinate order down as a comment.

**Idea:** find the first `LineString` feature, map each position `[lon, lat, *rest]` to
`(lat, lon)`, then format the first, last and min / max values.

**Walkthrough** the statement's example:

```text
coordinates [lon, lat, ele?]   ->  (lat, lon)
[-0.12, 51.5, 3.0]                 (51.5, -0.12)        start
[-0.11, 51.505]                    (51.505, -0.11)
[-0.1, 51.51, 7.5]                 (51.51, -0.1)        end
bbox: min lat 51.5, min lon -0.12, max lat 51.51, max lon -0.1
```

**Steps:**

1. `feature = next(f for f in ride["features"] if f["geometry"]["type"] == "LineString")`.
2. `points = [(pos[1], pos[0]) for pos in coordinates]`: index, don't unpack two values.
3. Format with `f"{lat:.6f},{lon:.6f}"` and join five lines with `"\\n"`.

**Complexity:** O(points).

**Pitfalls:**

- Keeping `[lon, lat]`: everything still "works" and the map is drawn in the wrong place.
- `lon, lat = pos`: crashes on positions that carry an elevation.
- `features[0]` when the file has another feature first.
- `str(51.5)` prints `51.5`, not `51.500000`.
""",
    """
**What this part adds:** one authenticated `POST` with a JSON body, binary image back, and
errors turned into two exception types.

**Idea:** build the body with `[lat, lon]` points, call
`client.post(path, json=body, headers={"X-Api-Key": key}, timeout=5)`. On `200` return the
render id header and `content`; otherwise raise `ApiError` with the parsed message; turn
`ConnectionError` / `TimeoutError` into `TransportError`.

**Walkthrough:**

```text
body    {"width": 640, "height": 480, "paths": [{"points": [[52.37, 4.9], [52.3, 4.95], ...]}]}
200  -> ("rnd_abc", b"\\x89PNG...")          write it with open(path, "wb")
400  -> ApiError(400, "paths[0].points needs at least 2 positions")
404 with a non-JSON body -> ApiError(404, None)
ConnectionError -> TransportError
```

**Steps:**

1. Build the body from part 1's points.
2. Wrap the call in `try/except (ConnectionError, TimeoutError)`.
3. Check the status before touching the body; parse the error message defensively.

**Complexity:** O(points) to build the body.

**Pitfalls:**

- `data=body` (form-encoded) or `json=json.dumps(body)` (a JSON **string**).
- `response.json()` or `.text` on a PNG.
- Writing the output file before checking the status (in the real round the spec says an
  error must leave no file behind).
- The key in a query parameter or a bearer token when the docs say `X-Api-Key`.
- No `timeout`: a hung server hangs your program forever.
""",
    """
**What this part adds:** alternating segment colors, start and end markers, and bounded
retries on temporary failures.

**Idea:** the docs already offer `"colors": [c0, c1]`, which colors segment `k` with
`colors[k % 2]`, so there's no need to split the path into many paths. Put the retry in **one
helper** used for every API call: up to 3 attempts, retry on `500/502/503/504` and on no
response, never on `4xx`, with a short sleep in between.

**Walkthrough** the retry loop:

```text
attempt 1: 503            retryable -> sleep, try again
attempt 2: TimeoutError   retryable -> sleep, try again
attempt 3: 200            return

attempt 1: 429 / 400 / 401 / 404 / 413  -> raise ApiError at once (one call)
attempts 1-3: 500, 502, 504             -> raise ApiError(504) after the third
```

**Steps:**

1. `if annotate:` add `colors` to the path and the two markers (both `[lat, lon]`).
2. `for attempt in range(1, 4):` try the call; on a retryable outcome and attempts left,
   sleep and continue; otherwise return or raise.

**Complexity:** at most 3 requests per call.

**Pitfalls:**

- Retrying every error, including `400` (it will never succeed) or `401`.
- Retrying forever, or 3 **retries** (4 attempts) instead of 3 attempts.
- Splitting the route into one path per segment and losing the "single request" rule or the
  5,000-position limit.
- Markers in `[lon, lat]`: the markers land off the route.
- (Real round) `Retry-After` on `429`: the docs say retry, but this part's spec lists only
  the 5xx codes. Ask, or follow the spec.
""",
    """
**What this part adds:** follow pagination to fetch every landmark, drop invalid records, and
find each track point's nearest landmark with a deterministic tie-break.

**Idea:** loop pages through the same retrying helper until `next_page_token` is `None`. Filter
with one `usable(record)` function. For each point, take
`min((distance, id, record) for each landmark)`: tuples compare by distance, then by id.

**Walkthrough** (two landmarks, one point exactly between them):

```text
page 1: params {limit: 10}            -> 10 records, next "lmp_10"
page 2: params {limit: 10, page_token: "lmp_10"} -> 5 records, next None: stop

point (52.0, 4.9): lm_9 at 68.5 m, lm_10 at 68.5 m (same distance)
min over (68.5, "lm_10"), (68.5, "lm_9") -> "lm_10" ("lm_10" < "lm_9" as strings)
```

**Steps:**

1. Fetch all pages; keep usable records.
2. For each point (in order), compute the nearest with the tuple `min`.
3. Build the result dicts with `round(d, 1)`.

**Complexity:** O(points × landmarks) distance computations.

**Pitfalls:**

- Stopping after the first page.
- `isinstance(True, (int, float))` is true: `[True, False]` passes a naive number check.
- Forgetting the latitude / longitude ranges, or accepting 3-number coordinates.
- Rounding before comparing, which changes ties.
- Passing the landmark's `[lat, lon]` as `(lon, lat)` to `haversine_m`.

**Follow-ups:** Part 5 in the reported round computes ride statistics (elapsed time, distance,
average and maximum speed) while skipping glitched points: bad positions and missing or
non-UTC timestamps. For many points, use a spatial index (a grid or k-d tree) instead of
scanning every landmark; cache the landmark list since it changes rarely; and log every request
with its status and attempt number so failures can be diagnosed.
""",
]

BIKE["discussion_answers"] = [
    """
The nearest-landmark scan is 200,000 × 50,000 = 10¹⁰ haversine calls: far too slow. Options:

- **Spatial index:** bucket landmarks into a grid of cells (say 0.01° ≈ 1 km). For a point,
  search its cell and the neighbours, widening the ring until you've found a candidate and the
  ring is farther than the best distance so far. Or build a k-d tree / ball tree on the
  landmarks (`scipy.spatial.cKDTree` on 3-D unit vectors gives exact great-circle ordering).
- **Cheaper distance first:** an equirectangular approximation to rank candidates, then exact
  haversine for the few closest.
- **Fewer points:** simplify the track (Douglas–Peucker) or sample it if the product allows.

Also: the render API caps a request at 5,000 positions, so a long ride must be simplified or
split before rendering, and the landmark list should be fetched once and cached, not per ride.
""",
    """
Split the work by latency and cost:

- **Upload API** stores the raw ride file (object storage) and a ride row (id, user, status),
  returns at once, and enqueues a job. Use an **idempotency key** so a retried upload doesn't
  create two rides.
- **Workers** pull jobs: parse, validate, compute stats, call the render API with retries and
  backoff, and store the PNG. Rendering has no side effects, so retries are safe; cache images
  by a hash of the request body (the API's render id already identifies identical requests).
- **Rate limits:** the map API allows 20 requests per second per key, so throttle workers with
  a shared token bucket and back off on `429` with `Retry-After`.
- **Landmarks** are cached and refreshed periodically, with a spatial index built at refresh.
- **Status and failures:** the ride row goes `uploaded → processing → ready / failed`; failed
  jobs go to a dead-letter queue with the error, and clients poll or get a webhook.

Metrics on render latency, error rates by status code and queue depth tell you when to scale.
""",
    """
Inject the HTTP client (as these parts do) or use a local mock server, so tests never touch the
network:

```python
class FakeClient:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), []
    def post(self, path, **kw):
        self.calls.append((path, kw))
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item
```

What to test, one behaviour per test:

- **The request itself:** `json=` used, `[lat, lon]` order, the key header, a timeout.
- **Errors:** each status maps to the right exception and message; a non-JSON error body.
- **Retries:** 503 then 200 succeeds in 2 calls; three 5xx raise after exactly 3; a 4xx is
  never retried; a timeout counts as retryable.
- **Pagination:** every page fetched, tokens passed back, stop on `None`.
- **Data:** each kind of bad landmark record skipped; ties; the coordinate swap on a known point.

Keep one end-to-end test against the mock server for the happy path.
""",
]

PROBLEMS.append(BIKE)
