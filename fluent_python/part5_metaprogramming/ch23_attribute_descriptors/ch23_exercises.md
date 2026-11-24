# Ch23 — Explanation of `ch23_exercises.py`

Companion notes to [ch23_exercises.py](ch23_exercises.py) (Fluent Python Part V, Chapter 23 exercises). See [ch23_attribute_descriptors.md](ch23_attribute_descriptors.md) for the chapter lesson these build on.

## Exercise 1 — a `Quantity` descriptor using `__set_name__`

```python
class LineItem:
    weight = Quantity()
    price = Quantity()
```

Neither line passes a name, yet `LineItem.weight.storage_name` is `"weight"` and `LineItem.price.storage_name` is `"price"`. When Python finished building the `LineItem` class, it called `__set_name__(LineItem, "weight")` on the first descriptor and `__set_name__(LineItem, "price")` on the second. That's how each one knows which name it is managing, and why the error messages name the right field.

`self.weight = weight` inside `__init__` calls `Quantity.__set__`, so an invalid value fails at construction (`LineItem("pear", 1, -3)`) just as it does on a later assignment (`item.weight = 0`).

`vars(item)` shows the values stored under the plain names `weight` and `price`. Reading `item.weight` works without any `__get__`: the descriptor has none, so Python reads the stored value straight from the instance's `__dict__`.

`type(LineItem.weight)` is `Quantity`. Reading the attribute on the class itself, with no instance involved, returns the descriptor object. That's how the next two lines could reach `storage_name` on it.

## Exercise 2 — data vs. non-data descriptors

Both descriptors return a fixed string from `__get__`. The difference is that `DataDescriptor` also defines `__set__`.

**Before** the instance has entries with those names, both reads go through `__get__`.

**After** writing `"instance value"` straight into `d.__dict__` under both names:

- `d.data` still returns `from DataDescriptor.__get__`. A data descriptor ignores the instance entry.
- `d.nondata` returns `instance value`. A non-data descriptor is hidden by an instance entry with the same name.

**Assigning 42 to both:**

- `d.data = 42` called `__set__` (see `d.log`), and `d.__dict__["data"]` still holds `'instance value'`. Normal storage never happened, because a data descriptor intercepts every assignment.
- `d.nondata = 42` had no `__set__` to call, so Python stored `42` directly in `d.__dict__`.

That's the whole difference in one place. It's why a property ignored the `-5` in Chapter 22's Exercise 6, and why `cached_property` gave way to a stored value.

## Exercise 3 — methods are non-data descriptors

```
type(Dog.bark): function
type(rex.bark): method
```

The same attribute gives two different objects depending on how you reach it. Read through the class, you get the plain function. Read through an instance, the function's `__get__` runs and returns a **bound method**. `rex.bark.__self__ is rex` shows the bound method holds the instance, and `rex.bark.__func__ is Dog.bark` shows it wraps the original function.

`Dog.bark.__get__(rex, Dog)()` does by hand what `rex.bark()` does automatically. `Dog.bark(rex)` skips binding and passes `self` explicitly. All three print `Rex says woof`. This is the mechanism behind "Python passes `self` for you."

Because functions are non-data descriptors, `rex.bark = lambda: ...` stores an entry in `rex.__dict__` that hides the method for `rex` only. `Dog("Fido").bark()` still works normally.

`rex.__repr__ = lambda: "custom repr"` has no effect on `repr(rex)`, which still prints `Dog('Rex')`. Python looks special methods up on the class, never on the instance, so they can't be overridden one object at a time.

## Exercise 4 — read-only descriptors need `__set__`

`Constant` defines only `__get__`, so it's non-data. `s.loose_version = "hacked"` raised nothing. It just put `'hacked'` into `s.__dict__` (`vars(s)` shows it), and that entry now hides the descriptor. The "constant" was overwritten without any error.

`ReadOnlyConstant` adds a `__set__` that raises `AttributeError`. That makes it a data descriptor, so every assignment goes through `__set__` and fails, and the value stays `1.0`. A descriptor's `__set__` is the only reliable place to reject writes. Leaving `__set__` out allows them.

`property` works the same way. It always defines `__set__`, even when you give it no setter, in which case `__set__` raises. That's why a getter-only property, like Chapter 11's `Vector2d.x`, is read-only.

`if instance is None: return self` handles reading the attribute on the class (`Settings.strict_version`). In that case `__get__` receives `None` as the instance, and returning the descriptor itself is the usual convention. That's why `type(Settings.strict_version)` is `ReadOnlyConstant`.

## Exercise 5 — a reusable validation hierarchy

```python
class Product:
    description = NonBlank()
    weight = Positive()
    price = Positive()
```

`Validated.__set__` contains the steps every validated attribute shares: call `validate`, then store the result. Subclasses only supply `validate`. This is the template method pattern, with an ABC (Chapter 13) and inheritance (Chapter 14) working together.

`validate` returns the value that gets stored, so it can change it as well as check it. `"  coffee beans  "` was stored as `'coffee beans'` because `NonBlank.validate` stripped it.

`Product("   ", 1, 12)` fails because a string that's only spaces becomes empty after stripping. `Product("tea", 1, 0)` fails on `price`, with the message naming the right field thanks to `__set_name__`.

`Broken()` raises `TypeError: Can't instantiate abstract class Broken with abstract method validate`. A subclass that forgets `validate` can't be created at all, so it can never be put on a class and silently skip validation.

## Exercise 6 — classifying the attributes you've used all book

```python
def descriptor_kind(obj):
    cls = type(obj)
    if hasattr(cls, "__set__") or hasattr(cls, "__delete__"):
        return "data descriptor"
    if hasattr(cls, "__get__"):
        return "non-data descriptor"
    return "not a descriptor"
```

`vars(Sample)[name]` fetches each raw class attribute *without* triggering its `__get__`. A normal `Sample.prop` read would run the descriptor and give you its result instead of the descriptor itself. The checks look at `type(obj)` because Python looks for these methods on the descriptor's class, the same rule as for special methods in Exercise 3.

| Attribute | Type | Kind |
|---|---|---|
| `plain_value` | `int` | not a descriptor |
| `weight` | `Quantity` | data descriptor, from `__set__` alone with no `__get__` |
| `prop` | `property` | data descriptor |
| `cached` | `cached_property` | non-data descriptor |
| `method` | `function` | non-data descriptor |
| `cmethod` | `classmethod` | non-data descriptor |
| `smethod` | `staticmethod` | non-data descriptor |

Almost everything you've put in a class body since Chapter 11 has been a descriptor. Plain functions, `@classmethod`, `@staticmethod`, `@property` and `@cached_property` all work this way. `@classmethod` works by having its `__get__` bind the *class* instead of the instance, which is how `cls` reached the methods in Chapter 11.

## `main()`

Runs the six exercise functions in order, printing a numbered header before each with `enumerate(..., start=1)`.
