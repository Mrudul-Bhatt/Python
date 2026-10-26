"""
Chapter 6 exercises — Object References, Mutability, and Recycling
(Fluent Python, Part I).

See ch06_object_references_mutability_recycling.md for the chapter lesson
these build on.
"""

import copy


# ---------------------------------------------------------------------------
# Exercise 1 — identity vs. equality & aliasing
#
# Build two dicts with identical content but constructed SEPARATELY, and
# compare with == and is. Then alias one name to the other and show `is`
# becomes True, and that mutating through the alias affects the original.
# ---------------------------------------------------------------------------

def exercise_1():
    person_a = {"name": "Alice", "age": 30}
    person_b = {"name": "Alice", "age": 30}   # separately built, same content

    print("person_a == person_b:", person_a == person_b)   # True  -- same VALUE
    print("person_a is person_b:", person_a is person_b)    # False -- different OBJECTS

    alias = person_a   # NOT a copy -- another name for the SAME object
    print("alias is person_a:", alias is person_a)            # True

    alias["age"] = 31
    print("person_a after mutating through alias:", person_a)   # also shows age: 31!


# ---------------------------------------------------------------------------
# Exercise 2 — shallow vs. deep copy
#
# Make a shallow copy of a nested list and mutate the inner list through
# it -- show the original is affected. Then use copy.deepcopy and show
# the original is NOT affected.
# ---------------------------------------------------------------------------

def exercise_2():
    original = [1, [2, 3], "text"]

    shallow = list(original)             # new OUTER list, same INNER objects
    shallow[1].append(99)
    print("original after mutating shallow copy's inner list:", original)   # affected!
    print("shallow:", shallow)
    print("original[1] is shallow[1]:", original[1] is shallow[1])            # True -- shared

    print()

    original2 = [1, [2, 3], "text"]
    deep = copy.deepcopy(original2)       # new OUTER list AND new INNER objects
    deep[1].append(99)
    print("original2 after mutating deep copy's inner list:", original2)       # unaffected
    print("deep:", deep)
    print("original2[1] is deep[1]:", original2[1] is deep[1])                   # False -- independent


# ---------------------------------------------------------------------------
# Exercise 3 — call by sharing: mutate-through vs. rebind, and __defaults__
#
# One function mutates the passed list in place (visible to the caller).
# Another rebinds its local parameter to a new list (NOT visible to the
# caller). Then show the mutable-default-argument bug mechanically via
# __defaults__, and fix it with the None-sentinel pattern.
# ---------------------------------------------------------------------------

def mutate_in_place(basket):
    basket.append("mutated")   # changes the SAME object the caller passed in


def rebind_locally(basket):
    basket = ["replaced"]       # only repoints the LOCAL name -- caller unaffected


def add_item_buggy(item, basket=[]):
    basket.append(item)
    return basket


def add_item_fixed(item, basket=None):
    if basket is None:
        basket = []
    basket.append(item)
    return basket


def exercise_3():
    cart = ["apple"]
    mutate_in_place(cart)
    print("cart after mutate_in_place:", cart)     # ['apple', 'mutated']

    rebind_locally(cart)
    print("cart after rebind_locally: ", cart)     # unchanged -- still ['apple', 'mutated']

    print()

    first_call = add_item_buggy("x")
    print("add_item_buggy first call:           ", first_call)   # ['x']

    second_call = add_item_buggy("y")
    print("add_item_buggy second call:          ", second_call)   # ['x', 'y']
    print("first_call AFTER the second call too:", first_call)      # ALSO ['x', 'y'] -- same object!

    print("Same shared list object both times:", first_call is second_call)   # True
    print("add_item_buggy.__defaults__:", add_item_buggy.__defaults__)

    print()

    fixed_first = add_item_fixed("x")
    fixed_second = add_item_fixed("y")
    print("add_item_fixed first call: ", fixed_first)      # ['x']  -- stays ['x'], unaffected
    print("add_item_fixed second call:", fixed_second)      # ['y']  -- independent, correct
    print("Same object this time:", fixed_first is fixed_second)   # False -- genuinely different lists


def main():
    print("--- Exercise 1 ---")
    exercise_1()
    print()

    print("--- Exercise 2 ---")
    exercise_2()
    print()

    print("--- Exercise 3 ---")
    exercise_3()


if __name__ == "__main__":
    main()
