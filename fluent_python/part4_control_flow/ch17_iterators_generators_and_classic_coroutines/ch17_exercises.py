"""
Chapter 17 exercises — Iterators, Generators, and Classic Coroutines
(Fluent Python, Part IV).

See ch17_iterators_generators_and_classic_coroutines.md for the chapter
lesson these build on.
"""

import itertools


# ---------------------------------------------------------------------------
# Exercise 1 — the iterator protocol + the __getitem__ fallback
# ---------------------------------------------------------------------------

class LegacyIterable:
    def __init__(self, data):
        self._data = list(data)

    def __getitem__(self, index):
        return self._data[index]


def exercise_1():
    obj = LegacyIterable([10, 20, 30])
    it = iter(obj)   # works via the __getitem__ fallback -- no __iter__ defined at all
    print("type(it):", type(it).__name__)

    print(next(it))
    print(next(it))
    print(next(it))
    try:
        next(it)
    except StopIteration:
        print("next(it) raises StopIteration once exhausted")


# ---------------------------------------------------------------------------
# Exercise 2 — iterable vs. iterator, and the "bad design" gotcha
# ---------------------------------------------------------------------------

class BadRepeatable:
    def __init__(self, data):
        self._data = list(data)
        self._index = 0

    def __iter__(self):
        return self   # returns ITSELF -- no fresh state per iteration

    def __next__(self):
        if self._index >= len(self._data):
            raise StopIteration
        value = self._data[self._index]
        self._index += 1
        return value


def exercise_2():
    nums = [1, 2, 3]
    print("First full pass: ", list(iter(nums)))
    print("Second full pass:", list(iter(nums)))   # a FRESH iterator each time -- fine

    it = iter(nums)
    print("Consuming the SAME iterator once:", list(it))
    print("Consuming it AGAIN:               ", list(it))   # exhausted -- empty!

    print()

    bad = BadRepeatable([1, 2, 3])
    print("BadRepeatable first for-loop: ", list(bad))
    print("BadRepeatable second for-loop:", list(bad))   # empty! same exhausted object every time


# ---------------------------------------------------------------------------
# Exercise 3 — generator function: pause/resume via next()
# ---------------------------------------------------------------------------

def count_up_to(n):
    i = 1
    while i <= n:
        yield i
        i += 1


def exercise_3():
    gen = count_up_to(3)
    print("type(gen):", type(gen).__name__)

    print(next(gen))
    print(next(gen))
    print(next(gen))
    try:
        next(gen)
    except StopIteration:
        print("next(gen) raises StopIteration once the function body finishes")


# ---------------------------------------------------------------------------
# Exercise 4 — generator expression == generator function, same result
# ---------------------------------------------------------------------------

def squares_gen_func(n):
    for x in range(n):
        yield x ** 2


def exercise_4():
    from_function = list(squares_gen_func(5))
    from_expression = list(x ** 2 for x in range(5))

    print("From generator function:  ", from_function)
    print("From generator expression:", from_expression)
    print("Equal:", from_function == from_expression)


# ---------------------------------------------------------------------------
# Exercise 5 — lazy evaluation: an INFINITE generator, safely consumed
# ---------------------------------------------------------------------------

def infinite_counter():
    i = 0
    while True:
        yield i
        i += 1


def exercise_5():
    first_five = list(itertools.islice(infinite_counter(), 5))
    print("First 5 values from an INFINITE generator:", first_five)
    print("(a plain list(infinite_counter()) would hang forever / exhaust memory)")


# ---------------------------------------------------------------------------
# Exercise 6 — classic coroutine: receiving values via .send()
# ---------------------------------------------------------------------------

def running_total():
    total = 0
    while True:
        value = yield total
        total += value


def exercise_6():
    coro = running_total()
    print("Priming with next():", next(coro))   # must prime first -- runs to the first yield

    print("send(10):", coro.send(10))
    print("send(5): ", coro.send(5))
    print("send(20):", coro.send(20))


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
