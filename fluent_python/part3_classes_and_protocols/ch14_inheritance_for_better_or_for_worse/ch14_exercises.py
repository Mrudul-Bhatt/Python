"""
Chapter 14 exercises — Inheritance: For Better or for Worse
(Fluent Python, Part III).

See ch14_inheritance_for_better_or_for_worse.md for the chapter lesson
these build on.
"""


# ---------------------------------------------------------------------------
# Exercise 1 — super() extending __init__, and what breaks without it
# ---------------------------------------------------------------------------

class Animal:
    def __init__(self, name):
        self.name = name


class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)   # let Animal set self.name first
        self.breed = breed


class BadDog(Animal):
    def __init__(self, name, breed):
        self.breed = breed   # forgot super().__init__(name) -- self.name never gets set!


def exercise_1():
    dog = Dog("Rex", "Labrador")
    print("dog.name:", dog.name, "| dog.breed:", dog.breed)

    bad_dog = BadDog("Fido", "Poodle")
    print("bad_dog.breed:", bad_dog.breed)
    try:
        print("bad_dog.name:", bad_dog.name)
    except AttributeError as e:
        print("bad_dog.name raises AttributeError:", e)


# ---------------------------------------------------------------------------
# Exercise 2 — multiple inheritance + MRO: order determines resolution
# ---------------------------------------------------------------------------

class A:
    def greet(self):
        return "A"


class B:
    def greet(self):
        return "B"


class C(A, B):
    pass


class C2(B, A):
    pass


def exercise_2():
    print("C.__mro__: ", [cls.__name__ for cls in C.__mro__])
    print("C().greet():", C().greet())

    print("C2.__mro__: ", [cls.__name__ for cls in C2.__mro__])
    print("C2().greet():", C2().greet())


# ---------------------------------------------------------------------------
# Exercise 3 — cooperative multiple inheritance: the diamond problem, solved
#
# Child(Left, Right), both Left and Right inherit from Base. Every class
# calls super().__init__() cooperatively. Base.__init__ should run exactly
# ONCE, not twice, despite being reachable through two paths.
# ---------------------------------------------------------------------------

call_log = []


class Base:
    def __init__(self):
        call_log.append("Base.__init__")


class Left(Base):
    def __init__(self):
        call_log.append("Left.__init__ (before super)")
        super().__init__()


class Right(Base):
    def __init__(self):
        call_log.append("Right.__init__ (before super)")
        super().__init__()


class Child(Left, Right):
    def __init__(self):
        call_log.append("Child.__init__ (before super)")
        super().__init__()


def exercise_3():
    print("Child.__mro__:", [cls.__name__ for cls in Child.__mro__])

    Child()
    print("Call log:", call_log)
    print("Base.__init__ ran exactly once:", call_log.count("Base.__init__") == 1)


# ---------------------------------------------------------------------------
# Exercise 4 — mixins
# ---------------------------------------------------------------------------

class ComparableMixin:
    def __ne__(self, other):
        return not self.__eq__(other)


class Point(ComparableMixin):
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)


def exercise_4():
    p1 = Point(1, 2)
    p2 = Point(1, 2)
    p3 = Point(9, 9)

    print("p1 == p2:                      ", p1 == p2)
    print("p1 != p3 (via mixin's __ne__):", p1 != p3)
    print("p1 != p2 (via mixin's __ne__):", p1 != p2)


# ---------------------------------------------------------------------------
# Exercise 5 — composition over inheritance
#
# Car HOLDS a logger instead of inheriting from a Logger class. Swapping
# in a FakeLogger for testing requires zero changes to Car's class
# hierarchy -- just passing a different object in.
# ---------------------------------------------------------------------------

class Logger:
    def log(self, message):
        print(f"[LOG] {message}")


class FakeLogger:
    def __init__(self):
        self.messages = []

    def log(self, message):
        self.messages.append(message)


class Car:
    def __init__(self, logger=None):
        self.logger = logger if logger is not None else Logger()

    def drive(self):
        self.logger.log("Car is driving")


def exercise_5():
    car = Car()
    car.drive()   # prints via the real Logger

    test_car = Car(logger=FakeLogger())
    test_car.drive()
    print("FakeLogger captured:", test_car.logger.messages)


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
