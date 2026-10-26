# Ch01 — Line-by-line walkthrough of `ch01_data_model.py`

Companion notes to [ch01_data_model.py](ch01_data_model.py) (Fluent Python Part I, Chapter 1: The Python Data Model). Goes through every line, nothing assumed.

## Line 1: `import collections`

This loads a module from Python's standard library — same idea as `using System.Collections.Generic;` in C#. `collections` contains helper tools for building data structures. We only use one tool from it: `namedtuple`.

## Line 6: `Card = collections.namedtuple("Card", ["rank", "suit"])`

The strangest-looking line, so let's isolate it. `namedtuple` is a **function that builds a brand-new class for you** and hands it back.

- First argument `"Card"` — the name you want this new class to have.
- Second argument `["rank", "suit"]` — the field names it should have.
- The function *returns* that new class, and we store it in the variable `Card`.

After this line runs, `Card` is usable exactly like a tiny class you wrote by hand:

```python
ace_of_spades = Card("A", "spades")
ace_of_spades.rank    # "A"
ace_of_spades.suit    # "spades"
print(ace_of_spades)  # Card(rank='A', suit='spades')  — printing works for free
```

C# equivalent, if you wrote it by hand: `record Card(string Rank, string Suit);` — a tiny immutable data holder. `namedtuple` just generates that for you instead of you typing a class.

## Line 9: `class FrenchDeck:`

Starts defining a new class. Everything indented below, until the indentation goes back to column 0, belongs to this class.

## Line 10: `ranks = [str(n) for n in range(2, 11)] + list("JQKA")`

This is a **class attribute** — one shared value that belongs to `FrenchDeck` itself, not to any particular deck. Break the right-hand side into pieces:

```python
range(2, 11)                       # the numbers 2,3,4,5,6,7,8,9,10 (11 is NOT included)
[str(n) for n in range(2, 11)]     # ['2','3','4','5','6','7','8','9','10']  — turn each number into a string
list("JQKA")                       # ['J','Q','K','A']  — splitting a string into its individual characters
```

Then `+` joins the two lists end to end:
```python
ranks = ['2','3','4','5','6','7','8','9','10','J','Q','K','A']   # 13 items
```

## Line 11: `suits = "spades diamonds clubs hearts".split()`

`.split()` with no arguments splits a string wherever there's whitespace:
```python
suits = ['spades', 'diamonds', 'clubs', 'hearts']   # 4 items
```

## Lines 13-16: `__init__` (the constructor)

Runs once, automatically, when you write `FrenchDeck()`. `self` means "the specific deck being built right now."

```python
self._cards = [Card(rank, suit) for suit in self.suits for rank in self.ranks]
```

This comprehension has **two `for` clauses**, which is exactly a nested loop written inline. It's the same as writing:

```python
self._cards = []
for suit in self.suits:        # outer loop: 4 suits
    for rank in self.ranks:    # inner loop: 13 ranks, for EACH suit
        self._cards.append(Card(rank, suit))
```

4 suits × 13 ranks = 52 `Card` objects, all collected into one flat list stored as `self._cards`. Because it's assigned to `self.`, it becomes this particular deck's own data (an *instance attribute*) — a different `FrenchDeck()` would get its own separate list of 52 cards. The leading underscore in `_cards` is just a convention meaning "internal, don't poke at this from outside."

## Lines 18-20: `__len__`

```python
def __len__(self):
    return len(self._cards)
```

This is a **hook**, not something you call yourself. When you write `len(some_deck)` anywhere in your code, Python secretly calls `some_deck.__len__()` for you. Here, that just forwards to the length of the internal list (52).

## Lines 22-25: `__getitem__`

```python
def __getitem__(self, position):
    return self._cards[position]
```

Same idea: when you write `some_deck[5]` or `some_deck[0:3]`, Python secretly calls `some_deck.__getitem__(5)` or `some_deck.__getitem__(slice(0, 3))`. Here it just hands that straight to the real list, which already knows how to handle both a single index and a slice.

## Putting it together — why bother with just these two methods?

Because Python's built-ins (`len()`, `for`, `in`, `random.choice()`, indexing `[ ]`) are all written to call `__len__`/`__getitem__` under the hood when they see an object that has them. So this tiny class gets all of this **for free**, with no extra code:

```python
deck = FrenchDeck()
len(deck)                 # 52                   → via __len__
deck[0]                   # Card('2', 'spades')   → via __getitem__
deck[:3]                   # a slice, still via __getitem__
for card in deck: ...      # loops by repeatedly calling __getitem__(0), (1), (2)...
Card('A', 'hearts') in deck   # also works, same mechanism
```

See [Ch01_bare_class_demo.md](Ch01_bare_class_demo.md) for what happens if `__len__`/`__getitem__` are *not* implemented.
