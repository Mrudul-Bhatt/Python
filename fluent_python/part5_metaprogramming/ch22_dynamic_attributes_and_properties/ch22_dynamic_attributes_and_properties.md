## Chapter 22: Dynamic Attributes and Properties

This is the first chapter of Part V (Metaprogramming), meaning code that controls how *other* code behaves, in this case how attribute access itself works. You've already seen pieces of it: Chapter 11's read-only `@property` and Chapter 12's `__getattr__`/`__setattr__`. This chapter finishes `@property` (setters, caching, building properties with a function) and gives the full picture of how Python looks up an attribute.

### Dynamic attributes: treating JSON keys as attributes

The book's opening example wraps nested JSON so you can write `feed.Schedule.speakers` instead of `feed["Schedule"]["speakers"]`:

```python
from collections import abc
import keyword

class FrozenJSON:
    def __new__(cls, arg):
        if isinstance(arg, abc.Mapping):
            return super().__new__(cls)          # a dict -> build a FrozenJSON
        elif isinstance(arg, abc.MutableSequence):
            return [cls(item) for item in arg]   # a list -> list of wrapped items
        else:
            return arg                           # anything else -> return it as-is

    def __init__(self, mapping):
        self.__data = {}
        for key, value in mapping.items():
            if keyword.iskeyword(key):
                key += "_"                        # "class" -> "class_", so it's usable
            self.__data[key] = value

    def __getattr__(self, name):
        try:
            return getattr(self.__data, name)     # dict methods like .keys() still work
        except AttributeError:
            return FrozenJSON(self.__data[name])  # otherwise, look up the key and wrap it
```

`__getattr__` works exactly as in Chapter 12: Python calls it only when normal attribute lookup fails. Every time you go one level deeper, the returned value is wrapped in another `FrozenJSON`, so `feed.Schedule.speakers` works at any depth. Keys that are Python keywords get a trailing underscore, because `event.class` is a syntax error while `event.class_` is fine.

**C# comparison:** this is what `dynamic` with `ExpandoObject`, or a `DynamicObject` overriding `TryGetMember`, does in C#. Python needs no special type for it: any class with `__getattr__` behaves this way.

### `__new__` vs. `__init__`: Python splits construction into two steps

`FrozenJSON` uses `__new__` because it sometimes needs to return something that isn't a `FrozenJSON` at all, such as a plain `list` or a number.

- **`__new__(cls, ...)`** creates and returns the object. It runs first and receives the class (`cls`), similar to a classmethod.
- **`__init__(self, ...)`** fills in the object `__new__` returned.

If `__new__` returns an instance of the class, Python then calls `__init__` on it. If it returns anything else, `__init__` is skipped entirely. That's how `FrozenJSON([1, 2])` can hand back a plain list.

**C# comparison:** a C# constructor does both steps in one and must always return an instance of its own class. Python's `__new__` can return any type, which in C# you could only do with a static factory method. You'll rarely override `__new__`, but now you know what it's for.

### Properties with setters: validation on assignment

Chapter 11's `@property` was read-only. Adding a setter lets you validate every assignment:

```python
class LineItem:
    def __init__(self, description, weight, price):
        self.description = description
        self.weight = weight      # this line goes through the setter below
        self.price = price

    @property
    def weight(self):
        return self.__weight

    @weight.setter
    def weight(self, value):
        if value <= 0:
            raise ValueError("weight must be > 0")
        self.__weight = value
```

`@weight.setter` attaches a second method to the existing `weight` property. Every `item.weight = ...` now passes through that check, including the assignment inside `__init__`. That matters because invalid values get rejected even at construction time.

**C# comparison:** this is almost exactly a C# property with `get` and `set` accessors, where `set` validates `value` and writes a private backing field. `self.__weight` plays the role of that backing field.

### `property` is a class, and the decorator is shorthand

```python
weight = property(get_weight, set_weight)   # same result as the decorator form
```

`property(fget, fset, fdel, doc)` builds a property object directly. The `@property` / `@x.setter` form is a more readable way of producing the same object.

### Property factories: avoiding the same validation twice

If `price` needs the same `> 0` check as `weight`, copying the getter/setter pair is tedious. Instead, write a function that *returns* a property:

```python
def quantity(storage_name):
    def getter(instance):
        return instance.__dict__[storage_name]

    def setter(instance, value):
        if value <= 0:
            raise ValueError(f"{storage_name} must be > 0")
        instance.__dict__[storage_name] = value

    return property(getter, setter)

class LineItem:
    weight = quantity("weight")
    price = quantity("price")
```

`getter` and `setter` are closures (Chapter 9) that remember `storage_name`. Each call to `quantity()` builds a separate property with its own validation. The values are stored directly in `instance.__dict__` under the same name, and this works without the property calling itself recursively (explained in the next section). The one awkward part is having to type each name twice (`weight = quantity("weight")`). Chapter 23's descriptors remove that duplication.

### `functools.cached_property`: compute once, then reuse

```python
from functools import cached_property

class Report:
    @cached_property
    def summary(self):
        print("computing...")      # runs only on the first access
        return expensive_calculation()
```

The first time you read `report.summary`, the method runs and its result is stored in the instance's `__dict__` under the name `summary`. Every later read finds that stored value directly, and the method never runs again. **C# comparison:** this is the lazily-initialized backing field you'd normally build with `Lazy<T>`.

### Why a property beats an instance attribute with the same name

```python
item.__dict__["weight"] = -5   # write directly into the instance's own storage
item.weight                    # still goes through the property getter, not -5
```

When you read an attribute, Python normally checks the instance's own `__dict__` first. A property is the exception: because it's defined on the class and has a setter, it takes priority over an instance entry with the same name. That's why the property factory above can safely store values under the same name. The details (properties are "data descriptors") are the subject of Chapter 23.

### The full attribute-access toolkit

You've met most of these already. Here they all are in one place:

| Tool | What it does |
|---|---|
| `getattr(obj, "name", default)` | Reads an attribute whose name is in a string |
| `setattr(obj, "name", value)` | Assigns an attribute by string name |
| `hasattr(obj, "name")` | Checks whether reading it would succeed |
| `delattr(obj, "name")` | Deletes an attribute by string name |
| `vars(obj)` | Returns the instance's `__dict__` |
| `dir(obj)` | Lists available attribute names |
| `__getattr__` | Runs only when normal lookup **fails** (Chapter 12) |
| `__getattribute__` | Runs on **every** lookup. Rarely worth overriding, because it's easy to cause infinite recursion |
| `__setattr__` | Runs on **every** assignment (Chapter 12's defense against shadow attributes) |
| `__delattr__` | Runs on every `del obj.name` |

**C# comparison:** `getattr(obj, "name")` does what reflection does in C# (`GetType().GetProperty("name").GetValue(obj)`). In C#, reflection is heavyweight and usually avoided. In Python, `getattr`/`setattr` are ordinary, everyday tools, which is a big part of why Python metaprogramming feels so much lighter.
