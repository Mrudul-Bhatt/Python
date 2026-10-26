# Ch14 — Explanation of `ch14_exercises.py`

Companion notes to [ch14_exercises.py](ch14_exercises.py) (Fluent Python Part III, Chapter 14 exercises). See [ch14_inheritance_for_better_or_for_worse.md](ch14_inheritance_for_better_or_for_worse.md) for the chapter lesson these build on.

## Exercise 1 — `super()` extending `__init__`, and what breaks without it

```python
class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed

class BadDog(Animal):
    def __init__(self, name, breed):
        self.breed = breed   # never calls super().__init__(name)
```

`Dog.__init__` calls `super().__init__(name)` first, which runs `Animal.__init__` and sets `self.name`, before `Dog` adds its own `self.breed`. `BadDog` skips that call entirely — `Animal.__init__` never runs for a `BadDog` instance, so `self.name` is never set at all. `bad_dog.breed` works fine (that line *did* run), but `bad_dog.name` raises `AttributeError: 'BadDog' object has no attribute 'name'` — not because `name` doesn't belong on `BadDog` conceptually, but because the one piece of code that would have created it was simply never executed.

## Exercise 2 — MRO determines which `greet()` wins

```python
class C(A, B):
    pass

class C2(B, A):
    pass
```

`C.__mro__` is `['C', 'A', 'B', 'object']`; `C2.__mro__` is `['C2', 'B', 'A', 'object']` — literally the same two classes, listed in the opposite order. `C().greet()` returns `"A"` because `A` appears before `B` in `C`'s MRO; `C2().greet()` returns `"B"` for the mirror-image reason. Neither `A` nor `B` is inherently "more important" — the **order you write them in the class statement** is the entire deciding factor, and `__mro__` lets you see exactly what that order resolved to rather than having to guess.

## Exercise 3 — the diamond problem, solved by `super()` following the MRO

```python
class Child(Left, Right):
    def __init__(self):
        ...
        super().__init__()
```

`Child.__mro__` is `['Child', 'Left', 'Right', 'Base', 'object']`. The call log reads:

```
Child.__init__ (before super)
Left.__init__ (before super)
Right.__init__ (before super)
Base.__init__
```

This is the subtle point made concrete: `Child.__init__`'s `super().__init__()` calls `Left.__init__` (the next class after `Child` in the MRO) — unsurprising. But `Left.__init__`'s own `super().__init__()` does **not** call `Base` directly, even though `Left` inherits straight from `Base` — it calls **`Right`**, because `Right` is what comes immediately after `Left` in `Child`'s specific MRO. Only `Right.__init__`'s `super().__init__()` finally reaches `Base`. `super()` is resolving "next in *this* object's MRO," not "my own direct parent" — and that's exactly why `Base.__init__` executes exactly once instead of twice, despite both `Left` and `Right` independently inheriting from it.

## Exercise 4 — mixins

```python
class ComparableMixin:
    def __ne__(self, other):
        return not self.__eq__(other)

class Point(ComparableMixin):
    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)
```

`Point` never defines `__ne__` itself. `p1 != p3` and `p1 != p2` both work correctly anyway, because `ComparableMixin.__ne__` calls `self.__eq__(other)` — and `self` here is always the actual `Point` instance, so it calls `Point`'s own `__eq__`, not some `__eq__` belonging to the mixin (which doesn't define one at all). `ComparableMixin` contributes pure behavior with zero state of its own, and was never meant to be instantiated by itself — the defining trait of a mixin.

## Exercise 5 — composition over inheritance

```python
class Car:
    def __init__(self, logger=None):
        self.logger = logger if logger is not None else Logger()

    def drive(self):
        self.logger.log("Car is driving")
```

`Car` never inherits from `Logger` — it just **holds a reference** to one (composition), and delegates to it (`self.logger.log(...)`) whenever logging is needed. Swapping in a completely different logging implementation — `FakeLogger`, which just records messages into a list instead of printing them — requires **no changes to `Car`'s class hierarchy at all**: `Car(logger=FakeLogger())` just passes a different object in through the constructor, and `test_car.logger.messages` ends up holding `['Car is driving']` for inspection afterward. Had `Car` instead *inherited* from `Logger` (`class Car(Logger)`), swapping logging behavior would require changing `Car`'s actual base class or reaching for multiple inheritance — composition sidesteps that coupling entirely, which is the practical case for the chapter's "favor composition over inheritance" thesis.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
