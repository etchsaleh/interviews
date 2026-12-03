/* Short docs for the autocomplete: what a method or function does, its signature, what it
   returns (used to guess the type of chained calls) and a one-line example.

   Each entry: [signature, description, returns, example]. "returns" is a type name the
   autocomplete knows ("list", "str", "dict"...), "item" for an element of the container,
   "self" for the same type, or "" when it doesn't matter. Java equivalents are noted where
   they help. */
var PyDocs = (function () {
  "use strict";

  var types = {
    list: {
      append: ["append(x)", "Add x to the end. O(1). Like ArrayList.add.", "None", "xs.append(4)"],
      extend: ["extend(iterable)", "Add every item of the iterable to the end. Same as xs += other.", "None", "xs.extend([5, 6])"],
      insert: ["insert(i, x)", "Insert x before index i. O(n): everything after it shifts.", "None", "xs.insert(0, 'first')"],
      pop: ["pop(i=-1)", "Remove and return the item at i (default: the last). O(1) at the end, O(n) at the front: use a deque for queues.", "item", "last = xs.pop()"],
      remove: ["remove(x)", "Remove the first item equal to x. ValueError if absent. O(n).", "None", "xs.remove('b')"],
      index: ["index(x, start=0, end=len)", "Position of the first item equal to x. ValueError if absent (not -1 like Java). O(n).", "int", "i = xs.index(42)"],
      count: ["count(x)", "How many items equal x. O(n).", "int", "xs.count(0)"],
      sort: ["sort(*, key=None, reverse=False)", "Sort in place (stable, O(n log n)) and return None. For a new list use sorted(xs).", "None", "xs.sort(key=lambda p: (p.age, p.name))"],
      reverse: ["reverse()", "Reverse in place, returns None. For a reversed copy: xs[::-1].", "None", "xs.reverse()"],
      copy: ["copy()", "Shallow copy, same as xs[:] or list(xs). Nested lists are shared: use copy.deepcopy.", "self", "ys = xs.copy()"],
      clear: ["clear()", "Remove every item.", "None", "xs.clear()"]
    },
    tuple: {
      count: ["count(x)", "How many items equal x.", "int", "t.count(1)"],
      index: ["index(x)", "Position of the first item equal to x. ValueError if absent.", "int", "t.index('b')"]
    },
    dict: {
      get: ["get(key, default=None)", "The value for key, or default if it's missing. Never raises. Like Map.getOrDefault.", "value", "n = counts.get(word, 0)"],
      items: ["items()", "A live view of (key, value) pairs, in insertion order.", "items", "for name, score in d.items():"],
      keys: ["keys()", "A live view of the keys, in insertion order. Supports set operations: a.keys() & b.keys().", "keys", "common = a.keys() & b.keys()"],
      values: ["values()", "A live view of the values.", "values", "total = sum(d.values())"],
      setdefault: ["setdefault(key, default=None)", "Return d[key]; if missing, first store default there. Like Map.computeIfAbsent (but default is always built). defaultdict is usually cleaner.", "value", "d.setdefault(k, []).append(v)"],
      pop: ["pop(key[, default])", "Remove key and return its value. KeyError if missing unless you give a default.", "value", "old = d.pop(key, None)"],
      popitem: ["popitem()", "Remove and return the last inserted (key, value) pair. KeyError if empty.", "tuple", "k, v = d.popitem()"],
      update: ["update(other=(), **kwargs)", "Merge another dict or pairs in place; later values win. Also d |= other (3.9+).", "None", "d.update(extra)"],
      copy: ["copy()", "Shallow copy. Same as dict(d) or {**d}.", "self", "snapshot = d.copy()"],
      clear: ["clear()", "Remove every key.", "None", "d.clear()"],
      fromkeys: ["dict.fromkeys(iterable, value=None)", "A new dict with these keys, all set to value. list(dict.fromkeys(xs)) dedupes keeping order.", "dict", "dict.fromkeys('abc', 0)"]
    },
    set: {
      add: ["add(x)", "Add x. O(1). No error if already present.", "None", "seen.add(node)"],
      update: ["update(*iterables)", "Add every item of the iterables. Same as s |= other.", "None", "s.update(more)"],
      remove: ["remove(x)", "Remove x. KeyError if absent: use discard to ignore that.", "None", "s.remove(x)"],
      discard: ["discard(x)", "Remove x if present; no error otherwise.", "None", "s.discard(x)"],
      pop: ["pop()", "Remove and return an arbitrary item. KeyError if empty.", "item", "x = s.pop()"],
      union: ["union(*others)", "New set with items from either. Same as a | b.", "set", "a.union(b)"],
      intersection: ["intersection(*others)", "New set with items in both. Same as a & b.", "set", "a.intersection(b)"],
      difference: ["difference(*others)", "New set with items in a but not b. Same as a - b.", "set", "a.difference(b)"],
      symmetric_difference: ["symmetric_difference(other)", "Items in exactly one of the two. Same as a ^ b.", "set", "a ^ b"],
      issubset: ["issubset(other)", "True if every item is in other. Same as a <= b.", "bool", "a.issubset(b)"],
      issuperset: ["issuperset(other)", "True if a contains every item of other. Same as a >= b.", "bool", "a.issuperset(b)"],
      isdisjoint: ["isdisjoint(other)", "True if they share no items.", "bool", "a.isdisjoint(b)"],
      copy: ["copy()", "Shallow copy.", "self", "t = s.copy()"],
      clear: ["clear()", "Remove every item.", "None", "s.clear()"]
    },
    str: {
      split: ["split(sep=None, maxsplit=-1)", "List of pieces. With no sep, splits on any run of whitespace and drops empty strings; with a sep, keeps empty pieces ('a,,b'.split(',') → ['a', '', 'b']).", "list[str]", "name, age = line.split(',')"],
      rsplit: ["rsplit(sep=None, maxsplit=-1)", "Like split, but maxsplit counts from the right.", "list[str]", "path.rsplit('/', 1)"],
      join: ["sep.join(iterable)", "Glue strings together with sep between them. Items must be str: ', '.join(map(str, nums)). Replaces StringBuilder.", "str", "', '.join(names)"],
      strip: ["strip(chars=None)", "Copy without leading and trailing whitespace (or the given characters).", "str", "line.strip()"],
      lstrip: ["lstrip(chars=None)", "Strip from the left only.", "str", "s.lstrip('0')"],
      rstrip: ["rstrip(chars=None)", "Strip from the right only; rstrip('\\n') drops a newline.", "str", "line.rstrip('\\n')"],
      lower: ["lower()", "Lower-case copy.", "str", "s.lower()"],
      upper: ["upper()", "Upper-case copy.", "str", "s.upper()"],
      casefold: ["casefold()", "Aggressive lower-casing for case-insensitive comparison (handles ß and friends).", "str", "a.casefold() == b.casefold()"],
      title: ["title()", "Each Word Capitalised.", "str", "'ada lovelace'.title()"],
      capitalize: ["capitalize()", "First character upper case, the rest lower.", "str", "s.capitalize()"],
      startswith: ["startswith(prefix, start=0)", "True if it starts with prefix. Takes a tuple to test several.", "bool", "url.startswith(('http://', 'https://'))"],
      endswith: ["endswith(suffix)", "True if it ends with suffix. Takes a tuple to test several.", "bool", "name.endswith(('.csv', '.tsv'))"],
      find: ["find(sub, start=0)", "Index of the first sub, or -1. (index raises instead.)", "int", "i = s.find(':')"],
      rfind: ["rfind(sub)", "Index of the last sub, or -1.", "int", "s.rfind('.')"],
      index: ["index(sub, start=0)", "Index of the first sub; ValueError if absent.", "int", "s.index('=')"],
      replace: ["replace(old, new, count=-1)", "Copy with occurrences of old replaced (all of them by default).", "str", "s.replace(' ', '_')"],
      count: ["count(sub)", "Non-overlapping occurrences of sub.", "int", "s.count('a')"],
      isdigit: ["isdigit()", "True if non-empty and every character is a digit. '-1'.isdigit() is False.", "bool", "tok.isdigit()"],
      isalpha: ["isalpha()", "True if non-empty and all letters.", "bool", "c.isalpha()"],
      isalnum: ["isalnum()", "True if non-empty and all letters or digits.", "bool", "c.isalnum()"],
      isspace: ["isspace()", "True if non-empty and all whitespace.", "bool", "c.isspace()"],
      isupper: ["isupper()", "True if it has cased characters and all are upper case.", "bool", "c.isupper()"],
      islower: ["islower()", "True if it has cased characters and all are lower case.", "bool", "c.islower()"],
      partition: ["partition(sep)", "Split at the first sep into (head, sep, tail); never raises.", "tuple", "key, _, value = line.partition('=')"],
      rpartition: ["rpartition(sep)", "Split at the last sep into (head, sep, tail).", "tuple", "base, _, ext = name.rpartition('.')"],
      splitlines: ["splitlines(keepends=False)", "List of lines, without the line breaks.", "list[str]", "for line in text.splitlines():"],
      zfill: ["zfill(width)", "Pad with zeros on the left to width.", "str", "'7'.zfill(3)  # '007'"],
      ljust: ["ljust(width, fill=' ')", "Pad on the right to width. f'{s:<10}' does the same.", "str", "s.ljust(10)"],
      rjust: ["rjust(width, fill=' ')", "Pad on the left to width. f'{s:>10}' does the same.", "str", "s.rjust(10)"],
      center: ["center(width, fill=' ')", "Pad both sides to width.", "str", "s.center(20, '-')"],
      format: ["format(*args, **kwargs)", "Fill {} placeholders. f-strings are usually clearer.", "str", "'{}: {:.2f}'.format(name, x)"],
      removeprefix: ["removeprefix(prefix)", "Copy without prefix, if it starts with it (3.9+). Unlike lstrip, removes the exact string.", "str", "s.removeprefix('ID-')"],
      removesuffix: ["removesuffix(suffix)", "Copy without suffix, if it ends with it (3.9+).", "str", "name.removesuffix('.csv')"],
      encode: ["encode(encoding='utf-8')", "str → bytes.", "bytes", "s.encode()"],
      translate: ["translate(table)", "Map or delete characters; build the table with str.maketrans.", "str", "s.translate(str.maketrans('', '', ',.!'))"],
      maketrans: ["str.maketrans(x, y='', z='')", "Build a table for translate: map x's characters to y's, delete z's.", "dict", "str.maketrans('abc', 'xyz')"],
      swapcase: ["swapcase()", "Swap upper and lower case.", "str", "s.swapcase()"],
      expandtabs: ["expandtabs(tabsize=8)", "Replace tabs with spaces.", "str", "s.expandtabs(4)"]
    },
    bytes: {
      decode: ["decode(encoding='utf-8')", "bytes → str.", "str", "data.decode()"],
      hex: ["hex()", "Hex string of the bytes.", "str", "digest.hex()"]
    },
    deque: {
      append: ["append(x)", "Add to the right end. O(1).", "None", "q.append(node)"],
      appendleft: ["appendleft(x)", "Add to the left end. O(1). Like ArrayDeque.addFirst.", "None", "q.appendleft(x)"],
      pop: ["pop()", "Remove and return the rightmost item. O(1). IndexError if empty.", "item", "x = q.pop()"],
      popleft: ["popleft()", "Remove and return the leftmost item. O(1): this is your queue's poll(). IndexError if empty.", "item", "node = q.popleft()"],
      extend: ["extend(iterable)", "Add many to the right.", "None", "q.extend(neighbors)"],
      extendleft: ["extendleft(iterable)", "Add many to the left (they end up reversed).", "None", "q.extendleft([1, 2])"],
      rotate: ["rotate(n=1)", "Rotate n steps to the right (negative: left).", "None", "q.rotate(-1)"],
      maxlen: ["maxlen", "The size limit set by deque(maxlen=n), or None. A full deque drops items from the other end.", "int", "window = deque(maxlen=3)"],
      count: ["count(x)", "How many items equal x.", "int", "q.count(x)"],
      remove: ["remove(x)", "Remove the first x. O(n).", "None", "q.remove(x)"],
      clear: ["clear()", "Remove every item.", "None", "q.clear()"],
      copy: ["copy()", "Shallow copy.", "self", "q.copy()"]
    },
    Counter: {
      most_common: ["most_common(n=None)", "[(item, count), ...] highest count first; ties keep first-seen order. O(n log k).", "list[tuple]", "counts.most_common(3)"],
      elements: ["elements()", "Iterator over items, each repeated count times.", "iterator", "sorted(c.elements())"],
      total: ["total()", "Sum of all counts (3.10+).", "int", "c.total()"],
      update: ["update(iterable_or_mapping)", "Add counts (unlike dict.update, which replaces).", "None", "c.update(more_words)"],
      subtract: ["subtract(iterable_or_mapping)", "Subtract counts; can go to zero or negative.", "None", "c.subtract(used)"]
    },
    OrderedDict: {
      move_to_end: ["move_to_end(key, last=True)", "Move key to the end (or the front with last=False). O(1). The core of an LRU cache.", "None", "cache.move_to_end(key)"],
      popitem: ["popitem(last=True)", "Remove and return the newest pair, or the oldest with last=False. O(1).", "tuple", "cache.popitem(last=False)"]
    },
    defaultdict: {
      default_factory: ["default_factory", "The function called to make a value for a missing key (list, int, set...).", "", "groups.default_factory"]
    },
    file: {
      read: ["read(size=-1)", "The whole file as one string (or size characters).", "str", "text = f.read()"],
      readline: ["readline()", "The next line, with its '\\n'; '' at end of file.", "str", "header = f.readline()"],
      readlines: ["readlines()", "All lines as a list, with '\\n'. Iterating the file directly is usually better.", "list[str]", "for line in f:"],
      write: ["write(text)", "Write text (no newline added). Returns characters written.", "int", "f.write(line + '\\n')"],
      writelines: ["writelines(lines)", "Write each string; no newlines added.", "None", "f.writelines(rows)"],
      close: ["close()", "Close the file. Prefer with open(...) as f:, which closes for you.", "None", "f.close()"]
    },
    datetime: {
      strftime: ["strftime(format)", "Format as text: '%Y-%m-%d %H:%M:%S'.", "str", "dt.strftime('%Y-%m-%d')"],
      isoformat: ["isoformat(sep='T')", "ISO 8601 text, e.g. '2024-03-01T09:30:00'.", "str", "dt.isoformat()"],
      date: ["date()", "The date part.", "date", "dt.date()"],
      time: ["time()", "The time-of-day part.", "time", "dt.time()"],
      replace: ["replace(year=..., hour=..., tzinfo=...)", "Copy with some fields changed (datetimes are immutable).", "datetime", "dt.replace(hour=0, minute=0)"],
      astimezone: ["astimezone(tz)", "Convert to another time zone (same instant).", "datetime", "dt.astimezone(ZoneInfo('Asia/Dubai'))"],
      timestamp: ["timestamp()", "Epoch seconds as a float. Naive datetimes are taken as local time.", "float", "dt.timestamp()"],
      weekday: ["weekday()", "Monday = 0 … Sunday = 6. (isoweekday: Monday = 1.)", "int", "dt.weekday() >= 5"],
      isoweekday: ["isoweekday()", "Monday = 1 … Sunday = 7.", "int", "dt.isoweekday()"],
      year: ["year", "", "int", ""], month: ["month", "1–12.", "int", ""], day: ["day", "", "int", ""],
      hour: ["hour", "0–23.", "int", ""], minute: ["minute", "", "int", ""], second: ["second", "", "int", ""],
      tzinfo: ["tzinfo", "The time zone, or None for a naive datetime.", "", ""],
      now: ["datetime.now(tz=None)", "The current time; pass a tz for an aware datetime.", "datetime", "datetime.now(timezone.utc)"],
      fromisoformat: ["datetime.fromisoformat(text)", "Parse ISO text like '2024-03-01T09:30:00' (and 'Z' from 3.11).", "datetime", "datetime.fromisoformat('2024-03-01 09:30')"],
      strptime: ["datetime.strptime(text, format)", "Parse text with a format. Like DateTimeFormatter.parse.", "datetime", "datetime.strptime(s, '%d/%m/%Y')"],
      fromtimestamp: ["datetime.fromtimestamp(secs, tz=None)", "Epoch seconds → datetime.", "datetime", "datetime.fromtimestamp(ts, timezone.utc)"],
      combine: ["datetime.combine(date, time)", "Join a date and a time.", "datetime", "datetime.combine(d, time(9))"]
    },
    date: {
      isoformat: ["isoformat()", "'YYYY-MM-DD'.", "str", "d.isoformat()"],
      strftime: ["strftime(format)", "Format as text.", "str", "d.strftime('%a %d %b')"],
      weekday: ["weekday()", "Monday = 0 … Sunday = 6.", "int", "d.weekday()"],
      isoweekday: ["isoweekday()", "Monday = 1 … Sunday = 7.", "int", "d.isoweekday()"],
      replace: ["replace(year=..., month=..., day=...)", "Copy with some fields changed.", "date", "d.replace(day=1)"],
      toordinal: ["toordinal()", "Days since 0001-01-01: handy for day arithmetic.", "int", "b.toordinal() - a.toordinal()"],
      year: ["year", "", "int", ""], month: ["month", "", "int", ""], day: ["day", "", "int", ""],
      today: ["date.today()", "Today's local date.", "date", "date.today()"],
      fromisoformat: ["date.fromisoformat(text)", "Parse 'YYYY-MM-DD'.", "date", "date.fromisoformat('2024-03-01')"]
    },
    timedelta: {
      total_seconds: ["total_seconds()", "The whole duration in seconds (float). .seconds is only the seconds part!", "float", "(end - start).total_seconds()"],
      days: ["days", "Whole days part.", "int", ""], seconds: ["seconds", "Seconds part, 0–86399 (not the total).", "int", ""]
    },
    Path: {
      read_text: ["read_text(encoding=None)", "The whole file as a string.", "str", "Path('data.txt').read_text()"],
      write_text: ["write_text(text)", "Write a string, replacing the file.", "int", "p.write_text(out)"],
      exists: ["exists()", "True if the path exists.", "bool", "p.exists()"],
      is_file: ["is_file()", "True if it's a regular file.", "bool", "p.is_file()"],
      is_dir: ["is_dir()", "True if it's a directory.", "bool", "p.is_dir()"],
      glob: ["glob(pattern)", "Matching paths in this directory ('*.csv'); '**/' recurses.", "iterator", "for f in root.glob('*.csv'):"],
      rglob: ["rglob(pattern)", "Matching paths in every subdirectory.", "iterator", "root.rglob('*.py')"],
      iterdir: ["iterdir()", "The directory's children.", "iterator", "sorted(p.iterdir())"],
      mkdir: ["mkdir(parents=False, exist_ok=False)", "Create the directory.", "None", "p.mkdir(parents=True, exist_ok=True)"],
      open: ["open(mode='r')", "Open the file, like open(path).", "file", "with p.open() as f:"],
      name: ["name", "File name with extension.", "str", ""], stem: ["stem", "File name without extension.", "str", ""],
      suffix: ["suffix", "Extension, with the dot: '.csv'.", "str", ""], parent: ["parent", "The containing directory.", "Path", ""],
      parts: ["parts", "Tuple of the path's components.", "tuple", ""],
      resolve: ["resolve()", "Absolute path with symlinks resolved.", "Path", "p.resolve()"],
      with_suffix: ["with_suffix(suffix)", "Same path with another extension.", "Path", "p.with_suffix('.json')"]
    },
    Match: {
      group: ["group(n=0)", "The text of group n (0 = the whole match), or a named group.", "str", "m.group(1)"],
      groups: ["groups(default=None)", "Tuple of all groups' text.", "tuple", "year, month = m.groups()"],
      groupdict: ["groupdict()", "Dict of the named groups (?P<name>...).", "dict", "m.groupdict()"],
      start: ["start(group=0)", "Index where the match starts.", "int", "m.start()"],
      end: ["end(group=0)", "Index just after the match.", "int", "m.end()"],
      span: ["span(group=0)", "(start, end).", "tuple", "m.span()"]
    },
    Pattern: {
      match: ["match(text)", "Match at the start, or None.", "Match", "pat.match(line)"],
      fullmatch: ["fullmatch(text)", "Match the whole text, or None. Like Java's matches().", "Match", "pat.fullmatch(s)"],
      search: ["search(text)", "First match anywhere, or None. Like Matcher.find().", "Match", "pat.search(line)"],
      findall: ["findall(text)", "All matches as strings (or tuples of groups).", "list", "pat.findall(text)"],
      finditer: ["finditer(text)", "Iterator of Match objects.", "iterator", "for m in pat.finditer(text):"],
      sub: ["sub(repl, text, count=0)", "Replace matches; repl can use \\1 or be a function.", "str", "pat.sub('-', s)"],
      split: ["split(text)", "Split on the pattern.", "list[str]", "pat.split(s)"]
    },
    int: {
      bit_length: ["bit_length()", "Bits needed to represent it.", "int", "n.bit_length()"],
      bit_count: ["bit_count()", "Number of 1 bits (3.10+). Like Integer.bitCount.", "int", "n.bit_count()"],
      to_bytes: ["to_bytes(length, byteorder)", "int → bytes.", "bytes", "n.to_bytes(4, 'big')"]
    },
    float: {
      is_integer: ["is_integer()", "True if it has no fractional part.", "bool", "x.is_integer()"],
      as_integer_ratio: ["as_integer_ratio()", "Exact (numerator, denominator).", "tuple", "x.as_integer_ratio()"]
    },
    Decimal: {
      quantize: ["quantize(exp, rounding=None)", "Round to the exponent's places: Decimal('0.01') for cents.", "Decimal", "d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)"],
      normalize: ["normalize()", "Strip trailing zeros.", "Decimal", "d.normalize()"]
    },
    ListNode: {
      val: ["val", "The node's value.", "", ""],
      next: ["next", "The next node, or None at the tail.", "ListNode", "while node:\n    node = node.next"]
    },
    TreeNode: {
      val: ["val", "The node's value.", "", ""],
      left: ["left", "Left child, or None.", "TreeNode", ""],
      right: ["right", "Right child, or None.", "TreeNode", ""]
    },
    Response: {
      json: ["json()", "Parse the body as JSON.", "", "data = resp.json()"],
      status_code: ["status_code", "HTTP status as an int (200, 404, 429...).", "int", ""],
      text: ["text", "Body as a string.", "str", ""],
      headers: ["headers", "Case-insensitive dict of response headers.", "dict", "resp.headers.get('Retry-After')"],
      ok: ["ok", "True if status_code < 400.", "bool", ""],
      raise_for_status: ["raise_for_status()", "Raise requests.HTTPError for a 4xx/5xx status.", "None", "resp.raise_for_status()"]
    }
  };

  var modules = {
    collections: {
      Counter: ["Counter(iterable_or_mapping=None)", "A dict that counts: Counter('banana') → {'a': 3, 'n': 2, 'b': 1}. Missing keys read as 0. Supports +, -, most_common.", "Counter", "counts = Counter(words)"],
      defaultdict: ["defaultdict(default_factory)", "A dict that creates missing values with the factory: list, int, set. Replaces Java's computeIfAbsent.", "defaultdict", "groups = defaultdict(list)"],
      deque: ["deque(iterable=(), maxlen=None)", "Double-ended queue: O(1) append/pop at both ends. Python's Queue/ArrayDeque.", "deque", "q = deque([start])"],
      OrderedDict: ["OrderedDict()", "A dict with move_to_end and popitem(last=False): the LinkedHashMap you use for an LRU cache.", "OrderedDict", "cache = OrderedDict()"],
      namedtuple: ["namedtuple(name, fields)", "A tuple class with named fields. @dataclass is usually nicer.", "", "Point = namedtuple('Point', 'x y')"],
      ChainMap: ["ChainMap(*maps)", "Look keys up in several dicts in order (scopes, config layers).", "dict", "ChainMap(overrides, defaults)"]
    },
    heapq: {
      heappush: ["heappush(heap, item)", "Push onto a min-heap (a plain list). O(log n). For max-first push -priority; ties: (priority, seq, item).", "None", "heappush(h, (dist, node))"],
      heappop: ["heappop(heap)", "Pop and return the smallest item. O(log n). IndexError if empty. h[0] peeks.", "item", "dist, node = heappop(h)"],
      heapify: ["heapify(list)", "Turn a list into a heap in place. O(n).", "None", "heapify(nums)"],
      heappushpop: ["heappushpop(heap, item)", "Push then pop the smallest, faster than both. Keeps a size-k heap of the k largest.", "item", "heappushpop(h, x)"],
      heapreplace: ["heapreplace(heap, item)", "Pop the smallest then push. IndexError if empty.", "item", "heapreplace(h, x)"],
      nlargest: ["nlargest(n, iterable, key=None)", "The n largest, largest first. O(m log n).", "list", "nlargest(3, scores, key=lambda s: s.points)"],
      nsmallest: ["nsmallest(n, iterable, key=None)", "The n smallest, smallest first.", "list", "nsmallest(2, prices)"],
      merge: ["merge(*sorted_iterables, key=None)", "Lazily merge already-sorted inputs.", "iterator", "list(merge(a, b))"]
    },
    bisect: {
      bisect_left: ["bisect_left(a, x, lo=0, hi=len(a), key=None)", "Index to insert x in sorted a, before equal items = first index with a[i] >= x. O(log n).", "int", "i = bisect_left(times, t)"],
      bisect_right: ["bisect_right(a, x, lo=0, hi=len(a), key=None)", "Index to insert x after equal items = first index with a[i] > x.", "int", "bisect_right(a, x) - bisect_left(a, x)  # count of x"],
      bisect: ["bisect(a, x)", "Same as bisect_right.", "int", "bisect(breakpoints, score)"],
      insort: ["insort(a, x, key=None)", "Insert x keeping a sorted. O(log n) search + O(n) shift.", "None", "insort(sorted_list, x)"],
      insort_left: ["insort_left(a, x)", "Insert before equal items.", "None", "insort_left(a, x)"]
    },
    itertools: {
      accumulate: ["accumulate(iterable, func=operator.add, initial=None)", "Running totals (or running max with func=max). Prefix sums in one line.", "iterator", "prefix = list(accumulate(nums, initial=0))"],
      groupby: ["groupby(iterable, key=None)", "Groups of consecutive items with the same key → (key, group iterator). Sort by the key first to group everything.", "iterator", "for k, grp in groupby(sorted(rows, key=f), key=f):"],
      chain: ["chain(*iterables)", "One iterable after another. chain.from_iterable flattens a list of lists.", "iterator", "list(chain(a, b))"],
      islice: ["islice(iterable, stop) / islice(iterable, start, stop, step)", "Slice any iterator, lazily. Like Stream.limit/skip.", "iterator", "first10 = list(islice(gen, 10))"],
      product: ["product(*iterables, repeat=1)", "Cartesian product: nested for-loops as one.", "iterator", "for dr, dc in product((-1, 0, 1), repeat=2):"],
      permutations: ["permutations(iterable, r=None)", "Every ordering (of length r). n! of them.", "iterator", "permutations('abc')"],
      combinations: ["combinations(iterable, r)", "Every subset of size r, in input order. C(n, r) of them.", "iterator", "for a, b in combinations(points, 2):"],
      combinations_with_replacement: ["combinations_with_replacement(iterable, r)", "Subsets of size r where items can repeat.", "iterator", "combinations_with_replacement(coins, 2)"],
      pairwise: ["pairwise(iterable)", "Overlapping pairs: (a, b), (b, c)... (3.10+).", "iterator", "for prev, cur in pairwise(times):"],
      count: ["count(start=0, step=1)", "Infinite counter.", "iterator", "for i in count(1):"],
      cycle: ["cycle(iterable)", "Repeat the items forever (round robin).", "iterator", "turns = cycle(players)"],
      repeat: ["repeat(x, times=None)", "x over and over.", "iterator", "list(repeat(0, 3))"],
      zip_longest: ["zip_longest(*iterables, fillvalue=None)", "zip that pads the shorter inputs.", "iterator", "zip_longest(a, b, fillvalue=0)"],
      starmap: ["starmap(func, iterable)", "map with argument unpacking.", "iterator", "starmap(pow, [(2, 3)])"],
      takewhile: ["takewhile(pred, iterable)", "Items while pred is true, then stop.", "iterator", "takewhile(lambda x: x < 10, nums)"],
      dropwhile: ["dropwhile(pred, iterable)", "Skip while pred is true, then yield the rest.", "iterator", "dropwhile(str.isspace, chars)"],
      tee: ["tee(iterable, n=2)", "n independent iterators over one input.", "tuple", "a, b = tee(it)"],
      batched: ["batched(iterable, n)", "Tuples of n items (3.12+).", "iterator", "for chunk in batched(ids, 100):"]
    },
    functools: {
      lru_cache: ["@lru_cache(maxsize=128)", "Memoize a function by its arguments (which must be hashable). maxsize=None for unbounded. Top-down DP in one line.", "", "@lru_cache(maxsize=None)\ndef ways(n): ..."],
      cache: ["@cache", "Unbounded memoization (3.9+); same as lru_cache(maxsize=None).", "", "@cache\ndef fib(n): ..."],
      reduce: ["reduce(func, iterable, initial)", "Fold the items into one value. sum/max/any are usually clearer.", "", "reduce(operator.mul, nums, 1)"],
      partial: ["partial(func, *args, **kwargs)", "A new function with some arguments fixed.", "", "parse_hex = partial(int, base=16)"],
      cmp_to_key: ["cmp_to_key(compare)", "Turn a Java-style compare(a, b) → negative/0/positive into a sort key.", "", "sorted(xs, key=cmp_to_key(compare))"],
      wraps: ["@wraps(func)", "Copy the name and docstring onto a decorator's wrapper.", "", "@wraps(fn)\ndef wrapper(*a): ..."],
      total_ordering: ["@total_ordering", "Define __eq__ and one of __lt__/__le__/... and get the rest.", "", "@total_ordering\nclass Version: ..."],
      cached_property: ["@cached_property", "A property computed once per instance.", "", "@cached_property\ndef area(self): ..."]
    },
    operator: {
      itemgetter: ["itemgetter(*keys)", "A function that fetches obj[key]: a fast sort key. itemgetter(1, 0) gives a tuple.", "", "rows.sort(key=itemgetter('dept', 'name'))"],
      attrgetter: ["attrgetter(*names)", "A function that fetches obj.name.", "", "people.sort(key=attrgetter('age'))"],
      add: ["add(a, b)", "a + b as a function.", "", "reduce(add, nums)"],
      mul: ["mul(a, b)", "a * b as a function.", "", "reduce(mul, nums, 1)"],
      neg: ["neg(a)", "-a as a function.", "", ""]
    },
    math: {
      inf: ["math.inf", "Positive infinity (float). -math.inf for minus. Like Integer.MAX_VALUE as a start value.", "float", "best = math.inf"],
      ceil: ["ceil(x)", "Round up to an int. For ints, -(-a // b) avoids floats.", "int", "math.ceil(n / k)"],
      floor: ["floor(x)", "Round down to an int.", "int", "math.floor(x)"],
      sqrt: ["sqrt(x)", "Square root (float).", "float", "math.sqrt(dx * dx + dy * dy)"],
      isqrt: ["isqrt(n)", "Integer square root, exact for big ints.", "int", "math.isqrt(n)"],
      gcd: ["gcd(*ints)", "Greatest common divisor.", "int", "math.gcd(12, 18)"],
      lcm: ["lcm(*ints)", "Least common multiple (3.9+).", "int", "math.lcm(4, 6)"],
      log: ["log(x, base=e)", "Logarithm.", "float", "math.log(n, 2)"],
      log2: ["log2(x)", "Log base 2.", "float", "math.log2(n)"],
      log10: ["log10(x)", "Log base 10.", "float", "math.log10(n)"],
      pow: ["pow(x, y)", "Float power. For ints use ** or pow(b, e, mod).", "float", "math.pow(2, 0.5)"],
      factorial: ["factorial(n)", "n!", "int", "math.factorial(5)"],
      comb: ["comb(n, k)", "n choose k.", "int", "math.comb(5, 2)"],
      perm: ["perm(n, k)", "Ordered selections of k from n.", "int", "math.perm(5, 2)"],
      isclose: ["isclose(a, b, rel_tol=1e-9, abs_tol=0)", "Float comparison with tolerance.", "bool", "math.isclose(x, 0.3)"],
      fsum: ["fsum(iterable)", "Accurate float sum.", "float", "math.fsum(prices)"],
      prod: ["prod(iterable, start=1)", "Product of the items (3.8+).", "", "math.prod(dims)"],
      pi: ["math.pi", "3.141592653589793", "float", ""],
      dist: ["dist(p, q)", "Euclidean distance between two points.", "float", "math.dist((0, 0), (3, 4))"],
      trunc: ["trunc(x)", "Drop the fraction toward zero (Java's int cast).", "int", "math.trunc(-2.5)"]
    },
    statistics: {
      mean: ["mean(data)", "Average.", "float", "statistics.mean(xs)"],
      median: ["median(data)", "Middle value (average of the two middle ones for even n).", "", "statistics.median(xs)"],
      mode: ["mode(data)", "Most common value.", "", "statistics.mode(xs)"],
      stdev: ["stdev(data)", "Sample standard deviation.", "float", ""],
      pstdev: ["pstdev(data)", "Population standard deviation.", "float", ""],
      quantiles: ["quantiles(data, n=4)", "n-1 cut points (quartiles by default).", "list", "statistics.quantiles(xs, n=100)"]
    },
    random: {
      randint: ["randint(a, b)", "Random int with a <= n <= b (both ends included).", "int", "random.randint(1, 6)"],
      randrange: ["randrange(start, stop, step=1)", "Random int from range(...), stop excluded.", "int", "random.randrange(10)"],
      choice: ["choice(seq)", "One random element.", "", "random.choice(items)"],
      choices: ["choices(population, weights=None, k=1)", "k picks with replacement, optionally weighted.", "list", "random.choices(opts, weights=w, k=5)"],
      sample: ["sample(population, k)", "k distinct picks.", "list", "random.sample(ids, 3)"],
      shuffle: ["shuffle(list)", "Shuffle in place; returns None.", "None", "random.shuffle(deck)"],
      random: ["random()", "Float in [0, 1).", "float", ""],
      seed: ["seed(a)", "Make the sequence reproducible.", "None", "random.seed(42)"]
    },
    re: {
      compile: ["compile(pattern, flags=0)", "Compile once, reuse many times.", "Pattern", "pat = re.compile(r'(\\d+)-(\\d+)')"],
      match: ["match(pattern, text)", "Match at the start of text only, or None.", "Match", "re.match(r'\\d+', s)"],
      fullmatch: ["fullmatch(pattern, text)", "Match the whole text, or None. Java's String.matches.", "Match", "re.fullmatch(r'[A-Z]{3}-\\d{4}', code)"],
      search: ["search(pattern, text)", "First match anywhere, or None.", "Match", "m = re.search(r'id=(\\w+)', line)"],
      findall: ["findall(pattern, text)", "All matches as strings; with groups, tuples of the groups.", "list", "re.findall(r'\\d+', s)"],
      finditer: ["finditer(pattern, text)", "Iterator of Match objects (positions, groups).", "iterator", "for m in re.finditer(p, s):"],
      sub: ["sub(pattern, repl, text, count=0)", "Replace matches; repl can use \\1 or be a function of the match.", "str", "re.sub(r'\\s+', ' ', s)"],
      split: ["split(pattern, text)", "Split on a pattern.", "list[str]", "re.split(r'[,;]\\s*', s)"],
      escape: ["escape(text)", "Escape special characters to match text literally.", "str", "re.escape(user_input)"],
      IGNORECASE: ["re.IGNORECASE", "Flag: case-insensitive (re.I).", "", "re.search(p, s, re.I)"],
      MULTILINE: ["re.MULTILINE", "Flag: ^ and $ match at each line.", "", ""],
      DOTALL: ["re.DOTALL", "Flag: . also matches newlines.", "", ""]
    },
    string: {
      ascii_lowercase: ["string.ascii_lowercase", "'abcdefghijklmnopqrstuvwxyz'", "str", ""],
      ascii_uppercase: ["string.ascii_uppercase", "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'", "str", ""],
      ascii_letters: ["string.ascii_letters", "Both cases.", "str", ""],
      digits: ["string.digits", "'0123456789'", "str", ""],
      punctuation: ["string.punctuation", "ASCII punctuation characters.", "str", ""]
    },
    json: {
      loads: ["loads(text)", "JSON text → dicts, lists, str, int, float, bool, None.", "", "data = json.loads(body)"],
      dumps: ["dumps(obj, indent=None, sort_keys=False, default=None)", "Object → JSON text. default=str handles dates.", "str", "json.dumps(d, sort_keys=True)"],
      load: ["load(file)", "Read JSON from an open file.", "", "json.load(f)"],
      dump: ["dump(obj, file)", "Write JSON to an open file.", "None", "json.dump(d, f, indent=2)"]
    },
    csv: {
      reader: ["reader(lines, delimiter=',')", "Rows as lists of strings; handles quotes. Feed it a file or io.StringIO(text).", "iterator", "for row in csv.reader(io.StringIO(text)):"],
      DictReader: ["DictReader(lines)", "Rows as dicts keyed by the header row. Values are strings: convert them.", "iterator", "for row in csv.DictReader(io.StringIO(text)):"],
      writer: ["writer(file)", "Write rows with .writerow(list).", "", "csv.writer(out).writerow(['a', 1])"],
      DictWriter: ["DictWriter(file, fieldnames)", "Write dicts; call .writeheader() first.", "", "w = csv.DictWriter(out, fieldnames=cols)"]
    },
    io: {
      StringIO: ["StringIO(initial='')", "A file-like object over a string: feed text to csv, or collect output.", "file", "csv.reader(io.StringIO(text))"],
      BytesIO: ["BytesIO(initial=b'')", "A file-like object over bytes.", "file", ""]
    },
    datetime: {
      datetime: ["datetime(year, month, day, hour=0, minute=0, second=0, tzinfo=None)", "A date and time. Parse with datetime.fromisoformat / strptime. Java's LocalDateTime (naive) or ZonedDateTime (with tzinfo).", "datetime", "datetime(2024, 3, 1, 9, 30)"],
      date: ["date(year, month, day)", "A calendar date. Java's LocalDate.", "date", "date(2024, 3, 1)"],
      time: ["time(hour=0, minute=0, second=0)", "A time of day.", "time", "time(9, 30)"],
      timedelta: ["timedelta(days=0, seconds=0, minutes=0, hours=0, weeks=0)", "A duration; add it to dates and datetimes. Java's Duration.", "timedelta", "start + timedelta(hours=2)"],
      timezone: ["timezone(offset)", "A fixed-offset zone; timezone.utc for UTC.", "", "datetime.now(timezone.utc)"]
    },
    zoneinfo: {
      ZoneInfo: ["ZoneInfo(key)", "An IANA time zone with daylight saving rules. Java's ZoneId.", "", "dt.astimezone(ZoneInfo('Europe/London'))"]
    },
    time: {
      time: ["time()", "Epoch seconds (float).", "float", "start = time.time()"],
      perf_counter: ["perf_counter()", "High-resolution timer for measuring durations.", "float", "t0 = time.perf_counter()"],
      sleep: ["sleep(seconds)", "Pause.", "None", "time.sleep(0.5)"],
      monotonic: ["monotonic()", "A clock that never goes backwards: use it for timeouts and rate limits.", "float", ""],
      strptime: ["strptime(text, format)", "Parse to a struct_time.", "", ""],
      gmtime: ["gmtime(secs)", "Epoch seconds → UTC struct_time.", "", ""]
    },
    calendar: {
      timegm: ["timegm(struct_time)", "UTC struct_time → epoch seconds.", "int", ""],
      monthrange: ["monthrange(year, month)", "(weekday of the 1st, days in the month).", "tuple", "calendar.monthrange(2024, 2)[1]  # 29"],
      isleap: ["isleap(year)", "Leap year?", "bool", ""]
    },
    decimal: {
      Decimal: ["Decimal(value)", "Exact decimal numbers, Java's BigDecimal. Build from strings: Decimal('19.99'), never Decimal(19.99).", "Decimal", "Decimal('0.10') + Decimal('0.20')"],
      ROUND_HALF_UP: ["ROUND_HALF_UP", "Rounding mode for quantize: 0.5 rounds up (round() would go to even).", "", "x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)"],
      InvalidOperation: ["InvalidOperation", "Raised by Decimal('abc').", "", ""]
    },
    fractions: { Fraction: ["Fraction(numerator, denominator=1)", "Exact rational numbers.", "", "Fraction(1, 3) * 3 == 1"] },
    dataclasses: {
      dataclass: ["@dataclass(frozen=False, order=False)", "Generate __init__, __repr__ and __eq__ from annotated fields: a Java record/POJO. frozen=True makes it hashable; order=True adds <.", "", "@dataclass\nclass Order:\n    id: str\n    total: int = 0"],
      field: ["field(default=..., default_factory=...)", "Per-field options. Mutable defaults need a factory: field(default_factory=list).", "", "tags: list[str] = field(default_factory=list)"],
      asdict: ["asdict(obj)", "Dataclass → dict (recursively).", "dict", "asdict(order)"],
      replace: ["replace(obj, **changes)", "Copy with some fields changed.", "", "replace(p, x=0)"],
      astuple: ["astuple(obj)", "Dataclass → tuple.", "tuple", ""]
    },
    enum: {
      Enum: ["class Name(Enum)", "An enumeration. Members have .name and .value.", "", "class Status(Enum):\n    OPEN = 'open'"],
      IntEnum: ["class Name(IntEnum)", "An enum whose members are ints.", "", ""],
      auto: ["auto()", "Automatic member values.", "", "RED = auto()"]
    },
    typing: {
      Optional: ["Optional[X]", "X or None. From 3.10: X | None.", "", "def find(k) -> Optional[int]:"],
      Any: ["Any", "Any type.", "", ""], Iterable: ["Iterable[X]", "Anything you can loop over.", "", ""],
      Iterator: ["Iterator[X]", "An iterator, e.g. a generator's return type.", "", ""],
      Callable: ["Callable[[Args], Ret]", "A function type.", "", "key: Callable[[str], int]"],
      NamedTuple: ["class P(NamedTuple)", "Typed namedtuple.", "", ""], TypedDict: ["class D(TypedDict)", "A dict with typed keys.", "", ""],
      Protocol: ["class P(Protocol)", "Structural interface (duck typing with types).", "", ""]
    },
    pathlib: {
      Path: ["Path(*parts)", "A filesystem path: / joins, .read_text(), .glob(). Java's Path/Files in one.", "Path", "Path('data') / 'orders.csv'"],
      PurePosixPath: ["PurePosixPath(*parts)", "Path parsing without touching the filesystem.", "Path", ""]
    },
    os: {
      path: ["os.path", "Older path helpers: join, exists, basename, splitext.", "", "os.path.splitext(name)"],
      walk: ["walk(top)", "(dirpath, dirnames, filenames) for every directory.", "iterator", "for root, dirs, files in os.walk(top):"],
      listdir: ["listdir(path='.')", "Names in a directory.", "list[str]", ""],
      makedirs: ["makedirs(path, exist_ok=False)", "Create directories.", "None", ""],
      remove: ["remove(path)", "Delete a file.", "None", ""],
      environ: ["os.environ", "Environment variables as a dict.", "dict", "os.environ.get('API_KEY')"],
      getcwd: ["getcwd()", "Current directory.", "str", ""]
    },
    sys: {
      maxsize: ["sys.maxsize", "Largest list index; ints themselves have no limit.", "int", ""],
      setrecursionlimit: ["setrecursionlimit(n)", "Allow deeper recursion (default ~1000).", "None", "sys.setrecursionlimit(10**6)"],
      stdin: ["sys.stdin", "Standard input as a file: for line in sys.stdin, or sys.stdin.read().", "file", "data = sys.stdin.read().split()"],
      argv: ["sys.argv", "Command-line arguments.", "list[str]", ""]
    },
    copy: {
      copy: ["copy(x)", "Shallow copy.", "", ""],
      deepcopy: ["deepcopy(x)", "Copy nested structures all the way down.", "", "grid2 = deepcopy(grid)"]
    },
    contextlib: {
      contextmanager: ["@contextmanager", "Write a with-block helper as a generator: setup, yield, teardown.", "", "@contextmanager\ndef timer(): ..."],
      suppress: ["suppress(*exceptions)", "A with-block that ignores the listed exceptions.", "", "with suppress(KeyError): del d[k]"]
    },
    hashlib: {
      sha256: ["sha256(data=b'')", "SHA-256; .hexdigest() for text.", "", "hashlib.sha256(b).hexdigest()"],
      md5: ["md5(data=b'')", "MD5 (fine for dedup, not security).", "", ""]
    },
    uuid: { uuid4: ["uuid4()", "A random UUID.", "", "str(uuid.uuid4())"] },
    textwrap: {
      dedent: ["dedent(text)", "Remove common leading indentation.", "str", ""],
      wrap: ["wrap(text, width=70)", "Wrap into a list of lines.", "list[str]", ""]
    },
    abc: {
      ABC: ["class Base(ABC)", "Abstract base class (Java's abstract class).", "", ""],
      abstractmethod: ["@abstractmethod", "Subclasses must implement this method.", "", ""]
    },
    "concurrent.futures": {
      ThreadPoolExecutor: ["ThreadPoolExecutor(max_workers=None)", "A thread pool, Java's ExecutorService. pool.map(fn, items) keeps order.", "", "with ThreadPoolExecutor(8) as pool:\n    results = list(pool.map(fetch, urls))"],
      as_completed: ["as_completed(futures)", "Futures in the order they finish.", "iterator", ""]
    },
    unittest: { TestCase: ["class T(TestCase)", "A test class: self.assertEqual(...).", "", ""] },
    requests: {
      get: ["get(url, params=None, headers=None, timeout=None)", "HTTP GET. params builds the query string. Always pass a timeout.", "Response", "resp = requests.get(url, params={'page': 2}, timeout=5)"],
      post: ["post(url, json=None, data=None, headers=None, timeout=None)", "HTTP POST; json= sends a JSON body.", "Response", "requests.post(url, json=payload, timeout=5)"],
      put: ["put(url, json=None, ...)", "HTTP PUT.", "Response", ""],
      delete: ["delete(url, ...)", "HTTP DELETE.", "Response", ""],
      Session: ["Session()", "Reuse connections and default headers across requests.", "", "s = requests.Session()"],
      HTTPError: ["HTTPError", "Raised by raise_for_status().", "", ""],
      RequestException: ["RequestException", "Base class of every requests error (timeouts, connection errors...).", "", ""]
    }
  };

  var builtins = {
    len: ["len(x)", "Number of items. O(1) for every built-in container.", "int", "len(nums)"],
    range: ["range(stop) / range(start, stop, step=1)", "Integers from start up to stop (excluded). Lazy: no list is built.", "range", "for i in range(len(xs) - 1, -1, -1):"],
    enumerate: ["enumerate(iterable, start=0)", "(index, item) pairs: the Pythonic indexed loop.", "iterator", "for i, x in enumerate(xs):"],
    zip: ["zip(*iterables, strict=False)", "Tuples taking one item from each, stopping at the shortest. strict=True raises on unequal lengths.", "iterator", "for name, score in zip(names, scores):"],
    sorted: ["sorted(iterable, *, key=None, reverse=False)", "New sorted list; stable, O(n log n). key= replaces a Comparator; sort descending by a number with key=lambda x: -x.n.", "list", "sorted(people, key=lambda p: (-p.score, p.name))"],
    reversed: ["reversed(seq)", "Reverse iterator (no copy). xs[::-1] makes a reversed copy.", "iterator", "for x in reversed(xs):"],
    sum: ["sum(iterable, start=0)", "Total of numbers.", "", "sum(x * x for x in xs)"],
    min: ["min(iterable, *, key=None, default=...) / min(a, b, ...)", "Smallest item. ValueError on empty input unless default= is given.", "", "min(points, key=lambda p: p.dist, default=None)"],
    max: ["max(iterable, *, key=None, default=...) / max(a, b, ...)", "Largest item; first one wins ties. ValueError on empty input unless default=.", "", "max(counts, key=counts.get)"],
    abs: ["abs(x)", "Absolute value.", "", ""],
    any: ["any(iterable)", "True if any item is truthy; stops early.", "bool", "any(x < 0 for x in xs)"],
    all: ["all(iterable)", "True if every item is truthy (True for empty); stops early.", "bool", "all(c.isdigit() for c in s)"],
    map: ["map(func, iterable, ...)", "Apply func to each item, lazily. A comprehension is often clearer.", "iterator", "nums = list(map(int, line.split()))"],
    filter: ["filter(func, iterable)", "Items where func is truthy, lazily.", "iterator", "list(filter(None, parts))  # drop empties"],
    list: ["list(iterable=())", "A new list. list('abc') → ['a', 'b', 'c'].", "list", "chars = list(s)"],
    dict: ["dict(mapping_or_pairs=(), **kwargs)", "A new dict. dict(zip(keys, values)) pairs two lists up.", "dict", "dict(zip(names, ages))"],
    set: ["set(iterable=())", "A new set. {} is an empty dict, so use set() for an empty set.", "set", "seen = set()"],
    frozenset: ["frozenset(iterable=())", "Immutable, hashable set: can be a dict key.", "set", ""],
    tuple: ["tuple(iterable=())", "Immutable sequence; hashable if its items are: good dict keys.", "tuple", "key = tuple(sorted(word))"],
    str: ["str(x)", "Text form of x. Strings are immutable.", "str", "str(42)"],
    int: ["int(x, base=10)", "Parse or truncate to an int. int('ff', 16) → 255. Unlimited size.", "int", "int(token)"],
    float: ["float(x)", "Floating point. float('inf') is infinity.", "float", "float('inf')"],
    bool: ["bool(x)", "Truthiness: 0, '', [], {}, None are False.", "bool", ""],
    print: ["print(*values, sep=' ', end='\\n')", "Write to standard output.", "None", "print(a, b, sep=', ')"],
    isinstance: ["isinstance(obj, type_or_tuple)", "Type check, like instanceof.", "bool", "isinstance(x, (int, float))"],
    type: ["type(obj)", "The object's class.", "", ""],
    divmod: ["divmod(a, b)", "(a // b, a % b) in one go. Floors toward minus infinity.", "tuple", "mins, secs = divmod(total, 60)"],
    round: ["round(x, ndigits=None)", "Round half to even (banker's): round(2.5) == 2. Use Decimal for money rounding.", "", "round(x, 2)"],
    ord: ["ord(ch)", "Character → code point. ord('a') == 97.", "int", "ord(c) - ord('a')"],
    chr: ["chr(i)", "Code point → character.", "str", "chr(ord('a') + i)"],
    hash: ["hash(obj)", "Hash value (hashable objects only).", "int", ""],
    id: ["id(obj)", "Identity (like == vs equals: compare identity with 'is').", "int", ""],
    iter: ["iter(iterable)", "Get an iterator.", "iterator", "it = iter(xs)"],
    next: ["next(iterator, default)", "Next item; StopIteration at the end unless default is given.", "", "first = next((x for x in xs if x > 0), None)"],
    open: ["open(path, mode='r', encoding=None)", "Open a file; use it in a with-block so it closes. Modes: r, w, a, rb.", "file", "with open(path) as f:"],
    input: ["input(prompt='')", "Read one line from standard input, without the newline.", "str", "n = int(input())"],
    repr: ["repr(obj)", "Debug text: strings get quotes.", "str", ""],
    hex: ["hex(i)", "'0xff'.", "str", ""], bin: ["bin(i)", "'0b101'.", "str", "bin(n).count('1')"],
    pow: ["pow(base, exp, mod=None)", "Power; with mod it's fast modular exponentiation.", "int", "pow(2, 10, 1_000_000_007)"],
    getattr: ["getattr(obj, name, default)", "Attribute by name.", "", ""], setattr: ["setattr(obj, name, value)", "Set an attribute by name.", "None", ""],
    hasattr: ["hasattr(obj, name)", "Has this attribute?", "bool", ""], vars: ["vars(obj)", "The object's attributes as a dict.", "dict", ""],
    super: ["super()", "The parent class: super().__init__(...).", "", "super().__init__(name)"],
    object: ["object", "Base class of everything.", "", ""],
    property: ["@property", "A method read like an attribute (a getter).", "", "@property\ndef total(self): ..."],
    staticmethod: ["@staticmethod", "A method without self.", "", ""], classmethod: ["@classmethod", "A method that gets the class (cls): alternate constructors.", "", "@classmethod\ndef from_row(cls, row): ..."],
    callable: ["callable(obj)", "Can it be called?", "bool", ""], slice: ["slice(start, stop, step)", "A slice object.", "", ""],
    bytes: ["bytes(...)", "Immutable bytes.", "bytes", ""], bytearray: ["bytearray(...)", "Mutable bytes.", "", ""],
    ListNode: ["ListNode(val=0, next=None)", "LeetCode's linked-list node, predefined on linked-list problems.", "ListNode", "dummy = ListNode(0, head)"],
    TreeNode: ["TreeNode(val=0, left=None, right=None)", "LeetCode's binary-tree node, predefined on tree problems.", "TreeNode", ""],
    build_list: ["build_list(values, pos=-1)", "Custom tests: [1, 2, 3] → a linked list (pos ≥ 0 makes the tail loop back to that node).", "ListNode", "to_list(reverse_list(build_list([1, 2, 3])))"],
    to_list: ["to_list(head)", "Custom tests: a linked list → a Python list.", "list", ""],
    build_tree: ["build_tree(level_order)", "Custom tests: [3, 9, 20, None, None, 15, 7] → a tree (None marks a gap).", "TreeNode", "build_tree([2, 1, 3])"],
    to_tree: ["to_tree(root)", "Custom tests: a tree → its level-order list.", "list", ""],
    find_node: ["find_node(root, val)", "Custom tests: the node holding val in a tree built with build_tree.", "TreeNode", ""],
    ValueError: ["ValueError", "Right type, wrong value: int('abc').", "", "raise ValueError(f'bad amount: {x}')"],
    KeyError: ["KeyError", "Missing dict key.", "", ""], IndexError: ["IndexError", "Index out of range.", "", ""],
    TypeError: ["TypeError", "Wrong type for the operation.", "", ""], RuntimeError: ["RuntimeError", "Generic runtime error.", "", ""],
    Exception: ["Exception", "Base class for your own errors: class InsufficientFunds(Exception): pass", "", ""],
    StopIteration: ["StopIteration", "An iterator is exhausted.", "", ""], NotImplementedError: ["NotImplementedError", "Placeholder in a base class method.", "", ""],
    ZeroDivisionError: ["ZeroDivisionError", "Division by zero.", "", ""], AssertionError: ["AssertionError", "A failed assert.", "", ""]
  };

  return { types: types, modules: modules, builtins: builtins };
})();
