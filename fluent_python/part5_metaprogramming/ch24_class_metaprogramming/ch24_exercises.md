# Ch24 — Explanation of `ch24_exercises.py`

Companion notes to [ch24_exercises.py](ch24_exercises.py) (Fluent Python Part V, Chapter 24 exercises). See [ch24_class_metaprogramming.md](ch24_class_metaprogramming.md) for the chapter lesson these build on.

## Exercise 1 — classes are objects, and `type` is the class of classes

```python
DogToo = type("DogToo", (object,), {"legs": 4, "__init__": init, "bark": bark})
```

`Dog` comes from a normal `class` statement and `DogToo` from calling `type` with a name, a tuple of bases, and a namespace dict. They behave the same: both bark `Rex says Woof`, `DogToo.legs` is `4`, and `type(...)` of each is `type`. `isinstance(Dog, type)` is `True`, because a class is an instance of `type`. The `registry` dict holds classes as values, and `registry["dog_too"]("Fido")` calls one to make an instance, the same as any other object.

The next line shows where the chain ends: `type(type)` is `type`, `type.__bases__` is `(object,)`, and `type(object)` is `type`. `type` is its own class and a subclass of `object`, and `object` is an instance of `type`. The last line shows two metaclasses you've already used: `abc.ABC` is built by `ABCMeta` (Chapter 13) and `enum.Enum` by `EnumType`.

## Exercise 2 — a class factory

```python
def record_factory(cls_name, field_names):
    ...
    cls_attrs = {"__slots__": slots, "__init__": __init__, "__iter__": __iter__, "__repr__": __repr__}
    return type(cls_name, (object,), cls_attrs)
```

`record_factory("Dog", "name weight owner")` returns a brand-new class, built at runtime from a string of field names. `Dog("Rex", 30, owner="Bob")` accepts positional and keyword arguments (`__init__` zips positionals with `__slots__`, then applies the keywords), and prints as `Dog(name='Rex', weight=30, owner='Bob')`. Unpacking `name, weight, _ = rex` works because the factory added `__iter__`. Fields can be reassigned (`rex.weight = 32`), but `rex.age = 3` raises `AttributeError`, because the class has `__slots__` and no `__dict__`. Field names are checked with `str.isidentifier()`, so `"2fast"` raises `ValueError`.

This is how `collections.namedtuple` works, and it shows the cost of building classes this way: a type checker can't see `weight` on `Dog`, since the field names are just a string until the code runs.

## Exercise 3 — what runs when

```python
@logging_decorator
class Demo(Base):            # Base uses metaclass=LoggingMeta
    attr = LoggingDescriptor()
    def method(self): ...
```

Each hook appends a line to `order_log`, so the printed log is the real order rather than a description of it.

The first block was recorded at **import time**, when the module's own `class Base(metaclass=LoggingMeta)` statement ran: `__prepare__`, `__new__` before and after `type.__new__`, then `__init__`. Base has no parent with an `__init_subclass__` and no descriptors, so those steps are absent.

The second block is for `Demo`:

1. `__prepare__` creates the namespace dict.
2. The **class body** runs. This is where `attr = LoggingDescriptor()` is evaluated.
3. `LoggingMeta.__new__` calls `type.__new__`, and inside that call:
4. `__set_name__` runs on the descriptor (`Demo.attr`),
5. then `Base.__init_subclass__(Demo)`.
6. `type.__new__` returns the finished class to `LoggingMeta.__new__`.
7. `LoggingMeta.__init__` runs.
8. The **class decorator** runs last.
9. The class statement is complete.
10. `Demo.method` only runs when it's called, after everything else.

`Demo` never names `LoggingMeta`. It gets the metaclass by inheriting from `Base`, because metaclasses are inherited.

## Exercise 4 — `__init_subclass__`: `Checked`

```python
class Checked:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name, constructor in cls._fields().items():
            setattr(cls, name, Field(name, constructor))

class Movie(Checked):
    title: str
    year: int
    box_office: float
```

When `class Movie(Checked)` runs, `__init_subclass__` turns each type hint into a `Field` descriptor. `vars(Movie)['year']` is a `Field`, which proves it. `Field.__set__` calls the hint as a converter:

- `box_office=137` is stored as `137.0`, by `float(137)`.
- `Movie(title='Up')` fills the missing fields with each type's empty value: `year=0`, `box_office=0.0`. A missing argument arrives as `...` (Ellipsis), which `Field.__set__` treats as "call the type with no arguments".
- `movie.year = '1999'` stores the int `1999`. The descriptor runs on **every assignment**, not only in `__init__`.
- `year='nineteen'` raises `TypeError: 'nineteen' is not compatible with year:int`, because `int('nineteen')` fails.
- `director='Coppola'` raises `AttributeError`, because `Checked.__init__` rejects keywords that aren't fields.
- `Movie(title=42).title` is `'42'`. `str(42)` succeeds, so the value is converted, not rejected. This is conversion, not strict validation.

`Field` has no `__get__`, so reading `movie.year` falls through to the instance `__dict__` (Chapter 23's lookup rules). It also takes its name in `__init__` rather than using `__set_name__`, because it's added with `setattr` after the class exists, and Python only calls `__set_name__` during class creation.

## Exercise 5 — a class decorator, and why subclasses differ

```python
@checked
class Book:
    title: str
    pages: int

class Ebook(Book):     # not decorated
    size_mb: float

class Remake(Movie):   # Movie is a Checked subclass
    director: str
```

`@checked` does `Checked`'s job as a decorator: it installs `Field`s and adds `__init__` and `__repr__`. `Book(title='Dune', pages='412')` stores `pages=412`, and `pages='many'` raises `TypeError`.

The difference shows up in subclasses. The decorator ran once, on `Book`, so it never sees `Ebook`'s new `size_mb` hint. `'size_mb' has a Field on Ebook` is `False`, and `size_mb='big'` is stored as the string `'big'`, unchecked. The inherited `_checked_init` still assigns it, but with no `Field` there, nothing converts it. `Remake(Movie)` is the opposite case: `__init_subclass__` runs again for the new subclass, so `director` gets a `Field` (`True`) and `director=7` is converted to `'7'`.

## Exercise 6 — a metaclass can set `__slots__`; `__init_subclass__` can't

```python
class SlotsMeta(type):
    def __new__(mcls, name, bases, namespace, **kwargs):
        namespace["__slots__"] = tuple(namespace.get("__annotations__", {}))
        return super().__new__(mcls, name, bases, namespace, **kwargs)
```

`SlotsMeta.__new__` edits the namespace **before** calling `type.__new__`, so `Point` is created with `__slots__ = ('x', 'y')`. Its instances have no `__dict__`, and `p.z = 3` raises `AttributeError`.

`TriesSlots` attempts the same thing from `__init_subclass__`. `Point2.__slots__` does come out as `('x', 'y')`, but only as an ordinary class attribute that nothing reads. Slots are processed inside `type.__new__`, and `__init_subclass__` runs after that. So `Point2` instances still have a `__dict__`, and `p2.z = 3` works.

## Exercise 7 — `__prepare__`, and the one-metaclass limit

```python
class NoDuplicatesMeta(type):
    @classmethod
    def __prepare__(mcls, name, bases, **kwargs):
        return NoDuplicatesDict()     # raises on a repeated non-dunder key
```

In a plain class, defining `speak()` twice is legal and silent: the second definition replaces the first, so `Normal().speak()` returns `'second'`. Under `NoDuplicatesMeta`, `__prepare__` makes the class body run inside a `NoDuplicatesDict`, so the second `def speak` raises `AttributeError: duplicate attribute 'speak' in class body` while the class is still being defined. No other hook can do this, because nothing else runs *during* the class body. (Dunder keys are exempt, since Python itself sets `__module__` and `__qualname__` in the namespace. `__new__` converts the namespace back to a plain `dict` before building the class.)

Last, `class C(A, B)` where `A` uses `MetaA` and `B` uses `MetaB` raises `TypeError: metaclass conflict`. Python needs one metaclass for `C` and can't choose between two unrelated ones. The fix is a metaclass that inherits from both (`class MetaAB(MetaA, MetaB)`), passed explicitly as `class C(A, B, metaclass=MetaAB)`. This is one of the few metaprogramming mistakes mypy catches before the code runs, which is why that line carries a `# type: ignore[metaclass]`.

## `main()`

Runs the seven exercise functions in order, with a header before each and a blank line after. Same pattern as Chapters 22–23.
