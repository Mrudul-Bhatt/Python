# Ch22 — Explanation of `ch22_exercises.py`

Companion notes to [ch22_exercises.py](ch22_exercises.py) (Fluent Python Part V, Chapter 22 exercises). See [ch22_dynamic_attributes_and_properties.md](ch22_dynamic_attributes_and_properties.md) for the chapter lesson these build on.

## Exercise 1 — `FrozenJSON`: JSON keys as attributes

```python
feed = FrozenJSON(raw)
feed.Schedule.venue                  # 'Hall A'
feed.Schedule.speakers[0].name       # 'Ada'
feed.Schedule.speakers[1].class_     # 'talk'
```

`FrozenJSON` has no attribute named `Schedule`, so normal lookup fails and Python calls `__getattr__("Schedule")`. That finds the key in the stored dict and wraps the inner dict in a new `FrozenJSON`, so the next `.venue` works the same way, one level deeper.

`__new__` decides what each wrapped value becomes. The `speakers` value is a list, so `__new__` returns a plain `list` of wrapped items instead of a `FrozenJSON` (`type(...)` prints `list`), and indexing with `[0]` works normally. The final string values (`'Ada'`, `'talk'`) match neither branch, so `__new__` returns them unchanged.

The JSON key `"class"` was stored as `"class_"` in `__init__`, because `keyword.iskeyword("class")` is `True` and `feed...class` would be a syntax error.

`feed.Schedule.keys()` still works because `__getattr__` checks the underlying dict's own attributes first.

This version improves on the lesson's code in one place: a missing key raises `AttributeError` instead of `KeyError`. That's why `hasattr(feed, "missing")` correctly returns `False`. `hasattr()` only treats `AttributeError` as "not there," so a `KeyError` would have escaped as a crash.

## Exercise 2 — `__new__` vs. `__init__`

```
Tracer(5)    -> Tracer          | log: ['__new__ called with 5', '__init__ called with 5']
Tracer(None) -> 'not a Tracer'  | log: ['__new__ called with None']
```

The log shows the order: `__new__` always runs first and decides what gets created. For `5`, it returns a real `Tracer` instance (via `super().__new__(cls)`), so Python goes on to call `__init__` on it. For `None`, it returns a plain string. Python only calls `__init__` when `__new__` returns an instance of the class, so `__init__` never ran, and the log has only one entry.

## Exercise 3 — property setters validate every assignment

Both classes behave identically:

- `item.weight = -1` raises `weight must be > 0`, because assignment goes through the setter.
- `cls("pear", 0)` also raises, because `self.weight = weight` inside `__init__` goes through the same setter. Invalid objects can't even be created.
- `type(vars(cls)['weight'])` is `property` in both classes.

`LineItem` uses the decorator form (`@property` and `@weight.setter`). `LineItemPlain` calls `property(get_weight, set_weight)` directly. The last line of output confirms that both end up as the same kind of object stored on the class. The decorator syntax is only a nicer way to write the second form.

## Exercise 4 — a property factory

```python
class Order:
    weight = quantity("weight")
    price = quantity("price")
```

Each call to `quantity()` returns a new `property` whose getter and setter remember their own `storage_name` (closures, Chapter 9). One function now gives two validated attributes, and each error message names the right field: `price must be > 0` and `weight must be > 0`.

`vars(order)` shows `{'weight': 2, 'price': 10}`. The setter stores the value directly in the instance's `__dict__` under the same name as the property. You might expect `order.weight` to then find that stored `2` instead of going through the property. Exercise 6 shows why it doesn't.

## Exercise 5 — `cached_property`

```
first read:  6
second read: 6
computations so far: 1
```

The first read runs `total()` and stores `6` in the instance's `__dict__` under `"total"`. The second read finds that stored value and never calls the method, so `computations` stays at `1`.

The cache doesn't know the data changed. After `report.numbers.append(10)`, `report.total` still returns the stale `6`. `del report.total` removes the stored value from `__dict__`, so the next read runs the method again and gets `16` (`computations` becomes `2`). If the inputs to a `cached_property` can change, you have to clear the cache yourself.

## Exercise 6 — a property wins over the instance `__dict__`; `cached_property` doesn't

```
item.weight: 3   <- the property still wins
vars(item): {'description': 'apple', '_LineItem__weight': 3, 'weight': -5}
```

The `-5` really is in the instance's `__dict__` under `"weight"`, as `vars(item)` shows. Reading `item.weight` still returns `3`. A property with a setter defined on the class takes priority over an instance entry with the same name, so Python calls the getter, which reads the real value from `_LineItem__weight`. This is also why Exercise 4's factory can store values under the same name as the property without any conflict.

```
report.total: 999   <- the instance __dict__ wins
computations: 0     <- the method never ran
```

`cached_property` behaves the opposite way. It defines no setter, so an entry in the instance's `__dict__` takes priority over it. That's exactly how its caching works: once the value is stored, Python finds it first and never looks at the method again. Here the `999` was put there by hand, so `total()` never ran at all. Chapter 23 explains this rule properly. A property is a "data descriptor" and `cached_property` is a "non-data descriptor."

## Exercise 7 — the attribute toolkit, driven by string names

```python
for name, value in settings.items():
    setattr(config, name, value)
```

`setattr` copies each dict entry onto the object as an attribute, using names that only exist as strings at runtime. You couldn't write this with ordinary `config.model = ...` syntax, because the code doesn't know the names in advance.

- `getattr(config, "temperature", 0.7)` returns the default `0.7` instead of raising, since that attribute was never set.
- `hasattr(config, "stream")` is `True` until `delattr` removes it, then `False`.
- `dir(config)` lists everything available, including many inherited `__dunder__` names. Filtering out names starting with `_` leaves just the two remaining settings.

In C#, the same thing would need reflection. In Python it's ordinary code.

## Exercise 8 — `__getattribute__` vs. `__getattr__`

```
__getattribute__('name')
__getattribute__('missing')
__getattr__('missing')
```

`__getattribute__` ran for **both** lookups: `name`, which exists, and `missing`, which doesn't. It runs on every attribute read. `__getattr__` ran only for `missing`, after the normal lookup inside `__getattribute__` raised `AttributeError`.

Inside `__getattribute__`, the code uses `object.__getattribute__(self, ...)` instead of `self.something`. Writing `self.log` there would call `__getattribute__` again, which would read `self.log` again, and so on until a `RecursionError`. That trap is why the lesson says `__getattribute__` is rarely worth overriding: every attribute read on the object goes through it, including the ones inside the method itself. The `if name != "log"` check exists for a related reason: it keeps reads of the log itself from being added to the log.

## `main()`

Runs the eight exercise functions in order. A loop with `enumerate(..., start=1)` prints each `--- Exercise N ---` header, so the eight calls don't have to be written out one by one.
