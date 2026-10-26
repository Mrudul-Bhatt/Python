## Chapter 11: A Pythonic Object

This chapter is about making a custom class behave like a proper, idiomatic Python object — not just functionally, but in the way experienced Python developers expect a well-built class to behave. It introduces three genuinely new mechanisms: `@classmethod`, `@staticmethod`, and `@property`.

### `@classmethod` — alternate constructors

A **classmethod** is bound to the *class itself*, not to an instance — its first parameter is conventionally named `cls` (not `self`), representing the class. The most common use: an alternate way to construct an object besides `__init__`.

```python
class Vector2d:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    @classmethod
    def from_bytes(cls, octets):
        typecode = chr(octets[0])
        memv = memoryview(octets[1:]).cast(typecode)
        return cls(*memv)   # NOT Vector2d(...) -- calling cls() respects subclasses
```

**Why `cls(...)` instead of hardcoding `Vector2d(...)`:** if someone later subclasses `Vector2d`, calling `SubVector2d.from_bytes(...)` correctly constructs and returns a `SubVector2d`, not a `Vector2d` — the classmethod automatically respects whichever class it was actually called on.

**C# comparison — where Python's version is genuinely more flexible:** this plays the role of a C# static factory method (`public static Vector2d FromBytes(byte[] data)`). But C# static methods are **not** polymorphic across subclasses the way `cls` is — a C# static method hardcodes its return type at the point it's written, regardless of what subclass calls it. Python's `classmethod` + `cls` pattern is one of the places Python's dynamism does something C# genuinely can't do as directly.

### `@staticmethod` — just a function living in the class namespace

```python
class Vector2d:
    @staticmethod
    def is_valid_coordinate(value):
        return isinstance(value, (int, float))
```

No `self`, no `cls` — a `staticmethod` doesn't receive anything automatically. It's a plain function that happens to be organized inside the class body because it's conceptually related. This maps directly onto a C# `static` method — same idea, same lack of implicit binding.

| | receives | used for |
|---|---|---|
| instance method | `self` | behavior tied to one specific object |
| `@classmethod` | `cls` | alternate constructors, behavior tied to the class itself |
| `@staticmethod` | nothing | a utility function, just namespaced under the class |

### `@property` — exposing a "private" attribute as a read-only computed one

```python
class Vector2d:
    def __init__(self, x, y):
        self.__x = float(x)   # name-mangled -- becomes self._Vector2d__x internally
        self.__y = float(y)

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y
```

`@property` turns a method into something accessed **without parentheses**, like a plain attribute: `v.x`, not `v.x()`. The double-underscore name mangling (briefly mentioned back in the classes-basics syntax foundations topic) makes `self.__x` awkward to reach from outside by accident, and the `@property` getter is the *only* sanctioned way to read it — there's no setter here, so `v.x = 5` would raise `AttributeError`, making `x` effectively read-only from outside the class.

**C# comparison — this is nearly a direct 1:1 mapping:** `@property` plays exactly the role of a C# property's `get` accessor. A getter-only Python property (no corresponding `@x.setter`) is the direct equivalent of a C# `public float X { get; }` — read access, no external mutation.

### Why this matters: making a class hashable

Chapter 3 established that dict keys/set members must be hashable, and a hash must never change while an object is in use as a key. Chapter 6 explained identity/mutability in depth. This chapter is where those threads combine into a real, common pattern: making your *own* class safely hashable.

```python
class Vector2d:
    def __init__(self, x, y):
        self.__x = float(x)
        self.__y = float(y)

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))
```

Because `x`/`y` are read-only properties (no setters), a `Vector2d` instance can't be mutated after construction through normal means — which is exactly the precondition hashability needs. `__hash__` combines the coordinates into a tuple and hashes that — reusing the fact that tuples of hashable things are themselves hashable (Chapter 3 again). Without the read-only enforcement via `@property`, someone could do `v.x = 999` after putting `v` in a set, silently corrupting that set's internal hash table — precisely the danger Chapter 3 warned about in the abstract, now shown as a concrete design discipline.

### `__format__` — another dunder hook, this time for `format()`/f-string specs

```python
def __format__(self, fmt_spec=""):
    components = (format(c, fmt_spec) for c in (self.x, self.y))
    return f"({', '.join(components)})"

v = Vector2d(3, 4)
format(v, ".2f")    # "(3.00, 4.00)"
f"{v:.2f}"            # same thing, via f-string syntax
```

Same theme as every dunder method since Chapter 1: `format(obj, spec)` and `f"{obj:spec}"` both work by calling `obj.__format__(spec)` — the format-spec mini-language you've already used (`:.1f`, `:04d`) is just forwarded to whatever `__format__` the object defines.

### Brief mention: `__slots__` for memory efficiency

```python
class Vector2d:
    __slots__ = ("__x", "__y")
```

By default, Python instances carry a flexible per-instance `__dict__`, letting you attach arbitrary new attributes at any time (mentioned back in the classes-basics topic). `__slots__` trades that flexibility away — declaring a fixed set of allowed attribute names — in exchange for meaningfully lower memory use per instance. Worth knowing primarily when creating *many* instances of a simple class; the tradeoff is instances can no longer accept attributes outside the declared slots, and it complicates multiple inheritance somewhat. **C# framing:** this makes a Python class behave more like a C# class's fixed field layout — normally Python is more dynamic than that by default.
