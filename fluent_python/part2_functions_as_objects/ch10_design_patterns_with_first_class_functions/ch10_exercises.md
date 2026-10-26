# Ch10 — Explanation of `ch10_exercises.py`

Companion notes to [ch10_exercises.py](ch10_exercises.py) (Fluent Python Part II, Chapter 10 exercises). See [ch10_design_patterns_with_first_class_functions.md](ch10_design_patterns_with_first_class_functions.md) for the chapter lesson these build on.

## Exercise 1 — Strategy pattern, classic OOP vs. function-based

```python
class FidelityPromo(Promotion):
    def discount(self, order):
        return order.total * 0.05 if order.customer.fidelity >= 1000 else 0

def total_discount_classic(order):
    return order.promotion.discount(order)
```

```python
def fidelity_promo(order):
    return order.total * 0.05 if order.customer.fidelity >= 1000 else 0

def total_discount_functional(order):
    return order.promotion(order)
```

Both versions compute the exact same discount logic. The only real difference is *what* `order.promotion` is: in the classic version it's an **instance** of a `Promotion` subclass, and `total_discount_classic` calls `.discount(order)` on it; in the functional version it's just the **function itself**, and `total_discount_functional` calls it directly as `order.promotion(order)`. Both print `5.0` for the same loyal customer and order total, proving the simplification changes nothing about the result — only how much ceremony it took to express it.

## Exercise 2 — `best_promo` via `max()` + generator expression

```python
def best_promo(order, promos):
    return max(promo(order) for promo in promos)
```

`promo(order) for promo in promos` is a generator expression — for each function in the `promos` list, call it with `order` and produce its discount value, one at a time, without building an intermediate list first. `max()` consumes that generator and keeps the largest value it sees.

Three different orders picked three different winners:
- `order_a` (small total, loyal customer): only `fidelity_promo` applies → `5.0` wins by default.
- `order_b` (large total, casual customer): `fidelity_promo` gives `0` (not loyal enough), but `bulk_order_promo` (`25.0`) beats `large_order_promo` (`15.0`).
- `order_c` (medium total, loyal customer): `fidelity_promo` only gives `8.0` worth of 5%, but `large_order_promo`'s flat `15.0` is bigger, so it wins instead.

This is the practical point of the pattern: `best_promo` never needed to know *which* strategy would win for a given order — it just calls all of them and takes the best result.

## Exercise 3 — auto-discovery via `globals()`

```python
auto_promos = [
    promo for name, promo in globals().items()
    if name.endswith("_promo") and name != "best_promo"
]
```

`globals()` returns the module's own global namespace as a real `dict` — every top-level name defined in this file, mapped to its value, exactly like any other dict from Chapter 3. The comprehension filters that dict for names ending in `_promo`, specifically excluding `"best_promo"` itself (which would otherwise match, since it does end in that same substring). The printed `['fidelity_promo', 'bulk_order_promo', 'large_order_promo']` matches the manually-written list exactly, confirming the automatic approach found the same functions without anyone having to remember to list them by hand.

## Exercise 4 — Command pattern: function vs. callable class for undo

```python
def make_add_command(target_list, item):
    def command():
        target_list.append(item)
    return command
```

A closure (Chapter 9) that remembers `target_list` and `item`. Calling `add_apple()` appends `"apple"` — that's the entire job of a Command object in the classic pattern, reduced to one function call.

```python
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
```

The moment "undo" enters the picture, a plain function isn't enough — undoing requires remembering *whether* the command already ran, so it isn't undone twice or undone without having run. `self.executed` is exactly that memory. `AddCommand` is callable (`__call__`, from Chapter 7/9) so `add_banana()` still reads like calling a function, but it's really invoking the instance's `__call__` method, which is why it can also expose a *second* method (`undo`) that a plain function never could. This is the same closure-vs-class decision from Chapter 9's `make_averager` vs. `Averager` — reach for a class specifically when there's more than one operation to expose, or when inspecting/resetting the state from outside matters.

## `main()`

Calls the four exercise functions in order with separating headers/blank lines — nothing new syntactically.
