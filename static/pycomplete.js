/* Python autocomplete for the CodeMirror editors, with docs and automatic imports.

   - Names in scope first (your variables, parameters, functions, classes), then built-ins,
     keywords and standard-library names. Matching is fuzzy: "mc" finds most_common,
     "ppl" finds popleft.
   - After "x." the members of x's type, inferred from the code: assignments
     (q = deque()), annotations (counts: dict[str, list[int]]), loops (for line in
     text.splitlines()), chained calls (s.strip().split()), indexing (groups[key] on a
     defaultdict(list)), self.attributes and your own classes' methods.
   - A docs panel next to the list: signature, what it does, cost, return type, example.
   - Inside a call, a signature tooltip with the current argument highlighted.
   - Picking a method inserts its parentheses; picking a standard-library name that isn't
     imported yet (Counter, deque, heappush, lru_cache...) adds the import at the top.
   - An "Imports" panel maps Java types to their Python equivalents, with an insert button.
   - Completions pop up as you type when the toggle is on (remembered); Ctrl/⌘+Space always
     opens them. Nothing pops up inside strings or comments. Docs live in pydocs.js. */
var PracticeComplete = (function () {
  "use strict";
  var KEY = "autocomplete";

  // ------------------------------------------------------------- catalogue
  var DOCS = window.PyDocs || (typeof PyDocs !== "undefined" ? PyDocs : { types: {}, modules: {}, builtins: {} });
  var MODULES = DOCS.modules, BUILTINS = DOCS.builtins, TYPES = DOCS.types;
  var PARENT = { Counter: "dict", OrderedDict: "dict", defaultdict: "dict", frozenset: "set" };
  var ALIAS = { List: "list", Dict: "dict", Set: "set", FrozenSet: "frozenset", Tuple: "tuple", Deque: "deque",
                DefaultDict: "defaultdict", Sequence: "list", Iterable: "iterator", Iterator: "iterator", Generator: "iterator",
                Optional: "", TextIO: "file", IO: "file", Mapping: "dict", MutableMapping: "dict" };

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
  // Imported classes whose "Class." completions are the type's own (class) methods.
  var CLASS_TYPE = { datetime: "datetime", date: "date", Path: "Path", Decimal: "Decimal", deque: "deque", Counter: "Counter",
                     OrderedDict: "OrderedDict", defaultdict: "defaultdict", dict: "dict", str: "str", int: "int" };

  var KEYWORDS = ("False None True and as assert async await break class continue def del elif else except finally for " +
    "from global if import in is lambda nonlocal not or pass raise return try while with yield match case").split(" ");
  var KEYWORD_DOC = {
    lambda: ["lambda args: expr", "A one-expression anonymous function, e.g. a sort key.", "", "key=lambda p: (p.age, p.name)"],
    yield: ["yield value", "Make this function a generator: it returns values one at a time, lazily.", "", ""],
    with: ["with expr as name:", "Run a block with setup and guaranteed cleanup (files, locks) — try-with-resources.", "", "with open(path) as f:"],
    nonlocal: ["nonlocal name", "Assign to a variable of the enclosing function from a nested one.", "", ""],
    is: ["a is b", "Identity, like Java's ==. Use it for None: if x is None.", "", ""],
    match: ["match value:", "Structural pattern matching (3.10+), a richer switch.", "", "match cmd.split():\n    case ['add', x]: ..."]
  };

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

  // ------------------------------------------------------------- code scanning
  // The code with string contents and comments blanked out, same length, so a regex match in
  // it lines up with the raw text.
  function blank(text) {
    return text.replace(/("""|''')[\s\S]*?(?:\1|$)|(["'])(?:\\.|(?!\2)[^\\\n])*(?:\2|$)|#[^\n]*/g, function (m) {
      if (m[0] === "#") return m.replace(/[^\n]/g, " ");
      var q = /^("""|'''|"|')/.exec(m)[1].length;
      return m.slice(0, q) + m.slice(q, m.length - q).replace(/[^\n]/g, " ") + m.slice(m.length - q);
    });
  }
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  function context(text, offset) {
    return { text: text, code: blank(text), offset: offset === undefined ? text.length : offset };
  }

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

  // ------------------------------------------------------------- types
  // A type is a string in annotation syntax: "list[str]", "dict[str, list[int]]", "deque",
  // "class:Account" for a class in your code. "?" is an unknown argument.
  function splitTop(s, sep) {
    var out = [], depth = 0, cur = "";
    for (var i = 0; i < s.length; i++) {
      var c = s[i];
      if ("([{".indexOf(c) >= 0) depth++;
      else if (")]}".indexOf(c) >= 0) depth--;
      if (c === sep && depth === 0) { out.push(cur.trim()); cur = ""; } else cur += c;
    }
    out.push(cur.trim());
    return out;
  }
  function parseAnn(ann) {
    ann = (ann || "").trim().replace(/^["']|["']$/g, "");
    var alts = splitTop(ann, "|").filter(function (a) { return a && a !== "None"; });
    if (alts.length !== 1) return null;
    var m = /^([A-Za-z_][\w.]*)\s*(?:\[(.*)\])?$/.exec(alts[0]);
    if (!m) return null;
    var base = m[1].split(".").pop();
    if (base === "Optional" && m[2]) return parseAnn(m[2]);
    if (ALIAS.hasOwnProperty(base)) base = ALIAS[base];
    if (!base) return null;
    if (/^[A-Z]/.test(base) && !TYPES[base] && base !== "Counter") base = "class:" + base;
    if (!m[2]) return base;
    return base + "[" + splitTop(m[2], ",").map(function (a) { return parseAnn(a) || "?"; }).join(", ") + "]";
  }
  function baseOf(t) { return t ? t.split("[")[0] : null; }
  function argsOf(t) { var i = t ? t.indexOf("[") : -1; return i < 0 ? [] : splitTop(t.slice(i + 1, -1), ","); }
  function known(t) { return t && t !== "?" ? t : null; }
  var ITERABLE = ["list", "set", "frozenset", "deque", "iterator", "dict", "defaultdict", "OrderedDict", "Counter"];
  function elemOf(t) {  // what a for-loop over t gives
    var b = baseOf(t), a = argsOf(t);
    if (b === "str" || b === "file") return "str";
    if (b === "range") return "int";
    if (b === "tuple") return a.length && a.every(function (x) { return x === a[0]; }) ? known(a[0]) : null;
    return ITERABLE.indexOf(b) >= 0 ? known(a[0]) : null;
  }
  function valueOf(t) {  // t[key]
    var b = baseOf(t), a = argsOf(t);
    if (b === "Counter") return "int";
    if (b === "dict" || b === "defaultdict" || b === "OrderedDict") return known(a[1]);
    if (b === "Match" || b === "str") return "str";
    if (b === "tuple") return null;
    return elemOf(t);
  }
  function members(t, ctx) {
    var b = baseOf(t);
    if (!b) return {};
    if (b.indexOf("class:") === 0) return classMembers(b.slice(6), ctx);
    var out = {};
    [b, PARENT[b]].forEach(function (c) {
      var m = c && TYPES[c];
      if (m) Object.keys(m).forEach(function (k) { if (!out[k]) out[k] = m[k]; });
    });
    return out;
  }
  // The type a member or function gives back, from its doc's "returns".
  function retOf(doc, owner) {
    var r = doc && doc[2];
    if (!r || r === "None") return null;
    if (r === "item") return elemOf(owner);
    if (r === "value") return valueOf(owner);
    if (r === "self") return owner;
    if (r === "items") return "iterator[tuple[" + (argsOf(owner)[0] || "?") + ", " + (valueOf(owner) || "?") + "]]";
    if (r === "keys") return "iterator[" + (argsOf(owner)[0] || "?") + "]";
    if (r === "values") return "iterator[" + (valueOf(owner) || "?") + "]";
    if (r === "list[tuple]" && baseOf(owner) === "Counter") return "list[tuple[" + (argsOf(owner)[0] || "?") + ", int]]";
    return r;
  }
  // "defaultdict[?, int]" -> "defaultdict[Any, int]", "deque[?]" -> "deque", "class:Bank" -> "Bank"
  function pretty(t) {
    if (!t) return "";
    return t.replace(/class:/g, "").replace(/\[\?\]/g, "").replace(/\?/g, "Any");
  }
  function isCallable(doc) { return !!doc && /^[\w.]+\(/.test(doc[0]); }

  // ------------------------------------------------------------- expressions
  function matchOpen(s, close) {
    var depth = 0;
    for (var i = close; i >= 0; i--) {
      var c = s[i];
      if (")]}".indexOf(c) >= 0) depth++;
      else if ("([{".indexOf(c) >= 0 && --depth === 0) return i;
    }
    return -1;
  }
  // The expression that ends at the end of s: "self.groups[k].", "line.strip().split(',')"...
  function tailExpr(s) {
    var i = s.length;
    while (i > 0) {
      var c = s[i - 1];
      if (/[\w.]/.test(c)) { i--; continue; }
      if (")]}".indexOf(c) >= 0) { var j = matchOpen(s, i - 1); if (j < 0) break; i = j; continue; }
      if (c === '"' || c === "'") {
        var k = s.lastIndexOf(c, i - 2);
        if (k < 0) break;
        i = k;
        while (i > 0 && /[rbfuRBFU]/.test(s[i - 1])) i--;
        continue;
      }
      break;
    }
    return s.slice(i).replace(/^\.+/, "");
  }
  function lastTopDot(e) {
    var depth = 0, quote = null;
    for (var i = e.length - 1; i >= 0; i--) {
      var c = e[i];
      if (quote) { if (c === quote) quote = null; continue; }
      if (c === '"' || c === "'") quote = c;
      else if (")]}".indexOf(c) >= 0) depth++;
      else if ("([{".indexOf(c) >= 0) depth--;
      else if (c === "." && depth === 0 && !/\d/.test(e[i + 1] || "")) return i;
    }
    return -1;
  }
  function moduleOf(name, ctx) {
    var imp = importedNames(ctx.text)[name];
    if (imp) return imp.name === null && MODULES[imp.module] ? imp.module : null;  // `from datetime import datetime` is the class
    return MODULES[name] ? name : null;
  }
  // A method called on something of unknown type: if every type that has it returns the same
  // concrete type (strip, splitlines, split...), that's the answer.
  var BY_METHOD = {};
  Object.keys(TYPES).forEach(function (t) {
    Object.keys(TYPES[t]).forEach(function (k) { (BY_METHOD[k] = BY_METHOD[k] || []).push(TYPES[t][k][2]); });
  });
  function retByName(name) {
    var rets = BY_METHOD[name];
    if (!rets) return null;
    var r = rets[0];
    return r && !/^(item|value|self|items|keys|values|None|)$/.test(r) && rets.every(function (x) { return x === r; }) ? r : null;
  }
  // The class an imported or built-in class name stands for (datetime -> datetime), or null.
  function classOf(name, ctx) {
    var imp = importedNames(ctx.text)[name];
    var real = imp && imp.name ? imp.name : name;
    return CLASS_TYPE[real] && (imp || BUILTINS[real]) ? CLASS_TYPE[real] : null;
  }

  function typeOfExpr(e, ctx, depth) {
    depth = (depth || 0) + 1;
    e = (e || "").trim();
    if (!e || depth > 10) return null;
    var last = e[e.length - 1];
    if (last === ")") {
      var j = matchOpen(e, e.length - 1);
      if (j < 0) return null;
      var callee = e.slice(0, j).trim(), inner = e.slice(j + 1, -1);
      if (!callee) return /\bfor\b/.test(inner) ? "iterator" : splitTop(inner, ",").length > 1 ? "tuple" : typeOfExpr(inner, ctx, depth);
      return callType(callee, inner, ctx, depth);
    }
    if (last === "]") {
      var k = matchOpen(e, e.length - 1);
      if (k < 0) return null;
      var base = e.slice(0, k).trim(), idx = e.slice(k + 1, -1);
      if (!base) {
        var first = /\bfor\b/.test(idx) ? idx.split(/\s+for\s+/)[0] : splitTop(idx, ",")[0];
        return "list[" + (first ? typeOfExpr(first, ctx, depth) || "?" : "?") + "]";
      }
      var bt = typeOfExpr(base, ctx, depth);
      return splitTop(idx, ":").length > 1 ? bt : valueOf(bt);
    }
    if (last === "}") {
      if (e[0] !== "{") return null;
      var body = e.slice(1, -1).trim();
      return !body || splitTop(body, ":").length > 1 ? "dict" : "set";
    }
    if (/^[rbfuRBFU]*("|')/.test(e) && (last === '"' || last === "'")) return /^[rR]?[bB]/.test(e) ? "bytes" : "str";
    if (/^-?\d[\d_]*$/.test(e)) return "int";
    if (/^-?\d[\d_]*\.\d*(e-?\d+)?$/.test(e)) return "float";
    if (e === "True" || e === "False") return "bool";
    var dot = lastTopDot(e);
    if (dot > 0) {
      var owner = e.slice(0, dot), name = e.slice(dot + 1);
      var mod = moduleOf(owner, ctx);
      if (mod) { var md = MODULES[mod][name]; return md && !isCallable(md) ? known(md[2]) : null; }
      var direct = nameType(e, ctx, depth);
      if (direct) return direct;
      var ot = classOf(owner, ctx) || typeOfExpr(owner, ctx, depth);
      var doc = members(ot, ctx)[name];
      return doc && !isCallable(doc) ? retOf(doc, ot) : null;
    }
    return /^[A-Za-z_]\w*$/.test(e) ? nameType(e, ctx, depth) : null;
  }

  var FACTORY = { list: "list", set: "set", int: "int", float: "float", str: "str", dict: "dict", deque: "deque", Counter: "Counter" };
  function callType(callee, argText, ctx, depth) {
    var args = splitTop(argText, ",").filter(function (a) { return a && !/^\w+\s*=[^=]/.test(a); });
    var arg0 = function () { return args[0] ? typeOfExpr(args[0], ctx, depth) : null; };
    var dot = lastTopDot(callee);
    if (dot > 0) {
      var owner = callee.slice(0, dot), name = callee.slice(dot + 1);
      var mod = moduleOf(owner, ctx);
      if (mod) return moduleCallType(mod, name, args, arg0, ctx, depth);
      var ot = classOf(owner, ctx) || typeOfExpr(owner, ctx, depth);
      return ot ? retOf(members(ot, ctx)[name], ot) : retByName(name);
    }
    var elem = function () { return elemOf(arg0()) || "?"; };
    switch (callee) {
      case "sorted": case "list": return args.length ? "list[" + elem() + "]" : "list";
      case "set": case "frozenset": return args.length ? "set[" + elem() + "]" : "set";
      case "reversed": case "iter": case "filter": return "iterator[" + elem() + "]";
      case "enumerate": return "iterator[tuple[int, " + elem() + "]]";
      case "zip": return "iterator[tuple[" + args.map(function (a) { return elemOf(typeOfExpr(a, ctx, depth)) || "?"; }).join(", ") + "]]";
      case "min": case "max": case "next": return args.length === 1 ? elemOf(arg0()) : arg0();
      case "dict": return "dict";
      case "tuple": return "tuple";
    }
    var defs = definitions(ctx);
    if (defs[callee] && defs[callee].kind === "class") return "class:" + callee;
    if (defs[callee] && defs[callee].kind === "function") return defs[callee].ret || null;
    var imp = importedNames(ctx.text)[callee];
    var real = imp && imp.name ? imp.name : callee;
    var from = imp && imp.name ? imp.module : FROM_OF[real];
    if (from && MODULES[from]) return moduleCallType(from, real, args, arg0, ctx, depth);
    return BUILTINS[callee] ? known(BUILTINS[callee][2]) : null;
  }
  function moduleCallType(mod, name, args, arg0, ctx, depth) {
    var doc = MODULES[mod][name];
    if (!doc) return null;
    if (name === "defaultdict") return "defaultdict[?, " + (FACTORY[args[0]] || "?") + "]";
    if (name === "deque") return "deque[" + (elemOf(arg0()) || "?") + "]";
    if (name === "Counter") return "Counter[" + (elemOf(arg0()) || "?") + ", int]";
    if (/^(heappop|heappushpop|heapreplace)$/.test(name)) return elemOf(arg0());
    if (/^(nlargest|nsmallest)$/.test(name)) return "list[" + (args[1] ? elemOf(typeOfExpr(args[1], ctx, depth)) || "?" : "?") + "]";
    return known(doc[2]);
  }

  // ------------------------------------------------------------- names
  // The type of a variable (or self.attr) from its annotation, assignment, loop or with-block.
  function nameType(name, ctx, depth) {
    depth = (depth || 0) + 1;
    if (depth > 10) return null;
    if (name === "self" || name === "cls") { var c = enclosingClass(ctx); return c ? "class:" + c : null; }
    var n = esc(name), code = ctx.code, m;
    var params = paramTypes(ctx);
    if (params[name]) return params[name];
    // statement annotation: name: T  or  name: T = ...
    m = new RegExp("^[ \\t]*" + n + "[ \\t]*:[ \\t]*([^=\\n]+?)[ \\t]*(?:=.*)?$", "m").exec(code);
    if (m && !/^\s*$/.test(m[1])) { var a = parseAnn(ctx.text.substr(m.index + m[0].indexOf(m[1], m[0].indexOf(":")), m[1].length)); if (a) return a; }
    // the last assignment before the cursor (else the first one after it)
    var re = new RegExp("^[ \\t]*" + n + "[ \\t]*(?::[^=\\n]*)?=(?!=)[ \\t]*(.*)$", "gm"), best = null;
    while ((m = re.exec(code))) {
      if (m.index < ctx.offset || !best) best = m;
      if (m.index >= ctx.offset) break;
    }
    if (best) {
      var start = best.index + best[0].length - best[1].length;
      var rhs = readExpr(ctx.text, start);
      var t = typeOfExpr(rhs, { text: ctx.text, code: ctx.code, offset: best.index }, depth);
      if (t) return t;
    }
    // for name in X  /  for i, name in enumerate(X)  /  comprehension variables
    var fre = /\bfor[ \t]+([\w \t,()]+?)[ \t]+in[ \t]+/g;
    while ((m = fre.exec(code))) {
      var targets = m[1].replace(/[()]/g, "").split(",").map(function (s) { return s.trim(); });
      var pos = targets.indexOf(name);
      if (pos < 0) continue;
      var it = typeOfExpr(readExpr(ctx.text, m.index + m[0].length, true), ctx, depth);
      var el = elemOf(it);
      if (targets.length === 1) return el;
      if (baseOf(el) === "tuple") return known(argsOf(el)[pos]);
      return null;
    }
    m = new RegExp("\\bwith\\s+(.+?)\\s+as\\s+" + n + "\\b").exec(code);
    if (m) return typeOfExpr(ctx.text.substr(m.index + m[0].indexOf(m[1]), m[1].length), ctx, depth);
    // self.x declared as a class-level field (dataclasses)
    var self = /^self\.(\w+)$/.exec(name);
    if (self) {
      var cls = enclosingClass(ctx), info = cls && classInfo(cls, ctx);
      if (info && info.fields[self[1]]) return info.fields[self[1]];
    }
    return null;
  }
  // The expression starting at `start`: to the end of the line, or (forLoop) up to the
  // loop's ":" / " if " / the closing bracket of a comprehension.
  function readExpr(text, start, forLoop) {
    var depth = 0, out = "", quote = null;
    for (var i = start; i < text.length; i++) {
      var c = text[i];
      if (quote) { out += c; if (c === quote && text[i - 1] !== "\\") quote = null; continue; }
      if (c === '"' || c === "'") { quote = c; out += c; continue; }
      if (c === "#" && depth === 0) break;
      if (c === "\n" && depth === 0) break;
      if ("([{".indexOf(c) >= 0) depth++;
      if (")]}".indexOf(c) >= 0) { if (depth === 0) break; depth--; }
      if (forLoop && depth === 0 && (c === ":" || /^\s(if|for)\s/.test(text.slice(i, i + 5)))) break;
      out += c;
    }
    return out.trim();
  }

  function lineOf(ctx) { return ctx.text.slice(0, ctx.offset).split("\n").length - 1; }
  function indentOf(line) { return /^[ \t]*/.exec(line)[0].length; }
  function enclosingClass(ctx) {
    var lines = ctx.code.split("\n"), at = lineOf(ctx), cur = lines[at] || "";
    var ind = cur.trim() ? indentOf(cur) : Infinity;
    for (var i = at - (cur.trim() ? 1 : 0); i >= 0; i--) {
      var l = lines[i];
      if (!l.trim() || indentOf(l) >= ind) continue;
      var m = /^\s*class\s+(\w+)/.exec(l);
      if (m) return m[1];
      ind = indentOf(l);
      if (ind === 0) return null;
    }
    return null;
  }
  function docstringAfter(lines, i) {
    var next = (lines[i + 1] || "").trim();
    var m = /^[rR]?("""|''')(.*?)(?:\1)?$/.exec(next);
    return m ? m[2].trim() : "";
  }
  function defDoc(name, params, ret, docstring, kind) {
    var shown = params.filter(function (p) { return !/^(self|cls)$/.test(p.replace(/[:=].*$/, "").trim()); });
    return [name + "(" + shown.join(", ") + ")", docstring || (kind === "method" ? "A method of your class." : "Your function."),
            ret || "", ""];
  }
  // A class in your code: its methods, attributes (self.x = ... and class-level fields) and bases.
  function classInfo(cls, ctx) {
    var lines = ctx.code.split("\n"), raw = ctx.text.split("\n");
    for (var i = 0; i < lines.length; i++) {
      var m = /^(\s*)class\s+(\w+)\s*(?:\(([^)]*)\))?\s*:/.exec(lines[i]);
      if (!m || m[2] !== cls) continue;
      var ind = m[1].length, info = { methods: {}, attrs: {}, fields: {}, bases: m[3] ? splitTop(m[3], ",") : [] };
      var bodyInd = null;
      for (var j = i + 1; j < lines.length; j++) {
        var l = lines[j];
        if (!l.trim()) continue;
        var li = indentOf(l);
        if (li <= ind) break;
        if (bodyInd === null) bodyInd = li;
        var d = /^\s*(?:async\s+)?def\s+(\w+)\s*\(([^)]*)\)\s*(?:->\s*([^:]+))?:/.exec(l);
        if (d && li === bodyInd) {
          info.methods[d[1]] = defDoc(d[1], splitTop(d[2], ","), d[3] ? parseAnn(d[3]) : "", docstringAfter(raw, j), "method");
          continue;
        }
        var f = /^\s*(\w+)\s*:\s*([^=]+?)\s*(?:=.*)?$/.exec(l);
        if (f && li === bodyInd) { info.fields[f[1]] = parseAnn(f[2]); continue; }
        var s = /\bself\.(\w+)\s*(?::[^=\n]*)?=(?!=)/.exec(l);
        if (s && !info.attrs[s[1]]) info.attrs[s[1]] = true;
      }
      return info;
    }
    return null;
  }
  function classMembers(cls, ctx, seen) {
    var info = classInfo(cls, ctx), out = {};
    if (!info) return out;
    var inner = context(ctx.text, offsetInClass(cls, ctx));
    Object.keys(info.methods).forEach(function (k) { if (!/^__/.test(k)) out[k] = info.methods[k]; });
    Object.keys(info.fields).concat(Object.keys(info.attrs)).forEach(function (k) {
      if (out[k]) return;
      var t = info.fields[k] || nameType("self." + k, inner, 3);
      out[k] = [k, "An attribute of " + cls + (t ? ": " + pretty(t) : "") + ".", t || "", ""];
    });
    seen = seen || {};
    seen[cls] = true;
    info.bases.forEach(function (b) {
      if (seen[b]) return;
      var more = classInfo(b, ctx) ? classMembers(b, ctx, seen) : members(parseAnn(b), ctx);
      Object.keys(more).forEach(function (k) { if (!out[k]) out[k] = more[k]; });
    });
    return out;
  }
  function offsetInClass(cls, ctx) {
    var m = new RegExp("^[ \\t]*class\\s+" + esc(cls) + "\\b[^\\n]*\\n", "m").exec(ctx.code);
    if (!m) return ctx.offset;
    var rest = ctx.code.slice(m.index + m[0].length);
    var first = /^[ \t]*\S/m.exec(rest);
    return m.index + m[0].length + (first ? first.index + first[0].length : 0);
  }
  function paramTypes(ctx) {
    var out = {};
    ctx.code.replace(/\bdef\s+\w+\s*\(([^)]*)\)/g, function (all, params, at) {
      var start = at + all.indexOf("(") + 1;
      var rawParams = ctx.text.substr(start, params.length);
      splitTop(rawParams, ",").forEach(function (p) {
        var m = /^\**(\w+)\s*:\s*([^=]+?)\s*(?:=.*)?$/.exec(p.trim());
        if (m && !out[m[1]]) out[m[1]] = parseAnn(m[2]);
      });
      return all;
    });
    return out;
  }

  // Every name your code defines: functions, classes, parameters, variables, loop and
  // with-block names, imports. {name: {kind, ret?, doc?, line}}
  function definitions(ctx) {
    if (ctx.defs) return ctx.defs;
    var defs = {}, code = ctx.code, lines = code.split("\n"), raw = ctx.text.split("\n");
    function add(name, kind, extra) {
      if (!name || !/^[A-Za-z_]\w*$/.test(name) || KEYWORDS.indexOf(name) >= 0 || name === "_") return;
      if (defs[name] && kind === "variable") return;
      defs[name] = { kind: kind };
      if (extra) Object.keys(extra).forEach(function (k) { defs[name][k] = extra[k]; });
    }
    function targets(list, kind) {
      list.replace(/[()\[\]*]/g, " ").split(",").forEach(function (t) { add(t.replace(/:.*$/, "").trim(), kind); });
    }
    lines.forEach(function (l, i) {
      var m;
      if ((m = /^(\s*)(?:async\s+)?def\s+(\w+)\s*\(([^)]*)\)?\s*(?:->\s*([^:]+))?/.exec(l))) {
        var inClass = false;
        for (var j = i - 1; j >= 0; j--) {
          if (!lines[j].trim() || indentOf(lines[j]) >= m[1].length) continue;
          inClass = /^\s*class\s/.test(lines[j]);
          break;
        }
        var params = splitTop(m[3] || "", ",");
        if (!inClass) add(m[2], "function", { ret: m[4] ? parseAnn(m[4]) : null, doc: defDoc(m[2], params, m[4] ? parseAnn(m[4]) : "", docstringAfter(raw, i)) });
        params.forEach(function (p) { var n = p.replace(/^\*+/, "").replace(/[:=].*$/, "").trim(); if (n !== "self" && n !== "cls") add(n, "param"); });
        return;
      }
      if ((m = /^\s*class\s+(\w+)/.exec(l))) { add(m[1], "class"); return; }
      if ((m = /^\s*([\w\s,()\[\]*]+?)\s*(?::[^=\n]*)?(?:[-+*\/%|&^]|\/\/|\*\*|>>|<<)?=(?!=)/.exec(l)) && !/^\s*(if|elif|while|return|assert)\b/.test(l)) targets(m[1], "variable");
      else if ((m = /^\s*(\w+)\s*:\s*[^=]/.exec(l)) && !/^\s*(else|try|finally|lambda)\b/.test(l)) add(m[1], "variable");
    });
    code.replace(/\bfor\s+([\w\s,()]+?)\s+in\b/g, function (_, t) { targets(t, "variable"); return _; });
    code.replace(/\b(?:as)\s+(\w+)/g, function (_, n) { add(n, "variable"); return _; });
    code.replace(/\blambda\s+([\w\s,]*):/g, function (_, t) { targets(t, "param"); return _; });
    var imp = importedNames(ctx.text);
    Object.keys(imp).forEach(function (n) { if (!defs[n]) defs[n] = { kind: imp[n].name ? "import" : "module", module: imp[n].module, real: imp[n].name }; });
    ctx.defs = defs;
    return defs;
  }

  // Type of a name, for tests and callers outside: the base type ("deque", "dict"...).
  function guessType(text, name) {
    var t = typeOfExpr(name, context(text));
    return t ? baseOf(t) : null;
  }
  function typeOf(text, expr) { return typeOfExpr(expr, context(text)); }

  // The docs for a callee expression ("heapq.heappush", "counts.most_common", "len", "my_fn").
  function docFor(callee, ctx) {
    var dot = lastTopDot(callee);
    if (dot > 0) {
      var owner = callee.slice(0, dot), name = callee.slice(dot + 1);
      var mod = moduleOf(owner, ctx);
      if (mod) return MODULES[mod][name] || null;
      var ot = classOf(owner, ctx) || typeOfExpr(owner, ctx);
      return members(ot, ctx)[name] || null;
    }
    var defs = definitions(ctx), d = defs[callee];
    if (d && d.kind === "function") return d.doc;
    if (d && d.kind === "class") {
      var info = classInfo(callee, ctx);
      var init = info && info.methods.__init__;
      if (init) return [callee + init[0].slice("__init__".length), init[1] === "A method of your class." ? "Create a " + callee + "." : init[1], "class:" + callee, ""];
      return [callee + "(...)", "Create a " + callee + ".", "class:" + callee, ""];
    }
    if (d && d.kind === "import" && MODULES[d.module]) return MODULES[d.module][d.real] || null;
    if (BUILTINS[callee]) return BUILTINS[callee];
    if (KEYWORD_DOC[callee]) return KEYWORD_DOC[callee];
    if (FROM_OF[callee]) return MODULES[FROM_OF[callee]][callee];
    return null;
  }

  // ------------------------------------------------------------- the list
  var WEIGHT = { kwarg: -1, local: 0, param: 0, variable: 0, function: 0, class: 0, method: 0, attr: 0, member: 0, name: 0,
                 builtin: 1, keyword: 1, module: 2, import: 2 };

  function item(text, kind, doc, extra) {
    var o = { text: text, kind: kind, doc: doc || null, render: render };
    if (extra) Object.keys(extra).forEach(function (k) { o[k] = extra[k]; });
    return o;
  }
  function shortDetail(it) {
    if (it.detail !== undefined) return typeof it.detail === "function" ? it.detail() : it.detail;
    if (!it.doc) return "";
    var first = (it.doc[1] || "").split(/\.\s/)[0].replace(/\.$/, "");
    return it.doc[0] && it.doc[0] !== it.text && /\(/.test(it.doc[0]) ? it.doc[0].replace(/^[\w.@]+/, "") : first;
  }
  function render(el, self, data) {
    var badge = document.createElement("span");
    badge.className = "hint-kind hint-" + data.kind;
    badge.textContent = data.label || data.kind;
    var name = document.createElement("span");
    name.className = "hint-name";
    name.textContent = data.text;
    var detail = document.createElement("span");
    detail.className = "hint-detail";
    detail.textContent = shortDetail(data) + (data.note ? (shortDetail(data) ? " · " : "") + data.note : "");
    el.appendChild(badge);
    el.appendChild(name);
    el.appendChild(detail);
  }

  // How well `name` matches what was typed: 0 prefix, 1 prefix ignoring case, 2 word starts
  // ("mc" → most_common), 3 contains, 4 in order (same first letter); null = no match.
  function score(name, prefix) {
    if (!prefix) return 0;
    if (name.indexOf(prefix) === 0) return 0;
    var n = name.toLowerCase(), p = prefix.toLowerCase();
    if (n.indexOf(p) === 0) return 1;
    if (p.length < 2) return null;
    var i = 0, j = 0, last = -2;
    for (; i < n.length && j < p.length; i++) {
      var boundary = i === 0 || n[i - 1] === "_" || /[A-Z]/.test(name[i]);
      if (n[i] === p[j] && (boundary || last === i - 1)) { last = i; j++; }
    }
    if (j === p.length) return 2;
    if (n.indexOf(p) > 0) return 3;
    if (n[0] !== p[0]) return null;
    for (i = 0, j = 0; i < n.length && j < p.length; i++) if (n[i] === p[j]) j++;
    return j === p.length ? 4 : null;
  }
  function rank(list, prefix, uses) {
    var seen = {}, scored = [];
    list.forEach(function (it, order) {
      if (seen[it.text] || it.text === prefix) return;
      var s = score(it.text, prefix);
      if (s === null) return;
      seen[it.text] = true;
      scored.push({ it: it, s: s, w: WEIGHT[it.kind] || 0, u: -(uses[it.text] || 0), o: order });
    });
    scored.sort(function (a, b) { return a.s - b.s || a.w - b.w || a.u - b.u || a.o - b.o; });
    return scored.slice(0, 60).map(function (x) { return x.it; });
  }
  function usage(code) {
    var uses = {};
    (code.match(/[A-Za-z_]\w*/g) || []).forEach(function (w) { uses[w] = (uses[w] || 0) + 1; });
    return uses;
  }

  function inStringOrComment(cm, pos) {
    var t = cm.getTokenAt(pos).type || "";
    return /string|comment/.test(t);
  }

  function hint(cm) {
    var cur = cm.getCursor();
    var line = cm.getLine(cur.line).slice(0, cur.ch);
    var word = /[A-Za-z_]\w*$/.exec(line);
    var prefix = word ? word[0] : "";
    var start = cur.ch - prefix.length;
    var before = line.slice(0, start);
    var text = cm.getValue();
    var ctx = context(text, cm.indexFromPos(cur));
    var from = CodeMirror.Pos(cur.line, start), to = cur;
    var uses = usage(ctx.code), list;

    var fromImport = /^\s*from\s+([\w.]+)\s+import\s+(?:\(?[\w\s,]*,\s*)?$/.exec(before);
    if (fromImport) {
      var members_ = MODULES[fromImport[1]] || {};
      list = Object.keys(members_).map(function (k) { return item(k, "name", members_[k]); });
    } else if (/^\s*(import|from)\s+$/.test(before)) {
      list = Object.keys(MODULES).map(function (m) {
        return item(m, "module", null, { detail: Object.keys(MODULES[m]).slice(0, 4).join(", ") });
      });
    } else if (/\.$/.test(before)) {
      var owner = tailExpr(before.slice(0, -1));
      if (!owner || /^\d+$/.test(owner)) return null;
      var mod = moduleOf(owner, ctx);
      if (mod) {
        list = Object.keys(MODULES[mod]).map(function (k) { return item(k, "member", MODULES[mod][k], { call: isCallable(MODULES[mod][k]) }); });
      } else {
        var cls = classOf(owner, ctx);
        var type = cls || typeOfExpr(owner, ctx);
        var mem = members(type, ctx);
        if (Object.keys(mem).length) {
          list = Object.keys(mem).map(function (k) {
            var call = isCallable(mem[k]);
            return item(k, call ? "method" : "attr", mem[k], { call: call });
          });
          var b = baseOf(type);
          if (b && b.indexOf("class:") !== 0) list.forEach(function (it) { it.label = it.kind; });
        } else {
          // unknown type: the common methods, labelled with their type
          list = [];
          ["list", "dict", "str", "set", "deque", "Counter"].forEach(function (t) {
            Object.keys(TYPES[t]).forEach(function (k) {
              list.push(item(k, "method", TYPES[t][k], { note: t, call: isCallable(TYPES[t][k]) }));
            });
          });
        }
      }
    } else {
      if (!prefix) return null;
      if (/(^|[^\w.])(def|class)\s+$/.test(before)) return null;  // naming something new
      var defs = definitions(ctx), imported = importedNames(text);
      list = [];
      var call = callAt(cm), cdoc = call && docFor(call.callee, ctx);
      if (cdoc && /^\s*$/.test(before.slice(before.lastIndexOf(call.index ? "," : "(") + 1))) {
        var o = cdoc[0].indexOf("(");
        var keyword = false;
        splitTop(cdoc[0].slice(o + 1, matchClose(cdoc[0], o)), ",").forEach(function (p) {
          if (p === "*") { keyword = true; return; }
          var kw = /^(\w+)\s*(?::[^=]*)?=\s*(.*)$/.exec(p);
          if ((kw || keyword) && /^\w/.test(p) && !/^(self|cls)$/.test(paramName(p))) {
            var nm = paramName(p);
            list.push(item(nm + "=", "kwarg", cdoc, { detail: kw ? "default " + kw[2] : "keyword", label: "arg" }));
          }
        });
      }
      Object.keys(defs).forEach(function (n) {
        var d = defs[n];
        if (d.kind === "import" || d.kind === "module") return;
        var kind = d.kind === "variable" ? "local" : d.kind;
        list.push(item(n, kind, d.doc || null, d.kind === "function" || d.kind === "class" ? null : {
          detail: function () { return pretty(nameType(n, ctx)); }
        }));
      });
      Object.keys(BUILTINS).forEach(function (k) { list.push(item(k, "builtin", BUILTINS[k])); });
      KEYWORDS.forEach(function (k) { list.push(item(k, "keyword", KEYWORD_DOC[k] || null, { detail: KEYWORD_DOC[k] ? undefined : "" })); });
      Object.keys(imported).forEach(function (n) {
        var im = imported[n];
        if (im.name) list.push(item(n, "import", MODULES[im.module] ? MODULES[im.module][im.name] : null));
        else list.push(item(n, "module", null, { detail: "module" }));
      });
      Object.keys(MODULES).forEach(function (m) {
        if (m.indexOf(".") >= 0 || imported[m]) return;
        list.push(item(m, "module", null, { detail: "", note: "adds import " + m, importLine: "import " + m }));
      });
      Object.keys(FROM_OF).forEach(function (name) {
        if (imported[name] || defs[name]) return;
        var mod2 = FROM_OF[name];
        list.push(item(name, "import", MODULES[mod2][name], { note: "from " + mod2, fromModule: mod2 }));
      });
    }
    list = rank(list, prefix, uses);
    if (!list.length) return null;
    list.forEach(function (it) { it.hint = apply; });
    var data = { list: list, from: from, to: to };
    CodeMirror.on(data, "select", function (completion, el) { showDoc(completion, el); });
    CodeMirror.on(data, "close", hideDoc);
    return data;
  }

  function apply(cm, data, completion) {
    var text = completion.text, after = cm.getRange(data.to, CodeMirror.Pos(data.to.line, data.to.ch + 1));
    var params = null;
    if (completion.call && after !== "(") {
      var sig = completion.doc[0], open = sig.indexOf("(");
      params = sig.slice(open + 1, matchClose(sig, open)).trim();
      text += "()";
    }
    cm.replaceRange(text, data.from, data.to, "complete");
    if (params) cm.setCursor(CodeMirror.Pos(data.from.line, data.from.ch + text.length - 1));
    if (completion.fromModule) addImport(cm, completion.fromModule, completion.text);
    else if (completion.importLine) addImportLine(cm, completion.importLine);
    if (params) setTimeout(function () { updateSignature(cm); }, 0);
  }
  function matchClose(s, open) {
    var depth = 0;
    for (var i = open; i < s.length; i++) {
      if ("([{".indexOf(s[i]) >= 0) depth++;
      else if (")]}".indexOf(s[i]) >= 0 && --depth === 0) return i;
    }
    return s.length;
  }

  // ------------------------------------------------------------- docs panel
  var docEl = null;
  function retLabel(doc) {
    var r = doc[2];
    if (!r || r === "None") return r === "None" ? "None" : "";
    return { item: "an item", value: "the value", self: "a copy of the same type", items: "a view of (key, value) pairs",
             keys: "a view of the keys", values: "a view of the values", iterator: "an iterator (loop over it or wrap in list())" }[r] ||
           pretty(r);
  }
  function fillDoc(el, doc) {
    el.innerHTML = "";
    var sig = document.createElement("code");
    sig.className = "pydoc-sig";
    sig.textContent = doc[0];
    el.appendChild(sig);
    if (doc[1]) {
      var p = document.createElement("p");
      p.className = "pydoc-desc";
      p.textContent = doc[1];
      el.appendChild(p);
    }
    var ret = retLabel(doc);
    if (ret) {
      var r = document.createElement("p");
      r.className = "pydoc-ret";
      r.innerHTML = (isCallable(doc) ? "Returns" : "Type") + " <code></code>";
      r.querySelector("code").textContent = ret;
      el.appendChild(r);
    }
    if (doc[3]) {
      var ex = document.createElement("pre");
      ex.className = "pydoc-ex";
      if (window.PracticeHighlight && PracticeHighlight.python) PracticeHighlight.python(ex, doc[3]);
      else ex.textContent = doc[3];
      el.appendChild(ex);
    }
  }
  function showDoc(completion, el) {
    var doc = completion.doc;
    if (!doc || (!doc[1] && !doc[3] && doc[0] === completion.text)) { hideDoc(); return; }
    if (!docEl) {
      docEl = document.createElement("div");
      docEl.className = "pydoc-panel";
      document.body.appendChild(docEl);
    }
    fillDoc(docEl, doc);
    docEl.hidden = false;
    var hints = el.parentNode.getBoundingClientRect(), w = Math.min(320, window.innerWidth - 16);
    docEl.style.width = w + "px";
    var h = docEl.offsetHeight, left, top;
    if (window.innerWidth - hints.right >= w + 12) { left = hints.right + 6; top = hints.top; }
    else if (hints.left >= w + 12) { left = hints.left - w - 6; top = hints.top; }
    else {
      left = Math.max(8, Math.min(hints.left, window.innerWidth - w - 8));
      top = window.innerHeight - hints.bottom >= h + 12 ? hints.bottom + 6 : Math.max(8, hints.top - h - 6);
    }
    docEl.style.left = left + "px";
    docEl.style.top = Math.max(8, Math.min(top, window.innerHeight - h - 8)) + "px";
  }
  function hideDoc() { if (docEl) docEl.hidden = true; }

  // ------------------------------------------------------------- signature tooltip
  var sigEl = null;
  function callAt(cm) {
    var cur = cm.getCursor();
    if (inStringOrComment(cm, cur)) return null;
    var startLine = Math.max(0, cur.line - 6);
    var text = cm.getRange(CodeMirror.Pos(startLine, 0), cur);
    var depth = 0, index = 0, i;
    for (i = text.length - 1; i >= 0; i--) {
      var c = text[i];
      if (")]}".indexOf(c) >= 0) depth++;
      else if ("([{".indexOf(c) >= 0) { if (depth === 0) break; depth--; }
      else if (c === "," && depth === 0) index++;
      else if (c === "\n" && depth === 0 && /:\s*$/.test(text.slice(0, i))) return null;
    }
    if (i < 0 || text[i] !== "(") return null;
    var callee = tailExpr(text.slice(0, i));
    if (!callee || !/[A-Za-z_]/.test(callee[0]) || /^(if|while|for|return|and|or|not|in|elif)$/.test(callee)) return null;
    var current = splitTop(text.slice(i + 1), ",").pop();
    var kw = /^\s*(\w+)\s*=(?!=)/.exec(current);
    return { callee: callee, index: index, kw: kw ? kw[1] : null };
  }
  function paramName(p) { return p.replace(/^\*+/, "").replace(/[:=].*$/, "").trim(); }
  function sigParts(sig, index, kw) {
    var alts = sig.split(/\s+\/\s+(?=[\w.@]+\()/);
    var pick = alts[alts.length - 1];
    for (var a = 0; a < alts.length; a++) {
      var o = alts[a].indexOf("(");
      if (o >= 0 && splitTop(alts[a].slice(o + 1, matchClose(alts[a], o)), ",").filter(function (p) { return p && p !== "/" && p !== "*"; }).length > index) { pick = alts[a]; break; }
    }
    var open = pick.indexOf("("), close = matchClose(pick, open);
    if (open < 0) return null;
    var params = splitTop(pick.slice(open + 1, close), ","), active = -1, pos = 0;
    for (var i = 0; i < params.length; i++) {
      var p = params[i];
      if (!p || p === "/") continue;
      if (kw) { if (paramName(p) === kw) { active = i; break; } continue; }
      if (p === "*") break;
      if (/^\*[^*]/.test(p) || pos === index) { active = i; break; }
      if (/^\*\*/.test(p)) break;
      pos++;
    }
    return { head: pick.slice(0, open + 1), params: params, active: active, tail: pick.slice(close) };
  }
  function updateSignature(cm) {
    var call = enabled() && cm.hasFocus() ? callAt(cm) : null;
    var doc = call && docFor(call.callee, context(cm.getValue(), cm.indexFromPos(cm.getCursor())));
    var parts = doc && sigParts(doc[0], call.index, call.kw);
    if (!parts) { if (sigEl) sigEl.hidden = true; return; }
    if (!sigEl) {
      sigEl = document.createElement("div");
      sigEl.className = "pysig-tip";
      document.body.appendChild(sigEl);
    }
    sigEl.innerHTML = "";
    var code = document.createElement("code");
    code.appendChild(document.createTextNode(parts.head));
    parts.params.forEach(function (p, i) {
      if (i) code.appendChild(document.createTextNode(", "));
      var span = document.createElement(i === parts.active ? "b" : "span");
      span.textContent = p;
      code.appendChild(span);
    });
    code.appendChild(document.createTextNode(parts.tail));
    sigEl.appendChild(code);
    var desc = doc[1] ? doc[1].split(/\.\s/)[0].replace(/\.?$/, ".") : "";
    if (desc) {
      var d = document.createElement("div");
      d.className = "pysig-desc";
      d.textContent = desc;
      sigEl.appendChild(d);
    }
    sigEl.hidden = false;
    var at = cm.cursorCoords(true, "window"), w = sigEl.offsetWidth, h = sigEl.offsetHeight;
    sigEl.style.left = Math.max(8, Math.min(at.left - 12, window.innerWidth - w - 8)) + "px";
    sigEl.style.top = (at.top - h - 6 >= 8 ? at.top - h - 6 : at.bottom + 6) + "px";
  }
  function hideSignature() { if (sigEl) sigEl.hidden = true; }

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
      if (inStringOrComment(cm, cm.getCursor())) return;
      if (/[A-Za-z_.]/.test(ch) || (ch === " " && /^\s*(from\s+[\w.]+\s+import|import|from)\s$/.test(cm.getLine(change.from.line)))) {
        cm.showHint(options);
      }
    });
    var pending = false;
    function schedule() {
      if (pending) return;
      pending = true;
      (window.requestAnimationFrame || setTimeout)(function () { pending = false; updateSignature(cm); });
    }
    cm.on("cursorActivity", schedule);
    cm.on("scroll", schedule);
    cm.on("blur", function () { hideSignature(); setTimeout(hideDoc, 150); });
    cm.on("keydown", function (_, e) { if (e.key === "Escape") { hideSignature(); hideDoc(); } });
    // The docs panel belongs to the hint list: hide it whenever the list is gone, however it closed.
    cm.on("endCompletion", hideDoc);
    cm.on("cursorActivity", function () { if (!cm.state.completionActive) hideDoc(); });
    // A click anywhere in the editor dismisses the list and the tooltips (the click may not move the
    // cursor, so show-hint wouldn't close on its own). Typing brings the signature tip back.
    cm.on("mousedown", function () {
      if (cm.state.completionActive) cm.state.completionActive.close();
      hideDoc();
      hideSignature();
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
           missingImports: missingImports, enabled: enabled, setEnabled: setEnabled, hint: hint,
           guessType: guessType, typeOf: typeOf, docFor: function (text, callee) { return docFor(callee, context(text)); },
           sigParts: sigParts, score: score, definitions: function (text) { return definitions(context(text)); } };
})();
