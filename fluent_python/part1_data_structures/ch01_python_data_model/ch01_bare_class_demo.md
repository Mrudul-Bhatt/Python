# Ch01 — what happens without `__len__`/`__getitem__`

Companion notes to [Ch01_bare_class_demo.py](Ch01_bare_class_demo.py), which defines a `BareDeck` class with no dunder methods at all and tries `len()`, indexing, `for`, `in`, and `random.choice()` on it.

## The question

[ch01_data_model.py](ch01_data_model.py)'s `FrenchDeck` gets `len()`, indexing, slicing, `for`, `in`, and `random.choice()` "for free" just by implementing `__len__` and `__getitem__`. What happens if a class implements **neither**?

## The answer — every one of them fails, with a `TypeError` naming the missing hook

| Operation | Error without the dunder method |
|---|---|
| `len(deck)` | `object of type 'BareDeck' has no len()` |
| `deck[0]` | `'BareDeck' object is not subscriptable` |
| `for card in deck:` | `'BareDeck' object is not iterable` |
| `5 in deck` | `argument of type 'BareDeck' is not iterable` |
| `random.choice(deck)` | `object of type 'BareDeck' has no len()` |

Run `Ch01_bare_class_demo.py` yourself to see these printed directly.

## Why this is the core lesson of Chapter 1

None of this syntax is magic that "just works" on any object. `len()`, `[ ]`, `for`, `in` are themselves written (inside the Python interpreter) to look for a specific dunder method on whatever object you hand them, and to raise exactly this `TypeError` if it isn't there.

A few details worth noticing in the error table:

- `random.choice(deck)` fails with the *same* error as `len(deck)` — because `random.choice()`'s own implementation starts by calling `len()` on whatever you give it, to know the valid index range. It never even gets to try indexing.
- `for`/`in` both say "not iterable" — because without `__getitem__` (or `__iter__`, the "proper" way to support iteration, covered later in Fluent Python Part IV), Python has no way to step through the object's contents.
- Adding back just `__len__` and `__getitem__` — as `FrenchDeck` does — is enough to make every one of these pass, because those two are the specific hooks `for`, `in`, indexing, and `random.choice()` all fall back to when there's no dedicated `__iter__`.

**Pattern to internalize:** whenever Python syntax "just works" on a custom object, there's always a specific dunder method backing it — and you can always ask "which one?" and go check.
