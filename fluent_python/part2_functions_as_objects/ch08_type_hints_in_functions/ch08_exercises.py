"""
Chapter 8 exercises — Type Hints in Functions (Fluent Python, Part II).

See ch08_type_hints_in_functions.md for the chapter lesson these build on.
"""

from typing import Any


# ---------------------------------------------------------------------------
# Exercise 1 — proving hints aren't enforced at runtime
#
# Write add(a: int, b: int) -> int. Call it correctly, then call it with
# strings instead -- show Python runs it anyway, silently producing a
# nonsense result instead of raising any kind of type error.
# ---------------------------------------------------------------------------

def add(a: int, b: int) -> int:
    return a + b


def exercise_1():
    print("add(2, 3):", add(2, 3))              # 5 -- used correctly

    result = add("2", "3")                        # violates the hint -- Python doesn't care
    print('add("2", "3"):', result)                 # "23" -- string concatenation, not addition!
    print("type of result:", type(result))            # <class 'str'>, not int as the hint promised
    print("No exception was raised -- the hint was purely advisory.")


# ---------------------------------------------------------------------------
# Exercise 2 — basic annotation syntax practice
#
# Write a couple of small, correctly-annotated functions and call them
# with values matching their hints.
# ---------------------------------------------------------------------------

def square(n: int) -> int:
    return n * n


def shout(text: str) -> str:
    return text.upper() + "!"


def exercise_2():
    print("square(5):", square(5))
    print('shout("hello"):', shout("hello"))


# ---------------------------------------------------------------------------
# Exercise 3 — collection type hints
#
# Write total(numbers: list[int]) -> int and
# lookup(table: dict[str, float], key: str) -> float.
# ---------------------------------------------------------------------------

def total(numbers: list[int]) -> int:
    return sum(numbers)


def lookup(table: dict[str, float], key: str) -> float:
    return table[key]


def exercise_3():
    print("total([1, 2, 3, 4]):", total([1, 2, 3, 4]))

    prices = {"widget": 9.99, "gadget": 4.50}
    print('lookup(prices, "gadget"):', lookup(prices, "gadget"))


# ---------------------------------------------------------------------------
# Exercise 4 — Optional/Union with `| None`, and the typed mutable-default fix
#
# Write find_user(user_id, users) -> str | None, returning None when the
# id isn't found. Rewrite the Chapter 6 add_item_fixed with proper hints.
# ---------------------------------------------------------------------------

def find_user(user_id: int, users: dict[int, str]) -> str | None:
    return users.get(user_id)   # .get() returns None automatically if the key is missing


def add_item(item: str, basket: list[str] | None = None) -> list[str]:
    if basket is None:
        basket = []
    basket.append(item)
    return basket


def exercise_4():
    users = {1: "alice", 2: "bob"}
    print("find_user(1, users):", find_user(1, users))     # "alice"
    print("find_user(99, users):", find_user(99, users))     # None -- not found

    first = add_item("apple")
    second = add_item("banana")
    print("first:", first)     # ['apple']
    print("second:", second)    # ['banana'] -- independent, thanks to the None-sentinel pattern


# ---------------------------------------------------------------------------
# Exercise 5 — Any as a deliberate escape hatch
#
# Write process(data: Any) -> Any that returns data unchanged. Call it
# with several unrelated types to show it accepts anything.
# ---------------------------------------------------------------------------

def process(data: Any) -> Any:
    return data


def exercise_5():
    print("process(42):", process(42))
    print('process("hello"):', process("hello"))
    print("process([1, 2, 3]):", process([1, 2, 3]))
    print("Any accepted every type above -- it deliberately opts out of type checking.")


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
