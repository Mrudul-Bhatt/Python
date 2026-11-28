## Chapter 24: Class Metaprogramming

The last chapter of the book. **Class metaprogramming** means writing code that creates or customizes *classes* while the program runs. Chapter 22 customized attribute access on instances, and Chapter 23's descriptors customized individual attributes. This chapter goes one level up, to the class itself.

The book's running example is `Checked`: you declare fields with type hints, and a `Field` descriptor (Chapter 23) is installed for each one automatically, converting values on every assignment. That's a small, hand-built Pydantic. The chapter builds it three ways, from least to most powerful: `__init_subclass__`, a class decorator, and a metaclass. The advice it repeats throughout is to **use the least powerful tool that does the job**.

Tim Peters' line, quoted in the book: *"Metaclasses are deeper magic than 99% of users should ever worry about. If you wonder whether you need them, you don't."*

(Section titles are from memory of the 2nd edition — double-check against your copy if one looks off.)

### Classes are objects, and `type` is the class of classes

A `class` statement creates an ordinary object, which you can store in a dict, pass to a function, or call later. The class of that object is `type`:

```python
class Dog: ...
type(Dog)              # <class 'type'>
isinstance(Dog, type)  # True
```

`type` is the class of every class, including itself (`type(type) is type`), and it is also a subclass of `object`. A **metaclass** is any class whose instances are classes, and `type` is the default one. You've already used two others without noticing: `abc.ABC` is built by `ABCMeta` (Chapter 13), and `enum.Enum` by `EnumType` (named `EnumMeta` before Python 3.11).

**C# comparison:** C#'s `System.Type` is reflection metadata *about* a type. A Python class object *is* the type: you call it to make instances, and you can add or replace its attributes at runtime.

### Class factories: `type(name, bases, namespace)`

With one argument, `type(x)` returns `x`'s class. With three, it **builds a new class**:

```python
Dog = type("Dog", (object,), {"legs": 4, "bark": bark})
# equivalent to:
class Dog:
    legs = 4
    bark = bark
```

That makes a **class factory** possible: a function that builds and returns a class. `collections.namedtuple` is the standard example, and exercise 2's `record_factory("Dog", "name weight owner")` is a small version of it, with `__slots__`, `__init__`, `__iter__` and `__repr__` assembled into the namespace dict.

**The cost:** a class built at runtime is invisible to static checkers. mypy can't know that `Dog` has a `weight` field, because the names are only strings until the code runs. This is why `typing.NamedTuple` and `@dataclass` exist, and why mypy has special support for them. **C# comparison:** the runtime equivalent is `System.Reflection.Emit.TypeBuilder`, which is rarely used. Generating types is normally done at compile time with source generators.

### `__init_subclass__`: a hook on the parent class

Define `__init_subclass__` on a base class, and Python calls it **every time a subclass is created**, with the new subclass as its argument. It is implicitly a classmethod.

```python
class Checked:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name, constructor in get_type_hints(cls).items():
            setattr(cls, name, Field(name, constructor))

class Movie(Checked):
    title: str
    year: int
    box_office: float
```

When the `class Movie` statement runs, `Checked.__init_subclass__(Movie)` reads Movie's type hints (Chapter 15's `get_type_hints`) and installs a `Field` descriptor for each name. `Field.__set__` calls the hint as a converter, so `int("1999")` turns `"1999"` into `1999` and `float(137)` turns `137` into `137.0`. A value that can't be converted raises `TypeError`. Some details:

- **`Field` has no `__get__`.** Reading `movie.year` falls through to the instance `__dict__`, where `__set__` stored the value. Chapter 23's lookup rules make that work.
- **`Field` takes its name as an argument instead of using `__set_name__`.** Python only calls `__set_name__` for descriptors that are in the class body when the class is created. A descriptor added later with `setattr` never gets the call.
- **It converts, it doesn't validate strictly.** `Movie(title=42)` stores `'42'`, because `str(42)` succeeds. Pydantic does the same kind of work with much stricter, configurable rules, which is part of what the capstone covers.
- **Class keyword arguments reach it.** `class Movie(Checked, strict=True)` passes `strict=True` to `__init_subclass__`. Always forward the rest with `super().__init_subclass__(**kwargs)`, so other classes in the MRO get theirs.

Because it lives on the parent, `__init_subclass__` runs again for **every** subclass, including subclasses of subclasses (exercise 5's `Remake(Movie)`). **C# comparison:** there's no direct equivalent. A static constructor runs once per type, lazily, before first use, and a base class's static constructor doesn't run per derived class.

### Class decorators

A class decorator is a function that takes the finished class and returns a class, usually the same one, modified:

```python
def checked(cls):
    for name, constructor in get_type_hints(cls).items():
        setattr(cls, name, Field(name, constructor))
    cls.__init__ = _checked_init
    cls.__repr__ = _checked_repr
    return cls

@checked
class Book:
    title: str
    pages: int
```

This is the same mechanism as `@dataclass`, which reads the annotations and then adds `__init__`, `__repr__` and `__eq__`. The decorator can also return a completely different object, since `@checked` just means `Book = checked(Book)`.

**The key difference from `__init_subclass__`:** a decorator runs **once, on the class it decorates**. Subclasses inherit what it added, but it never runs for them. In exercise 5, `Ebook(Book)` adds a `size_mb: float` hint, and nothing installs a `Field` for it, so `size_mb="big"` is stored unchecked. With `__init_subclass__`, the matching `Remake(Movie)` does get its new field checked.

**C# comparison:** `@checked` looks like a C# attribute (`[Serializable]`), but the two work in opposite ways. A C# attribute is **passive metadata**, which does nothing until some other code reads it through reflection. A Python decorator is **active code** that runs when the class is defined and changes the class right then. The closest active C# tool is a source generator.

### What happens when: import time vs. runtime

**Import time** means when a module's top-level code first runs. Every `class` statement in the module runs then, from top to bottom, including the class body, `__set_name__`, `__init_subclass__`, metaclass hooks, and class decorators. Function and method *bodies* don't run until called. For one class statement, exercise 3's log shows this exact order:

1. `Metaclass.__prepare__` creates the namespace dict the body will run in.
2. **The class body** runs top to bottom, filling that namespace.
3. `Metaclass.__new__` calls `type.__new__`, which creates the class object and then, *inside* `type.__new__`:
4. calls `__set_name__` on each descriptor in the namespace, then
5. calls the parent's `__init_subclass__`.
6. `Metaclass.__new__` gets the finished class back.
7. `Metaclass.__init__` runs.
8. **Class decorators** run last, on the fully built class.

Methods defined in the body run only when called, after all of the above.

Two practical consequences. Importing a module runs all of this, so heavy work in class bodies or decorators slows every import and can have side effects. And a decorator always sees the *finished* class, while `__set_name__` and `__init_subclass__` run while the class is still being assembled.

**C# comparison:** C# types are compiled, and static initialization happens lazily on first use. Python has no compile step for classes, so a class doesn't exist until its module's code has run.

### Metaclasses

A metaclass is the class of a class. You choose one with `class Foo(metaclass=Meta)` and usually write it by subclassing `type`. The hooks run while the class is being built:

```python
class SlotsMeta(type):
    def __new__(mcls, name, bases, namespace, **kwargs):
        namespace["__slots__"] = tuple(namespace.get("__annotations__", {}))
        return super().__new__(mcls, name, bases, namespace, **kwargs)
```

- **`__prepare__(name, bases)`** returns the mapping that the class body runs in.
- **`__new__(mcls, name, bases, namespace)`** builds the class. It can edit the namespace *before* the class exists.
- **`__init__(cls, name, bases, namespace)`** runs after the class is built.
- **`__call__`** runs when you call the *class* to make an instance (`Foo()`), so it controls instance creation. A singleton metaclass overrides it to return the same instance every time.

**What only a metaclass can do.** Most uses of metaclasses now have simpler alternatives, but three things still need one:

- **Configure `__slots__`.** Slots are processed by `type.__new__` while the class is created. A metaclass's `__new__` can add them first. `__init_subclass__` runs too late: in exercise 6, `Point2.__slots__` is set, but instances still have a `__dict__` and accept any attribute.
- **Replace the class-body namespace with `__prepare__`.** Exercise 7 returns a dict that rejects duplicate names, so defining `speak()` twice in one class body raises instead of the second silently replacing the first. **C# comparison:** that's an ordinary compile error in C# (CS0102); Python needs a metaclass to catch it.
- **Control instance creation** through the metaclass's `__call__`.

**Metaclasses are inherited.** Every subclass of a class with metaclass `M` is also built by `M`. That's why defining `Base(metaclass=LoggingMeta)` in exercise 3 made `Demo(Base)` trigger the metaclass hooks.

**One metaclass per class.** If a class's bases have unrelated metaclasses, Python can't pick one and raises `TypeError: metaclass conflict` (exercise 7). This happens in real code, for example mixing `abc.ABC` (`ABCMeta`) into a class whose base uses a framework's metaclass. The fix is a combined metaclass, `class Combined(MetaA, MetaB): pass`, passed explicitly. This cost of metaclasses lands on *other* people's code, and it's one reason the book says metaclasses should be an implementation detail of a library, never something users of the library must think about.

### Modern features that replaced most metaclasses

Several Python 3 additions took over jobs that used to require a metaclass:

- **`__init_subclass__`** (3.6) handles customizing every subclass.
- **`__set_name__`** (3.6) lets a descriptor learn its attribute name (Chapter 23).
- **`__class_getitem__`** (3.7) supports `MyClass[int]` subscription, which is how generics work (Chapter 15).
- **Insertion-ordered `dict`** (guaranteed in 3.7) means the class namespace already keeps definition order. Older code used `__prepare__` to return an `OrderedDict` for that.

### Where you'll see this

- **Metaclasses:** `abc.ABC`, `enum.Enum`, Django's `Model`, Pydantic's `BaseModel`.
- **Class decorators:** `@dataclass`, `@functools.total_ordering` (Chapter 16).
- **`__init_subclass__`:** plugin registries and frameworks that configure each subclass.

The capstone's Pydantic models use this chapter's declaration style: type-hinted class attributes that the library turns into validation, done by its own metaclass.

### When to reach for which

| Need | Use |
|---|---|
| Customize one class | A class decorator |
| Customize every subclass of a base, automatically | `__init_subclass__` |
| Build a class from data at runtime | `type(name, bases, namespace)` in a factory function |
| `__slots__`, a custom class-body namespace, or control over instance creation | A metaclass |

### Takeaways

- Classes are objects, and `type` is their class. `type(name, bases, namespace)` builds a class at runtime, at the price of static checkers not seeing it.
- `__init_subclass__` runs for every subclass. A class decorator runs once, for one class. Both are simpler than a metaclass and cover most needs.
- Class creation follows a fixed order: `__prepare__`, the body, `type.__new__` (with `__set_name__` and then `__init_subclass__`), the metaclass's `__init__`, then decorators. All of it runs at import time.
- Metaclasses are still needed for `__slots__`, `__prepare__`, and instance-creation control. They are inherited, and a class can have only one, so keep them hidden inside libraries.
