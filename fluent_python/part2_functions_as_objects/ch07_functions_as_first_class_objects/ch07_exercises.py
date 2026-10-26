"""
Chapter 7 exercises — Functions as First-Class Objects (Fluent Python, Part II).

See ch07_functions_as_first_class_objects.md for the chapter lesson these
build on.
"""

from dataclasses import dataclass
from operator import attrgetter, itemgetter


# ---------------------------------------------------------------------------
# Exercise 1 — functions are objects
#
# Prove it: inspect type()/__name__, store several functions in a list and
# call them in a loop, and attach a custom attribute directly to a
# function object.
# ---------------------------------------------------------------------------

def shout(text):
    return text.upper() + "!"


def whisper(text):
    return text.lower() + "..."


def exercise_1():
    print("type(shout):", type(shout))
    print("shout.__name__:", shout.__name__)

    funcs = [shout, whisper]
    for func in funcs:
        print(f"{func.__name__}('Hello'):", func("Hello"))

    shout.custom_tag = "loud"   # functions are objects -- you can attach attributes
    print("shout.custom_tag:", shout.custom_tag)


# ---------------------------------------------------------------------------
# Exercise 2 — higher-order functions & lambda
#
# Write apply_twice(func, value) that calls func(func(value)). Use it with
# a named function and with a lambda. Sort words by length (named
# function) and by last letter (lambda).
# ---------------------------------------------------------------------------

def apply_twice(func, value):
    return func(func(value))


def add_ten(n):
    return n + 10


def exercise_2():
    print("apply_twice(add_ten, 5):", apply_twice(add_ten, 5))             # 5+10+10 = 25
    print("apply_twice(lambda x: x * 2, 3):", apply_twice(lambda x: x * 2, 3))   # 3*2*2 = 12

    words = ["banana", "kiwi", "apple", "fig"]
    print("Sorted by length:", sorted(words, key=len))
    print("Sorted by last letter:", sorted(words, key=lambda w: w[-1]))


# ---------------------------------------------------------------------------
# Exercise 3 — map/filter vs. comprehensions
#
# Square numbers with map+lambda, then with a comprehension. Filter evens
# with filter+lambda, then with a comprehension. Confirm both approaches
# agree.
# ---------------------------------------------------------------------------

def exercise_3():
    numbers = list(range(10))

    squared_map = list(map(lambda x: x ** 2, numbers))
    squared_comprehension = [x ** 2 for x in numbers]
    print("squared (map):          ", squared_map)
    print("squared (comprehension):", squared_comprehension)
    print("Agree:", squared_map == squared_comprehension)

    print()

    evens_filter = list(filter(lambda x: x % 2 == 0, numbers))
    evens_comprehension = [x for x in numbers if x % 2 == 0]
    print("evens (filter):         ", evens_filter)
    print("evens (comprehension):  ", evens_comprehension)
    print("Agree:", evens_filter == evens_comprehension)


# ---------------------------------------------------------------------------
# Exercise 4 — operator.itemgetter / attrgetter
#
# Sort a list of dicts with itemgetter instead of a lambda. Sort a list of
# dataclass instances with attrgetter instead of a lambda.
# ---------------------------------------------------------------------------

@dataclass
class Product:
    name: str
    price: float


def exercise_4():
    products_as_dicts = [
        {"name": "Widget", "price": 9.99},
        {"name": "Gadget", "price": 4.50},
        {"name": "Gizmo", "price": 7.25},
    ]
    by_price_dict = sorted(products_as_dicts, key=itemgetter("price"))
    print("Dicts sorted by price (itemgetter):", by_price_dict)

    products = [Product("Widget", 9.99), Product("Gadget", 4.50), Product("Gizmo", 7.25)]
    by_price_obj = sorted(products, key=attrgetter("price"))
    print("Objects sorted by price (attrgetter):", by_price_obj)


# ---------------------------------------------------------------------------
# Exercise 5 — callable objects via __call__
#
# Build a Multiplier class that's callable: Multiplier(3)(5) == 15. Build
# a stateful Counter callable that increments and returns its count each
# call. Use callable() on several different kinds of objects.
# ---------------------------------------------------------------------------

class Multiplier:
    def __init__(self, factor):
        self.factor = factor

    def __call__(self, value):
        return value * self.factor


class Counter:
    def __init__(self):
        self.count = 0

    def __call__(self):
        self.count += 1
        return self.count


def exercise_5():
    triple = Multiplier(3)
    print("triple(5):", triple(5))      # 15
    print("triple(10):", triple(10))     # 30

    counter = Counter()
    print("counter():", counter())        # 1
    print("counter():", counter())        # 2
    print("counter():", counter())        # 3

    print()
    print("callable(shout):   ", callable(shout))        # True -- a function
    print("callable(triple):  ", callable(triple))        # True -- has __call__
    print("callable(42):      ", callable(42))              # False -- an int has no __call__
    print("callable(Multiplier):", callable(Multiplier))     # True -- classes are callable too


# ---------------------------------------------------------------------------
# Exercise 6 — positional-only and keyword-only parameters
#
# Define greet(name, /, greeting, *, punctuation). Demonstrate valid
# calls, and catch the TypeErrors from calling it in ways the signature
# forbids.
# ---------------------------------------------------------------------------

def greet(name, /, greeting, *, punctuation):
    return f"{greeting}, {name}{punctuation}"


def exercise_6():
    print(greet("Alice", "Hello", punctuation="!"))             # valid
    print(greet("Alice", greeting="Hello", punctuation="!"))      # valid -- greeting can be either

    try:
        greet(name="Alice", greeting="Hello", punctuation="!")     # name is positional-only
    except TypeError as e:
        print("Passing `name` as a keyword fails:", e)

    try:
        greet("Alice", "Hello", "!")                                 # punctuation is keyword-only
    except TypeError as e:
        print("Passing `punctuation` positionally fails:", e)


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
