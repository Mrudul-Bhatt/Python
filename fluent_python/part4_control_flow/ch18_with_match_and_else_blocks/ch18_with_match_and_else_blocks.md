## Chapter 18: `with`, `match`, and `else` Blocks

This chapter formalizes `with` — used tacitly since Chapter 4's `open(path, encoding="utf-8") as f:` without ever being explained — and introduces `match`/`case`, Python's modern structural pattern matching. One quick note first: `for`/`while` ... `else` was already covered back in the syntax-foundations control-flow topic, so this chapter won't re-teach it.

### `with` and context managers: another dunder protocol

```python
class ManagedFile:
    def __init__(self, path):
        self.path = path

    def __enter__(self):
        self.file = open(self.path, "w")
        return self.file   # this becomes the value bound by `as f`

    def __exit__(self, exc_type, exc_value, traceback):
        self.file.close()
        return False   # False/None = don't suppress any exception

with ManagedFile("test.txt") as f:
    f.write("hello")
```

`with obj as x:` calls `obj.__enter__()` (binding its return value to `x`), runs the indented block, and **guarantees** `obj.__exit__(...)` runs afterward — even if the block raised an exception. This is exactly what was happening invisibly every time `with open(path, encoding="utf-8") as f:` appeared back in Chapter 4: file objects implement `__enter__`/`__exit__` themselves, which is why the file reliably gets closed even if something inside the block goes wrong.

**C# comparison — another close, direct match:** this is Python's version of C#'s `using` statement and `IDisposable`. `__enter__`/`__exit__` play the same roles as `IDisposable.Dispose()` being guaranteed to run when a `using` block exits — same underlying guarantee (cleanup always happens), expressed through a dunder-method pair instead of an interface.

### `__exit__`'s three parameters, and exception suppression

If the `with` block raised an exception, `__exit__` receives the exception's type, value, and traceback as `exc_type`/`exc_value`/`traceback`; if nothing went wrong, all three are `None`. The **return value of `__exit__` matters**: returning `True` tells Python "I handled this exception, don't propagate it further" (suppressing it entirely); returning `False` (or nothing at all, which defaults to `None` — falsy) lets the exception continue propagating normally after cleanup still ran.

### `@contextmanager` — writing a context manager as a generator (Ch9 + Ch17 converge)

Writing a full class just for `__enter__`/`__exit__` is often more ceremony than needed. `contextlib.contextmanager` is a decorator that lets you write the *entire* context manager as a single generator function:

```python
from contextlib import contextmanager

@contextmanager
def managed_file(path):
    f = open(path, "w")
    try:
        yield f   # becomes the `as f` value; code before this = __enter__, after = __exit__
    finally:
        f.close()

with managed_file("test.txt") as f:
    f.write("hello")
```

Everything **before** `yield` runs as `__enter__`; the single `yield`ed value becomes what `as f` binds to; everything **after** `yield` (typically in a `finally`, so it always runs) acts as `__exit__`. If the `with` block raises an exception, it gets *re-raised at the `yield` line* inside the generator — so wrapping `yield` in `try`/`except` inside the generator lets you catch and optionally suppress it, mirroring what returning `True` from a class-based `__exit__` would do.

This is a genuinely satisfying convergence of two earlier chapters: Chapter 9's decorator mechanics and Chapter 17's generator pause/resume mechanics combine here to replace an entire class — the same "simplify with first-class functions" spirit as Chapter 10, now applied to context managers specifically.

### `match`/`case` — structural pattern matching

```python
match command.split():
    case ["go", direction]:
        print(f"going {direction}")
    case ["look"]:
        print("looking around")
    case ["take", *items]:
        print(f"taking {items}")
    case _:
        print("unknown command")
```

`match`/`case` (Python 3.10+) matches on **structure and shape**, not just equality — far more capable than a plain value-by-value comparison. `["go", direction]` matches any 2-element list starting with `"go"`, binding the second element to `direction`; `["take", *items]` matches `"take"` followed by any number of remaining items (reusing the `*`-unpacking idea from Chapter 2), collecting them into `items`; `_` is the wildcard — matches anything, binds nothing, same "don't care" convention as `_` in unpacking from the Chapter 2 exercises.

**Patterns can also match class instances by type and attribute values** — a natural fit for the dataclasses from Chapter 5:

```python
match shape:
    case Circle(radius=r) if r > 10:
        print("big circle")
    case Circle():
        print("small circle")
    case Square(side=s):
        print(f"square with side {s}")
```

`Circle(radius=r)` matches only if `shape` is a `Circle` instance, binding its `radius` attribute to `r`; the `if r > 10` is a **guard** — an extra condition checked only if the structural pattern already matched.

**C# comparison — less of a divergence than usual here.** Modern C# (8+/9+) has gained genuine pattern-matching capability in `switch` expressions too (type patterns, property patterns, relational patterns) — this is one of the few areas where C# has moved *toward* Python rather than the two languages working fundamentally differently. If you've touched C#'s newer switch-expression patterns, `match`/`case` will likely feel more familiar than most of this book's other syntax.
