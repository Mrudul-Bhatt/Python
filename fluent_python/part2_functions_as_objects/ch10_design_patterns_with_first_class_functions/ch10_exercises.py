"""
Chapter 10 exercises — Design Patterns with First-Class Functions
(Fluent Python, Part II).

See ch10_design_patterns_with_first_class_functions.md for the chapter
lesson these build on.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Customer:
    name: str
    fidelity: int


@dataclass
class Order:
    customer: Customer
    total: float
    promotion: object   # either a Promotion instance OR a plain function, per exercise


# ---------------------------------------------------------------------------
# Exercise 1 — Strategy pattern, classic OOP vs. function-based, side by side
#
# Build the same discount logic two ways and confirm they agree.
# ---------------------------------------------------------------------------

class Promotion(ABC):
    @abstractmethod
    def discount(self, order):
        ...


class FidelityPromo(Promotion):
    def discount(self, order):
        return order.total * 0.05 if order.customer.fidelity >= 1000 else 0


def total_discount_classic(order):
    return order.promotion.discount(order)


def fidelity_promo(order):
    return order.total * 0.05 if order.customer.fidelity >= 1000 else 0


def total_discount_functional(order):
    return order.promotion(order)


def exercise_1():
    loyal_customer = Customer("Alice", 1200)

    order_classic = Order(loyal_customer, 100.0, FidelityPromo())
    order_functional = Order(loyal_customer, 100.0, fidelity_promo)

    classic_result = total_discount_classic(order_classic)
    functional_result = total_discount_functional(order_functional)

    print("Classic OOP discount:    ", classic_result)
    print("Function-based discount: ", functional_result)
    print("Match:", classic_result == functional_result)


# ---------------------------------------------------------------------------
# Exercise 2 — best_promo via max() + generator expression
#
# Three promo functions. best_promo picks whichever gives the largest
# discount, per order -- different orders should pick different winners.
# ---------------------------------------------------------------------------

def bulk_order_promo(order):
    return order.total * 0.10 if order.total >= 200 else 0


def large_order_promo(order):
    return 15.0 if order.total > 150 else 0


def best_promo(order, promos):
    return max(promo(order) for promo in promos)


def exercise_2():
    promos = [fidelity_promo, bulk_order_promo, large_order_promo]

    loyal = Customer("Alice", 1200)
    casual = Customer("Bob", 100)

    order_a = Order(loyal, 100.0, None)     # small order, loyal customer
    order_b = Order(casual, 250.0, None)      # big order, casual customer
    order_c = Order(loyal, 160.0, None)        # medium order, loyal customer

    for label, order in [("order_a", order_a), ("order_b", order_b), ("order_c", order_c)]:
        print(f"{label}: best discount = {best_promo(order, promos)}")


# ---------------------------------------------------------------------------
# Exercise 3 — auto-discovery via globals()
#
# Filter the module's global namespace for *_promo functions instead of
# maintaining the list by hand, and confirm it matches the manual list.
# ---------------------------------------------------------------------------

def exercise_3():
    manual_promos = [fidelity_promo, bulk_order_promo, large_order_promo]

    auto_promos = [
        promo for name, promo in globals().items()
        if name.endswith("_promo") and name != "best_promo"
    ]

    print("Manual promos:        ", [p.__name__ for p in manual_promos])
    print("Auto-discovered promos:", [p.__name__ for p in auto_promos])
    print("Same set of functions:", set(manual_promos) == set(auto_promos))


# ---------------------------------------------------------------------------
# Exercise 4 — Command pattern: plain function vs. a callable class for undo
#
# A plain function suffices when no extra state is needed. A callable
# class is needed the moment the command must support undo, because undo
# requires remembering state between the execute and undo calls.
# ---------------------------------------------------------------------------

def make_add_command(target_list, item):
    def command():
        target_list.append(item)
    return command


class AddCommand:
    def __init__(self, target_list, item):
        self.target_list = target_list
        self.item = item
        self.executed = False

    def __call__(self):
        self.target_list.append(self.item)
        self.executed = True

    def undo(self):
        if self.executed:
            self.target_list.remove(self.item)
            self.executed = False


def exercise_4():
    cart = []

    add_apple = make_add_command(cart, "apple")   # plain function -- no undo needed
    add_apple()
    print("cart after function-based command:", cart)

    add_banana = AddCommand(cart, "banana")          # callable class -- supports undo
    add_banana()
    print("cart after callable-class command:", cart)

    add_banana.undo()
    print("cart after undoing the callable-class command:", cart)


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


if __name__ == "__main__":
    main()
