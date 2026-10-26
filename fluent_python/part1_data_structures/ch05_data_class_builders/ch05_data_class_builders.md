## Chapter 5: Data Class Builders

### The problem these solve: writing a plain data-holding class is tedious

Suppose you want a simple class that just holds a latitude/longitude pair. Written the "classic" way:

```python
class Coordinate:
    def __init__(self, lat, lon):
        self.lat = lat
        self.lon = lon

    def __repr__(self):
        return f"Coordinate({self.lat!r}, {self.lon!r})"

    def __eq__(self, other):
        if not isinstance(other, Coordinate):
            return NotImplemented
        return (self.lat, self.lon) == (other.lat, other.lon)
```

Three methods, every single time, for every simple data-holding class — all of it boilerplate you've already learned to write by hand in Chapter 1's exercises. Python gives you three different tools that generate this automatically. The chapter's real content is comparing them.

### Tool 1 (recap): `collections.namedtuple`

You already met this in Chapter 1 — `Card = collections.namedtuple("Card", ["rank", "suit"])`. It builds a class that **is a `tuple`** underneath, with named field access layered on top. Immutable, auto-generates `__repr__` and `__eq__` for you (value-based, like the hand-written one above).

### Tool 2: `typing.NamedTuple` — same mechanism, nicer syntax

```python
from typing import NamedTuple

class Coordinate(NamedTuple):
    lat: float
    lon: float
```

Still produces a `tuple` subclass under the hood — same immutability, same auto `__repr__`/`__eq__`, same "supports indexing/unpacking/iteration because it *is* a tuple" behavior. The difference is purely syntactic: class-based syntax with type hints (which Chapter 8 covers properly — for now, just recognize `lat: float` as "this field is named `lat`, annotated as a `float`") instead of a function call with string lists. You can also add default values and your own methods inside the class body, which the plain function-call `namedtuple` can't do as cleanly.

### Tool 3: `dataclasses.dataclass` — the modern default choice

```python
from dataclasses import dataclass

@dataclass
class Coordinate:
    lat: float
    lon: float
```

`@dataclass` is a **decorator** — the `@` syntax directly above a class (or function) definition that wraps/modifies it. We haven't covered decorators properly yet (that's Chapter 9), so for now just treat `@dataclass` as "a built-in tool that inspects the type-annotated fields below it and auto-generates `__init__`, `__repr__`, and `__eq__` for you" — exactly the three methods from the hand-written version at the top, generated automatically from just two lines declaring the fields.

**The crucial difference from `namedtuple`/`NamedTuple`:** a `@dataclass` is a perfectly ordinary, **mutable** class — it does *not* secretly inherit from `tuple`. You can reassign `coord.lat = 5` freely, and it won't support tuple-style unpacking or indexing unless you add that yourself.

```python
c = Coordinate(41.5, -8.6)
c.lat = 0.0        # fine -- dataclasses are mutable by default
print(c)            # Coordinate(lat=0.0, lon=-8.6) -- __repr__ generated automatically
```

### Making a dataclass immutable, and comparing/ordering

```python
@dataclass(frozen=True)
class Coordinate:
    lat: float
    lon: float

c = Coordinate(41.5, -8.6)
c.lat = 0.0   # raises FrozenInstanceError
```

`frozen=True` locks instances after construction — the closest dataclass equivalent to `namedtuple`'s built-in immutability. There's also `order=True`, which additionally generates `__lt__`/`__le__`/etc., comparing fields in declaration order — useful if you want `sorted()` to work on a list of these objects without writing a `key=` function yourself.

### Mutable defaults — the dataclass version of a gotcha you've already seen

Remember the mutable-default-argument trap from functions (`def f(x, basket=[])`)? Dataclasses have the exact same danger with mutable field defaults, and actually **refuse** to let you write it the naive way:

```python
@dataclass
class Team:
    members: list = []   # raises ValueError immediately -- Python won't even let you try
```

The fix:

```python
from dataclasses import dataclass, field

@dataclass
class Team:
    members: list = field(default_factory=list)   # calls list() fresh for EACH instance
```

`field(default_factory=list)` tells the dataclass machinery "don't share one default list across every instance — call this factory function fresh, per instance, just like the `None`-sentinel pattern you used for function defaults." Same underlying problem, same underlying fix, different syntax because dataclasses need a special marker (`field(...)`) to express it declaratively.

### Comparison table

| | `namedtuple` | `typing.NamedTuple` | `@dataclass` |
|---|---|---|---|
| Underlying base | `tuple` | `tuple` | `object` (plain class) |
| Mutable? | No | No | Yes (unless `frozen=True`) |
| Syntax | function call | class + type hints | class + type hints + decorator |
| Supports unpacking/indexing like a tuple | Yes | Yes | No (unless you add it) |
| Auto `__repr__`/`__eq__` | Yes | Yes | Yes |

**When to reach for which:** `namedtuple`/`NamedTuple` when you want something that genuinely behaves like an immutable tuple with named fields (unpacking, indexing included). `@dataclass` when you want a normal, mutable, object-oriented class and just don't want to hand-write the boilerplate — this is the most common modern choice for plain data-holding classes in Python generally.

**C# comparison:** `@dataclass` is close in spirit to a C# `record` — both synthesize `Equals`/equality-by-value and a readable string representation from field declarations, instead of making you write them. C# records default to reference-type-with-value-equality and support `with`-expressions for non-destructive copies; Python dataclasses default to fully mutable, with `frozen=True` as the opt-in for immutability instead of C#'s opt-in `init`-only properties.

**Why this chapter matters for where you're headed:** `@dataclass`'s syntax — a class body full of `name: type` annotations — is *nearly identical* to how you'll define Pydantic models in the LLM-APIs phase of your plan (`class Message(BaseModel): role: str; content: str`). Pydantic goes further by validating those types at runtime (and raising clear errors on bad data), which plain dataclasses don't do — but the mental model and syntax you're building right now carries over directly.
