// Checks static/pycomplete.js: missing-import detection and type guessing.
// Usage: node tests/js/pycomplete_check.js SOLUTIONS.json   (prints "OK" or the failures)
global.document = { querySelectorAll: () => [] };
global.localStorage = { getItem: () => null, setItem: () => {} };
const fs = require("fs");
const path = require("path");
global.window = {};
const read = (f) => fs.readFileSync(path.join(__dirname, "../../static", f), "utf8");
const PC = eval(read("pydocs.js") + read("pycomplete.js") + "; PracticeComplete");
const failures = [];

const missing = [
  ["q = deque()\nc = Counter(x)", ["Counter", "deque"]],
  ["from collections import deque\nq = deque()", []],
  ["heapq.heappush(h, 1)", ["heapq"]],
  ["import heapq\nheapq.heappush(h, 1)", []],
  ["def f(date, count):\n    return date.year + count(3)", []],
  ["for chain in chains:\n    chain.append(1)", []],
  ["s = 'Counter(x) deque()'  # Counter()", []],
  ["@lru_cache(maxsize=None)\ndef f(n): return n", ["lru_cache"]],
  ["@dataclass\nclass P:\n    x: int", ["dataclass"]],
  ["x = math.inf\ny = re.findall(p, s)", ["math", "re"]],
  ["total = Decimal('1.10')", ["Decimal"]],
  ["import datetime as dt\nnow = dt.datetime.now()", []],
  ["from collections.abc import Iterator\ndef f() -> Iterator[int]: yield 1", []],
];
for (const [code, want] of missing) {
  const got = Object.keys(PC.missingImports(code)).sort();
  if (JSON.stringify(got) !== JSON.stringify(want)) failures.push(`missingImports(${JSON.stringify(code)}) = ${got}, want ${want}`);
}

const types = [["q = deque(maxlen=3)", "q", "deque"], ["counts = Counter(words)", "counts", "Counter"],
               ["def f(nums: list[int]):", "nums", "list"], ["seen = set()", "seen", "set"], ["d = {}", "d", "dict"],
               ["self.cache = OrderedDict()", "self.cache", "OrderedDict"], ["name = 'x'.strip()", "name", "str"]];
for (const [code, name, want] of types) {
  const got = PC.guessType(code, name);
  if (got !== want) failures.push(`guessType(${JSON.stringify(code)}, ${name}) = ${got}, want ${want}`);
}

// Full types of expressions, from assignments, annotations, loops, chained calls and indexing.
const exprs = [
  ["groups = defaultdict(list)", "groups[k]", "list"],
  ["counts: dict[str, list[int]] = {}", "counts['a']", "list[int]"],
  ["def f(rows: list[str]):\n    for row in rows:\n        pass", "row", "str"],
  ["for line in text.splitlines():\n    pass", "line", "str"],
  ["parts = line.strip().split(',')", "parts", "list[str]"],
  ["parts = line.strip().split(',')", "parts[0]", "str"],
  ["c = Counter(words)", "c.most_common(1)", "list[tuple[?, int]]"],
  ["q = deque([start])\nnode = q.popleft()", "q", "deque[?]"],
  ["nums: list[int] = []\nfor i, x in enumerate(nums):\n    pass", "x", "int"],
  ["nums: list[int] = []\nfor i, x in enumerate(nums):\n    pass", "i", "int"],
  ["d: dict[str, int] = {}\nfor k, v in d.items():\n    pass", "v", "int"],
  ["m = re.match(r'(\\d+)', s)", "m", "Match"],
  ["import re\npat = re.compile('x')\nm = pat.search(s)", "m", "Match"],
  ["s = 'abc'\ns = s.upper()", "s", "str"],
  ["from datetime import datetime\nnow = datetime.now()", "now", "datetime"],
  ["from datetime import datetime\nnow = datetime.now()", "now.date()", "date"],
  ["class Account:\n    def __init__(self):\n        self.history = []\n    def add(self):\n        self.", "self.history", "list[?]"],
  ["class Bank:\n    pass\nb = Bank()", "b", "class:Bank"],
  ["with open(p) as f:\n    pass", "f", "file"],
  ["resp = requests.get(url)", "resp", "Response"],
  ["h = []\nheappush(h, (1, 'a'))\nitems: list[tuple[int, str]] = []\ntop = heappop(items)", "top", "tuple[int, str]"],
];
for (const [code, expr, want] of exprs) {
  const got = PC.typeOf(code, expr);
  if (got !== want) failures.push(`typeOf(${JSON.stringify(code)}, ${expr}) = ${got}, want ${want}`);
}

// Members of your own classes after "self.".
const cls = "class LRU:\n    def __init__(self, cap: int):\n        self.cap = cap\n        self.items = OrderedDict()\n" +
            "    def get(self, key):\n        \"\"\"Value for key, or -1.\"\"\"\n        return self.items.get(key, -1)\n";
const doc = PC.docFor(cls, "LRU(3).get");
if (!doc || doc[0] !== "get(key)" || doc[1] !== "Value for key, or -1.") failures.push(`docFor LRU.get = ${JSON.stringify(doc)}`);
if (PC.typeOf(cls, "LRU(1).items") !== "OrderedDict") failures.push(`LRU.items type = ${PC.typeOf(cls, "LRU(1).items")}`);
if (PC.typeOf(cls, "LRU(1).cap") !== "int") failures.push(`LRU.cap type = ${PC.typeOf(cls, "LRU(1).cap")}`);

// Fuzzy matching.
const scores = [["most_common", "mc", 2], ["popleft", "pop", 0], ["popleft", "ppl", 4], ["defaultdict", "dd", 4],
                ["append", "x", null], ["bisect_left", "bl", 2], ["setdefault", "SetD", 1]];
for (const [name, typed, want] of scores) {
  const got = PC.score(name, typed);
  if (got !== want) failures.push(`score(${name}, ${typed}) = ${got}, want ${want}`);
}

// Signature help: the active parameter.
const sp = PC.sigParts("heappush(heap, item)", 1, null);
if (sp.params[sp.active] !== "item") failures.push("sigParts heappush arg 1");
const sk = PC.sigParts("sorted(iterable, *, key=None, reverse=False)", 1, "key");
if (sk.params[sk.active] !== "key=None") failures.push("sigParts sorted key=");
const sr = PC.sigParts("range(stop) / range(start, stop, step=1)", 1, null);
if (sr.params[sr.active] !== "stop" || sr.params.length !== 3) failures.push("sigParts range alternatives");

// Every documented signature parses.
for (const group of [PyDocs.builtins, ...Object.values(PyDocs.types), ...Object.values(PyDocs.modules)]) {
  for (const [name, d] of Object.entries(group)) {
    if (!Array.isArray(d) || d.length !== 4) failures.push(`bad doc entry ${name}`);
  }
}

// Correct code (every reference solution) must never be told it's missing an import.
const sols = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
for (const [id, code] of Object.entries(sols)) {
  const m = Object.keys(PC.missingImports(code));
  if (m.length) failures.push(`false alarm in ${id}: ${m}`);
}
console.log(failures.length ? failures.join("\n") : "OK");
