# Ch06 — Explanation of `ch06_exercises.py`

Companion notes to [ch06_exercises.py](ch06_exercises.py) (Fluent Python Part I, Chapter 6 exercises). See [ch06_object_references_mutability_recycling.md](ch06_object_references_mutability_recycling.md) for the chapter lesson these build on.

## Exercise 1 — identity vs. equality & aliasing

```python
person_a = {"name": "Alice", "age": 30}
person_b = {"name": "Alice", "age": 30}

print(person_a == person_b)   # True  -- same VALUE
print(person_a is person_b)    # False -- different OBJECTS
```

Two dicts built **separately**, even with identical contents, are two different objects living at two different memory locations. `==` compares their values (equal), `is` compares their identity (not equal — they're genuinely two distinct dicts that merely look alike).

```python
alias = person_a
print(alias is person_a)   # True

alias["age"] = 31
print(person_a)              # {'name': 'Alice', 'age': 31}
```

`alias = person_a` does **not** create a new dict — it just gives the *same* dict object a second name. `alias is person_a` confirms this directly. Mutating through `alias` is indistinguishable from mutating through `person_a`, because there was never two objects here, only one object with two labels.

## Exercise 2 — shallow vs. deep copy

```python
original = [1, [2, 3], "text"]
shallow = list(original)
shallow[1].append(99)

print(original)                       # [1, [2, 3, 99], 'text']  -- changed!
print(original[1] is shallow[1])        # True -- SAME inner list object
```

`list(original)` builds a genuinely new *outer* list — `original is shallow` would be `False`. But every element inside that new outer list is copied by *reference*, not by value: `original[1]` and `shallow[1]` are literally the same inner list object. Appending to `shallow[1]` is appending to that one shared inner list, which `original[1]` also points at.

```python
deep = copy.deepcopy(original2)
deep[1].append(99)

print(original2)                        # [1, [2, 3], 'text']  -- unaffected
print(original2[1] is deep[1])            # False -- independent objects now
```

`copy.deepcopy()` recursively rebuilds every nested mutable object too, not just the outermost container. `original2[1]` and `deep[1]` are now two separate list objects with (initially) equal contents, so mutating one has no effect on the other.

## Exercise 3 — call by sharing, and `__defaults__`

```python
def mutate_in_place(basket):
    basket.append("mutated")

def rebind_locally(basket):
    basket = ["replaced"]
```

`mutate_in_place` calls `.append()` *on* the object the caller passed — same object, so the caller's list grows. `rebind_locally` instead does `basket = [...]`, which only repoints the *local name* `basket` at a brand-new list; the caller's original list was never touched, and that local name disappears the moment the function returns anyway. This is exactly why `cart` was `['apple', 'mutated']` after both calls — the second function had no effect at all.

```python
def add_item_buggy(item, basket=[]):
    basket.append(item)
    return basket

first_call = add_item_buggy("x")      # ['x']
second_call = add_item_buggy("y")      # ['x', 'y']
print(first_call)                        # ALSO ['x', 'y'] now!
print(first_call is second_call)          # True
print(add_item_buggy.__defaults__)         # (['x', 'y'],)
```

`first_call` and `second_call` were never two different lists — `return basket` in both calls handed back the *exact same* default list object, every time. By the time `second_call` is created, that shared object has grown to `['x', 'y']`, and since `first_call` is just another name for that identical object, printing it *afterward* shows the updated contents too — there was only ever one list the whole time. `add_item_buggy.__defaults__` makes this literal: it's the actual tuple holding that one shared list, created once when `def add_item_buggy(...)` was first read by Python, not once per call.

```python
def add_item_fixed(item, basket=None):
    if basket is None:
        basket = []
    basket.append(item)
    return basket

fixed_first = add_item_fixed("x")    # ['x']
fixed_second = add_item_fixed("y")    # ['y']
print(fixed_first is fixed_second)      # False
```

Here, `basket = []` runs **inside the function body**, not as a default expression — meaning it executes fresh, every single call, creating a brand-new empty list each time. `fixed_first` and `fixed_second` end up as two genuinely separate objects, which is why appending to one never shows up in the other.

## `main()`

Calls the three exercise functions in order with separating headers/blank lines — nothing new syntactically.
