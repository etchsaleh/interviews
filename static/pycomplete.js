/* Python autocomplete for the CodeMirror editors, with automatic imports.

   - Keywords, built-ins and names already in the code.
   - After "x." the methods of x's type when it can be guessed from the code (q = deque(),
     counts: dict[str, int] = {}, ...), otherwise the common container and string methods.
   - After "module." that module's members; after "from m import " / "import " the names.
   - Picking a standard-library name that isn't imported yet (Counter, deque, heappush,
     lru_cache, dataclass, ...) also adds its import at the top of the code.
   - An "Imports" panel maps Java types to their Python equivalents, with an insert button.
   - Typing completions pop up automatically when the toggle is on (remembered); Ctrl/⌘+Space
     always opens them. */
var PracticeComplete = (function () {
  "use strict";
  var KEY = "autocomplete";

  // ------------------------------------------------------------- catalogue
  // module -> {member: description}
  var MODULES = {
    collections: {
      Counter: "dict of counts; most_common(n), +, -", defaultdict: "dict with a default factory, e.g. defaultdict(list)",
      deque: "double-ended queue: append/appendleft/pop/popleft O(1)", OrderedDict: "dict with move_to_end / popitem(last=False)",
      namedtuple: "tuple with named fields", ChainMap: "layered dict lookups"
    },
    heapq: {
      heappush: "push onto a min-heap", heappop: "pop the smallest", heapify: "list -> heap in place, O(n)",
      heappushpop: "push then pop (faster)", heapreplace: "pop then push", nlargest: "n largest, with key=", nsmallest: "n smallest, with key=",
      merge: "merge sorted iterables lazily"
    },
    bisect: {
      bisect_left: "insertion index (before equal items)", bisect_right: "insertion index (after equal items)",
      bisect: "same as bisect_right", insort: "insert keeping the list sorted", insort_left: "insert before equal items"
    },
    itertools: {
      accumulate: "running totals", groupby: "group consecutive equal keys (sort first)", chain: "concatenate iterables",
      islice: "slice an iterator", product: "cartesian product", permutations: "orderings", combinations: "subsets of size r",
      combinations_with_replacement: "subsets with repeats", pairwise: "overlapping pairs (3.10+)", count: "infinite counter",
      cycle: "repeat forever", repeat: "repeat a value", zip_longest: "zip, padding the shorter", starmap: "map with unpacking",
      takewhile: "take while true", dropwhile: "skip while true", tee: "split one iterator in n"
    },
    functools: {
      lru_cache: "memoize a function (@lru_cache(maxsize=None))", cache: "unbounded memoize (3.9+)", reduce: "fold a sequence",
      partial: "freeze some arguments", cmp_to_key: "use a Java-style comparator as a sort key", wraps: "for writing decorators",
      total_ordering: "fill in comparison methods", cached_property: "computed once per instance"
    },
    operator: { itemgetter: "key=itemgetter('name')", attrgetter: "key=attrgetter('age')", add: "a + b", mul: "a * b" },
    math: {
      inf: "infinity", ceil: "round up", floor: "round down", sqrt: "square root", isqrt: "integer square root", gcd: "greatest common divisor",
      lcm: "least common multiple", log: "logarithm", log2: "log base 2", pow: "float power", factorial: "n!", comb: "n choose k",
      perm: "n permute k", isclose: "float comparison", fsum: "accurate float sum", pi: "3.14159…", prod: "product of an iterable"
    },
    statistics: { mean: "average", median: "middle value", mode: "most common", stdev: "sample std dev", pstdev: "population std dev", quantiles: "cut points" },
    random: { randint: "int in [a, b]", choice: "one element", choices: "k with replacement", sample: "k without replacement", shuffle: "in place", random: "float in [0, 1)", seed: "reproducible" },
    re: {
      compile: "compile a pattern", match: "match at the start", fullmatch: "match the whole string", search: "first match anywhere",
      findall: "all matches as strings", finditer: "all matches as Match objects", sub: "replace", split: "split on a pattern",
      escape: "escape special characters", IGNORECASE: "flag", MULTILINE: "flag", DOTALL: "flag"
    },
    string: { ascii_lowercase: "'abc…z'", ascii_uppercase: "'ABC…Z'", ascii_letters: "both cases", digits: "'0123456789'", punctuation: "punctuation characters" },
    json: { loads: "str -> object", dumps: "object -> str (indent=, sort_keys=, default=)", load: "file -> object", dump: "object -> file" },
    csv: { reader: "rows as lists", DictReader: "rows as dicts by header", writer: "write rows", DictWriter: "write dicts" },
    io: { StringIO: "a file-like string (feed csv from text)", BytesIO: "file-like bytes" },
    datetime: {
      datetime: "date and time", date: "calendar date", time: "time of day", timedelta: "a duration", timezone: "fixed-offset zone; timezone.utc"
    },
    zoneinfo: { ZoneInfo: "IANA time zone, e.g. ZoneInfo('Europe/London')" },
    time: { time: "epoch seconds (float)", perf_counter: "timer for measuring", sleep: "pause", strptime: "parse to struct_time", gmtime: "UTC struct_time" },
    calendar: { timegm: "UTC struct_time -> epoch seconds", monthrange: "(first weekday, days in month)", isleap: "leap year?" },
    decimal: { Decimal: "exact decimal money: Decimal('19.99')", ROUND_HALF_UP: "rounding mode", InvalidOperation: "bad input" },
    fractions: { Fraction: "exact rational number" },
    dataclasses: { dataclass: "@dataclass: __init__, __repr__, __eq__ for you", field: "field(default_factory=list)", asdict: "dataclass -> dict", replace: "copy with changes" },
    enum: { Enum: "enumeration", IntEnum: "enum that is an int", auto: "automatic value" },
    typing: { Optional: "X or None", Any: "anything", Iterable: "iterable type", Iterator: "iterator type", Callable: "function type", NamedTuple: "typed namedtuple", TypedDict: "typed dict", Protocol: "structural interface" },
    pathlib: { Path: "filesystem path: / joins, .read_text(), .glob()", PurePosixPath: "path parsing without the filesystem" },
    os: { path: "os.path helpers", walk: "walk a directory tree", listdir: "names in a directory", makedirs: "create directories", remove: "delete a file", environ: "environment variables", getcwd: "current directory" },
    sys: { maxsize: "largest int index", setrecursionlimit: "deeper recursion", stdin: "standard input", argv: "command-line arguments" },
    copy: { copy: "shallow copy", deepcopy: "deep copy (nested lists)" },
    contextlib: { contextmanager: "@contextmanager generator -> with-block", suppress: "ignore listed exceptions" },
    hashlib: { sha256: "hash bytes", md5: "hash bytes (not for security)" },
    uuid: { uuid4: "random UUID" },
    textwrap: { dedent: "remove common indentation", wrap: "wrap long text" },
    abc: { ABC: "abstract base class", abstractmethod: "@abstractmethod" },
    "concurrent.futures": { ThreadPoolExecutor: "pool of threads: pool.map(fn, items)", as_completed: "results as they finish" },
    unittest: { TestCase: "test class" }
  };
  // Module members worth offering as bare names with a "from" import.
  var FROM_IMPORTS = ["Counter", "defaultdict", "deque", "OrderedDict", "namedtuple", "ChainMap",
    "heappush", "heappop", "heapify", "heappushpop", "nlargest", "nsmallest", "bisect_left", "bisect_right", "insort",
    "accumulate", "groupby", "chain", "islice", "product", "permutations", "combinations", "pairwise", "zip_longest",
    "lru_cache", "cache", "reduce", "partial", "cmp_to_key", "itemgetter", "attrgetter",
    "dataclass", "field", "Enum", "auto", "Optional", "Any", "Iterable", "Callable",
    "datetime", "date", "timedelta", "timezone", "ZoneInfo", "Decimal", "ROUND_HALF_UP", "Fraction", "Path",
    "StringIO", "contextmanager", "suppress", "ThreadPoolExecutor", "deepcopy", "dedent", "timegm"];
  var FROM_OF = {};
  Object.keys(MODULES).forEach(function (m) {
    Object.keys(MODULES[m]).forEach(function (name) {
      if (FROM_IMPORTS.indexOf(name) >= 0 && !FROM_OF[name]) FROM_OF[name] = m;
    });
  });
  FROM_OF.datetime = "datetime";  // `from datetime import datetime` is the common form

  var KEYWORDS = ("False None True and as assert async await break class continue def del elif else except finally for " +
    "from global if import in is lambda nonlocal not or pass raise return try while with yield match case").split(" ");
  var BUILTINS = {
    len: "length", range: "range(start, stop, step)", enumerate: "index, item pairs", zip: "pair up iterables (strict=True)",
    sorted: "new sorted list (key=, reverse=)", reversed: "reverse iterator", sum: "total", min: "smallest (key=, default=)",
    max: "largest (key=, default=)", abs: "absolute value", any: "True if any truthy", all: "True if all truthy", map: "apply to each",
    filter: "keep matching", list: "list(iterable)", dict: "dict(pairs or **kwargs)", set: "set(iterable)", frozenset: "immutable set",
    tuple: "tuple(iterable)", str: "text", int: "int(x, base)", float: "float", bool: "bool", print: "print(*args, sep=, end=)",
    isinstance: "type check", type: "type of a value", divmod: "(quotient, remainder)", round: "banker's rounding",
    ord: "char -> code point", chr: "code point -> char", hash: "hash value", id: "identity", iter: "iterator", next: "next(it, default)",
    open: "with open(path) as f:", input: "read a line", repr: "debug text", hex: "hex string", bin: "binary string", pow: "pow(b, e, mod)",
    getattr: "attribute by name", setattr: "set attribute", hasattr: "has attribute?", vars: "object __dict__", super: "parent class",
    object: "base class", property: "@property", staticmethod: "@staticmethod", classmethod: "@classmethod", callable: "is it callable?",
    slice: "slice object", bytes: "bytes", bytearray: "mutable bytes", ValueError: "exception", KeyError: "exception",
    IndexError: "exception", TypeError: "exception", RuntimeError: "exception", Exception: "base exception",
    StopIteration: "exception", NotImplementedError: "exception", ZeroDivisionError: "exception", AssertionError: "exception"
  };

  // type -> {method: description}
  var TYPES = {
    list: { append: "add to the end", extend: "add many", insert: "insert(i, x)", pop: "pop(i=-1)", remove: "first equal value",
      index: "position of a value", count: "occurrences", sort: "in place (key=, reverse=); returns None", reverse: "in place",
      copy: "shallow copy", clear: "empty it" },
    dict: { get: "get(key, default)", items: "(key, value) pairs", keys: "keys view", values: "values view", setdefault: "get or insert default",
      pop: "pop(key, default)", popitem: "remove last inserted", update: "merge in place", copy: "shallow copy", clear: "empty it",
      fromkeys: "dict.fromkeys(keys, value)" },
    set: { add: "add one", update: "add many", remove: "KeyError if missing", discard: "remove if present", pop: "remove any",
      union: "a | b", intersection: "a & b", difference: "a - b", symmetric_difference: "a ^ b", issubset: "a <= b",
      issuperset: "a >= b", isdisjoint: "no common items", copy: "shallow copy" },
    str: { split: "split(sep=None, maxsplit=-1)", join: "sep.join(strings)", strip: "trim whitespace", lstrip: "trim left", rstrip: "trim right",
      lower: "lower case", upper: "upper case", casefold: "for case-insensitive compare", title: "Title Case", startswith: "prefix (tuple ok)",
      endswith: "suffix (tuple ok)", find: "index or -1", index: "index or ValueError", replace: "replace(old, new)", count: "occurrences",
      isdigit: "all digits?", isalpha: "all letters?", isalnum: "letters or digits?", isspace: "whitespace?", partition: "(head, sep, tail)",
      rpartition: "split at the last sep", splitlines: "lines", zfill: "pad with zeros", ljust: "pad right", rjust: "pad left",
      center: "pad both", format: "str.format", removeprefix: "3.9+", removesuffix: "3.9+", encode: "str -> bytes", translate: "map characters" },
    deque: { append: "add right", appendleft: "add left", pop: "remove right", popleft: "remove left, O(1)", extend: "add many right",
      extendleft: "add many left", rotate: "rotate(n)", maxlen: "fixed size", clear: "empty it" },
    Counter: { most_common: "[(item, count)] highest first", elements: "items repeated by count", total: "sum of counts (3.10+)",
      update: "add counts", subtract: "subtract counts" },
    OrderedDict: { move_to_end: "move_to_end(key, last=True)", popitem: "popitem(last=False) = oldest" },
    file: { read: "whole file", readline: "one line", readlines: "all lines", write: "write text", close: "close" },
    datetime: { strftime: "format", isoformat: "ISO 8601 text", date: "date part", replace: "copy with changes", astimezone: "convert zone",
      timestamp: "epoch seconds", weekday: "Mon=0", year: "", month: "", day: "", hour: "", minute: "" },
    Path: { read_text: "file contents", write_text: "write file", exists: "exists?", is_file: "a file?", is_dir: "a directory?",
      glob: "matching paths", rglob: "recursive glob", iterdir: "children", mkdir: "create (parents=True)", name: "file name",
      stem: "name without suffix", suffix: "extension", parent: "parent directory", resolve: "absolute path" }
  };
  TYPES.defaultdict = TYPES.dict;
  Object.keys(TYPES.dict).forEach(function (k) { if (!TYPES.Counter[k]) TYPES.Counter[k] = TYPES.dict[k]; });
  Object.keys(TYPES.dict).forEach(function (k) { if (!TYPES.OrderedDict[k]) TYPES.OrderedDict[k] = TYPES.dict[k]; });

  // Java -> Python, for the Imports panel and NameError help.
  var JAVA = [
    ["HashMap", "dict", "", "Built in: {}, d.get(k, default), d.items()"],
    ["LinkedHashMap", "dict", "", "Plain dicts keep insertion order"],
    ["LinkedHashMap (LRU)", "OrderedDict", "from collections import OrderedDict", "move_to_end(key), popitem(last=False)"],
    ["TreeMap / TreeSet", "sorted list + bisect", "import bisect", "No built-in sorted map; bisect.insort keeps a list sorted (sortedcontainers is third-party)"],
    ["HashSet", "set", "", "Built in: set(), {1, 2}, a & b, a | b"],
    ["LinkedHashSet", "dict.fromkeys", "", "list(dict.fromkeys(items)) dedupes keeping order"],
    ["ArrayList", "list", "", "Built in: [], append, pop, slicing"],
    ["LinkedList / ArrayDeque / Queue / Deque", "deque", "from collections import deque", "append, popleft: O(1) at both ends"],
    ["Stack", "list", "", "append to push, pop to pop"],
    ["PriorityQueue", "heapq", "import heapq", "Min-heap on a list: heappush, heappop; push (-priority, item) for max-first"],
    ["Map counting (merge / getOrDefault)", "Counter", "from collections import Counter", "Counter(words).most_common(3)"],
    ["Map<K, List<V>> computeIfAbsent", "defaultdict", "from collections import defaultdict", "groups = defaultdict(list)"],
    ["record / POJO / Lombok", "dataclass", "from dataclasses import dataclass", "@dataclass gives __init__, __repr__, __eq__"],
    ["Pair / tuple record", "namedtuple", "from collections import namedtuple", "Or just a tuple: (x, y)"],
    ["enum", "Enum", "from enum import Enum", "class Color(Enum): RED = 1"],
    ["Optional<T>", "None / Optional", "from typing import Optional", "Return None; annotate as int | None (3.10+)"],
    ["Comparator", "key=", "", "sorted(xs, key=lambda x: (x.age, x.name)); reverse=True"],
    ["Comparator (compare method)", "cmp_to_key", "from functools import cmp_to_key", "sorted(xs, key=cmp_to_key(compare))"],
    ["Collections.sort / Arrays.sort", "sorted / list.sort", "", "sorted() returns a new list; .sort() sorts in place and returns None"],
    ["Arrays.binarySearch", "bisect", "import bisect", "bisect.bisect_left(sorted_list, x)"],
    ["Collectors.groupingBy", "defaultdict / groupby", "from itertools import groupby", "groupby needs sorted input; defaultdict(list) doesn't"],
    ["Stream map / filter", "comprehension", "", "[f(x) for x in xs if cond(x)]"],
    ["Stream.limit / skip", "islice", "from itertools import islice", "islice(iterable, start, stop)"],
    ["Iterator / Iterable", "generator", "", "def gen(): yield x"],
    ["memoization (HashMap cache)", "lru_cache / cache", "from functools import lru_cache", "@lru_cache(maxsize=None) above the function"],
    ["BigDecimal", "Decimal", "from decimal import Decimal", "Decimal('19.99'); never Decimal(19.99)"],
    ["BigInteger / long", "int", "", "Python ints have no size limit"],
    ["Math", "math", "import math", "math.ceil, math.inf, math.gcd, math.isqrt"],
    ["Random", "random", "import random", "random.choice, random.randint(a, b)"],
    ["LocalDate / LocalDateTime", "date / datetime", "from datetime import date, datetime", "datetime.fromisoformat(s), d.strftime('%Y-%m-%d')"],
    ["Duration", "timedelta", "from datetime import timedelta", "now + timedelta(days=1)"],
    ["ZoneId / ZonedDateTime", "ZoneInfo", "from zoneinfo import ZoneInfo", "dt.astimezone(ZoneInfo('Europe/London'))"],
    ["Pattern / Matcher", "re", "import re", "re.fullmatch, re.findall, re.compile(p).search(s)"],
    ["StringBuilder", "join / f-string", "", "''.join(parts); f'{name}: {total:.2f}'"],
    ["Files / Paths", "Path", "from pathlib import Path", "Path('a') / 'b.txt', .read_text()"],
    ["Jackson / Gson", "json", "import json", "json.loads(text), json.dumps(obj)"],
    ["OpenCSV", "csv", "import csv", "csv.DictReader(io.StringIO(text))"],
    ["ExecutorService", "ThreadPoolExecutor", "from concurrent.futures import ThreadPoolExecutor", "with ThreadPoolExecutor(8) as pool: pool.map(fn, items)"],
    ["Collections.unmodifiableList", "tuple / frozenset", "", "tuple(xs), frozenset(xs)"],
    ["Objects.equals / hashCode", "@dataclass(frozen=True)", "from dataclasses import dataclass", "Hashable value objects for dict keys and sets"],
    ["deep copy (clone)", "deepcopy", "from copy import deepcopy", "copy.copy is shallow"]
  ];

  // ------------------------------------------------------------- settings
  function enabled() {
    if (document.body.classList.contains("doc-mode")) return false;  // Google-style doc: no help
    try { return localStorage.getItem(KEY) !== "off"; } catch (e) { return true; }
  }
  function setEnabled(on) {
    try { localStorage.setItem(KEY, on ? "on" : "off"); } catch (e) { /* no storage */ }
    document.querySelectorAll(".complete-toggle input").forEach(function (i) { i.checked = on; });
  }

  // ------------------------------------------------------------- analysis
  function importedNames(text) {
    var names = {};
    text.replace(/^\s*from\s+([\w.]+)\s+import\s+\(?([^)\n]+)\)?/gm, function (_, mod, list) {
      list.split(",").forEach(function (part) {
        var bits = part.trim().split(/\s+as\s+/);
        if (bits[0]) names[(bits[1] || bits[0]).trim()] = { module: mod, name: bits[0].trim() };
      });
    });
    text.replace(/^\s*import\s+([^\n]+)/gm, function (_, list) {
      list.split(",").forEach(function (part) {
        var bits = part.trim().split(/\s+as\s+/);
        if (bits[0]) names[(bits[1] || bits[0]).trim()] = { module: bits[0].trim(), name: null };
      });
    });
    return names;
  }

  // Guess the type of `name` from assignments and annotations in the code.
  function guessType(text, name) {
    var esc = name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    var ann = new RegExp("(?:^|[(,\\s])" + esc + "\\s*:\\s*([A-Za-z_][\\w.]*)", "m").exec(text);
    if (ann) {
      var t = ann[1].split(".").pop();
      if (TYPES[t]) return t;
      if (t === "Dict") return "dict";
      if (t === "List") return "list";
    }
    var re = new RegExp("(?:^|\\s)" + esc + "\\s*(?::[^=\\n]+)?=\\s*([^\\n]+)", "gm"), m, last = null;
    while ((m = re.exec(text))) last = m[1].trim();
    if (!last) return null;
    if (/^(collections\.)?deque\(/.test(last)) return "deque";
    if (/^(collections\.)?Counter\(/.test(last)) return "Counter";
    if (/^(collections\.)?OrderedDict\(/.test(last)) return "OrderedDict";
    if (/^(collections\.)?defaultdict\(/.test(last)) return "dict";
    if (/^(dict\(|\{\s*\}|\{[^}]*:)/.test(last)) return "dict";
    if (/^(set\(|frozenset\(|\{)/.test(last)) return "set";
    if (/^(list\(|sorted\(|\[)/.test(last)) return "list";
    if (/^(str\(|f?["']|["']{3})/.test(last) || /\.(strip|lower|upper|join|replace)\(/.test(last)) return "str";
    if (/^(open\()/.test(last)) return "file";
    if (/^(Path\(|pathlib\.Path\()/.test(last)) return "Path";
    if (/^(datetime\.(now|fromisoformat|strptime)|datetime\()/.test(last)) return "datetime";
    return null;
  }

  function wordsInCode(text) {
    var seen = {};
    (text.match(/[A-Za-z_][A-Za-z0-9_]{2,}/g) || []).forEach(function (w) { seen[w] = true; });
    return Object.keys(seen);
  }

  // ------------------------------------------------------------- hinting
  function item(text, detail, kind, extra) {
    var o = { text: text, detail: detail || "", kind: kind, render: render };
    if (extra) Object.keys(extra).forEach(function (k) { o[k] = extra[k]; });
    return o;
  }

  function render(el, self, data) {
    var name = document.createElement("span");
    name.className = "hint-name";
    name.textContent = data.text;
    var badge = document.createElement("span");
    badge.className = "hint-kind hint-" + data.kind;
    badge.textContent = data.kind;
    var detail = document.createElement("span");
    detail.className = "hint-detail";
    detail.textContent = data.detail;
    el.appendChild(badge);
    el.appendChild(name);
    el.appendChild(detail);
  }

  function rank(list, prefix) {
    var lower = prefix.toLowerCase();
    var starts = [], contains = [];
    list.forEach(function (it) {
      var t = it.text.toLowerCase();
      if (!prefix || t.indexOf(lower) === 0) starts.push(it);
      else if (prefix.length >= 2 && t.indexOf(lower) > 0) contains.push(it);
    });
    var seen = {};
    return starts.concat(contains).filter(function (it) {
      if (seen[it.text] || it.text === prefix) return false;
      seen[it.text] = true;
      return true;
    }).slice(0, 60);
  }

  function hint(cm) {
    var cur = cm.getCursor();
    var line = cm.getLine(cur.line).slice(0, cur.ch);
    var word = /[A-Za-z_][\w]*$/.exec(line);
    var prefix = word ? word[0] : "";
    var start = cur.ch - prefix.length;
    var before = line.slice(0, start);
    var text = cm.getValue();
    var from = CodeMirror.Pos(cur.line, start), to = cur;
    var list;

    var fromImport = /^\s*from\s+([\w.]+)\s+import\s+(?:\(?[\w\s,]*,\s*)?$/.exec(before);
    if (fromImport) {
      var members = MODULES[fromImport[1]] || {};
      list = Object.keys(members).map(function (k) { return item(k, members[k], "name"); });
    } else if (/^\s*(import|from)\s+$/.test(before)) {
      list = Object.keys(MODULES).map(function (m) {
        return item(m, Object.keys(MODULES[m]).slice(0, 4).join(", "), "module");
      });
    } else if (/\.$/.test(before)) {
      var owner = /([A-Za-z_][\w.]*)\.$/.exec(before);
      var obj = owner ? owner[1] : "";
      var imported = importedNames(text);
      var mod = MODULES[obj] ? obj : (imported[obj] && imported[obj].name === null && MODULES[imported[obj].module] ? imported[obj].module : null);
      if (mod) {
        list = Object.keys(MODULES[mod]).map(function (k) { return item(k, MODULES[mod][k], "member"); });
      } else {
        var type = guessType(text, obj);
        var types = type ? [type] : ["list", "dict", "str", "set", "deque", "Counter"];
        list = [];
        types.forEach(function (t) {
          Object.keys(TYPES[t]).forEach(function (k) { list.push(item(k, (type ? "" : t + " · ") + TYPES[t][k], "method")); });
        });
      }
    } else {
      if (!prefix) return null;
      if (/(^|[^\w.])(def|class)\s+$/.test(before)) return null;  // naming something new
      var imported2 = importedNames(text);
      list = [];
      KEYWORDS.forEach(function (k) { list.push(item(k, "keyword", "keyword")); });
      Object.keys(BUILTINS).forEach(function (k) { list.push(item(k, BUILTINS[k], "builtin")); });
      Object.keys(MODULES).forEach(function (m) {
        if (m.indexOf(".") >= 0) return;
        list.push(item(m, imported2[m] ? "module" : "module · adds import " + m, "module",
          imported2[m] ? null : { importLine: "import " + m }));
      });
      Object.keys(FROM_OF).forEach(function (name) {
        var mod = FROM_OF[name];
        var desc = MODULES[mod][name] || "";
        list.push(item(name, imported2[name] ? desc : desc + " · from " + mod, "import",
          imported2[name] ? null : { fromModule: mod }));
      });
      wordsInCode(text).forEach(function (w) {
        if (w !== prefix) list.push(item(w, "in your code", "local"));
      });
    }
    list = rank(list, prefix);
    if (!list.length) return null;
    list.forEach(function (it) { it.hint = apply; });
    return { list: list, from: from, to: to };
  }

  function apply(cm, data, completion) {
    cm.replaceRange(completion.text, data.from, data.to, "complete");
    if (completion.fromModule) addImport(cm, completion.fromModule, completion.text);
    else if (completion.importLine) addImportLine(cm, completion.importLine);
  }

  // ------------------------------------------------------------- imports
  function importBlockEnd(cm) {
    var last = -1;
    for (var i = 0; i < cm.lineCount(); i++) {
      var l = cm.getLine(i);
      if (/^(import|from)\s/.test(l)) last = i;
      else if (l.trim() && !/^#/.test(l) && !/^("""|''')/.test(l) && last >= 0) break;
    }
    return last;
  }

  function addImportLine(cm, line) {
    var mod = line.replace(/^import\s+/, "");
    for (var i = 0; i < cm.lineCount(); i++) {
      if (new RegExp("^import\\s+([\\w.]+\\s*,\\s*)*" + mod.replace(".", "\\.") + "\\b").test(cm.getLine(i))) return false;
    }
    var at = importBlockEnd(cm) + 1;
    cm.replaceRange(line + "\n" + (at === 0 && cm.getLine(0).trim() ? "\n" : ""), CodeMirror.Pos(at, 0));
    return true;
  }

  function addImport(cm, module, name) {
    for (var i = 0; i < cm.lineCount(); i++) {
      var l = cm.getLine(i);
      var m = new RegExp("^from\\s+" + module.replace(".", "\\.") + "\\s+import\\s+(.+)$").exec(l);
      if (m) {
        var names = m[1].split(",").map(function (s) { return s.trim(); });
        if (names.indexOf(name) >= 0) return false;
        cm.replaceRange(", " + name, CodeMirror.Pos(i, l.length));
        return true;
      }
    }
    return addImportLine(cm, "from " + module + " import " + name);
  }

  // Insert a full import statement ("import heapq", "from collections import deque, Counter").
  function insertStatement(cm, statement) {
    var m = /^from\s+([\w.]+)\s+import\s+(.+)$/.exec(statement);
    var changed = false;
    if (m) m[2].split(",").forEach(function (n) { changed = addImport(cm, m[1], n.trim()) || changed; });
    else changed = addImportLine(cm, statement);
    return changed;
  }

  // The import for a name used without one (for NameError help), or null.
  function importFor(name) {
    if (FROM_OF[name]) return "from " + FROM_OF[name] + " import " + name;
    if (MODULES[name]) return "import " + name;
    return null;
  }

  // Standard-library names the code uses without importing them: {name: "import line"}.
  function missingImports(text) {
    var code = text.replace(/("""|\'\'\')[\s\S]*?\1/g, "")
      .replace(/(["'])(?:\\.|(?!\1)[^\\\n])*\1/g, '""')
      .replace(/#.*$/gm, "");
    var imported = importedNames(code), defined = {};
    function define(list) {
      list.split(",").forEach(function (part) {
        var n = part.replace(/[:=*].*$/, "").replace(/[()\s]/g, "");
        if (n) defined[n] = true;
      });
    }
    code.replace(/^\s*(?:async\s+)?(?:def|class)\s+(\w+)/gm, function (_, n) { defined[n] = true; return _; });
    code.replace(/def\s+\w+\s*\(([^)]*)\)/g, function (_, params) { define(params); return _; });
    code.replace(/^\s*([\w\s,()]+?)\s*(?::[^=\n]*)?=(?!=)/gm, function (_, targets) { define(targets); return _; });
    code.replace(/\bfor\s+([\w\s,()]+?)\s+in\b/g, function (_, targets) { define(targets); return _; });
    code.replace(/\b(?:as|lambda)\s+([\w\s,]+?)\s*[:)]/g, function (_, targets) { define(targets); return _; });
    var need = {};
    code = code.replace(/^\s*(?:from|import)\s.*$/gm, "");  // usages only, not the import lines themselves
    code.replace(/(^|[^\w.])@?([A-Za-z_]\w*)\s*(?=[(.\[]|$)/gm, function (_, pre, name) {
      if (imported[name] || defined[name] || BUILTINS.hasOwnProperty(name)) return _;
      var line = importFor(name);
      if (line) need[name] = line;
      return _;
    });
    code.replace(/^\s*@(\w+)/gm, function (_, name) {
      if (!imported[name] && !defined[name] && importFor(name)) need[name] = importFor(name);
      return _;
    });
    return need;
  }

  // ------------------------------------------------------------- wiring
  function attach(cm) {
    if (!window.CodeMirror || !CodeMirror.showHint) return;
    var options = { hint: hint, completeSingle: false, closeCharacters: /[\s()\[\]{};:>,=+\-*\/]/, alignWithWord: true };
    cm.addKeyMap({ "Ctrl-Space": function () { cm.showHint(options); }, "Cmd-Space": function () { cm.showHint(options); } });
    cm.on("inputRead", function (_, change) {
      if (!enabled() || change.origin !== "+input" || cm.state.completionActive) return;
      var ch = change.text[change.text.length - 1].slice(-1);
      if (/[A-Za-z_.]/.test(ch) || (ch === " " && /^\s*(from\s+[\w.]+\s+import|import|from)\s$/.test(cm.getLine(change.from.line)))) {
        cm.showHint(options);
      }
    });
  }

  // Toggles, the Imports panel and the missing-import chip, wherever they appear on the page.
  function bindControls(getEditor) {
    document.querySelectorAll(".complete-toggle input").forEach(function (box) {
      box.checked = enabled();
      box.addEventListener("change", function () { setEnabled(box.checked); });
    });
    var btn = document.querySelector(".imports-btn");
    if (btn) btn.addEventListener("click", function () { togglePanel(btn, getEditor); });
    var bar = document.querySelector(".editor-bar"), cm = getEditor();
    if (!bar || !cm) return;
    var chip = document.createElement("button");
    chip.type = "button";
    chip.className = "ghost small-btn import-chip";
    chip.hidden = true;
    bar.insertBefore(chip, bar.querySelector(".complete-toggle"));
    var missing = {}, timer = null;
    function check() {
      missing = missingImports(cm.getValue());
      var names = Object.keys(missing);
      chip.hidden = !names.length;
      chip.textContent = "+ import " + (names.length > 2 ? names.slice(0, 2).join(", ") + " +" + (names.length - 2) : names.join(", "));
      chip.title = "Add: " + names.map(function (n) { return missing[n]; }).join("; ");
    }
    chip.addEventListener("click", function () {
      Object.keys(missing).forEach(function (n) { insertStatement(cm, missing[n]); });
      check();
      cm.focus();
    });
    cm.on("changes", function () { clearTimeout(timer); timer = setTimeout(check, 350); });
    check();
  }

  function togglePanel(btn, getEditor) {
    var open = document.querySelector(".imports-panel");
    if (open) { open.remove(); return; }
    var panel = document.createElement("div");
    panel.className = "imports-panel";
    panel.innerHTML = "<div class='imports-head'><strong>Where is it in Python?</strong>" +
      "<input type='search' placeholder='Search: PriorityQueue, TreeMap, Counter…' aria-label='Search imports'>" +
      "<button type='button' class='ghost small-btn' aria-label='Close'>✕</button></div><div class='imports-list'></div>";
    var list = panel.querySelector(".imports-list"), input = panel.querySelector("input");
    function draw() {
      var q = input.value.trim().toLowerCase();
      list.innerHTML = "";
      JAVA.forEach(function (row) {
        if (q && (row[0] + " " + row[1] + " " + row[2] + " " + row[3]).toLowerCase().indexOf(q) < 0) return;
        var r = document.createElement("div");
        r.className = "imports-row";
        r.innerHTML = "<div class='imports-java'></div><div class='imports-py'><code></code><span class='imports-note'></span></div><div class='imports-act'></div>";
        r.querySelector(".imports-java").textContent = row[0];
        r.querySelector("code").textContent = row[1];
        r.querySelector(".imports-note").textContent = row[3];
        var act = r.querySelector(".imports-act");
        if (row[2]) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "ghost small-btn";
          b.textContent = row[2];
          b.title = "Add this import to your code";
          b.addEventListener("click", function () {
            var cm = getEditor();
            var added = cm && insertStatement(cm, row[2]);
            b.textContent = added ? "Added ✓" : "Already imported";
            setTimeout(function () { b.textContent = row[2]; }, 1400);
          });
          act.appendChild(b);
        } else {
          act.innerHTML = "<span class='muted small'>built in</span>";
        }
        list.appendChild(r);
      });
    }
    input.addEventListener("input", draw);
    panel.querySelector(".imports-head button").addEventListener("click", function () { panel.remove(); });
    draw();
    var host = btn.closest(".pane") || document.body;
    var bar = btn.closest(".editor-bar");
    if (bar) panel.style.top = (bar.offsetTop + bar.offsetHeight + 6) + "px";
    host.appendChild(panel);
    input.focus();
  }

  return { attach: attach, bindControls: bindControls, importFor: importFor, insertStatement: insertStatement,
           missingImports: missingImports,
           enabled: enabled, setEnabled: setEnabled, hint: hint, guessType: guessType };
})();
