## Chapter 7: Functions as First-Class Objects

### The core realization: functions are just objects

"First-class object" means something can be: created at runtime, assigned to a variable, passed as an argument, returned from a function, and stored in a data structure. In Python, **functions satisfy every one of these** — a `def` statement doesn't declare something special to the language; it creates an ordinary object (of type `function`) and binds it to a name, exactly like any other assignment.

```python
def square(n):
    return n * n

type(square)          # <class 'function'>
square.__name__        # 'square'
doubler = square        # just another name for the same function object
my_funcs = [square, doubler]   # functions living inside a list, like any value
```

**C# comparison:** this is the same underlying idea as C# delegates/`Func<T, TResult>`, except Python needs no special wrapper type at all — every function is *already* a first-class value, directly, with no `Func<>`/method-group conversion required.

### Higher-order functions — you've already been using these

A **higher-order function** takes a function as an argument, or returns one. You did this back in Chapter 2/3:

```python
sorted(students, key=get_score)   # passing get_score itself, NOT calling it (no parentheses!)
```

`sorted` is a higher-order function — it accepts another function (`key`) and calls *that* internally, once per comparison. `len` works the same way: `sorted(words, key=len)` passes the built-in `len` function directly as a value.

### `lambda` — anonymous, single-expression functions

Back in those sorting exercises, we deliberately wrote named helper functions like `get_score` instead of something shorter — because `lambda` hadn't been introduced yet. Now it has:

```python
sorted(students, key=lambda s: s["score"])
```

`lambda <params>: <single expression>` creates a small, unnamed function inline. Equivalent to:

```python
def _(s):
    return s["score"]
```

**Real limitations, not stylistic ones:** a `lambda` body must be exactly **one expression** — no `if` statements (though a conditional *expression*, `x if cond else y`, is allowed since that's an expression), no loops, no assignments, no multiple lines, no docstring. The book's own advice: prefer a plain named `def` whenever the logic is non-trivial or deserves a name — `lambda` shines specifically for small, throwaway, one-off logic passed directly as an argument, like a `sorted(key=...)` call, and starts hurting readability the moment it's doing anything more than that.

### `map`/`filter` exist, but comprehensions are usually preferred

```python
list(map(lambda x: x * 2, range(5)))        # [0, 2, 4, 6, 8]
[x * 2 for x in range(5)]                      # same result, generally preferred

list(filter(lambda x: x % 2 == 0, range(10)))   # [0, 2, 4, 6, 8]
[x for x in range(10) if x % 2 == 0]              # same result, generally preferred
```

Note `map`/`filter` return **iterators**, not lists — same lazy-evaluation idea as the generator expressions from Chapter 2, which is why `list(...)` is needed to see the actual values. The book's take: comprehensions read more naturally in Python specifically, so prefer them — `map`/`filter` remain genuinely useful when you already have a named function handy (no `lambda` needed) or when chaining into other lazy tools.

### `operator` module — skip the lambda entirely for common cases

```python
from operator import itemgetter

sorted(students, key=itemgetter("score"))     # same as key=lambda s: s["score"], no lambda needed
```

`itemgetter("score")` *returns a small callable* that does exactly `lambda d: d["score"]` — built into the standard library specifically because "get this key/attribute" is such a common `key=` need that it doesn't deserve a lambda every time. `operator.attrgetter("name")` is the equivalent for object attributes (`obj.name` instead of `obj["name"]`).

### Callable objects — the payoff: `__call__` joins the dunder-method family

`callable(x)` checks whether `x()` is valid. Several different kinds of things are callable — functions, built-in functions like `len`, methods, and **classes themselves** (calling `Coordinate(1, 2)` is literally invoking the class as a callable, which is why class instantiation looks like a function call).

The one most worth internalizing now: **any object becomes callable the moment its class defines `__call__`** — exactly the same "magic is always a specific dunder hook" theme from Chapter 1, just applied to the `()` operator this time.

```python
class Averager:
    def __init__(self):
        self.values = []

    def __call__(self, new_value):
        self.values.append(new_value)
        return sum(self.values) / len(self.values)

avg = Averager()
avg(10)   # 10.0  -- calling the INSTANCE like a function
avg(20)   # 15.0  -- it remembers state between calls, unlike a plain function
```

`avg(10)` works because Python sees `avg()` being called and checks for `avg.__call__`. This pattern — a callable object that *remembers state* across calls — is genuinely useful, and sets up Chapter 9's decorators nicely, since many decorators are implemented as exactly this kind of callable class.

### Brief note: positional-only and keyword-only parameters

```python
def f(a, b, /, c, d, *, e, g):
    ...
```

Parameters before a bare `/` are **positional-only** — can't be passed by keyword (`f(a=1, ...)` would fail for `a`). Parameters after a bare `*` are **keyword-only** — must be passed by name, can't be passed positionally. This refines the `*args`/`**kwargs` ordering rules from the functions topic in syntax foundations with finer-grained control over how each individual parameter may be passed.
