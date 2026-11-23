# Ch17 — Explanation of `ch17_exercises.py`

Companion notes to [ch17_exercises.py](ch17_exercises.py) (Fluent Python Part IV, Chapter 17 exercises). See [ch17_iterators_generators_and_classic_coroutines.md](ch17_iterators_generators_and_classic_coroutines.md) for the chapter lesson these build on.

## Exercise 1 — the `__getitem__` fallback, proven directly

```python
class LegacyIterable:
    def __getitem__(self, index):
        return self._data[index]

it = iter(obj)
```

`LegacyIterable` defines no `__iter__` at all. Calling `iter(obj)` still succeeds — Python detects the absence of `__iter__`, falls back to the legacy protocol, and hands back a real iterator object (`type(it).__name__` prints `"iterator"`, confirming it's a genuine iterator, not just the original object). Calling `next(it)` three times walks through `obj.__getitem__(0)`, `(1)`, `(2)`, returning `10, 20, 30`; the fourth call hits `obj.__getitem__(3)`, which raises `IndexError` internally — and the iterator protocol translates that into the expected `StopIteration` for anything consuming it with `next()`.

## Exercise 2 — iterable vs. iterator, and why `BadRepeatable` fails on the second loop

```python
nums = [1, 2, 3]
list(iter(nums))   # [1, 2, 3]
list(iter(nums))   # [1, 2, 3]  -- works again!
```

Each `iter(nums)` call produces a **brand-new** iterator object — `list` itself is iterable, but is never itself "used up." That's why both full passes succeed.

```python
it = iter(nums)
list(it)   # [1, 2, 3]
list(it)   # []
```

This time, `it` is captured once and reused. The first `list(it)` drains it completely; the second call starts from an iterator that's already exhausted, so it immediately raises `StopIteration` internally, producing an empty list with no error visible at this level.

```python
class BadRepeatable:
    def __iter__(self):
        return self
```

`BadRepeatable.__iter__` returns `self` instead of a fresh iterator — meaning *every* `for`/`list()` call over a `BadRepeatable` instance shares the *same* `_index` counter. The first `for`-loop (`list(bad)`) runs `_index` from `0` up past the end, correctly producing `[1, 2, 3]`. The second `for`-loop calls `iter(bad)` again, which *still* returns the same object — with `_index` already sitting past the end from the first pass — so it raises `StopIteration` immediately, giving `[]`. This is the concrete version of the "bad design" warning from the lesson: `BadRepeatable` behaves fine the first time and silently breaks on reuse.

## Exercise 3 — a generator function's pause/resume cycle

```python
def count_up_to(n):
    i = 1
    while i <= n:
        yield i
        i += 1

gen = count_up_to(3)
```

Calling `count_up_to(3)` does **not** run any of the function body — it just builds a generator object (`type(gen).__name__` prints `"generator"`, confirming this). Each `next(gen)` call resumes execution from exactly where it last paused: the first call runs from the top through `yield i` (with `i=1`), pausing there and returning `1`; the second call resumes right after that `yield`, runs `i += 1`, loops back, hits `yield i` again (now `i=2`), and pauses again. After `i` exceeds `3`, the `while` condition fails, the function body reaches its natural end, and the *next* `next(gen)` call raises `StopIteration` — a generator function finishing is what triggers that exception, with no explicit `raise` anywhere in the code.

## Exercise 4 — generator expression and generator function, same lazy mechanism

```python
def squares_gen_func(n):
    for x in range(n):
        yield x ** 2

from_expression = list(x ** 2 for x in range(5))
```

Both produce `[0, 1, 4, 9, 16]`. `squares_gen_func(5)` is an explicit generator function; `(x ** 2 for x in range(5))` is the same logic as a generator expression — Python treats them identically under the hood (both are objects with `__next__`, both pause/resume the same way), which is why wrapping either one in `list(...)` to force full evaluation gives the exact same result.

## Exercise 5 — proof that an infinite generator is genuinely lazy

```python
def infinite_counter():
    i = 0
    while True:
        yield i
        i += 1

first_five = list(itertools.islice(infinite_counter(), 5))
```

`infinite_counter()` has a `while True` loop with no exit condition — calling `list(infinite_counter())` directly would never finish. `itertools.islice(infinite_counter(), 5)` instead asks for only the first 5 values the generator ever produces, calling `next()` on it exactly 5 times and then stopping on its own — it never needs to know (or care) that the underlying generator could keep going forever. `list(...)` around that islice finishes immediately with `[0, 1, 2, 3, 4]`, because only 5 values were ever actually requested or computed.

## Exercise 6 — a classic coroutine: `.send()` for two-way communication

```python
def running_total():
    total = 0
    while True:
        value = yield total
        total += value
```

`next(coro)` runs the function from the top, hits `yield total` with `total=0`, and pauses there, returning `0` — this initial `next()` ("priming") is required before `.send()` can be used; a generator can't receive a value from `.send()` until it's already paused at a `yield` expression. `coro.send(10)` resumes execution *at* that paused `yield` expression, with the `yield total` expression itself now evaluating to `10` (the sent value) — so `value = 10`, `total` becomes `10`, the loop repeats, and execution pauses again at `yield total`, this time returning the updated `total` (`10`). Each subsequent `.send()` repeats this cycle: `.send(5)` → `total` becomes `15`; `.send(20)` → `total` becomes `35`. This is the "classic coroutine" pattern the chapter mentions as superseded by `async`/`await` for real concurrent code — but the pause/resume mechanics on display here are the same ones `async`/`await` builds on.

## `main()`

Calls the six exercise functions in order with separating headers/blank lines — nothing new syntactically.
