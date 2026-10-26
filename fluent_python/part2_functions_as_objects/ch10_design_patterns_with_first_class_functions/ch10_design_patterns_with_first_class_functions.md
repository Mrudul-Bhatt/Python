## Chapter 10: Design Patterns with First-Class Functions

This is the payoff chapter for all of Part II — it's less about new syntax and more about realizing what Chapters 7 and 9 already unlocked: several classic object-oriented design patterns exist specifically to compensate for a language that *lacks* first-class functions. Python has them, so some patterns collapse dramatically.

### The core thesis

Design patterns aren't universal truths — they're solutions to recurring problems **caused by a particular language's limitations**. The Gang-of-Four patterns were catalogued using C++/Smalltalk-era languages where "pass a piece of behavior around" required building a class and an object just to hold one method. In a language where functions are already values you can pass, return, and store (Chapter 7) — several of those patterns either disappear or reduce to "just use a function."

### Case study: Strategy, the classic OOP way

A discount-calculation system: an abstract `Promotion` with a `discount(order)` method, and one subclass per discount strategy:

```python
from abc import ABC, abstractmethod

class Promotion(ABC):
    @abstractmethod
    def discount(self, order):
        ...

class FidelityPromo(Promotion):
    def discount(self, order):
        return order.total * 0.05 if order.customer.fidelity >= 1000 else 0

class BulkItemPromo(Promotion):
    def discount(self, order):
        ...   # different logic

class Order:
    def __init__(self, customer, cart, promotion):
        self.customer = customer
        self.cart = cart
        self.promotion = promotion   # an INSTANCE of some Promotion subclass

    def total_discount(self):
        return self.promotion.discount(self)
```

Every new discount strategy means a new class, inheriting from an abstract base, instantiated somewhere, just to hold one method.

### The same thing, refactored with first-class functions

```python
def fidelity_promo(order):
    return order.total * 0.05 if order.customer.fidelity >= 1000 else 0

def bulk_item_promo(order):
    ...   # same logic, now just a plain function

class Order:
    def __init__(self, customer, cart, promotion):
        self.customer = customer
        self.cart = cart
        self.promotion = promotion   # just a FUNCTION, no class needed

    def total_discount(self):
        return self.promotion(self)   # call it directly
```

No abstract base class, no subclassing, no instantiation ceremony. A "strategy" is just a function that takes an order and returns a discount — which is all it ever needed to be.

**C# connection — you've likely already done this.** This is exactly the shift C# itself made once delegates/`Func<>`/lambdas became idiomatic: `list.Sort(Comparison<T> comparer)`, or any LINQ call like `.Where(x => x.Score > 50)`, *is* the Strategy pattern — a swappable piece of behavior passed as a value — implemented via a delegate instead of an interface hierarchy. You've probably been doing this pattern intuitively in C# without necessarily labeling it; Python just leans into it harder since there's no delegate type needed at all — any function already qualifies.

### Finding the best strategy automatically

```python
promos = [fidelity_promo, bulk_item_promo, large_order_promo]

def best_promo(order):
    return max(promo(order) for promo in promos)
```

`promo(order) for promo in promos` is a generator expression (Chapter 2) — lazily computing each discount, and `max()` picks the largest. Adding a new discount strategy now means adding one function and appending it to `promos` — no new class, no touching `Order` at all.

### Removing even the manual list: strategy auto-discovery

Maintaining `promos` by hand means remembering to add every new function to the list — easy to forget. Since functions are just objects sitting in a namespace (and `globals()` is literally a `dict` mapping names to whatever's defined at module level — Chapter 3's dictionaries, directly reused), you can discover them automatically:

```python
promos = [promo for name, promo in globals().items()
          if name.endswith("_promo") and name != "best_promo"]
```

This filters the module's own global namespace for anything whose name ends in `_promo` (excluding `best_promo` itself) — functions that follow a naming convention get picked up without anyone maintaining a list by hand.

### Brief mention: Command pattern

Classically, Command wraps "an action to perform later" in an object with an `execute()` method — useful for things like undo/redo stacks or deferred GUI actions. The function-based equivalent: a command can just *be* a function — calling it directly replaces calling `.execute()`. When a command needs to carry its own state (e.g., to support undo), a callable class (`__call__`, from Chapter 7/9) stands in for what would otherwise be a whole Command class hierarchy — the same closure-vs-class choice from Chapter 9 applies here too.

### The takeaway

This isn't "classes are bad" — it's "pick the simplest tool that solves the actual problem." When the thing varying between cases is *just a piece of behavior with a fixed shape* (one input, one output), a plain function is usually enough — no need to reach for interfaces, inheritance, and class hierarchies just because that's the pattern's textbook presentation. Part II's recurring thread — functions as objects, higher-order functions, closures, decorators — all converges here: once you treat functions as ordinary values, several design patterns stop being necessary scaffolding and become simple composition.
