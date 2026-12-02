// Checks static/pycomplete.js: missing-import detection and type guessing.
// Usage: node tests/js/pycomplete_check.js SOLUTIONS.json   (prints "OK" or the failures)
global.document = { querySelectorAll: () => [] };
global.localStorage = { getItem: () => null, setItem: () => {} };
const fs = require("fs");
const path = require("path");
const PC = eval(fs.readFileSync(path.join(__dirname, "../../static/pycomplete.js"), "utf8") + "; PracticeComplete");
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

// Correct code (every reference solution) must never be told it's missing an import.
const sols = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
for (const [id, code] of Object.entries(sols)) {
  const m = Object.keys(PC.missingImports(code));
  if (m.length) failures.push(`false alarm in ${id}: ${m}`);
}
console.log(failures.length ? failures.join("\n") : "OK");
