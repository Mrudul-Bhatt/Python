## Chapter 13: Interfaces, Protocols, and ABCs

This chapter is where `typing.Protocol` — name-dropped back in Chapter 8 — finally gets explained properly, and where Python's informal duck-typing style (everything since Chapter 1) gets contrasted against the much more C#-like explicit interface model.

### Recap: duck typing — what you've been doing since Chapter 1

`FrenchDeck`, `Playlist`, `Vector` all worked without inheriting from anything, declaring any interface, or registering with anything — they just happened to implement `__len__`/`__getitem__`. Python calls this **duck typing**: "if it quacks like a duck." No explicit contract exists anywhere in the code; it's purely informal, verified only by what happens to work at runtime.

### ABCs: the explicit, enforced alternative — closest thing to C#'s `interface`/`abstract class`

```python
from abc import ABC, abstractmethod

class Fillable(ABC):
    @abstractmethod
    def fill(self, amount):
        ...

class Tank(Fillable):
    def fill(self, amount):
        return f"Filled with {amount}"

Fillable()   # TypeError: Can't instantiate abstract class Fillable with abstract method fill
Tank()        # fine -- Tank actually implements fill
```

This is the first Python mechanism in this book that's a **direct, close match to C#**: `ABC` + `@abstractmethod` behaves almost exactly like a C# `abstract class` with `abstract` methods (or an `interface`). The crucial difference from everything in Part I: this is **enforced at instantiation time** — forgetting to implement `fill` doesn't let you create a broken `Tank` that fails later when `fill()` is eventually called; Python refuses to build the object at all, immediately, with a clear error naming exactly what's missing.

### `collections.abc` — the standard library already named the protocols you've been using

```python
from collections import abc

isinstance([1, 2, 3], abc.Sequence)    # True
isinstance({1, 2, 3}, abc.Sequence)     # False -- sets aren't ordered/indexable
```

`collections.abc.Sequence` formally describes exactly what Chapter 1's `FrenchDeck` and Chapter 12's `Vector` were informally implementing all along. Here's the part worth sitting with: **if `Vector` had inherited from `collections.abc.Sequence`** (implementing only the two genuinely required methods, `__getitem__` and `__len__`), it would have received `__contains__`, `__iter__`, `index()`, `count()`, and more **automatically**, instead of writing `__contains__` by hand the way Chapter 12 did. Inheriting from the right ABC isn't just about `isinstance()` checks — it's a way to get a bunch of correct, consistent default method implementations for free, built on top of just the couple of methods you actually need to supply.

### Virtual subclasses: `isinstance()` without inheritance

```python
class MyABC(ABC):
    ...

MyABC.register(SomeUnrelatedClass)
isinstance(some_instance, MyABC)   # True -- even though SomeUnrelatedClass never inherited from MyABC!
```

An ABC can declare, from the *outside*, that some unrelated class "counts as" a subclass for `isinstance()` purposes — without that class's own definition mentioning the ABC at all. This has no real C# equivalent; it's a uniquely dynamic, "nominal typing declared out-of-band" feature.

### `typing.Protocol` — structural typing, checked statically, no inheritance required

```python
from typing import Protocol

class Sized(Protocol):
    def __len__(self) -> int: ...

def describe(obj: Sized) -> str:
    return f"has {len(obj)} items"
```

**Any** class with a `__len__` method satisfies this `Protocol` for type-checking purposes — `FrenchDeck`, `Vector`, a `list`, anything — with **zero inheritance** required, unlike ABCs' explicit subclassing. A static checker (mypy/Pyright) verifies this by checking the *shape* of the type, not by running `isinstance()` at runtime. This is the proper formalization of duck typing itself: you keep writing code the traditional Python way (just implement the right methods, no base class needed), but `Protocol` lets a type checker still verify callers are passing something compatible, catching mismatches before runtime the same way the rest of Chapter 8's hints do.

(`@runtime_checkable` can optionally enable limited `isinstance()` support for a `Protocol` too, but the primary use is static checking, not runtime verification.)

### When to reach for which

- **Plain duck typing, no formal protocol** — fine for small scripts, prototypes, or anything where you fully control both the producer and consumer of an interface.
- **ABCs** — when you want real runtime enforcement (refuse to instantiate incomplete implementations) and you're building something like a framework where subclasses are expected to explicitly opt in via inheritance.
- **`typing.Protocol`** — when you want static-checker confidence that something has "the right shape," without forcing unrelated classes (that you may not even control) to inherit from a shared base — this is usually the most idiomatically Pythonic choice for describing "anything with a `.read()` method," etc.
