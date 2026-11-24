"""
Chapter 18 exercises — with, match, and else Blocks (Fluent Python, Part IV).

See ch18_with_match_and_else_blocks.md for the chapter lesson these build on.
"""

from contextlib import contextmanager
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1 — class-based context manager: __exit__ always runs
# ---------------------------------------------------------------------------

class Resource:
    def __init__(self, name):
        self.name = name
        self.log = []

    def __enter__(self):
        self.log.append(f"enter {self.name}")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.log.append(f"exit {self.name} (exc_type={exc_type})")
        return False   # don't suppress -- let any exception propagate


def exercise_1():
    r = Resource("normal")
    with r as res:
        res.log.append("inside block")
    print("Normal case log:", r.log)

    r2 = Resource("with-exception")
    try:
        with r2 as res2:
            res2.log.append("about to fail")
            raise ValueError("boom")
    except ValueError as e:
        print("Exception propagated after __exit__ still ran:", e)
    print("Exception case log:", r2.log)


# ---------------------------------------------------------------------------
# Exercise 2 — exception suppression via __exit__ returning True
# ---------------------------------------------------------------------------

class Suppressor:
    def __init__(self, *exc_types):
        self.exc_types = exc_types

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None and issubclass(exc_type, self.exc_types):
            print(f"  Suppressing {exc_type.__name__}: {exc_value}")
            return True   # suppress this exception
        return False


def exercise_2():
    with Suppressor(ValueError):
        print("Before raising")
        raise ValueError("this will be suppressed")
    print("Code after the with-block still runs -- exception was suppressed")

    try:
        with Suppressor(ValueError):
            raise TypeError("this will NOT be suppressed")
    except TypeError as e:
        print("TypeError was NOT suppressed, propagated normally:", e)


# ---------------------------------------------------------------------------
# Exercise 3 — @contextmanager: same behavior, generator-based
# ---------------------------------------------------------------------------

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


def exercise_3():
    with resource_ctx("normal") as log:
        log.append("inside block")

    with resource_ctx("suppressing") as log:
        log.append("about to raise")
        raise ValueError("boom via generator")
    print("No exception escaped -- the generator's try/except suppressed it")


# ---------------------------------------------------------------------------
# Exercise 4 — match/case: sequence patterns + wildcard
# ---------------------------------------------------------------------------

def handle_command(command):
    match command.split():
        case ["go", direction]:
            return f"going {direction}"
        case ["look"]:
            return "looking around"
        case ["take", *items]:
            return f"taking {items}"
        case _:
            return "unknown command"


def exercise_4():
    for command in ["go north", "look", "take sword shield", "dance"]:
        print(f"{command!r} ->", handle_command(command))


# ---------------------------------------------------------------------------
# Exercise 5 — match/case: class patterns with guards
# ---------------------------------------------------------------------------

@dataclass
class Circle:
    radius: float


@dataclass
class Square:
    side: float


def describe(shape):
    match shape:
        case Circle(radius=r) if r > 10:
            return f"big circle, radius={r}"
        case Circle(radius=r):
            return f"small circle, radius={r}"
        case Square(side=s):
            return f"square, side={s}"
        case _:
            return "unknown shape"


def exercise_5():
    shapes = [Circle(5), Circle(15), Square(4), "not a shape"]
    for shape in shapes:
        print(f"{shape!r} ->", describe(shape))


def main():
    print("--- Exercise 1 ---")
    exercise_1()
    print()

    print("--- Exercise 2 ---")
    exercise_2()
    print()

    print("--- Exercise 3 ---")
    exercise_3()
    print()

    print("--- Exercise 4 ---")
    exercise_4()
    print()

    print("--- Exercise 5 ---")
    exercise_5()


if __name__ == "__main__":
    main()
