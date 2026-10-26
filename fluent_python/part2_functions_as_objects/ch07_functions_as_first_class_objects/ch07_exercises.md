# Ch07 — Explanation of `ch07_exercises.py`

Companion notes to [ch07_exercises.py](ch07_exercises.py) (Fluent Python Part II, Chapter 7 exercises). See [ch07_functions_as_first_class_objects.md](ch07_functions_as_first_class_objects.md) for the chapter lesson these build on.

## Exercise 1 — functions are objects

```python
print(type(shout))          # <class 'function'>
print(shout.__name__)        # 'shout'
```

`shout` isn't special syntax — it's a value of type `function`, same as `5` is a value of type `int`. `__name__` is just one of several attributes every function object carries.

```python
funcs = [shout, whisper]
for func in funcs:
    print(func("Hello"))
```

Storing functions in a list and calling each one via `func(...)` works because a function is a perfectly ordinary object — lists don't care what type their elements are.

```python
shout.custom_tag = "loud"
print(shout.custom_tag)   # 'loud'
```

Since `shout` is an object, it can hold arbitrary attributes, exactly like any instance of a class can — functions aren't a restricted special case.

## Exercise 2 — higher-order functions & `lambda`

```python
def apply_twice(func, value):
    return func(func(value))

apply_twice(add_ten, 5)            # add_ten(add_ten(5)) = add_ten(15) = 25
apply_twice(lambda x: x * 2, 3)     # (3*2)*2 = 12
```

`apply_twice` doesn't care whether `func` is a named `def` or a `lambda` — both are just callables being passed in as the `func` parameter. This is the essence of "higher-order function": it treats its `func` argument as data to be called later, not as something fixed in its own source code.

```python
sorted(words, key=len)                     # sorts by each word's length
sorted(words, key=lambda w: w[-1])          # sorts by each word's LAST character
```

`len` is passed directly — no parentheses, because we want `sorted` to *call* it itself, once per comparison, not call it ourselves right now. `lambda w: w[-1]` is a tiny one-off function with no name, used exactly once, right where it's needed.

## Exercise 3 — `map`/`filter` vs. comprehensions

```python
squared_map = list(map(lambda x: x ** 2, numbers))
squared_comprehension = [x ** 2 for x in numbers]
print(squared_map == squared_comprehension)   # True
```

Both produce the identical list of squared numbers. `map()` needed wrapping in `list(...)` because — like the generator expressions from Chapter 2 — it's lazy, producing values on demand rather than building the full list immediately.

```python
evens_filter = list(filter(lambda x: x % 2 == 0, numbers))
evens_comprehension = [x for x in numbers if x % 2 == 0]
print(evens_filter == evens_comprehension)   # True
```

Same relationship: `filter()` keeps only items where the function returns something truthy, and the comprehension's `if` clause expresses the identical logic more directly.

## Exercise 4 — `operator.itemgetter`/`attrgetter`

```python
sorted(products_as_dicts, key=itemgetter("price"))
```

`itemgetter("price")` builds a small callable equivalent to `lambda d: d["price"]`, without writing the lambda yourself. It's handed to `sorted` exactly the same way `get_score` was back in the Chapter 2/3 exercises — `itemgetter` is just the standard-library's ready-made version of that same pattern.

```python
sorted(products, key=attrgetter("price"))
```

`attrgetter("price")` is the equivalent for **attributes** instead of dict keys — it builds `lambda obj: obj.price`, working here on the `Product` `@dataclass` instances from Chapter 5.

## Exercise 5 — callable objects via `__call__`

```python
class Multiplier:
    def __init__(self, factor):
        self.factor = factor

    def __call__(self, value):
        return value * self.factor

triple = Multiplier(3)
triple(5)    # 15
```

`Multiplier(3)` constructs an instance, storing `factor = 3`. `triple(5)` then calls that *instance* as if it were a function — Python sees `triple(...)` and looks for `triple.__call__`, finding the method defined above and running it with `value=5`.

```python
class Counter:
    def __init__(self):
        self.count = 0

    def __call__(self):
        self.count += 1
        return self.count

counter = Counter()
counter()   # 1
counter()   # 2
```

Unlike a plain function, `counter` carries its own state (`self.count`) between calls — each call mutates `self.count` and returns the updated value, which is why repeated calls produce `1`, `2`, `3`, rather than the same result every time.

```python
callable(shout)      # True  -- a function
callable(triple)      # True  -- has __call__
callable(42)           # False -- an int defines no __call__
callable(Multiplier)    # True  -- classes themselves are callable (calling one builds an instance)
```

`callable()` is just checking "does this object's type define `__call__`?" — the same dunder-hook question asked about every other piece of "magic" syntax so far in this book.

## Exercise 6 — positional-only and keyword-only parameters

```python
def greet(name, /, greeting, *, punctuation):
    return f"{greeting}, {name}{punctuation}"
```

`name` sits before the bare `/`, making it **positional-only** — it can only be supplied by position, never by keyword. `greeting` sits between `/` and `*`, so it can be passed either way. `punctuation` sits after the bare `*`, making it **keyword-only** — it must always be passed by name.

```python
greet("Alice", "Hello", punctuation="!")            # valid
greet("Alice", greeting="Hello", punctuation="!")     # valid -- greeting used either way
```

```python
greet(name="Alice", greeting="Hello", punctuation="!")
# TypeError: greet() got some positional-only arguments passed as keyword arguments: 'name'
```

Passing `name` by keyword violates its positional-only restriction, and Python's error message names exactly which argument caused the problem.

```python
greet("Alice", "Hello", "!")
# TypeError: greet() takes 2 positional arguments but 3 were given
```

`punctuation` can never be supplied positionally, so the third positional argument here has nowhere valid to go — Python counts only 2 parameters (`name`, `greeting`) as acceptable positionally, and three positional arguments were supplied.

## `main()`

Calls the six exercise functions in order with separating headers/blank lines — nothing new syntactically.
