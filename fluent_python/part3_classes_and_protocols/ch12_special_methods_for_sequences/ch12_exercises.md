# Ch12 — Explanation of `ch12_exercises.py`

Companion notes to [ch12_exercises.py](ch12_exercises.py) (Fluent Python Part III, Chapter 12 exercises). See [ch12_special_methods_for_sequences.md](ch12_special_methods_for_sequences.md) for the chapter lesson these build on.

## Exercise 1 — `__getitem__`: slice vs. plain index vs. invalid key

```python
def __getitem__(self, key):
    if isinstance(key, slice):
        cls = type(self)
        return cls(self._components[key])
    index = operator.index(key)
    return self._components[index]
```

`v[2]` passes a plain `int` as `key`, so `isinstance(key, slice)` is `False`, and `operator.index(2)` simply confirms `2` is already a valid index, returning `self._components[2]` — a single `int` value, type `int`.

`v[1:3]` passes a real `slice` object (Python builds that automatically from the `a:b` syntax inside `[ ]`), so the `if` branch runs: `self._components[1:3]` slices the underlying list to `[2, 3]`, and `cls([2, 3])` wraps it back into a brand-new `Vector` — which is why `type(sliced).__name__` prints `Vector`, not `list`.

`v[1.5]` passes a `float`. It isn't a `slice`, so execution reaches `operator.index(1.5)`, which raises `TypeError: 'float' object cannot be interpreted as an integer` — `operator.index` specifically rejects anything that was never a legitimate index, rather than letting a nonsensical value silently propagate further.

## Exercise 2 — `__contains__` is actually being called

```python
def __contains__(self, item):
    self._contains_calls += 1
    return item in self._components
```

`self._contains_calls` is a plain counter, incremented only inside `__contains__`. After checking `3 in v` and `99 in v`, the counter reads `2` — direct proof that both `in` checks went through this method rather than falling back to the generic `__getitem__`-based iteration from Chapter 1. Without a method like `__contains__` defined, `in` would still work (via that fallback), but there'd be no way to verify or customize *how* it worked.

## Exercise 3 — the `__getattr__`/`__setattr__` gotcha and its fix

```python
nd = VectorNoDefense([1, 2, 3])
nd.x        # 1 -- via __getattr__, since no real `x` attribute exists yet
nd.x = 99   # creates a brand-new INSTANCE attribute called `x`
nd.x        # 99 -- now reads that new instance attribute directly, __getattr__ never runs again
nd[0]        # 1  -- the underlying list is completely untouched
```

The first `nd.x` triggers `__getattr__` because normal lookup fails to find any real `x`. The assignment `nd.x = 99` uses Python's ordinary attribute-setting machinery (unaffected by `__getattr__`, which only ever handles *failed* lookups) and creates a genuine new attribute. From that point on, `nd.x` succeeds through *normal* lookup, so `__getattr__` is never consulted again — `nd.x` and `nd[0]` have silently diverged into two unrelated values.

```python
def __setattr__(self, name, value):
    cls = type(self)
    if len(name) == 1 and name in cls.shortcut_names:
        raise AttributeError(f"readonly attribute {name!r}")
    super().__setattr__(name, value)
```

`Vector.__setattr__` runs on **every** attribute assignment, not just failed lookups — the opposite timing from `__getattr__`. It checks whether the name being assigned is one of the single-letter shortcuts (`"xyzt"`) and refuses outright if so, raising `AttributeError` before any shadow attribute can ever be created. Every *other* assignment (like `self._components = ...` inside `__init__`, which is multiple characters long) passes the `if` check and falls through to `super().__setattr__(name, value)` — the normal behavior, unaffected. This is why `v.x = 99` fails immediately on `Vector`, keeping `v.x` and `v[0]` permanently in agreement.

## Exercise 4 — efficient equality via `zip()`/`all()`

```python
def __eq__(self, other):
    return len(self) == len(other) and all(a == b for a, b in zip(self, other))
```

`a == c` compares a 3-element and a 4-element `Vector` — `len(self) == len(other)` is `False` immediately, and because `and` short-circuits, `zip`/`all` never even run. `a == d` has matching lengths, so `zip`/`all` do run, pairing up `(1,1)`, `(2,2)`, `(3,99)` — the third pair is unequal, so `all(...)` returns `False` the moment it reaches that pair. `a == b`, with every pair equal, lets `all(...)` run through everything and return `True`. Note `zip(self, other)` works here even though `Vector` never defined `__iter__` — `zip()` calls `iter()` on each argument, and `iter()` on an object with `__getitem__` but no `__iter__` automatically falls back to the same legacy protocol from Chapter 1 (repeatedly calling `__getitem__(0)`, `(1)`, ... until `IndexError`).

## Exercise 5 — hashing via `functools.reduce` + `operator.xor`

```python
def __hash__(self):
    hashes = (hash(x) for x in self._components)
    return functools.reduce(operator.xor, hashes, 0)
```

For `Vector([1, 2, 3])`, this computes `hash(1)`, `hash(2)`, `hash(3)` lazily (a generator expression, Chapter 2), then folds them together: start with `0`, XOR in the first hash, XOR that result with the second, and so on. Two `Vector`s built from identical component lists produce identical hashes (since the same sequence of XOR operations runs both times), which is why `hash(a) == hash(b)` is `True` and `{a, b}` correctly collapses to a single set element — the same hashable-object contract from Chapter 3/Chapter 11, now implemented for a sequence with an arbitrary number of components instead of a fixed 2.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
