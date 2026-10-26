# Ch05 — Explanation of `ch05_exercises.py`

Companion notes to [ch05_exercises.py](ch05_exercises.py) (Fluent Python Part I, Chapter 5 exercises). See [ch05_data_class_builders.md](ch05_data_class_builders.md) for the chapter lesson these build on.

## Exercise 1 — `namedtuple` vs `typing.NamedTuple` vs `@dataclass`, side by side

```python
PointNT = namedtuple("PointNT", ["x", "y"])

class PointTyped(NamedTuple):
    x: float
    y: float

@dataclass
class PointData:
    x: float
    y: float
```

Three different syntaxes building "the same idea" — a point with an `x` and a `y`. All three auto-generate `__repr__`, which is why `print(p1)`, `print(p2)`, `print(p3)` all produce a clean `ClassName(x=1, y=2)` style output despite none of them having a hand-written `__repr__`.

```python
x1, y1 = p1   # works
x2, y2 = p2   # works
print(p1[0])   # works
print(p2[0])   # works
```

`PointNT` and `PointTyped` both **are** `tuple` subclasses under the hood (that's the whole mechanism behind `namedtuple`/`NamedTuple` from the lesson). Since they're real tuples, every tuple behavior — unpacking, indexing, iteration — comes along for free, with zero extra code.

```python
try:
    x3, y3 = p3
except TypeError as e:
    print(e)   # cannot unpack non-iterable PointData object
```

`PointData` is a `@dataclass` — a plain `object`-based class, not a tuple in disguise. It never got `__iter__` or `__getitem__` from anywhere, so both unpacking (which needs iteration under the hood) and indexing fail with `TypeError`. This is the concrete proof of the lesson's core distinction: `@dataclass` only saves you from writing `__init__`/`__repr__`/`__eq__` — it does not pretend to be a sequence.

## Exercise 2 — frozen dataclass immutability + auto value-equality

```python
@dataclass(frozen=True)
class Coordinate:
    lat: float
    lon: float

c1 = Coordinate(41.5, -8.6)
c2 = Coordinate(41.5, -8.6)
print(c1 == c2)   # True
```

`c1` and `c2` are two **separate objects** in memory (different `id()`), but `==` returns `True` because `@dataclass` auto-generates `__eq__` to compare field values, not object identity — same idea as the hand-written `Money.__eq__` from Chapter 1, just generated for you instead of typed out.

```python
try:
    c1.lat = 0.0
except FrozenInstanceError as e:
    print(e)   # cannot assign to field 'lat'
```

`frozen=True` makes `@dataclass` generate a `__setattr__` that rejects any attempt to assign to a field after construction, raising `dataclasses.FrozenInstanceError` (a subclass of `AttributeError`) instead of silently allowing the mutation.

## Exercise 3 — the mutable-default gotcha, demonstrated and fixed

```python
BROKEN_DATACLASS_SOURCE = """
@dataclass
class BrokenTeam:
    name: str
    members: list = []
"""

try:
    exec(BROKEN_DATACLASS_SOURCE, {"dataclass": dataclass})
except ValueError as e:
    print(e)   # mutable default <class 'list'> for field members is not allowed: use default_factory
```

Writing `members: list = []` directly inside a real class body would make Python crash *immediately* while reading this file — the class could never be defined, so nothing afterward would run either. `exec()` runs that broken class definition as a separate string of code instead, so the `ValueError` it raises can be caught right here, letting the rest of the exercises still execute. This isn't something you'd normally do in real code — it's purely a way to safely demonstrate "Python refuses this outright" without taking down the whole script.

```python
@dataclass
class Team:
    name: str
    members: list = field(default_factory=list)

team_a = Team("Team A")
team_b = Team("Team B")
team_a.members.append("Alice")

print(team_a.members)   # ['Alice']
print(team_b.members)    # []  -- independent, not shared
```

`field(default_factory=list)` tells the dataclass machinery to call `list()` **fresh, once per instance**, instead of sharing one list object across every `Team`. That's why appending to `team_a.members` leaves `team_b.members` untouched — each instance got its own independent list. This is the exact same "shared mutable reference" danger from the Chapter 2 aliasing trap (`[[' '] * 3] * 3`) and the Chapter 3/functions mutable-default-argument gotcha, just surfacing a third time in a third syntax.

## `main()`

Calls the three exercise functions in order with separating headers/blank lines — nothing new syntactically.
