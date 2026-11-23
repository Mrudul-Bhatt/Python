## Chapter 17: Iterators, Generators, and Classic Coroutines

This chapter finally formalizes the mechanism that's been operating silently since Chapter 1 — every time `for card in deck:` worked on `FrenchDeck` without a real `__iter__`, or `zip(self, other)` worked on `Vector` in Chapter 12 without one either, this is the machinery that made it happen. It also has one of the strongest C# parallels in the whole book: `yield` works almost identically to C#'s `yield return`.

### The iterator protocol, formalized

```python
for card in deck:
    ...
```

This has always secretly meant: call `iter(deck)` to get an **iterator**, then repeatedly call `next()` on that iterator until it raises `StopIteration`. `iter(obj)` works by checking for `obj.__iter__` first; if that's missing, it falls back to the **legacy protocol** — repeatedly calling `obj.__getitem__(0)`, `(1)`, `(2)`... until `IndexError` — which is *exactly* what let `FrenchDeck` (Chapter 1) and `Vector` (Chapter 12) support `for`/`in`/`zip()` despite never defining `__iter__` at all. That fallback was never magic; it's this specific, now-named mechanism.

### Iterable vs. iterator — a crucial, easily-confused distinction

- An **iterable** is anything `iter()` can be called on successfully — a `list`, a `FrenchDeck`, anything with `__iter__` or the `__getitem__` fallback.
- An **iterator** is the *separate, stateful* object `iter()` *returns* — it has `__next__()` and remembers its current position. It's also, itself, trivially iterable (`iter()` on an iterator just returns itself), but it's **exhaustible**: once fully consumed, it's permanently done.

```python
nums = [1, 2, 3]   # nums is ITERABLE
it = iter(nums)      # it is an ITERATOR

list(it)    # [1, 2, 3]
list(it)    # []  -- the SAME iterator, already exhausted!

list(nums)   # [1, 2, 3]  -- fine, because iter(nums) makes a FRESH iterator each time
```

**Common design mistake this distinction prevents:** writing a class where `__iter__` returns `self` and the class itself also implements `__next__` makes the object *both* its own iterable and iterator — fine for something genuinely meant to be consumed once (a file object, a network stream), but wrong for something meant to be iterated repeatedly (a collection), since the second `for` loop over it would silently produce nothing.

### `yield` — generator functions: C#'s `yield return`, basically exactly

```python
def count_up_to(n):
    i = 1
    while i <= n:
        yield i
        i += 1

gen = count_up_to(3)   # body does NOT run yet -- just builds a generator object
next(gen)   # 1  -- runs up to the first `yield`, then PAUSES
next(gen)   # 2  -- RESUMES right after that yield, runs to the next one
next(gen)   # 3
next(gen)   # StopIteration -- function body has nothing left to run
```

A function containing `yield` **anywhere** in its body becomes a **generator function** — calling it never executes the body immediately; it returns a generator object (itself a full iterator, with `__iter__`/`__next__` provided automatically) that runs the body lazily, pausing at each `yield` and resuming exactly where it left off on the next `next()` call. This single mechanism replaces writing a whole pair of classes (one holding the data, one tracking iteration position) — your entire "iterator" is just a function with `yield` in it.

**C# comparison — this is about as close to 1:1 as this book gets:** C#'s `yield return` inside an `IEnumerable<T>`-returning method does exactly this — the C# compiler generates a hidden state-machine class behind the scenes that pauses/resumes at each `yield return`, which is conceptually identical to what CPython does for a generator function. `IEnumerable<T>`/`IEnumerator<T>` (`GetEnumerator()`, `MoveNext()`, `Current`) are C#'s names for exactly the iterable/iterator split above.

### Generator expressions — closing the loop from Chapter 2

Chapter 2 introduced `(x for x in range(10))` without fully explaining it. Now the full picture: a generator expression is just a generator function written inline — `(x**2 for x in range(10))` behaves identically to:

```python
def _gen():
    for x in range(10):
        yield x**2
```

Same lazy, pause/resume mechanics, just compact syntax for simple cases — anything requiring multiple statements or more complex logic needs a real `def`-based generator function instead.

### Lazy evaluation — a genuinely new capability, not just style

```python
def infinite_counter():
    i = 0
    while True:
        yield i
        i += 1
```

This cannot be expressed as a `list` at all — it would require infinite memory. As a generator, it's completely natural: each value is computed only when actually requested, never stored in bulk. This matters beyond elegance — processing huge files line-by-line, or streaming API responses, relies on exactly this "produce one value at a time, on demand" property.

### Brief mention: `itertools`

The standard library's `itertools` module (`itertools.count`, `itertools.islice`, `itertools.chain`, `itertools.cycle`, and more) provides a rich set of ready-made, generator-based building blocks for composing lazy sequences without writing the boilerplate yourself. Worth knowing it exists; not covering it exhaustively now.

### Brief mention: classic coroutines (`.send()`)

`yield` can also be used to **receive** values sent *into* a paused generator via `generator.send(value)`, turning it into a rudimentary two-way coroutine. This "classic coroutine" style predates Python's modern `async`/`await` syntax and has been **largely superseded by it** for real concurrent code — which is exactly what's coming up later in Part IV, and is the form that actually matters for the async LLM-API work in your plan. Worth recognizing the term if you see it in older code; not the mechanism to reach for going forward.
