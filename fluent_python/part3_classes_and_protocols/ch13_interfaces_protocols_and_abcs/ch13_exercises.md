# Ch13 — Explanation of `ch13_exercises.py`

Companion notes to [ch13_exercises.py](ch13_exercises.py) (Fluent Python Part III, Chapter 13 exercises). See [ch13_interfaces_protocols_and_abcs.md](ch13_interfaces_protocols_and_abcs.md) for the chapter lesson these build on.

## Exercise 1 — ABC enforcement

```python
class Fillable(ABC):
    @abstractmethod
    def fill(self, amount):
        ...

class BrokenTank(Fillable):
    pass   # forgot to implement fill()
```

`Fillable()` fails immediately: `TypeError: Can't instantiate abstract class Fillable with abstract method fill` — an `ABC` itself can never be instantiated directly, abstract method or not. `BrokenTank` inherits from `Fillable` but never overrides `fill`, so it still carries an unimplemented abstract method — `BrokenTank()` fails with the identical kind of error, naming `fill` specifically. `Tank`, which *does* implement `fill`, instantiates and calls normally. This is Python actively refusing to let an incomplete implementation exist as an object at all, rather than letting it silently fail later when `fill()` is eventually called.

## Exercise 2 — `collections.abc.Sequence` giving methods for free

```python
class SimpleSequence(cabc.Sequence):
    def __init__(self, data):
        self._data = list(data)

    def __getitem__(self, index):
        return self._data[index]

    def __len__(self):
        return len(self._data)
```

Only two methods are written here. Yet `20 in seq`, `list(seq)`, `seq.index(30)`, and `seq.count(20)` all work correctly — none of `__contains__`, `__iter__`, `index`, or `count` appear anywhere in `SimpleSequence`. `collections.abc.Sequence` supplies default implementations of all of them, built entirely on top of the two methods it actually requires (`__getitem__` and `__len__`). This is the direct payoff mentioned in the lesson: `Vector` in Chapter 12 wrote `__contains__` by hand purely because it didn't inherit from `Sequence` — had it done so, that method (and several more) would never have needed writing at all. `isinstance(seq, cabc.Sequence)` returning `True` is the ordinary, expected result here, since `SimpleSequence` really does inherit from `Sequence` through normal class definition.

## Exercise 3 — virtual subclass registration

```python
class Honker:
    def quack(self):
        return "HONK (close enough)"

Duck.register(Honker)
```

`Honker.__bases__` prints `(<class 'object'>,)` — proof `Honker` has no real inheritance relationship with `Duck` whatsoever; it's a completely ordinary, unrelated class. `Duck.register(Honker)` is a separate, out-of-band declaration: "treat `Honker` as if it were a `Duck` subclass for `isinstance`/`issubclass` purposes." That single line is enough to make both `isinstance(honker, Duck)` and `issubclass(Honker, Duck)` return `True`, even though nothing about `Honker`'s own class definition changed or ever mentioned `Duck`. This only affects *type-checking* functions — `Honker` still doesn't get any of `Duck`'s methods or behavior through this registration; it's purely a declaration of "counts as," not real code sharing.

## Exercise 4 — `typing.Protocol`: structural typing, zero inheritance

```python
@runtime_checkable
class HasArea(Protocol):
    def area(self) -> float: ...

class Circle:
    def area(self):
        return 3.14159 * self.radius ** 2

class Square:
    def area(self):
        return self.side ** 2
```

`Circle.__bases__` is also just `(object,)` — like `Honker`, `Circle` and `Square` share no base class with each other or with `HasArea` at all. `total_area(shapes)` works on a mixed list of both regardless, because it only ever calls `.area()` — ordinary duck typing, same as every example since Chapter 1.

```python
isinstance(Circle(2), HasArea)   # True
isinstance(42, HasArea)            # False
```

Normally a `Protocol` is purely a *static*-analysis tool (what mypy/Pyright check, not what `isinstance()` checks) — but `@runtime_checkable` specifically opts this one into also supporting `isinstance()` at runtime. Unlike `Duck.register(Honker)` from Exercise 3, **no registration step happened here at all** — `isinstance` is checking `Circle`/`42` directly against the *shape* `HasArea` describes (does this object have an `area` method?), live, at the moment of the check. `Circle`/`Square` pass because they both happen to define `area`; `42` fails because `int` has no such method. This is the cleanest illustration of the difference from ABCs: ABCs need an explicit step (inheritance, or `.register()`) to establish the relationship; `Protocol` needs nothing but the right method existing.

## `main()`

Calls the four exercise functions in order with separating headers/blank lines — nothing new syntactically.
