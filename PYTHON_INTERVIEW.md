<!-- stage: py-discuss -->
Questions interviewers ask when the conversation moves past the algorithm: Bloomberg's guide
says its coding round covers concurrency, OOP, memory management, error handling and your
language; backend loops (Stripe included) add APIs, databases, testing and Git. Each answer
is what you'd **say**, in about 30–60 seconds, with the Java contrast where it helps.

**How to use it:** read the question, answer out loud, then click to compare. Every Python
example on this page runs as part of the app's test suite, so the outputs shown are real
(CPython 3.13).

## Python fundamentals

<details class="qa" markdown="1">
<summary markdown="span">What happens when you write `a = b` in Python? Is Python pass-by-value or pass-by-reference?</summary>

Neither, in Java terms exactly: **names are bound to objects**. `a = b` makes `a` point at the
same object as `b`; nothing is copied. Calling a function binds the parameter name to the
caller's object ("pass by object reference", or "call by sharing"). So a function can
**mutate** a list it receives, but **rebinding** the parameter doesn't affect the caller.

```python
>>> def mutate(xs):
...     xs.append(4)
>>> def rebind(xs):
...     xs = [0]
>>> nums = [1, 2, 3]
>>> mutate(nums); rebind(nums)
>>> nums
[1, 2, 3, 4]
```

That's the same as Java object references; the difference is that in Python *everything*
is an object, ints included, and there are no primitives.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Mutable vs immutable: which built-in types are which, and why does it matter?</summary>

**Immutable:** `int`, `float`, `bool`, `str`, `bytes`, `tuple`, `frozenset`, `None`.
**Mutable:** `list`, `dict`, `set`, `bytearray`, and most user-defined objects.

It matters for three things:

- **Hashing:** only hashable (in practice, immutable) values can be dict keys or set
  members. A tuple is hashable only if everything inside it is.
- **Aliasing:** two names bound to one mutable object see each other's changes.
- **"Modifying" an immutable value creates a new object:** `s += "x"` builds a new string,
  which is why building a string in a loop is O(n²) in the worst case and `"".join(parts)`
  is the idiom.
</details>

<details class="qa" markdown="1">
<summary markdown="span">`is` vs `==`?</summary>

`==` compares **values** (calls `__eq__`); `is` compares **identity** (same object, like
Java's `==` on references). Use `is` only for singletons: `x is None`, `x is True` in rare
cases, sentinel objects.

```python
>>> a = [1, 2]; b = [1, 2]
>>> a == b, a is b
(True, False)
```

Small ints (-5 to 256) and some strings are cached by CPython, so `is` can *appear* to work on
them: that's an implementation detail, never something to rely on.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Explain the mutable default argument bug.</summary>

Default values are evaluated **once**, when the `def` runs, not on every call. A mutable
default is shared across calls:

```python
>>> def add(item, bucket=[]):
...     bucket.append(item)
...     return bucket
>>> add(1), add(2)
([1, 2], [1, 2])
>>> def add(item, bucket=None):
...     if bucket is None:
...         bucket = []
...     bucket.append(item)
...     return bucket
>>> add(1), add(2)
([1], [2])
```

The `None` sentinel is the fix. Linters (ruff's B006) flag the first version.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Shallow vs deep copy?</summary>

A **shallow** copy (`list(x)`, `x[:]`, `x.copy()`, `copy.copy(x)`) makes a new outer container
holding the **same** inner objects. A **deep** copy (`copy.deepcopy`) recursively copies the
inner objects too (and handles cycles).

```python
>>> import copy
>>> grid = [[0, 0], [0, 0]]
>>> shallow, deep = grid.copy(), copy.deepcopy(grid)
>>> grid[0][0] = 9
>>> shallow[0][0], deep[0][0]
(9, 0)
```

The classic trap is `[[0] * n] * m`: m references to **one** row. Use
`[[0] * n for _ in range(m)]`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do integers, division and floats behave compared with Java?</summary>

- **Ints never overflow:** they're arbitrary precision. `2 ** 100` is exact.
- `/` always returns a float; `//` is **floor** division, and `%` takes the sign of the
  divisor, so with negatives they differ from Java (which truncates toward zero):

```python
>>> 7 // 2, -7 // 2, -7 % 2
(3, -4, 1)
>>> int(-7 / 2)
-3
```

- Floats are IEEE 754 doubles, like Java's `double`: `0.1 + 0.2 != 0.3`. For money use
  `decimal.Decimal` built from **strings** (`Decimal("0.10")`), or integer cents.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is truthiness?</summary>

Any object can be tested in `if`. **Falsy:** `None`, `False`, `0`, `0.0`, empty `""`, `[]`,
`{}`, `set()`, `()`, `range(0)`, and objects whose `__bool__` returns False or `__len__`
returns 0. Everything else is truthy.

Idiom: `if not items:` for "empty". The trap: `if x:` when `0` or `""` is a valid value; write
`if x is not None:` then.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How does Python run your code? Is it compiled or interpreted?</summary>

CPython **compiles** source to **bytecode** (cached as `.pyc` in `__pycache__`), then a
**virtual machine** interprets the bytecode. There's no JIT in the default build to speak of
for interview purposes (3.13 added an experimental, off-by-default JIT); PyPy is the
alternative implementation with a mature JIT. Typing is **dynamic** (types belong to objects,
not names) and **strong** (`"1" + 1` raises `TypeError`, no implicit coercion).
</details>

<details class="qa" markdown="1">
<summary markdown="span">What does `if __name__ == "__main__":` do?</summary>

Every module has `__name__`; it's `"__main__"` only for the file Python was started with.
The guard lets a file be both a **script** and an importable **module**: the block runs on
`python file.py` but not on `import file`. It's also required for `multiprocessing` with the
spawn and forkserver start methods, which import the main module in each child: the default
on Windows and macOS, and on Linux from Python 3.14.
</details>

## Collections

<details class="qa" markdown="1">
<summary markdown="span">How is a `list` implemented, and what do its operations cost?</summary>

A **dynamic array** of pointers (like `ArrayList<Object>`). Index and `len` are O(1);
`append` and `pop()` from the end are amortised O(1) (it over-allocates when it grows);
`insert(0, x)`, `pop(0)`, `remove(x)` and `x in list` are O(n). Slicing copies: `xs[a:b]` is
O(b - a). Need fast pops at both ends: `collections.deque`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How does a `dict` work? Is it ordered?</summary>

A **hash table**: the key's `__hash__` picks a slot, `__eq__` resolves collisions (CPython uses
open addressing). Get, set, delete and `in` are O(1) on average, O(n) worst case. Since
**Python 3.7 the language guarantees insertion order** (it was a CPython 3.6 implementation
detail first), so a dict behaves like Java's `LinkedHashMap`, not `HashMap`.

Keys must be hashable, and **objects that compare equal must have equal hashes**. If you
define `__eq__` on a class, Python sets `__hash__` to `None` unless you define it too.
</details>

<details class="qa" markdown="1">
<summary markdown="span">List vs tuple: when do you use each?</summary>

A **list** is a mutable, homogeneous sequence ("the orders"); a **tuple** is an immutable
record, often heterogeneous ("(price, timestamp)"). Tuples are hashable (if their items are), so
they work as dict keys and set members: `seen.add((row, col))`. They're slightly smaller and
faster to create. For readable records: `typing.NamedTuple` or a `@dataclass`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Which `collections` types do you use, and for what?</summary>

- `Counter`: counting, `most_common(k)`, multiset arithmetic.
- `defaultdict(list)`: grouping without `if key not in d`.
- `deque`: O(1) append/pop at **both** ends; BFS queues; `deque(maxlen=n)` for a sliding
  buffer. Indexing the middle is O(n).
- `OrderedDict`: dicts are ordered now, but it still has `move_to_end` and
  `popitem(last=False)`, which make an LRU cache a few lines.
- `namedtuple`: lightweight immutable records (prefer `typing.NamedTuple` for type hints).
- `ChainMap`: layered lookups (config overrides).
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you get a max-heap in Python?</summary>

`heapq` is a **min-heap** of functions over a plain list (`heappush`, `heappop`,
`heapify` in O(n)). For a max-heap push negated keys: `heappush(h, (-count, word))`. Tuples
compare element by element, which gives tie-breaking for free; when the payload isn't
comparable, add a counter as a tie-breaker: `(priority, next(counter), item)`.
`heapq.nlargest(k, xs)` is O(n log k).
</details>

<details class="qa" markdown="1">
<summary markdown="span">Comprehensions vs `map`/`filter` vs loops?</summary>

Comprehensions (`[f(x) for x in xs if p(x)]`, and the dict and set forms) are the idiomatic
default: readable and a bit faster than an equivalent loop with `append`. `map`/`filter`
return lazy iterators; fine with an existing function (`map(int, line.split())`), clumsier with a
lambda. A **generator expression** `(f(x) for x in xs)` is lazy: use it when you only iterate
once, e.g. `sum(x * x for x in xs)`. Write a loop when there are side effects or the logic
needs more than one `if`.
</details>

## Functions

<details class="qa" markdown="1">
<summary markdown="span">Explain `*args`, `**kwargs`, keyword-only and positional-only parameters.</summary>

```python
>>> def f(a, b=2, /, c=3, *args, d, e=5, **kwargs):
...     return a, b, c, args, d, e, kwargs
>>> f(1, 9, 8, 7, 6, d=4, x=0)
(1, 9, 8, (7, 6), 4, 5, {'x': 0})
```

- Before `/`: **positional-only** (3.8+), callers can't pass them by name.
- `*args` collects extra positionals into a tuple; anything after it (or after a bare `*`) is
  **keyword-only**.
- `**kwargs` collects extra keywords into a dict.

At a call site, `*` and `**` **unpack**: `f(*pair, **options)`. Keyword-only parameters are
good API design for flags: `sort(items, reverse=True)` can't be called as `sort(items, True)`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What does "functions are first-class" mean, and what are lambdas good for?</summary>

Functions are objects: you can pass them, return them, store them in dicts (a dispatch table
instead of a `switch`), and attach attributes. A `lambda` is an anonymous **single
expression**: good for short keys and callbacks (`sorted(rows, key=lambda r: (-r.score,
r.name))`), bad for anything with statements. `operator.itemgetter` / `attrgetter` and
`functools.partial` cover many lambda uses more clearly.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you memoise a function?</summary>

`@functools.cache` (3.9+, unbounded) or `@functools.lru_cache(maxsize=N)`. Arguments must be
hashable; the cache lives as long as the function, so on a method it also keeps `self`
alive. Deep recursion still hits the recursion limit (1000 by default), so for large inputs
convert to bottom-up DP.

```python
>>> from functools import cache
>>> @cache
... def fib(n):
...     return n if n < 2 else fib(n - 1) + fib(n - 2)
>>> fib(90)
2880067194370816120
>>> fib.cache_info().hits
88
```
</details>

<details class="qa" markdown="1">
<summary markdown="span">Are type hints enforced?</summary>

No. Annotations are stored (`f.__annotations__`) but the interpreter ignores them at run
time. **Static checkers** (mypy, pyright) use them, and some libraries read them on purpose:
dataclasses, Pydantic and FastAPI validate or build behaviour from them. Say you use them
for documentation and tooling, and run a checker in CI.
</details>

## Scope and closures

<details class="qa" markdown="1">
<summary markdown="span">What is LEGB?</summary>

Name lookup order: **L**ocal, **E**nclosing function scopes, **G**lobal (module),
**B**uilt-ins. Blocks (`if`, `for`, `with`) don't create a scope, so a loop variable survives
the loop. Assignment anywhere in a function makes the name **local for the whole function**,
which causes `UnboundLocalError`:

```python
>>> count = 0
>>> def bump():
...     count += 1
>>> bump()
Traceback (most recent call last):
    ...
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

`global count` (module level) or `nonlocal count` (enclosing function) declares the intent.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is a closure? What's the late-binding trap?</summary>

A closure is an inner function that keeps access to variables of the function it was defined
in, even after that function returns: those variables live in **cells**.

```python
>>> def counter():
...     n = 0
...     def inc():
...         nonlocal n
...         n += 1
...         return n
...     return inc
>>> c = counter()
>>> c(), c()
(1, 2)
```

The trap: closures capture **variables, not values**, so they read the value at call time.

```python
>>> funcs = [lambda: i for i in range(3)]
>>> [f() for f in funcs]
[2, 2, 2]
>>> funcs = [lambda i=i: i for i in range(3)]
>>> [f() for f in funcs]
[0, 1, 2]
```

The default-argument trick (or `functools.partial`) binds the value at definition time.
</details>

## Decorators

<details class="qa" markdown="1">
<summary markdown="span">What is a decorator? Write one.</summary>

A callable that takes a function and returns a replacement; `@deco` above `def f` means
`f = deco(f)`. Use `functools.wraps` so the wrapper keeps the original's name, docstring and
signature metadata.

```python
>>> import functools, time
>>> def timed(func):
...     @functools.wraps(func)
...     def wrapper(*args, **kwargs):
...         start = time.perf_counter()
...         try:
...             return func(*args, **kwargs)
...         finally:
...             wrapper.last_seconds = time.perf_counter() - start
...     return wrapper
>>> @timed
... def slow_add(a, b):
...     "Add two numbers."
...     return a + b
>>> slow_add(2, 3), slow_add.__name__, slow_add.__doc__
(5, 'slow_add', 'Add two numbers.')
```

Typical uses: timing, logging, retries, caching, access checks, registering handlers (Flask's
`@app.get`).
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you write a decorator that takes arguments?</summary>

One more level: a function that takes the arguments and **returns the decorator**.

```python
>>> import functools
>>> def retry(times):
...     def decorator(func):
...         @functools.wraps(func)
...         def wrapper(*args, **kwargs):
...             for attempt in range(1, times + 1):
...                 try:
...                     return func(*args, **kwargs)
...                 except ConnectionError:
...                     if attempt == times:
...                         raise
...         return wrapper
...     return decorator
>>> calls = []
>>> @retry(times=3)
... def flaky():
...     calls.append(1)
...     if len(calls) < 3:
...         raise ConnectionError("try again")
...     return "ok"
>>> flaky(), len(calls)
('ok', 3)
```

Stacked decorators apply **bottom-up**: `@a` over `@b` over `def f` is `f = a(b(f))`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">`@staticmethod` vs `@classmethod` vs `@property`?</summary>

- `@staticmethod`: a plain function namespaced in the class; no `self` or `cls`.
- `@classmethod`: receives the **class** (`cls`); the idiom for alternative constructors
  (`Money.from_string("1.50 USD")`) that also work for subclasses.
- `@property`: a method read like an attribute; add a `.setter` to validate writes. It lets
  you start with a public attribute and add logic later without changing callers, which is
  why Python doesn't need Java-style getters and setters.
</details>

## Iterators and generators

<details class="qa" markdown="1">
<summary markdown="span">Iterable vs iterator?</summary>

An **iterable** has `__iter__` returning an iterator (lists, dicts, files, ranges). An
**iterator** has `__next__`, which returns the next item or raises `StopIteration`, and its
`__iter__` returns itself. A `for` loop calls `iter()` once, then `next()` until
`StopIteration`. Iterators are **one-pass**:

```python
>>> it = iter([1, 2, 3])
>>> list(it), list(it)
([1, 2, 3], [])
```

That's the bug when a generator is passed to two functions: the second sees nothing.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is a generator and why use one?</summary>

A function with `yield`. Calling it returns a generator (an iterator) without running the
body; each `next()` runs to the next `yield` and **pauses**, keeping local state. Benefits:
**lazy** (constant memory for huge or infinite streams), and pipelines compose:

```python
>>> def read_lines(lines):
...     for line in lines:
...         yield line.strip()
>>> def errors(lines):
...     return (l for l in lines if l.startswith("ERROR"))
>>> log = ["INFO ok\n", "ERROR disk\n", "ERROR net\n"]
>>> list(errors(read_lines(log)))
['ERROR disk', 'ERROR net']
```

`yield from sub()` delegates to another generator. Generators also power
`@contextmanager` and, historically, coroutines (`send()`).
</details>

<details class="qa" markdown="1">
<summary markdown="span">List comprehension vs generator expression: memory?</summary>

`[x * x for x in range(n)]` builds all n results now (O(n) memory);
`(x * x for x in range(n))` produces them one at a time (O(1) memory) but can be consumed
only once and has no `len`. Use the generator when you feed a reducer (`sum`, `max`, `any`,
`"".join`) or stream a large file; use the list when you need it twice, need indexing, or need
its length.
</details>

## OOP

<details class="qa" markdown="1">
<summary markdown="span">How do encapsulation, inheritance and polymorphism work in Python?</summary>

- **Encapsulation by convention:** no `private`. `_name` means "internal, don't touch";
  `__name` triggers **name mangling** (`_Class__name`) to avoid clashes in subclasses, not
  for security. `@property` controls access when needed.
- **Inheritance:** `class Savings(Account)`, `super().__init__(...)`. Multiple inheritance is
  allowed and resolved by the **MRO** (C3 linearisation; see `Class.__mro__`).
- **Polymorphism by duck typing:** any object with the right methods works; no interface
  declaration needed. For explicit contracts use `abc.ABC` with `@abstractmethod` (can't
  instantiate until all are implemented) or `typing.Protocol` (structural typing, checked
  statically).
</details>

<details class="qa" markdown="1">
<summary markdown="span">`__init__` vs `__new__`?</summary>

`__new__` (a static method on the class) **creates** the instance; `__init__` **initialises**
it after creation and returns `None`. You almost never override `__new__`; legitimate uses are
subclassing immutable types (`int`, `str`, `tuple`, where `__init__` is too late), and
controlling instance creation (singletons, caching instances).
</details>

<details class="qa" markdown="1">
<summary markdown="span">Class attributes vs instance attributes: what's the trap?</summary>

A class attribute is shared by all instances; assigning through `self.x = ...` creates an
instance attribute that **shadows** it. The trap is a **mutable** class attribute mutated
through an instance:

```python
>>> class Cart:
...     items = []              # shared by every Cart
...     def add(self, item):
...         self.items.append(item)
>>> a, b = Cart(), Cart()
>>> a.add("book")
>>> b.items
['book']
```

Initialise per-instance state in `__init__` (or `field(default_factory=list)` in a dataclass).
</details>

<details class="qa" markdown="1">
<summary markdown="span">Which dunder methods do you implement most, and `__repr__` vs `__str__`?</summary>

- `__repr__`: unambiguous, for developers (ideally looks like the constructor call);
  `__str__`: readable, for users. `print` uses `__str__`, falling back to `__repr__`.
- `__eq__` and `__hash__` together (equal objects must hash equal).
- `__lt__` (plus `functools.total_ordering`) to make objects sortable and heap-friendly.
- `__len__`, `__getitem__`, `__iter__`, `__contains__` for container behaviour.
- `__enter__` / `__exit__` for context managers; `__call__` for callable objects.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What does `@dataclass` give you?</summary>

Generated `__init__`, `__repr__` and `__eq__` from annotated fields. Options: `frozen=True`
(immutable and hashable), `order=True` (comparisons field by field), `slots=True` (3.10+).
Mutable defaults need `field(default_factory=list)`; a plain `= []` is rejected with a
`ValueError`.

```python
>>> from dataclasses import dataclass, field
>>> @dataclass(frozen=True, order=True)
... class Trade:
...     price: int
...     symbol: str
...     tags: tuple = field(default=(), compare=False)
>>> sorted([Trade(101, "IBM"), Trade(99, "MSFT")])
[Trade(price=99, symbol='MSFT', tags=()), Trade(price=101, symbol='IBM', tags=())]
>>> len({Trade(1, "A"), Trade(1, "A")})
1
```
</details>

<details class="qa" markdown="1">
<summary markdown="span">What are `__slots__`?</summary>

Declaring `__slots__ = ("x", "y")` replaces the per-instance `__dict__` with fixed storage:
less memory per object (meaningful with millions of small objects) and slightly faster
attribute access, but you can't add attributes that aren't listed. `@dataclass(slots=True)`
does it for you.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Composition or inheritance?</summary>

Prefer **composition** ("has a") and small interfaces; use inheritance for genuine "is a"
relationships and to share a template method. Example from the app: the pluggable cache
(LRU/LFU) takes an `EvictionPolicy` object rather than subclassing the cache once per policy,
so new policies need no change to the cache. Mixins (small classes adding one behaviour
through multiple inheritance) are the Pythonic middle ground.
</details>

## Advanced Python

<details class="qa" markdown="1">
<summary markdown="span">How does Python manage memory?</summary>

CPython uses **reference counting**: each object counts the references to it and is freed
**immediately** when the count hits zero (deterministic, unlike the JVM). Reference cycles
(a ↔ b) never reach zero, so a **cycle-detecting garbage collector** (the `gc` module) runs
periodically to find unreachable groups. Small objects come from a dedicated allocator
(pymalloc).

Practical points: `del x` removes a **name**, not necessarily the object; `weakref` refers to
an object without keeping it alive (caches, observers); memory leaks in Python are usually
something still referencing the data (a global cache, a growing list, an `lru_cache` on a
method).
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is a context manager? Write one two ways.</summary>

An object used with `with`: `__enter__` runs on entry, `__exit__` **always** runs on exit,
even on an exception (it receives the exception and can suppress it by returning True). It
replaces Java's try-with-resources and `finally` for files, locks, transactions and timers.

```python
>>> from contextlib import contextmanager
>>> class Opened:
...     def __init__(self, log):
...         self.log = log
...     def __enter__(self):
...         self.log.append("open")
...         return self
...     def __exit__(self, exc_type, exc, tb):
...         self.log.append("close")
...         return False          # don't swallow exceptions
>>> @contextmanager
... def opened(log):
...     log.append("open")
...     try:
...         yield
...     finally:
...         log.append("close")
>>> log = []
>>> try:
...     with opened(log):
...         raise ValueError("boom")
... except ValueError:
...     log.append("handled")
>>> log
['open', 'close', 'handled']
```
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you handle errors well in Python?</summary>

- **EAFP** ("easier to ask forgiveness than permission"): `try: value = d[key]` /
  `except KeyError:` is idiomatic, versus LBYL checks first, which can race.
- Catch the **narrowest** exception you can handle; never a bare `except:` (it catches
  `KeyboardInterrupt` and `SystemExit`).
- `try / except / else / finally`: `else` runs only if nothing was raised; `finally` always.
- Define a small hierarchy for your domain (`class PaymentError(Exception)`, subclasses
  below it).
- Re-raise with context: `raise PaymentError("charge failed") from exc` keeps the original
  traceback attached.
- Python has no checked exceptions: document what you raise.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What are descriptors and metaclasses? When would you use them?</summary>

A **descriptor** is an object with `__get__` / `__set__` that lives on a class and controls
attribute access for its instances: `property`, `staticmethod`, `classmethod` and methods
themselves are descriptors, and ORMs use them for fields.

A **metaclass** is the class of a class (`type` by default): it controls class creation, used
by frameworks to register or validate classes (Django models historically). In application
code, `__init_subclass__` or a class decorator does the same job more simply. Good answer:
"I know what they are and when frameworks use them; I'd reach for simpler tools first."
</details>

<details class="qa" markdown="1">
<summary markdown="span">`__getattr__` vs `__getattribute__`?</summary>

`__getattribute__` runs on **every** attribute access; overriding it is rarely right and easy
to make recurse forever. `__getattr__` runs only when normal lookup **fails**: the hook for
proxies, lazy loading and delegation.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do imports work, and how do you fix a circular import?</summary>

`import x` finds the module on `sys.path`, executes it **once**, and caches it in
`sys.modules`; later imports reuse the cached module. A package is a directory (with
`__init__.py` for a regular package). A circular import fails when module A imports B at the
top while B needs a name from A that isn't defined yet. Fixes: move the shared code into a
third module, import inside the function that needs it, or import the module (`import a`)
rather than the name (`from a import thing`).
</details>

## Concurrency: GIL, threads, processes, asyncio

<details class="qa" markdown="1">
<summary markdown="span">What is the GIL and what does it mean for performance?</summary>

The **global interpreter lock** lets only one thread execute Python bytecode at a time in a
CPython process. It exists because reference counting and much of the C API aren't
thread-safe without it; one lock is simple and makes single-threaded code fast.

Consequences: threads give **no speed-up for CPU-bound Python code**, but the GIL is
**released while waiting on I/O** (sockets, files, `time.sleep`) and by many C extensions
(NumPy, hashlib on large inputs), so threads do help I/O-bound work. CPU-bound work uses
processes.

Current state: Python 3.13 added an optional **free-threaded** build without the GIL
(PEP 703); 3.14 made it officially supported, but the standard build you install still has
the GIL.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Threading vs multiprocessing vs asyncio: how do you choose?</summary>

| Work | Use | Why |
|---|---|---|
| CPU-bound (parsing, maths in Python) | `multiprocessing` / `ProcessPoolExecutor` | Separate interpreters, so separate GILs: real parallelism. Costs: process start-up, and arguments and results are **pickled** between processes. |
| I/O-bound, a moderate number of calls, blocking libraries (`requests`, DB drivers) | `threading` / `ThreadPoolExecutor` | The GIL is released during I/O; existing blocking code works unchanged. |
| I/O-bound, thousands of concurrent connections | `asyncio` | One thread, an event loop, coroutines that `await`; very cheap per task, but every library on the path must be async. |

`concurrent.futures` gives threads and processes the same API (`submit`, `map`,
`as_completed`), so switching between them is a one-word change.
</details>

<details class="qa" markdown="1">
<summary markdown="span">If the GIL exists, why do you still need locks?</summary>

The GIL makes **single bytecode operations** atomic, not your **compound** operations. A
thread can be switched out between any two bytecodes (every 5 ms by default, see
`sys.getswitchinterval()`), so `counter += 1` (read, add, store) or "check then insert" can
interleave and lose updates. Protect shared state with `threading.Lock` (`with lock:`), or
avoid sharing: pass work through a `queue.Queue` (thread-safe) or give each thread its own
results. Single calls like `list.append` or `dict[key] = value` are safe in CPython; don't
build designs on that detail.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How does asyncio work?</summary>

`async def` defines a **coroutine**; calling it returns a coroutine object that does nothing
until awaited. An **event loop** (`asyncio.run(main())`) runs one coroutine at a time on one
thread; at each `await` on I/O it switches to another ready task. That's **cooperative**
multitasking: a task that does CPU work or calls a blocking function (`time.sleep`,
`requests.get`) **blocks the whole loop**. Run several tasks with `asyncio.gather` or
`asyncio.TaskGroup` (3.11+); push blocking code to a thread with `asyncio.to_thread`; limit
concurrency with `asyncio.Semaphore`; time out with `asyncio.timeout` (3.11+).

Java analogy: closer to `CompletableFuture` chains or virtual threads than to platform threads.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is a race condition and a deadlock, and how do you avoid them?</summary>

A **race condition**: the result depends on thread timing, e.g. two threads doing
`balance -= amount` after both read the old balance. Fix: a lock around the
read-modify-write, or an atomic operation in the database (`UPDATE ... SET balance =
balance - %s WHERE balance >= %s`).

A **deadlock**: threads each hold a lock and wait for the other's. Avoid by always acquiring
locks in **one global order**, holding them briefly, using timeouts (`lock.acquire(timeout=...)`),
or designing with queues instead of shared state.
</details>

## Data structures and algorithms in Python

<details class="qa" markdown="1">
<summary markdown="span">What sorting algorithm does Python use?</summary>

**Timsort** (a merge/insertion hybrid), for `list.sort()` and `sorted()`: O(n log n) worst
case, O(n) on data that's already sorted or made of sorted runs, and **stable**, so sorting
by a secondary key and then a primary key works. Sort by several keys with a tuple:
`key=lambda t: (-t.amount, t.time)`. `list.sort()` sorts in place and returns `None`;
`sorted()` returns a new list.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Recursion in Python: what are the limits?</summary>

No tail-call optimisation, and the default recursion limit is **1000** frames
(`sys.getrecursionlimit()`); exceeding it raises `RecursionError`. Raising the limit with
`sys.setrecursionlimit` risks crashing the interpreter on a real C stack overflow. For
inputs that can be deep (linked lists, skewed trees, long DFS paths), write the iterative
version with an explicit stack or a `deque`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Which Python tools map to which DSA patterns?</summary>

| Pattern | Tool |
|---|---|
| Counting, frequency | `Counter`, `defaultdict(int)` |
| Grouping | `defaultdict(list)` |
| BFS queue, sliding window of indices | `deque` |
| Top-K, Dijkstra, merging sorted streams | `heapq` (with tuples) |
| Binary search on a sorted list | `bisect.bisect_left` / `bisect_right` |
| Memoised recursion | `functools.cache` |
| Combinations, permutations, products | `itertools` |
| Ordered map by key (Java's `TreeMap`) | not built in: sorted list + `bisect`, or a heap, or `sortedcontainers` if allowed |

The [Python Reference](/reference#26-interview-pattern-snippets) has the snippets.
</details>

## Practical Python

<details class="qa" markdown="1">
<summary markdown="span">How do you manage dependencies and environments?</summary>

One **virtual environment** per project (`python -m venv .venv`, then activate) so projects
don't share packages. Declare dependencies in `pyproject.toml` (the modern standard) or
`requirements.txt`; **pin** versions for applications (a lock file, `pip freeze`, or tools
like uv / Poetry), keep ranges for libraries. Never install into the system Python.
</details>

<details class="qa" markdown="1">
<summary markdown="span">`logging` vs `print`?</summary>

`logging` has **levels** (DEBUG, INFO, WARNING, ERROR, CRITICAL), per-module loggers
(`logger = logging.getLogger(__name__)`), configurable handlers and formats, and the output
can be routed or silenced without changing code. `logger.exception("...")` inside `except`
records the traceback. Pass values as arguments (`logger.info("paid %s", order_id)`) so
formatting is skipped when the level is off. `print` is for CLI output only.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you process a file too large for memory?</summary>

Stream it: iterate over the file object line by line (`for line in f:` reads lazily),
chain generators for parsing and filtering, and aggregate as you go (counts, running sums,
a heap for top-K). For CSV, `csv.reader` / `csv.DictReader` over the open file also
streams. For binary data, read fixed-size chunks (`f.read(1 << 20)`). If one pass isn't
enough, sort externally or split by key into partition files.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you find out why Python code is slow?</summary>

Measure before optimising: `timeit` for small snippets, `cProfile` (`python -m cProfile -s
cumulative app.py`) for where time goes, and a sampling profiler (py-spy) on a running
process. Then fix the algorithm first (a list membership test in a loop → a set), use
built-ins (implemented in C), avoid repeated work, and only then consider caching,
processes, or native code.
</details>

## APIs

<details class="qa" markdown="1">
<summary markdown="span">What makes an API RESTful? What are the methods and which are idempotent?</summary>

Resources identified by URLs (`/customers/42/charges`), manipulated with HTTP methods,
stateless requests (each carries its own auth and context), and standard status codes.

| Method | Use | Safe | Idempotent |
|---|---|---|---|
| GET | read | yes | yes |
| POST | create, or an action | no | **no** |
| PUT | replace the whole resource | no | yes |
| PATCH | partial update | no | not guaranteed |
| DELETE | delete | no | yes |

**Idempotent** means repeating the request has the same effect as sending it once, which is
what makes **retries** safe.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you make a POST (like a payment) safe to retry?</summary>

An **idempotency key**: the client generates a unique key per logical operation and sends it
in a header; the server stores the key with the result, and a repeat with the same key
returns the stored result instead of acting twice. Stripe's API works this way. Server side:
store the key in the same transaction as the effect (or under a unique constraint), and
decide what happens if the same key arrives with a different body (reject it).
</details>

<details class="qa" markdown="1">
<summary markdown="span">Which status codes should you know?</summary>

`200` OK, `201` Created, `204` No Content; `301`/`302` redirects, `304` Not Modified; `400`
Bad Request (invalid input), `401` Unauthorized (not authenticated), `403` Forbidden
(authenticated, not allowed), `404` Not Found, `409` Conflict, `422` Unprocessable (valid
syntax, failed validation), `429` Too Many Requests (with `Retry-After`); `500` server error,
`502` Bad Gateway, `503` Service Unavailable, `504` Gateway Timeout. Retry 429 and 5xx with
backoff; don't retry other 4xx.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Offset vs cursor pagination?</summary>

**Offset** (`?limit=50&offset=100`): simple and lets you jump to page N, but slow on deep
pages (the database still walks the skipped rows) and unstable when rows are inserted
meanwhile (items skipped or repeated). **Cursor** (`?limit=50&starting_after=ch_123`): the
server returns an opaque pointer to the last item and continues from it with an indexed
`WHERE id > ...`: fast and stable, but no random access. Public APIs that list large
collections (Stripe's included) use cursors.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you call an external API robustly from Python?</summary>

```py
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()                      # reuses connections
retry = Retry(total=3, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504],
              allowed_methods=["GET", "PUT", "DELETE"])   # never blindly retry POST
session.mount("https://", HTTPAdapter(max_retries=retry))

resp = session.get(url, params={"limit": 100}, timeout=(3, 10))   # always a timeout
resp.raise_for_status()
data = resp.json()
```

Points to say: a **timeout** on every call (requests has none by default), retries only for
idempotent requests or with an idempotency key, exponential backoff with jitter, honour
`Retry-After`, log the request id, and fail with a clear error.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you authenticate API clients? Sessions, API keys, OAuth, JWT?</summary>

- **API keys** for server-to-server: a secret sent in a header over HTTPS, stored hashed, scoped
  and revocable.
- **Session cookies** for browsers talking to your own site.
- **OAuth 2.0** when a user grants a third-party app limited access to their account (the app
  gets an access token, never the password).
- **JWT**: a signed, self-contained token (claims + expiry) the server can verify without a
  lookup; trade-off: hard to revoke before expiry, so keep them short-lived.

Always: HTTPS, least privilege, rotate secrets, and rate-limit per client.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you receive webhooks reliably?</summary>

Verify the **signature** (HMAC of the raw body with a shared secret, compared with
`hmac.compare_digest`, plus a timestamp check against replays); return `2xx` **fast** and do
the work asynchronously (a queue); be **idempotent**, because providers retry and may deliver
duplicates or out of order (dedupe by event id, check the object's current state).
</details>

## Databases

<details class="qa" markdown="1">
<summary markdown="span">SQL vs NoSQL: how do you choose?</summary>

**Relational** (Postgres, MySQL): structured data with relationships, joins, constraints and
**ACID transactions**: the default for money and orders. **NoSQL**: key-value (Redis:
caching, counters), document (MongoDB: flexible nested records), wide-column (Cassandra:
huge write volume, queries known in advance), search (Elasticsearch). Choose from the access
patterns and consistency needs, not fashion; many systems use a relational store plus a cache.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is an index and what does it cost?</summary>

A separate structure (usually a **B-tree**) that finds rows by a column's value in O(log n)
instead of scanning the table. Costs: extra storage and **slower writes** (every insert and
update maintains it). A composite index `(customer_id, created_at)` serves queries filtering
on `customer_id` alone or on both, but not on `created_at` alone (the **leftmost prefix**
rule). Check with `EXPLAIN`.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Explain ACID and transaction isolation levels.</summary>

**Atomicity** (all or nothing), **Consistency** (constraints hold), **Isolation** (concurrent
transactions don't see each other's partial work), **Durability** (committed data survives a
crash).

Isolation levels, weakest to strongest, and what each still allows:

| Level | Dirty read | Non-repeatable read | Phantom |
|---|---|---|---|
| Read uncommitted | possible | possible | possible |
| Read committed (Postgres default) | no | possible | possible |
| Repeatable read (MySQL InnoDB default) | no | no | possible in the standard* |
| Serializable | no | no | no |

\*The SQL standard allows phantoms at repeatable read; Postgres's implementation prevents
them. For a balance update, use an atomic `UPDATE` or `SELECT ... FOR UPDATE` row lock
rather than read-then-write.
</details>

<details class="qa" markdown="1">
<summary markdown="span">What is the N+1 query problem?</summary>

Loading a list with one query, then running **one more query per row** to load a relation
(1 + N round trips), usually hidden by an ORM's lazy loading in a loop. Fix by loading the
relation up front: a join, or Django's `select_related` (joins, for foreign keys) and
`prefetch_related` (a second query, for many-to-many and reverse relations), or
SQLAlchemy's `joinedload` / `selectinload`. Spot it by logging queries per request.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you prevent SQL injection in Python?</summary>

**Parameterised queries**: pass values separately and let the driver escape them. Never build
SQL with f-strings or `%` formatting on user input.

```python
>>> import sqlite3
>>> db = sqlite3.connect(":memory:")
>>> _ = db.execute("CREATE TABLE users (name TEXT)")
>>> _ = db.execute("INSERT INTO users VALUES (?)", ("alice",))
>>> evil = "x' OR '1'='1"
>>> db.execute("SELECT count(*) FROM users WHERE name = ?", (evil,)).fetchone()
(0,)
>>> db.execute(f"SELECT count(*) FROM users WHERE name = '{evil}'").fetchone()
(1,)
```

The placeholder differs by driver (`?` in sqlite3, `%s` in psycopg); ORMs parameterise for you.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Why use a connection pool and migrations?</summary>

Opening a database connection is expensive (network, TLS, authentication), so a **pool**
keeps a few open and lends them to requests; size it below the database's connection limit
across **all** app processes. **Migrations** (Alembic, Django migrations) version the schema in
code, applied in order in every environment; make them backward compatible so old and new
app versions can run during a deploy (add a column, backfill, then switch reads, then drop).
</details>

## Testing

<details class="qa" markdown="1">
<summary markdown="span">How do you structure tests with pytest?</summary>

Plain functions named `test_*` with bare `assert` (pytest shows both sides on failure).
**Fixtures** provide setup and are injected by parameter name; `yield` in a fixture gives
teardown; scope (`function`, `class`, `module`, `package`, `session`) controls reuse.
`@pytest.mark.parametrize` runs one test over many inputs; `pytest.raises` checks exceptions.

```py
import pytest

@pytest.fixture
def ledger():
    ledger = Ledger()
    yield ledger
    ledger.close()

@pytest.mark.parametrize("amount, ok", [(100, True), (0, False), (-5, False)])
def test_deposit(ledger, amount, ok):
    if ok:
        ledger.deposit(amount)
        assert ledger.balance == amount
    else:
        with pytest.raises(ValueError):
            ledger.deposit(amount)
```
</details>

<details class="qa" markdown="1">
<summary markdown="span">How does mocking work, and what's the common mistake?</summary>

`unittest.mock` replaces a dependency with a `Mock` that records calls and returns what you
configure. `patch` replaces a name **where it is looked up**, not where it's defined: if
`billing.py` does `from payments import charge`, patch `billing.charge`, not
`payments.charge`.

```python
>>> from unittest.mock import Mock
>>> gateway = Mock()
>>> gateway.charge.return_value = {"status": "ok"}
>>> gateway.charge(500, currency="usd")["status"]
'ok'
>>> gateway.charge.assert_called_once_with(500, currency="usd")
```

Mock at **boundaries** (network, clock, randomness), not your own logic; too many mocks test
the implementation instead of the behaviour.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Unit vs integration vs end-to-end tests?</summary>

**Unit:** one function or class, fast, no I/O; most of your tests. **Integration:** several
parts together with real infrastructure (a test database in a container, a local HTTP
server). **End-to-end:** the whole system through its public interface; few, slow, most
realistic. That's the testing pyramid. Also worth naming: regression tests for every bug
fixed, and property-based tests (Hypothesis) that generate inputs to break invariants.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you deal with a flaky test?</summary>

Treat it as a bug, not noise. Usual causes: dependence on time (freeze or inject the clock),
ordering (sets, dict order of other runs, test order: run with random ordering), shared state
between tests, real network calls, and races in async or threaded code (wait for a condition,
never `sleep` a fixed time). Reproduce by running it in a loop, fix the root cause; quarantine
only temporarily, with a ticket.
</details>

## Git

<details class="qa" markdown="1">
<summary markdown="span">Merge vs rebase?</summary>

**Merge** joins two histories with a merge commit; history is true but can be noisy.
**Rebase** replays your commits on top of the target, giving a linear history; it rewrites
your commits (new hashes). Rule: rebase **your own unpublished** branch freely (e.g.
`git pull --rebase` to update it); never rebase commits others have based work on. Teams
often squash-merge PRs for a clean main.
</details>

<details class="qa" markdown="1">
<summary markdown="span">`git reset` vs `git revert`? How do you recover lost work?</summary>

`reset` moves the branch pointer back: `--soft` keeps the changes staged, `--mixed` (the
default) keeps them unstaged, `--hard` discards them. It rewrites history, so use it on local
work only. `revert` creates a **new commit** undoing an old one: the safe way to undo
something already pushed.

Recovery: `git reflog` lists every position HEAD has had, so a "lost" commit after a bad
reset or rebase can be restored with `git reset --hard <hash>` or a new branch at it.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How would you find the commit that introduced a bug?</summary>

`git bisect`: mark a known bad and a known good commit, and git checks out the midpoint for
you to test, halving the range each time (about log₂ N steps). `git bisect run ./test.sh`
automates it with a script that exits non-zero on the bug. Also useful: `git log -S "text"`
to find when a string appeared, and `git blame` for who last changed a line and why.
</details>

<details class="qa" markdown="1">
<summary markdown="span">`fetch` vs `pull`, `stash`, `cherry-pick`?</summary>

`fetch` downloads remote commits without touching your branch; `pull` is `fetch` plus a merge
(or a rebase with `--rebase`). `stash` shelves uncommitted changes (`git stash pop` brings them
back). `cherry-pick <hash>` copies one commit onto the current branch, e.g. a hotfix to a
release branch.
</details>

## Backend development

<details class="qa" markdown="1">
<summary markdown="span">WSGI vs ASGI?</summary>

**WSGI** (PEP 3333) is the synchronous interface between Python web apps and servers: one
request per worker thread or process (Flask, Django classically; served by gunicorn or
uWSGI). **ASGI** is its async successor, supporting `async` handlers, WebSockets and
long-lived connections (FastAPI and Starlette; Django also supports it; served by uvicorn or
hypercorn). Scaling WSGI means more workers; ASGI handles many concurrent I/O-bound requests
per worker, as long as nothing blocks the event loop.
</details>

<details class="qa" markdown="1">
<summary markdown="span">Flask vs FastAPI vs Django: when would you pick each?</summary>

| | Flask | FastAPI | Django |
|---|---|---|---|
| Style | micro-framework, choose your own pieces | API-first, async (ASGI) | batteries included |
| Validation | add a library (marshmallow, Pydantic) | built in from type hints (Pydantic) | forms / DRF serializers |
| Database | add SQLAlchemy | add SQLAlchemy or similar | built-in ORM, migrations, admin |
| API docs | add-on | automatic OpenAPI (Swagger) | via Django REST framework |
| Best for | small services, full control | typed JSON APIs, high I/O concurrency | full products with an admin and auth |
</details>

<details class="qa" markdown="1">
<summary markdown="span">What happens when a request hits a Python web service?</summary>

DNS and a load balancer → (often) a reverse proxy like nginx (TLS, static files, buffering) →
the app server (gunicorn / uvicorn) hands it to a worker → the framework routes the URL,
runs middleware (auth, logging, request id), **validates** input, calls the business logic
(database, cache, other services, each with timeouts) → serialises the response with the
right status code → logs and metrics are emitted. Mention where you'd add caching, rate
limiting, and background work.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you handle slow work in a request, and how do you scale a service?</summary>

Don't do it in the request: put a job on a **queue** (Celery, RQ, a cloud queue) and return
`202 Accepted` with a job id, or notify by webhook; workers process jobs with retries and are
idempotent. Scaling: run the app **stateless** (sessions and state in the database or Redis)
so you can add instances behind the load balancer; cache hot reads (Redis, with an expiry and
an invalidation plan); add read replicas; profile the slow endpoints before anything else.
</details>

<details class="qa" markdown="1">
<summary markdown="span">How do you handle configuration and secrets?</summary>

Configuration from the **environment** (twelve-factor style), validated at start-up so a missing
value fails fast; secrets from a secret manager or injected environment variables, **never**
in the repository or logs; different values per environment (dev, staging, prod) with the
same code. Rotate keys, and give each service only the permissions it needs.
</details>

<!-- stage: py-cheats -->
Quick revision, one screen per topic. Read it the evening before and in the 15 minutes
before an interview. The examples run as part of the app's test suite. For the longer
treatment of each built-in, see the [Python Reference](/reference).

## Python basics

| Topic | Remember |
|---|---|
| Types | `int` (unbounded), `float` (double), `bool` (subclass of int), `str` (immutable, Unicode), `bytes`, `None` |
| Division | `/` float, `//` floor, `%` sign of divisor, `divmod(a, b)`, `**` power, `pow(b, e, m)` modular |
| Comparison | chains: `0 <= i < n`; `==` value, `is` identity (only for `None` and sentinels) |
| Falsy | `None False 0 0.0 "" [] {} set() () range(0)` |
| Strings | `s[::-1]`, `s.split()`, `",".join(xs)`, `s.strip()`, `s.startswith(...)`, `s.isdigit()`, `ord`/`chr` |
| f-strings | `f"{x!r}"`, `f"{n:,}"`, `f"{p:.2f}"`, `f"{n:05d}"`, `f"{s:>10}"`, `f"{x=}"` (debug, 3.8+) |
| Unpacking | `a, b = b, a`; `first, *rest = xs`; `for i, x in enumerate(xs)`; `for a, b in zip(xs, ys)` |
| Conditional | `x if cond else y`; walrus `if (m := pattern.match(s)):` (3.8+) |
| Loops | `for ... else` (else runs if no `break`); `range(n - 1, -1, -1)` counts down |
| match (3.10+) | `match cmd:` / `case ["move", x, y]:` / `case {"type": "refund"}:` / `case _:` |

```python
>>> s = "Hello, World"
>>> s.lower().count("o"), s[::-1][:5], s.split(", ")
(2, 'dlroW', ['Hello', 'World'])
>>> f"{1234567.891:,.2f} | {42:05d} | {'id':>6}|"
'1,234,567.89 | 00042 |     id|'
>>> first, *middle, last = [1, 2, 3, 4, 5]
>>> first, middle, last
(1, [2, 3, 4], 5)
>>> divmod(-7, 2), round(2.5), round(3.5)
((-4, 1), 2, 4)
```

`round` uses banker's rounding (half to even). For money, `Decimal(...).quantize(Decimal("0.01"),
rounding=ROUND_HALF_UP)`.

## Collections

| Operation | list | dict | set | deque |
|---|---|---|---|---|
| index / key lookup | O(1) | O(1) avg | n/a | O(n) middle, O(1) ends |
| `x in` | O(n) | O(1) avg | O(1) avg | O(n) |
| add at end | O(1) amortised | O(1) avg | O(1) avg | O(1) |
| add / remove at front | O(n) | n/a | n/a | O(1) |
| remove by value | O(n) | `pop(k)` O(1) avg | `discard` O(1) avg | O(n) |
| sort | O(n log n) | `sorted(d)` | `sorted(s)` | n/a |

```python
>>> from collections import Counter, defaultdict, deque, OrderedDict
>>> Counter("mississippi").most_common(2)
[('i', 4), ('s', 4)]
>>> groups = defaultdict(list)
>>> for word in ["apple", "avocado", "banana"]:
...     groups[word[0]].append(word)
>>> dict(groups)
{'a': ['apple', 'avocado'], 'b': ['banana']}
>>> window = deque(maxlen=3)
>>> for x in range(5):
...     window.append(x)
>>> window
deque([2, 3, 4], maxlen=3)
>>> lru = OrderedDict(a=1, b=2, c=3)
>>> lru.move_to_end("a"); lru.popitem(last=False)
('b', 2)
>>> d = {"b": 2, "a": 1}
>>> d.get("z", 0), sorted(d.items()), {**d, "c": 3} == d | {"c": 3}
(0, [('a', 1), ('b', 2)], True)
>>> {1, 2, 3} & {2, 3, 4}, {1, 2} | {3}, {1, 2, 3} - {2}, {1, 2} ^ {2, 3}
({2, 3}, {1, 2, 3}, {1, 3}, {1, 3})
```

Dict iteration order is insertion order. Don't add or remove keys while iterating a dict
(`RuntimeError`); iterate over `list(d)` instead.

## Functions

```python
>>> from functools import partial, reduce, cache
>>> from operator import itemgetter, mul
>>> def greet(name, /, greeting="Hi", *, punct="!"):
...     return f"{greeting} {name}{punct}"
>>> greet("Ann"), greet("Bo", "Hey", punct=".")
('Hi Ann!', 'Hey Bo.')
>>> rows = [("b", 2), ("a", 2), ("c", 1)]
>>> sorted(rows, key=lambda r: (-r[1], r[0]))
[('a', 2), ('b', 2), ('c', 1)]
>>> max(rows, key=itemgetter(1))          # the first of the ties
('b', 2)
>>> int_from_hex = partial(int, base=16)
>>> int_from_hex("ff"), reduce(mul, [1, 2, 3, 4])
(255, 24)
>>> def total(*nums, **opts):
...     return sum(nums) * opts.get("scale", 1)
>>> total(1, 2, 3, scale=10), total(*[1, 2], **{"scale": 2})
(60, 6)
```

| Need | Tool |
|---|---|
| Memoise | `@cache` (3.9+), `@lru_cache(maxsize=1024)` |
| Fix some arguments | `functools.partial` |
| Sort / max key | `key=lambda ...`, `operator.itemgetter`, `attrgetter` |
| Keep metadata in a decorator | `functools.wraps` |
| Any / all | `any(x < 0 for x in xs)`, `all(...)` (short-circuit) |

## OOP

```python
>>> from abc import ABC, abstractmethod
>>> from dataclasses import dataclass, field
>>> from functools import total_ordering
>>> class Shape(ABC):
...     @abstractmethod
...     def area(self) -> float: ...
...     def describe(self):
...         return f"{type(self).__name__} with area {self.area():.1f}"
>>> class Circle(Shape):
...     def __init__(self, r):
...         self._r = r
...     @property
...     def r(self):
...         return self._r
...     @r.setter
...     def r(self, value):
...         if value <= 0:
...             raise ValueError("radius must be positive")
...         self._r = value
...     @classmethod
...     def unit(cls):
...         return cls(1)
...     def area(self):
...         return 3.14159 * self._r ** 2
...     def __repr__(self):
...         return f"Circle(r={self._r})"
>>> Circle.unit().describe(), Circle(2)
('Circle with area 3.1', Circle(r=2))
>>> Shape()
Traceback (most recent call last):
    ...
TypeError: Can't instantiate abstract class Shape without an implementation for abstract method 'area'
>>> @total_ordering
... class Version:
...     def __init__(self, major, minor):
...         self.key = (major, minor)
...     def __eq__(self, other):
...         return self.key == other.key
...     def __lt__(self, other):
...         return self.key < other.key
...     def __hash__(self):
...         return hash(self.key)
>>> Version(1, 2) >= Version(1, 10), len({Version(1, 0), Version(1, 0)})
(False, 1)
>>> @dataclass
... class Order:
...     id: str
...     items: list = field(default_factory=list)
>>> Order("o1")
Order(id='o1', items=[])
```

| Dunder | Called by |
|---|---|
| `__init__`, `__new__` | construction (`__new__` creates, `__init__` initialises) |
| `__repr__`, `__str__` | `repr(x)` / the REPL, `str(x)` / `print` |
| `__eq__`, `__hash__`, `__lt__` | `==`, dict keys and sets, sorting and `heapq` |
| `__len__`, `__getitem__`, `__iter__`, `__contains__` | `len`, `x[i]`, `for`, `in` |
| `__enter__`, `__exit__` | `with` |
| `__call__` | `obj(...)` |

MRO: `Class.__mro__`; `super()` follows it, which is what makes cooperative multiple
inheritance work.

## Advanced Python

```python
>>> import functools
>>> def log_calls(func):
...     @functools.wraps(func)
...     def wrapper(*args, **kwargs):
...         result = func(*args, **kwargs)
...         wrapper.calls.append((args, result))
...         return result
...     wrapper.calls = []
...     return wrapper
>>> @log_calls
... def square(x):
...     return x * x
>>> square(3), square.calls
(9, [((3,), 9)])
>>> def countdown(n):
...     while n > 0:
...         yield n
...         n -= 1
>>> def chain(*gens):
...     for g in gens:
...         yield from g
>>> list(chain(countdown(2), "ab"))
[2, 1, 'a', 'b']
>>> def make_multiplier(k):
...     return lambda x: x * k          # closes over k
>>> make_multiplier(3)(5)
15
>>> class Positive:                      # a descriptor, the machinery behind property
...     def __set_name__(self, owner, name):
...         self.name = "_" + name
...     def __get__(self, obj, objtype=None):
...         return getattr(obj, self.name)
...     def __set__(self, obj, value):
...         if value <= 0:
...             raise ValueError(f"{self.name[1:]} must be positive")
...         setattr(obj, self.name, value)
>>> class Account:
...     balance = Positive()
...     def __init__(self, balance):
...         self.balance = balance
>>> Account(5).balance
5
>>> Account(-1)
Traceback (most recent call last):
    ...
ValueError: balance must be positive
```

| Concept | One line |
|---|---|
| Decorator | `f = deco(f)`; with arguments, `deco(args)` returns the decorator |
| Generator | `yield` pauses; lazy; one pass; `yield from` delegates |
| Closure | inner function + captured variables (cells); captures variables, not values |
| Context manager | `__enter__`/`__exit__` or `@contextmanager` + `try/finally` around `yield` |
| Descriptor | `__get__`/`__set__` on a class attribute; `property` is one |
| Metaclass | class of a class (`type`); prefer `__init_subclass__` or class decorators |
| Memory | reference counting + cycle GC; `weakref` to avoid keeping objects alive |
| `__slots__` | no per-instance `__dict__`: less memory, fixed attributes |

## Data structures and algorithms

```python
>>> import heapq, bisect
>>> from collections import deque
>>> heapq.nsmallest(2, [5, 1, 4, 2]), heapq.nlargest(2, [5, 1, 4, 2])
([1, 2], [5, 4])
>>> h = []
>>> for word, count in [("a", 3), ("b", 5), ("c", 5)]:
...     heapq.heappush(h, (-count, word))        # max-heap by count, ties by word
>>> [heapq.heappop(h)[1] for _ in range(3)]
['b', 'c', 'a']
>>> xs = [1, 3, 3, 3, 7]
>>> bisect.bisect_left(xs, 3), bisect.bisect_right(xs, 3)
(1, 4)
>>> def bfs(graph, start):
...     dist, queue = {start: 0}, deque([start])
...     while queue:
...         node = queue.popleft()
...         for nxt in graph[node]:
...             if nxt not in dist:
...                 dist[nxt] = dist[node] + 1
...                 queue.append(nxt)
...     return dist
>>> bfs({"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}, "a")
{'a': 0, 'b': 1, 'c': 1, 'd': 2}
>>> parent = list(range(5))
>>> def find(x):
...     while parent[x] != x:
...         parent[x] = parent[parent[x]]        # path halving
...         x = parent[x]
...     return x
>>> parent[find(1)] = find(2); parent[find(3)] = find(4)
>>> find(1) == find(2), find(1) == find(3)
(True, False)
```

| Java | Python |
|---|---|
| `ArrayList` | `list` |
| `HashMap` / `LinkedHashMap` | `dict` (ordered) |
| `HashSet` | `set` |
| `ArrayDeque` / `Queue` | `collections.deque` |
| `PriorityQueue` | `heapq` on a list (min-heap) |
| `TreeMap` | none built in: sorted list + `bisect`, or `sortedcontainers` |
| `StringBuilder` | list of parts + `"".join(parts)` |
| `Integer.MAX_VALUE` | `float("inf")` (or `math.inf`) |

Grids: `for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):` and check `0 <= r < rows`. More
patterns: [Python Reference §26](/reference#26-interview-pattern-snippets).

## Practical Python

```python
>>> import csv, io, json
>>> from datetime import datetime, timezone, timedelta
>>> from pathlib import Path
>>> payload = json.loads('{"id": 7, "tags": ["a"]}')
>>> payload["id"], json.dumps(payload, sort_keys=True)
(7, '{"id": 7, "tags": ["a"]}')
>>> rows = list(csv.DictReader(io.StringIO("name,amount\nann,10\nbo,5\n")))
>>> sum(int(r["amount"]) for r in rows)
15
>>> t = datetime(2027, 1, 12, 9, 30, tzinfo=timezone.utc)
>>> (t + timedelta(hours=1)).isoformat(), t.strftime("%Y-%m-%d")
('2027-01-12T10:30:00+00:00', '2027-01-12')
>>> datetime.fromisoformat("2027-01-12T09:30:00+00:00") == t
True
>>> p = Path("reports") / "2027" / "jan.csv"
>>> p.name, p.stem, p.suffix, p.parent.as_posix()
('jan.csv', 'jan', '.csv', 'reports/2027')
```

```py
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger(__name__)
log.info("charged %s for %d cents", order_id, cents)    # lazy formatting
try:
    risky()
except ValueError:
    log.exception("risky failed")                         # includes the traceback

with open(path, encoding="utf-8") as f:                   # always say the encoding
    for line in f:                                        # streams, constant memory
        handle(line.rstrip("\n"))

import argparse
parser = argparse.ArgumentParser()
parser.add_argument("path")
parser.add_argument("--limit", type=int, default=10)
args = parser.parse_args()
```

| Task | Tool |
|---|---|
| Environment | `python -m venv .venv`, `pip install -r requirements.txt`, `pyproject.toml` |
| Lint / format / types | ruff, black, mypy or pyright |
| Debug | `breakpoint()` (pdb): `n` next, `s` step, `c` continue, `p x` print, `w` stack |
| Profile | `python -m cProfile -s cumulative app.py`, `timeit` |
| Run other programs | `subprocess.run([...], check=True, capture_output=True, text=True)` |
| Times | store UTC, timezone-aware (`datetime.now(timezone.utc)`); convert with `zoneinfo` only to display |

## GIL

- One thread runs Python bytecode at a time per process (standard CPython build).
- Released during blocking I/O and by many C extensions; threads switch every 5 ms
  (`sys.getswitchinterval()`).
- Exists to keep reference counting and the C API safe and single-threaded code fast.
- **CPU-bound → processes. I/O-bound → threads or asyncio.**
- It does **not** make your code thread-safe: compound operations (`x += 1`, check-then-act)
  still need a `Lock`.
- 3.13: optional free-threaded build (PEP 703); 3.14: officially supported; default builds
  still have the GIL.

## Threading

```python
>>> import threading
>>> from concurrent.futures import ThreadPoolExecutor, as_completed
>>> import queue
>>> def fetch(n):                     # stands in for an I/O call
...     return n * n
>>> with ThreadPoolExecutor(max_workers=4) as pool:
...     results = list(pool.map(fetch, range(5)))           # keeps input order
>>> results
[0, 1, 4, 9, 16]
>>> with ThreadPoolExecutor(max_workers=4) as pool:
...     futures = {pool.submit(fetch, n): n for n in range(3)}
...     done = sorted(f.result() for f in as_completed(futures))   # completion order
>>> done
[0, 1, 4]
>>> counter, lock = 0, threading.Lock()
>>> def add_many():
...     global counter
...     for _ in range(10_000):
...         with lock:                # without it, updates can be lost
...             counter += 1
>>> threads = [threading.Thread(target=add_many) for _ in range(4)]
>>> for t in threads: t.start()
>>> for t in threads: t.join()
>>> counter
40000
>>> jobs, out = queue.Queue(), []
>>> def worker():
...     while (item := jobs.get()) is not None:   # None is the stop signal
...         out.append(item * 2)
>>> w = threading.Thread(target=worker); w.start()
>>> for i in range(3): jobs.put(i)
>>> jobs.put(None); w.join()
>>> out
[0, 2, 4]
```

Also: `threading.Event` (signal), `RLock` (re-entrant), `Semaphore` (limit concurrency),
`daemon=True` (doesn't block exit). Exceptions in a `Future` re-raise on `.result()`.

## Multiprocessing

```py
from concurrent.futures import ProcessPoolExecutor

def crunch(n):                        # must be importable (top level) to be pickled
    return sum(i * i for i in range(n))

if __name__ == "__main__":            # required with spawn / forkserver
    with ProcessPoolExecutor() as pool:                    # defaults to the CPU count
        print(list(pool.map(crunch, [10**6] * 8, chunksize=2)))
```

| Point | Detail |
|---|---|
| Parallelism | each process has its own interpreter and GIL |
| Cost | start-up, and arguments and results are **pickled** across processes; send big chunks of work, not tiny tasks |
| Picklable | top-level functions and plain data; not lambdas, open files, sockets, locks |
| Start methods | `spawn` (Windows, macOS default), `fork` (Linux default before 3.14), `forkserver` (Linux default from 3.14) |
| Shared state | avoid it; return results. If needed: `multiprocessing.Queue`, `Manager`, `shared_memory` |

## Async / await

```python
>>> import asyncio
>>> async def fetch(name, delay):
...     await asyncio.sleep(delay)            # non-blocking: other tasks run meanwhile
...     return name
>>> async def main():
...     results = await asyncio.gather(fetch("a", 0.02), fetch("b", 0.01))
...     limit = asyncio.Semaphore(2)          # at most 2 at once
...     async def limited(i):
...         async with limit:
...             return await fetch(i, 0.01)
...     async with asyncio.TaskGroup() as tg:          # 3.11+: cancels the rest on error
...         tasks = [tg.create_task(limited(i)) for i in range(4)]
...     try:
...         async with asyncio.timeout(0.01):          # 3.11+
...             await fetch("slow", 1)
...     except TimeoutError:
...         results.append("timed out")
...     blocking = await asyncio.to_thread(sum, range(10))   # run blocking code off the loop
...     return results, [t.result() for t in tasks], blocking
>>> asyncio.run(main())
(['a', 'b', 'timed out'], [0, 1, 2, 3], 45)
```

| Rule | Why |
|---|---|
| `gather` keeps argument order | results line up with the calls |
| Never call blocking code in a coroutine (`time.sleep`, `requests`) | it freezes every task; use `asyncio.sleep`, an async client (`httpx`, `aiohttp`), or `to_thread` |
| A coroutine does nothing until awaited or scheduled | forgetting `await` gives a "never awaited" warning |
| One event loop per thread | `asyncio.run` once, at the top |

## APIs

| Code | Meaning | Retry? |
|---|---|---|
| 200 / 201 / 204 | OK / Created / No Content | n/a |
| 400 | invalid request | no, fix it |
| 401 / 403 | not authenticated / not allowed | no |
| 404 | not found | no |
| 409 | conflict (duplicate, state clash) | no, re-read state |
| 422 | validation failed | no |
| 429 | rate limited | yes, after `Retry-After` |
| 500 / 502 / 503 / 504 | server / gateway errors | yes, with backoff (idempotent requests only) |

| Method | Idempotent | Typical response |
|---|---|---|
| GET | yes | 200 |
| POST | no (add an idempotency key) | 201 + `Location` |
| PUT | yes | 200 / 204 |
| PATCH | not guaranteed | 200 |
| DELETE | yes | 204 |

```py
import requests

def list_all(session, url, api_key):
    """Cursor pagination, the Stripe style: ask for the page after the last id seen."""
    params, items = {"limit": 100}, []
    while True:
        resp = session.get(url, params=params, headers={"Authorization": f"Bearer {api_key}"},
                           timeout=10)
        resp.raise_for_status()
        page = resp.json()
        items += page["data"]
        if not page["has_more"]:
            return items
        params["starting_after"] = page["data"][-1]["id"]
```

Checklist: HTTPS, auth header, timeout, retries with backoff for 429/5xx only, idempotency
keys on POST, pagination, validate input, consistent error body (`{"error": {"code", "message"}}`),
versioning (`/v1/`), rate limits.

## Flask, FastAPI and Django

**Flask** (WSGI, minimal):

```py
from flask import Flask, jsonify, request, abort

app = Flask(__name__)
ORDERS = {}

@app.get("/orders/<order_id>")
def get_order(order_id):
    order = ORDERS.get(order_id) or abort(404)
    return jsonify(order)

@app.post("/orders")
def create_order():
    body = request.get_json()
    if not body or "amount" not in body:
        abort(400)
    order = {"id": str(len(ORDERS) + 1), "amount": body["amount"]}
    ORDERS[order["id"]] = order
    return jsonify(order), 201

# run: flask --app app run      production: gunicorn -w 4 app:app
```

**FastAPI** (ASGI, validation and docs from type hints):

```py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
ORDERS: dict[str, dict] = {}

class OrderIn(BaseModel):
    amount: int = Field(gt=0)          # invalid input -> 422 automatically
    currency: str = "usd"

@app.get("/orders/{order_id}")
async def get_order(order_id: str):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="order not found")
    return ORDERS[order_id]

@app.post("/orders", status_code=201)
async def create_order(order: OrderIn):
    record = {"id": str(len(ORDERS) + 1), **order.model_dump()}
    ORDERS[record["id"]] = record
    return record

# run: uvicorn main:app --reload      docs at /docs
```

**Django** (batteries included): a project of apps, each with `models.py` (ORM),
`views.py`, `urls.py`, plus migrations and the admin.

```py
# models.py
from django.db import models

class Order(models.Model):
    amount = models.PositiveIntegerField()
    customer = models.ForeignKey("Customer", on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

# views.py
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related("customer"), pk=pk)
    return JsonResponse({"id": order.pk, "amount": order.amount, "customer": order.customer.name})

# urls.py
from django.urls import path
urlpatterns = [path("orders/<int:pk>/", order_detail)]

# python manage.py makemigrations && python manage.py migrate && python manage.py runserver
```

| | Flask | FastAPI | Django |
|---|---|---|---|
| Interface | WSGI | ASGI | WSGI or ASGI |
| Route | `@app.get("/x/<id>")` | `@app.get("/x/{id}")` | `path("x/<int:id>/", view)` |
| Request body | `request.get_json()` | a Pydantic model parameter | `request.body` / forms / DRF serializers |
| Errors | `abort(404)` | `raise HTTPException(404)` | `get_object_or_404`, `Http404` |
| Dependencies | `g`, extensions | `Depends(...)` | middleware, settings |
| Tests | `app.test_client()` | `TestClient(app)` | `django.test.Client` |
| Serve | gunicorn | uvicorn (or gunicorn with uvicorn workers) | gunicorn / uvicorn |

## Testing and Git in one screen

| pytest | |
|---|---|
| `pytest -k name -x -q` | run matching tests, stop at the first failure, quiet |
| `@pytest.fixture` + `yield` | setup and teardown; `scope="module"` to share |
| `@pytest.mark.parametrize("a, b", [...])` | table-driven tests |
| `with pytest.raises(ValueError, match="positive"):` | expect an exception |
| `monkeypatch.setenv(...)`, `tmp_path` | built-in fixtures for env vars and temp dirs |
| `unittest.mock.patch("module.where.used.name")` | patch where the name is looked up |

| Git | |
|---|---|
| `git switch -c feature` | new branch |
| `git add -p` / `git commit -m` | stage hunks / commit |
| `git pull --rebase` | update a local branch without a merge commit |
| `git rebase -i main` | tidy your own unpublished commits |
| `git revert <sha>` | undo a pushed commit safely |
| `git reset --soft HEAD~1` | undo the last local commit, keep the changes staged |
| `git stash` / `git stash pop` | shelve and restore uncommitted work |
| `git cherry-pick <sha>` | copy one commit here |
| `git bisect start / bad / good` | binary-search the commit that broke something |
| `git reflog` | find "lost" commits |
