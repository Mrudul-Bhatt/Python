# Ch18 — Explanation of `ch18_exercises.py`

Companion notes to [ch18_exercises.py](ch18_exercises.py) (Fluent Python Part IV, Chapter 18 exercises). See [ch18_with_match_and_else_blocks.md](ch18_with_match_and_else_blocks.md) for the chapter lesson these build on.

## Exercise 1 — `__exit__` always runs, exception or not

```python
def __exit__(self, exc_type, exc_value, traceback):
    self.log.append(f"exit {self.name} (exc_type={exc_type})")
    return False
```

In the normal case, the log ends with `exit normal (exc_type=None)` — no exception occurred, so all three parameters `__exit__` receives are `None`. In the exception case, the log ends with `exit with-exception (exc_type=<class 'ValueError'>)` — `__exit__` still ran, and this time `exc_type` was populated with the actual exception class that was raised inside the block. Because `__exit__` returns `False`, the `ValueError` is allowed to continue propagating *after* cleanup — which is exactly why the `try`/`except ValueError` wrapped around the whole `with` statement in `exercise_1()` was needed to catch it; `__exit__` running doesn't swallow the exception by itself unless it explicitly says to.

## Exercise 2 — suppressing one exception type, letting another through

```python
def __exit__(self, exc_type, exc_value, traceback):
    if exc_type is not None and issubclass(exc_type, self.exc_types):
        return True
    return False
```

`Suppressor(ValueError)` only returns `True` (suppress) when the exception that occurred is a `ValueError` (or a subclass of it, via `issubclass`). When the `with` block raises `ValueError("this will be suppressed")`, `__exit__` detects a match, prints the suppression message, and returns `True` — Python then treats the exception as fully handled, and `print("Code after the with-block still runs...")` executes normally afterward, as if nothing had gone wrong.

When the second `with Suppressor(ValueError):` block instead raises a `TypeError`, `issubclass(TypeError, (ValueError,))` is `False`, so `__exit__` returns `False` — the exception is *not* suppressed, and propagates out of the `with` block exactly as if no context manager had been there at all, which is why the outer `try`/`except TypeError` is what actually catches it.

## Exercise 3 — the same behavior, written as a generator

```python
@contextmanager
def resource_ctx(name):
    log = [f"enter {name}"]
    try:
        yield log
    except ValueError as e:
        log.append(f"caught and suppressed ValueError: {e}")
    finally:
        log.append(f"exit {name}")
        print(f"  {name} log:", log)
```

The code before `yield log` (building the initial log entry) plays the role of `__enter__`; `log` itself is the value `as log` binds to. For the `"normal"` case, the `with` block runs to completion with no exception, so execution resumes right after `yield`, skips the `except` clause entirely, and runs the `finally` block, printing the completed log. For the `"suppressing"` case, `raise ValueError(...)` inside the `with` block causes that exception to be **re-raised at the `yield log` line** inside the generator — landing directly inside the `try`/`except ValueError` wrapped around it, which catches it, appends a note to the log, and then still runs `finally` to log the exit and print. Because the exception was fully handled inside the generator (not re-raised again), it never escapes the `with` statement at all — equivalent to a class-based `__exit__` returning `True`.

## Exercise 4 — sequence patterns

```python
match command.split():
    case ["go", direction]:
        return f"going {direction}"
    case ["take", *items]:
        return f"taking {items}"
    case _:
        return "unknown command"
```

`"go north".split()` produces `["go", "north"]` — matches the two-element `["go", direction]` pattern, binding `direction = "north"`. `"take sword shield".split()` produces `["take", "sword", "shield"]` — matches `["take", *items]`, with `*items` collecting everything after `"take"` into a list, giving `items = ["sword", "shield"]`. `"dance".split()` produces `["dance"]`, which matches none of the specific patterns (not `["go", ...]`, not `["look"]`, not `["take", ...]`), so it falls through to the wildcard `case _:`, returning `"unknown command"`. Patterns are checked top-to-bottom, and the first one that structurally matches wins.

## Exercise 5 — class patterns with a guard

```python
match shape:
    case Circle(radius=r) if r > 10:
        return f"big circle, radius={r}"
    case Circle(radius=r):
        return f"small circle, radius={r}"
    case Square(side=s):
        return f"square, side={s}"
    case _:
        return "unknown shape"
```

`Circle(radius=r)` first checks `isinstance(shape, Circle)` — if that fails, the pattern doesn't match at all, moving on to the next `case`. If `shape` *is* a `Circle`, its `.radius` attribute is bound to `r`, and *then* the `if r > 10` guard is checked — `Circle(15)` passes the guard (`"big circle"`), while `Circle(5)` matches the `isinstance` check but fails the guard, falling through to the next `case Circle(radius=r):` (no guard this time), which always matches any remaining `Circle`. `Square(side=4)` fails both `Circle` patterns (wrong type) and matches `Square(side=s)` instead. The plain string `"not a shape"` fails every class pattern (it isn't a `Circle` or `Square` instance at all) and lands on the wildcard `_`.

## `main()`

Calls the five exercise functions in order with separating headers/blank lines — nothing new syntactically.
