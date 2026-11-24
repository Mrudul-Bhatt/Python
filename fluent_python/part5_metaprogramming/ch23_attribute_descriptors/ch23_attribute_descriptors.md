## Chapter 23: Attribute Descriptors

Chapter 22 ended with a property factory that needed each name typed twice (`weight = quantity("weight")`), and with an unexplained rule: a property beats an entry in the object's `__dict__`, but `cached_property` loses to one. Descriptors are the mechanism behind both. They also explain how `self` gets passed to methods, which the syntax-foundations classes topic promised back at the start.

### What a descriptor is

A **descriptor** is any object whose class defines at least one of `__get__`, `__set__` or `__delete__`, and which is stored as a **class attribute** of another class. When you read, assign or delete that attribute through an instance, Python calls the descriptor's method instead of touching the instance directly.

`property` is a descriptor. So is `cached_property`. And so is every plain function defined in a class body, which is the surprising one.

### `Quantity`: the property factory, rebuilt as a descriptor

```python
class Quantity:
    def __set_name__(self, owner, name):
        self.storage_name = name   # Python tells the descriptor which name it was given

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.storage_name} must be > 0")
        instance.__dict__[self.storage_name] = value

class LineItem:
    weight = Quantity()
    price = Quantity()

    def __init__(self, description, weight, price):
        self.description = description
        self.weight = weight     # calls Quantity.__set__
        self.price = price
```

When Python creates the `LineItem` class, it calls `__set_name__` on each descriptor with the attribute name it was assigned to. So the `Quantity` stored as `weight` learns its own name is `"weight"`. That removes Chapter 22's duplication: you write `weight = Quantity()`, not `weight = quantity("weight")`.

`item.weight = 5` becomes `LineItem.weight.__set__(item, 5)`. The descriptor validates the value, then stores it in the instance's `__dict__` under the same name.

**Why there's no `__get__`:** reading `item.weight` finds no `__get__` on the descriptor, so Python falls back to the instance's `__dict__`, where `__set__` put the value. Reads go straight to the stored value with no extra method call.

A few terms the book uses, using this example:

| Term | In the example |
|---|---|
| descriptor class | `Quantity` |
| managed class | `LineItem` |
| descriptor instance | the `Quantity()` object stored as `LineItem.weight` |
| managed instance | `item`, a `LineItem` object |
| storage attribute | `item.__dict__["weight"]`, where the actual value lives |

### Data descriptors vs. non-data descriptors

This explains Chapter 22's Exercise 6.

- A **data descriptor** (the book calls it "overriding") defines `__set__` or `__delete__`. Assignments **always** go through it, even if the instance's `__dict__` has an entry with the same name. If it also has `__get__`, reads go through it too. `property` is a data descriptor, which is why `item.weight` returned `3` even after `-5` was written straight into `item.__dict__`.
- A **non-data descriptor** ("non-overriding") defines only `__get__`. If the instance's `__dict__` has an entry with the same name, that entry wins on reads, and the descriptor is ignored. `cached_property` is one. It runs once, stores its result in the instance's `__dict__`, and from then on that stored value hides it. That's the whole caching trick.

| Defines | Kind | Instance `__dict__` entry with the same name |
|---|---|---|
| `__get__` and `__set__` | data | ignored; the descriptor wins |
| `__get__` only | non-data | wins on reads |

### Methods are descriptors: how `self` gets passed

```python
class Dog:
    def bark(self):
        return f"{self.name} says woof"

rex = Dog()
rex.name = "Rex"

Dog.bark          # <function Dog.bark>: the plain function
rex.bark          # <bound method Dog.bark of <Dog object>>: a bound method
```

A function defined in a class body is a non-data descriptor: functions have a `__get__` method. Reading `rex.bark` calls `Dog.bark.__get__(rex, Dog)`, which returns a **bound method**, an object that remembers `rex` and passes it as `self` when called. That's the whole mechanism behind the "Python passes `self` automatically" rule from the syntax-foundations classes topic.

Because functions are *non-data* descriptors, an instance attribute with the same name hides the method for that one instance (`rex.bark = lambda: "quiet"`). Special methods such as `__repr__` are the exception: Python looks them up on the class, not the instance, so you can't override them per instance.

**C# comparison:** a bound method is much like a C# delegate created from an instance method (`Func<string> f = rex.Bark;`). The delegate stores its target object in `Delegate.Target`, and a bound method stores it as `__self__`.

### Read-only descriptors

To make an attribute read-only through a descriptor, define `__set__` and have it raise `AttributeError`. Leaving `__set__` out doesn't work: without it the descriptor is non-data, so `obj.x = 5` would just store a value in the instance's `__dict__`, which would then hide the descriptor.

### A reusable validation hierarchy (Chapters 13 and 14 combined)

The book finishes with an abstract base descriptor that handles storage and leaves the check to subclasses:

```python
import abc

class Validated(abc.ABC):
    def __set_name__(self, owner, name):
        self.storage_name = name

    def __set__(self, instance, value):
        value = self.validate(self.storage_name, value)
        instance.__dict__[self.storage_name] = value

    @abc.abstractmethod
    def validate(self, name, value):
        """Return the validated value or raise ValueError."""

class Quantity(Validated):
    def validate(self, name, value):
        if value <= 0:
            raise ValueError(f"{name} must be > 0")
        return value

class NonBlank(Validated):
    def validate(self, name, value):
        value = value.strip()
        if not value:
            raise ValueError(f"{name} cannot be blank")
        return value

class LineItem:
    description = NonBlank()
    weight = Quantity()
    price = Quantity()
```

`Validated.__set__` is a **template method**: it fixes the steps (validate, then store) and leaves one step for subclasses to fill in. `validate` can also *change* the value (here, stripping whitespace) before it's stored. The ABC from Chapter 13 makes forgetting `validate` an error at construction time, and Chapter 14's inheritance shares the storage logic.

**C# comparison:** C# has no direct equivalent. The nearest is data-annotation attributes such as `[Range(1, int.MaxValue)]` or `[Required]` on properties. Those are metadata that a separate validator checks when asked. A Python descriptor runs on every assignment, so an invalid value can never be stored at all.

### Where you'll see this pattern again

Model fields in ORMs such as Django and SQLAlchemy are implemented with descriptors. The declaration style, attributes declared on the class body that control how each instance behaves, is also what you'll see in Pydantic models in the capstone, even where the underlying mechanism differs.

### When to reach for which

- One validated attribute in one class: use `@property` (Chapter 22).
- The same validation repeated across several attributes or classes: write a descriptor.
- A value computed once and then reused: `cached_property`, or a hand-written non-data descriptor.
