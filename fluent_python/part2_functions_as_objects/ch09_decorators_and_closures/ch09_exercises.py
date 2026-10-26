"""
Chapter 9 exercises — Decorators and Closures (Fluent Python, Part II).

See ch09_decorators_and_closures.md for the chapter lesson these build on.
"""

import functools
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1 — the core mechanical equivalence
#
# Write a decorator that replaces the function entirely. Apply it with
# @deco to one function, and do the manual `name = deco(name)` equivalent
# on an undecorated copy -- prove both behave identically.
# ---------------------------------------------------------------------------

def deco(func):
    def inner():
        return f"inner() replacing {func.__name__}()"
    return inner


@deco
def target_decorated():
    return "original target_decorated()"


def target_manual():
    return "original target_manual()"


target_manual = deco(target_manual)   # the manual, un-sugared equivalent of @deco


def exercise_1():
    print("target_decorated():", target_decorated())
    print("target_manual():   ", target_manual())
    print("Both replaced by `inner` -- identical mechanism, just written two ways.")


# ---------------------------------------------------------------------------
# Exercise 2 — when decorators run: definition time, not call time
#
# A decorator that prints at DECORATION time (outside the wrapper). Show
# the message fires immediately for both functions, before either is
# ever called.
# ---------------------------------------------------------------------------

def announce(func):
    print(f"  (decorating {func.__name__} now, at definition time)")

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"  (calling {func.__name__} now, at call time)")
        return func(*args, **kwargs)

    return wrapper


@announce
def alpha():
    return "alpha ran"


@announce
def beta():
    return "beta ran"


def exercise_2():
    print("Both functions were decorated above, BEFORE exercise_2() even started.")
    print("Now calling them:")
    print(alpha())
    print(beta())


# ---------------------------------------------------------------------------
# Exercise 3 — realistic wrapping decorator: *args/**kwargs + functools.wraps
#
# A `trace` decorator applied to functions with DIFFERENT signatures, to
# show *args/**kwargs flexibility. Confirm __name__ survives thanks to
# functools.wraps, and show what breaks without it.
# ---------------------------------------------------------------------------

def trace(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"  Calling {func.__name__}{args!r} -> {result!r}")
        return result
    return wrapper


def trace_no_wraps(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


@trace
def add(a, b):
    return a + b


@trace
def shout(text):
    return text.upper() + "!"


@trace_no_wraps
def whisper(text):
    return text.lower() + "..."


def exercise_3():
    add(2, 3)
    shout("hello")

    print("add.__name__:  ", add.__name__)          # 'add' -- preserved by functools.wraps
    print("shout.__name__:", shout.__name__)          # 'shout'
    print("whisper.__name__ (no functools.wraps):", whisper.__name__)   # 'wrapper' -- identity lost!


# ---------------------------------------------------------------------------
# Exercise 4 — closures vs. a stateful class, same behavior two ways
#
# make_averager() (closure) and Averager (callable class, from Chapter 7)
# should produce identical running averages for the same inputs.
# ---------------------------------------------------------------------------

def make_averager():
    values = []

    def averager(new_value):
        values.append(new_value)
        return sum(values) / len(values)

    return averager


class Averager:
    def __init__(self):
        self.values = []

    def __call__(self, new_value):
        self.values.append(new_value)
        return sum(self.values) / len(self.values)


def exercise_4():
    closure_avg = make_averager()
    class_avg = Averager()

    for n in [10, 20, 30, 40]:
        closure_result = closure_avg(n)
        class_result = class_avg(n)
        print(f"n={n}: closure -> {closure_result}, class -> {class_result}, match: {closure_result == class_result}")


# ---------------------------------------------------------------------------
# Exercise 5 — the nonlocal gotcha, demonstrated
#
# A counter closure WITHOUT nonlocal raises UnboundLocalError on the first
# call. The WITH-nonlocal version works correctly across multiple calls.
# ---------------------------------------------------------------------------

def make_broken_counter():
    count = 0
    def counter():
        count += 1   # no `nonlocal` -- Python treats `count` as local to counter() throughout
        return count
    return counter


def make_counter():
    count = 0
    def counter():
        nonlocal count
        count += 1
        return count
    return counter


def exercise_5():
    broken = make_broken_counter()
    try:
        broken()
    except UnboundLocalError as e:
        print("make_broken_counter() raises on first call:", e)

    print()

    fixed = make_counter()
    print("fixed():", fixed())   # 1
    print("fixed():", fixed())   # 2
    print("fixed():", fixed())   # 3


# ---------------------------------------------------------------------------
# Exercise 6 — parameterized decorators, and the @dataclass(frozen=True) payoff
#
# A repeat(times) decorator factory. Confirm it runs the wrapped function
# `times` times. Then empirically confirm dataclass(frozen=True) is just
# an ordinary function call that returns a callable decorator.
# ---------------------------------------------------------------------------

def repeat(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            results = []
            for _ in range(times):
                results.append(func(*args, **kwargs))
            return results
        return wrapper
    return decorator


call_log = []


@repeat(3)
def greet():
    call_log.append("greet ran")
    return "Hi!"


def exercise_6():
    results = greet()
    print("results:", results)        # ['Hi!', 'Hi!', 'Hi!']
    print("call_log:", call_log)        # ran 3 separate times
    print()

    maybe_decorator = dataclass(frozen=True)
    print("type(dataclass(frozen=True)):", type(maybe_decorator))
    print("callable(dataclass(frozen=True)):", callable(maybe_decorator))
    print("Exactly like repeat(3): a plain function call that RETURNS a decorator,")
    print("which is THEN applied to the class below it.")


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
    print()

    print("--- Exercise 6 ---")
    exercise_6()


if __name__ == "__main__":
    main()
