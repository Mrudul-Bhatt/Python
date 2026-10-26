## Chapter 12: Special Methods for Sequences

This chapter builds a more complete, N-dimensional `Vector` class — generalizing Chapter 1's minimal `FrenchDeck` protocol and Chapter 11's 2-coordinate `Vector2d` into a proper sequence type done *correctly*, including slicing, dynamic attributes, and efficient equality/hashing.

### `__getitem__`, done properly: distinguishing slices from plain indices

Chapter 1's `FrenchDeck.__getitem__` just forwarded straight to the underlying list — slicing happened to work only because `list.__getitem__` already handles both cases. Writing your own sequence from scratch means handling that distinction yourself:

```python
import operator

class Vector:
    def __init__(self, components):
        self._components = list(components)

    def __len__(self):
        return len(self._components)

    def __getitem__(self, key):
        if isinstance(key, slice):
            cls = type(self)
            return cls(self._components[key])   # returns ANOTHER Vector, not a raw list!
        index = operator.index(key)
        return self._components[index]
```

`isinstance(key, slice)` checks whether `v[1:3]` was used (producing a real `slice` object) versus `v[1]` (producing a plain `int`). When it's a slice, the result should be **another `Vector`**, not a bare `list` — `cls(self._components[key])` builds that, using `type(self)` rather than hardcoding `Vector` so subclasses still get correctly typed results, the same `cls`-respecting idea from Chapter 11's classmethods.

`operator.index(key)` is a new tool: it converts `key` to a plain `int` *if that's valid* (works for `int` itself, and for any custom object implementing `__index__`), and raises `TypeError` for things that were never valid as an index (like a `float`) — more robust than just assuming `key` is already usable.

**C# comparison:** this directly parallels C# 8+'s ability to overload an indexer for both `int` and `Range` (`this[int i]` vs. `this[Range r]`) — same underlying need (an index operation must behave differently for "one item" vs. "a sub-range"), expressed as method overloading in C# and as a runtime `isinstance` check in Python.

### `__contains__` — overriding the slow fallback from Chapter 1

Back in Chapter 1, `in` worked on `FrenchDeck`/`Playlist` only via Python's fallback: repeatedly calling `__getitem__(0)`, `(1)`, `(2)`... until `IndexError`. That's correct, but potentially slow and doesn't let you customize the comparison. Implementing `__contains__` directly lets you override that:

```python
def __contains__(self, item):
    return item in self._components
```

Now `item in some_vector` calls this method directly instead of falling back to the slower generic iteration — same dunder-hook theme as always, just a case where the default fallback existed, and you're choosing to provide something more direct/efficient.

### `__getattr__` — dynamic attributes without writing four separate properties

Suppose `Vector` should support `v.x`, `v.y`, `v.z`, `v.t` as shortcuts for `v[0]`, `v[1]`, `v[2]`, `v[3]`. Writing four `@property` getters (Chapter 11's approach) works but doesn't scale. `__getattr__` is a fallback hook — **called only when normal attribute lookup already failed** — letting you handle arbitrary attribute names dynamically:

```python
class Vector:
    shortcut_names = "xyzt"

    def __getattr__(self, name):
        cls = type(self)
        if len(name) == 1:
            pos = cls.shortcut_names.find(name)
            if 0 <= pos < len(self._components):
                return self._components[pos]
        raise AttributeError(f"{cls.__name__!r} object has no attribute {name!r}")
```

`v.x` is attempted normally first; since no real `x` attribute exists, Python falls through to `__getattr__("x")`, which looks up `"x"`'s position in `"xyzt"` (position 0) and returns `self._components[0]`.

**The gotcha this creates, and the defense against it:** if someone then does `v.x = 10`, Python's *normal* attribute-setting creates a brand-new instance attribute called `x` — `__getattr__` is never involved in setting, only in the get-fallback. From then on, `v.x` returns that new shadow attribute (`10`), while `v[0]` still returns whatever `_components[0]` actually is — two inconsistent sources of truth for "the same" value. The book's real `Vector` defends against this by implementing `__setattr__` to explicitly `raise AttributeError` for single-letter names, closing the gap deliberately rather than leaving it as a silent trap.

**C# comparison:** Python's `__getattr__` has no everyday C# equivalent — the closest cousin is `DynamicObject`'s member-resolution override, which is comparatively rare/exotic in C#. This dynamic-attribute pattern is far more commonly reached for in idiomatic Python.

### Efficient equality with `zip()` and `all()` — two new built-ins

```python
def __eq__(self, other):
    return len(self) == len(other) and all(a == b for a, b in zip(self, other))
```

`zip(self, other)` pairs up corresponding elements from two iterables — `(self[0], other[0])`, `(self[1], other[1])`, etc. — stopping at the shorter one. `all(...)` returns `True` only if *every* value produced by the generator expression is truthy, and short-circuits the moment it finds a `False`. Checking `len(self) == len(other)` first avoids ever calling `zip`/`all` on mismatched-length sequences needlessly. **C# comparison:** `zip()` ≈ LINQ's `Zip()`; `all()` ≈ LINQ's `All()`.

### Hashing multiple components with `functools.reduce`

Chapter 7 mentioned `functools.reduce` exists but noted comprehensions are usually preferred. Combining *many* values into one accumulated hash is exactly the case where `reduce` is the right tool — there's no sensible way to express "fold this into one value" as a comprehension:

```python
import functools
import operator

def __hash__(self):
    hashes = (hash(x) for x in self._components)
    return functools.reduce(operator.xor, hashes, 0)
```

`operator.xor` is the bitwise XOR operator (`^`) as a plain function (same `operator` module family as `itemgetter`/`attrgetter` from Chapter 7). `reduce(operator.xor, hashes, 0)` starts with `0` and XORs every component's hash into it, one at a time — a standard way to combine multiple hash values into one.
