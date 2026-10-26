# Ch11 — Explanation of `ch11_exercises.py`

Companion notes to [ch11_exercises.py](ch11_exercises.py) (Fluent Python Part III, Chapter 11 exercises). See [ch11_a_pythonic_object.md](ch11_a_pythonic_object.md) for the chapter lesson these build on.

## Exercise 1 — classmethod alternate constructor, respecting subclasses

```python
@classmethod
def from_string(cls, s):
    x_str, y_str = s.split(",")
    return cls(float(x_str), float(y_str))
```

```python
class LabeledVector2d(Vector2d):
    pass
```

`from_string` is written **once**, on `Vector2d`, and never mentions `LabeledVector2d` anywhere. Yet `LabeledVector2d.from_string("5,6")` returns a `LabeledVector2d`, confirmed by `type(lv) is LabeledVector2d` printing `True`. This works because `cls` inside a classmethod is always bound to *whichever class the method was actually called on* — `Vector2d.from_string` sees `cls = Vector2d`, `LabeledVector2d.from_string` sees `cls = LabeledVector2d`, and `return cls(...)` constructs the right one automatically.

```python
def __repr__(self):
    return f"{type(self).__name__}({self.x!r}, {self.y!r})"
```

This line is doing the exact same "ask the actual class, don't hardcode a name" trick, just for string representation instead of construction — `type(self).__name__` is `"LabeledVector2d"` for `lv` and `"Vector2d"` for `v`, which is why `lv`'s printed repr correctly reads `LabeledVector2d(5.0, 6.0)` rather than lying and calling itself a `Vector2d`.

## Exercise 2 — staticmethod

```python
@staticmethod
def is_valid_coordinate(value):
    return isinstance(value, (int, float))
```

Calling `Vector2d.is_valid_coordinate(5)` and `v.is_valid_coordinate(3.0)` both work identically — neither call implicitly passes `self` or `cls`. `isinstance(value, (int, float))` checks whether `value` is one of *either* type (a tuple of types is how `isinstance` expresses "any of these") — this is why it correctly returns `False` for the string `"bad"`.

## Exercise 3 — read-only properties + hashability

```python
v.x = 10
# AttributeError: property 'x' of 'Vector2d' object has no setter
```

Since `x` is defined only with `@property` and no matching `@x.setter`, attempting to assign to it raises `AttributeError` immediately — Python's own, built-in enforcement of "this is read-only," no manual checking code required.

```python
v == v2            # True  -- same (x, y) values
hash(v) == hash(v2)   # True  -- same tuple hashed the same way
{v, v2}              # collapses to 1 element
lookup[v2]            # "first vector" -- found via v2, even though v was the key inserted
```

Because `__eq__` and `__hash__` both derive from `(self.x, self.y)`, two `Vector2d`s with equal coordinates are indistinguishable to a `set`/`dict` — exactly the contract hashable objects are required to uphold (Chapter 3), made safe here specifically *because* `x`/`y` can never change after construction (Exercise 3's first part).

## Exercise 4 — `__format__`

```python
def __format__(self, fmt_spec=""):
    components = (format(c, fmt_spec) for c in (self.x, self.y))
    return f"({', '.join(components)})"
```

`format(v)` calls `v.__format__("")` (empty spec, the default), producing `(3.0, 4.0)`. `format(v, ".2f")` and `f"{v:.2f}"` both call `v.__format__(".2f")` — the f-string syntax is just a different spelling of the exact same call. Inside `__format__`, `format(c, fmt_spec)` is applied to each coordinate individually, re-using Python's own built-in float formatting rather than reimplementing it.

## Exercise 5 — `__slots__`

```python
class FlexiblePoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y

flexible.z = 99   # works fine
```

```python
class SlottedPoint:
    __slots__ = ("x", "y")
    ...

slotted.z = 99
# AttributeError: 'SlottedPoint' object has no attribute 'z'
```

`FlexiblePoint` has a normal per-instance `__dict__`, so it accepts a brand-new attribute `z` that was never declared anywhere. `SlottedPoint`'s `__slots__ = ("x", "y")` removes that flexible `__dict__` entirely and tells Python "only `x` and `y` may ever exist on instances of this class" — attempting anything else raises `AttributeError` immediately, which is the direct tradeoff for the memory savings `__slots__` provides.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
