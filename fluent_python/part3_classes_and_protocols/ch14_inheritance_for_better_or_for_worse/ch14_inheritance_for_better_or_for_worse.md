## Chapter 14: Inheritance: For Better or for Worse

This chapter finally explains `super()`, which we deliberately avoided back in Chapter 11 (`LabeledVector2d` was written as a trivial `pass` subclass specifically to sidestep this). It also covers one of the biggest structural divergences from C# in the whole book: Python allows a class to inherit from **multiple** classes at once, which C# flatly disallows.

### `super()` — delegating to the superclass properly

```python
class Animal:
    def __init__(self, name):
        self.name = name

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)   # let Animal's __init__ run first
        self.breed = breed
```

`super().__init__(name)` calls the parent class's `__init__`, letting it do its own setup (`self.name = name`) before `Dog` adds its own (`self.breed = breed`). Without this, `Dog.__init__` would need to duplicate `Animal`'s logic by hand, or skip it entirely — `super()` is how a subclass *extends* its parent's behavior rather than fully replacing it.

**Revisiting Chapter 11:** `LabeledVector2d(Vector2d): pass` worked fine with no `__init__` at all, because with nothing overridden, Python just uses `Vector2d.__init__` directly — no `super()` needed when you don't override. `super()` only becomes necessary the moment a subclass defines its *own* version of a method but still wants the parent's version to run too.

### Multiple inheritance — something C# doesn't allow at all

```python
class A:
    def greet(self):
        return "A"

class B:
    def greet(self):
        return "B"

class C(A, B):
    pass

C().greet()   # "A"
```

**This is a major divergence from C#.** C# permits a class to inherit from exactly **one** base class (plus any number of *interfaces*) — specifically to avoid the ambiguity of "which parent's method wins?" Python allows a class to list multiple parent classes directly, and resolves any ambiguity using the **Method Resolution Order (MRO)** — a deterministic, computable order (via an algorithm called C3 linearization; the algorithm's internals aren't essential to know, just that the result is consistent and always inspectable):

```python
C.__mro__   # (C, A, B, object) -- exactly this order, always
```

`C().greet()` returns `"A"` because `A` comes before `B` in `C`'s MRO — not because of any special rule about `A` being "more correct," just positional order in the inheritance list `class C(A, B)`.

### `super()` in multiple inheritance follows the MRO, not just "my direct parent"

This is the subtle part: `super()` does **not** mean "call my base class." It means "call whatever comes **next** in the MRO after me." In a multiple-inheritance chain, this lets every class's `__init__` cooperatively call `super().__init__()`, and the entire chain runs exactly once each, in MRO order — a pattern the book calls **cooperative multiple inheritance**. This is precisely how Python avoids the classic "diamond problem" that makes other languages (like C++) ban or complicate multiple inheritance — the MRO guarantees a single, well-defined, non-ambiguous call order, computed once and always inspectable via `__mro__`.

### Mixins — the disciplined, endorsed use of multiple inheritance

A **mixin** is a small class, never meant to be instantiated alone, that provides one focused, reusable piece of behavior to be combined into other classes via multiple inheritance:

```python
class ComparableMixin:
    def __ne__(self, other):
        return not self.__eq__(other)

class Point(ComparableMixin):
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)
```

`Point` gets `__ne__` "for free" by mixing in `ComparableMixin`, without `ComparableMixin` ever holding any state of its own or being usable standalone. This is the book's "for better" side of the chapter's title: narrow, stateless, purely-behavioral mixins combine safely and predictably.

### The chapter's real thesis: favor composition over inheritance

Fluent Python is notably cautious about inheritance in general — especially deep hierarchies, and especially multiple inheritance of substantial, *stateful* classes (as opposed to thin, stateless mixins or interface-like ABCs). The book echoes a classic, broader OOP principle: **favor object composition over class inheritance** — an object *holding a reference to* another object and delegating to it is often more flexible and maintainable than inheriting from it, because inheritance tightly couples a subclass to its superclass's internal implementation details (the "fragile base class" problem — a seemingly unrelated change in the parent can silently break every subclass).

This connects directly back to **Chapter 10's entire thesis**: prefer the simplest tool — a plain function, a composed object holding another object — over reaching for a class hierarchy just because that's the textbook-presented pattern. Multiple inheritance of ABCs (interface-like, no state) is generally safe and common; multiple inheritance of concrete, stateful classes is where real trouble tends to start.
