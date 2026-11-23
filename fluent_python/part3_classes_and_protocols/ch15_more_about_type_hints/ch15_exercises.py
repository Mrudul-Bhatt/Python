"""
Chapter 15 exercises — More About Type Hints (Fluent Python, Part III).

See ch15_more_about_type_hints.md for the chapter lesson these build on.

IMPORTANT, per Chapter 8: none of these hints are enforced at runtime.
Every exercise below demonstrates correct RUNTIME behavior -- the actual
type-safety benefit (catching a wrong-type call before it ever runs) is
something only a static checker like mypy/Pyright would show, by refusing
to pass on misuse that Python itself would happily execute anyway.
"""

from numbers import Number
from typing import Generic, Self, TypeVar, overload


# ---------------------------------------------------------------------------
# Exercise 1 — TypeVar: same type in, same type out
# ---------------------------------------------------------------------------

T = TypeVar("T")


def first(items: list[T]) -> T:
    return items[0]


def exercise_1():
    ints = [10, 20, 30]
    strs = ["a", "b", "c"]

    print("first(ints):", first(ints), "| type:", type(first(ints)).__name__)
    print("first(strs):", first(strs), "| type:", type(first(strs)).__name__)
    print("(mypy would know first(ints) -> int and first(strs) -> str, from the SAME function)")


# ---------------------------------------------------------------------------
# Exercise 2 — Generic[T]: a reusable, type-parameterized Stack
# ---------------------------------------------------------------------------

class Stack(Generic[T]):
    def __init__(self) -> None:
        self.items: list[T] = []

    def push(self, item: T) -> None:
        self.items.append(item)

    def pop(self) -> T:
        return self.items.pop()

    def __repr__(self) -> str:
        return f"Stack({self.items!r})"


def exercise_2():
    int_stack: Stack[int] = Stack()   # the [int] here is purely a hint for the type checker
    int_stack.push(1)
    int_stack.push(2)
    print("int_stack:", int_stack)
    print("int_stack.pop():", int_stack.pop())

    str_stack: Stack[str] = Stack()
    str_stack.push("a")
    str_stack.push("b")
    print("str_stack:", str_stack)
    print("str_stack.pop():", str_stack.pop())

    # Subscripting is legal at RUNTIME too -- Stack[int] returns a generic
    # alias, and calling it still constructs a plain Stack instance.
    also_int_stack = Stack[int]()
    also_int_stack.push(99)
    print("Stack[int]() instance works the same way:", also_int_stack)


# ---------------------------------------------------------------------------
# Exercise 3 — bounded TypeVar
# ---------------------------------------------------------------------------

NumT = TypeVar("NumT", bound=Number)


def largest(items: list[NumT]) -> NumT:
    return max(items)


def exercise_3():
    print("largest([3, 1, 4, 1, 5]):", largest([3, 1, 4, 1, 5]))
    print("largest([2.5, 9.9, 1.1]):", largest([2.5, 9.9, 1.1]))
    print("(mypy would REJECT largest(['a', 'b']) -- str is not a Number --")
    print(" but Python itself still runs it fine, since str supports max()/comparison too)")
    print("largest(['a', 'b']) at runtime anyway:", largest(["a", "b"]))


# ---------------------------------------------------------------------------
# Exercise 4 — typing.Self: chainable builder methods
# ---------------------------------------------------------------------------

class Builder:
    def __init__(self) -> None:
        self.parts: list[str] = []

    def add(self, part: str) -> Self:
        self.parts.append(part)
        return self

    def build(self) -> str:
        return " ".join(self.parts)


class LoudBuilder(Builder):
    def add(self, part: str) -> Self:
        return super().add(part.upper())


def exercise_4():
    result = Builder().add("hello").add("world").build()
    print("Builder chain result:", result)

    loud_result = LoudBuilder().add("hello").add("world").build()
    print("LoudBuilder chain result:", loud_result)
    print("(Self tells a type checker LoudBuilder().add(...) still returns a")
    print(" LoudBuilder, not a plain Builder -- so .add() can keep being chained)")


# ---------------------------------------------------------------------------
# Exercise 5 — @overload: one real implementation, multiple type-checked shapes
# ---------------------------------------------------------------------------

@overload
def process(value: int) -> str: ...
@overload
def process(value: str) -> list[str]: ...
def process(value):
    if isinstance(value, int):
        return str(value)
    return list(value)


def exercise_5():
    print("process(5):", process(5), "| type:", type(process(5)).__name__)
    print('process("abc"):', process("abc"), "| type:", type(process("abc")).__name__)
    print("(The @overload stubs above are invisible at runtime -- only the final,")
    print(" undecorated `process` ever actually executes; mypy uses the stubs to know")
    print(" process(int) -> str and process(str) -> list[str] are the only valid shapes)")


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
