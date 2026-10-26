# Ch01 — Line-by-line walkthrough of `ch01_exercises.py`

Companion notes to [ch01_exercises.py](ch01_exercises.py) (Fluent Python Part I, Chapter 1 exercises). See also [Ch01_line_by_line_walkthrough.md](Ch01_line_by_line_walkthrough.md) for the `FrenchDeck` example these exercises build on.

## Lines 1-6: module docstring

A triple-quoted string at the very top of a file is the *module* docstring — same idea as a function docstring, but describing the whole file. Shows up if someone does `help(ch01_exercises)`.

## Line 8: `import random`

Needed for `random.choice()` later in `main()`.

## Exercise 1 — `Playlist` (lines 19-30)

```python
class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)
```

`list(songs)` makes a fresh, independent list copy of whatever `songs` you pass in. Why not just `self._songs = songs`? Because if someone passed in an actual list and later mutated *their* original list, `self._songs` would silently change too (lists are passed by reference, not copied automatically). Wrapping in `list(...)` protects against that — and it also means you could pass in something that *isn't* already a list (like a tuple) and it'd still work.

```python
    def __len__(self):
        return len(self._songs)

    def __getitem__(self, position):
        return self._songs[position]
```

Identical pattern to `FrenchDeck` — both hooks just forward to the real list, which already knows how to do everything.

## Exercise 2 — `PlaylistWithRepr(Playlist)` (lines 43-51)

```python
class PlaylistWithRepr(Playlist):
```

The parentheses after the class name mean **inheritance** — "this class *is a* `Playlist`, plus extra stuff." Equivalent to C#'s `class PlaylistWithRepr : Playlist`. Formal inheritance isn't covered until Fluent Python Ch. 14, but the short version: `PlaylistWithRepr` automatically gets `__init__`, `__len__`, and `__getitem__` for free from `Playlist` — only the *new* methods being added need to be written.

```python
    def __repr__(self):
        return f"Playlist({self._songs!r})"
```

The `!r` inside the `{ }` is a conversion flag — it means "use `repr()` on this value instead of `str()` before inserting it." Why it matters: `str(["Song A"])` and `repr(["Song A"])` look the same for a list of strings, but try it on a single string — `str("hi")` is `hi`, while `repr("hi")` is `'hi'` (with quotes). Using `!r` keeps `__repr__`'s promise from Chapter 1: it should look like valid Python code, quotes and all.

```python
    def __str__(self):
        return f"Playlist with {len(self._songs)} songs"
```

Calls the plain built-in `len()` on the list — note this is *inside* the class but still goes through the normal `len()` function, not `self.__len__()` directly (both would work, but calling `len(self._songs)` is the idiomatic way).

## Exercise 3 — `Money` (lines 64-88)

```python
    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency
```

`isinstance(other, Money)` checks "is `other` actually a `Money` object?" — roughly C#'s `other is Money`. `NotImplemented` (no parentheses — it's a constant value, not a function call) is a special signal, distinct from the exception `NotImplementedError`. Returning it tells Python's `==` machinery "I personally don't know how to compare myself to this other type — you figure out what to do" (Python will then try the other object's `__eq__`, and ultimately fall back to `False` if nobody can answer). It's not an error — it's a polite "not my job."

```python
    def __bool__(self):
        return self.amount != 0
```

Hook for truthiness — `Money(0, "USD")` is falsy, any nonzero amount is truthy.

```python
    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f"Cannot add {self.currency} to {other.currency}")
        return Money(self.amount + other.amount, self.currency)
```

Two different failure modes, deliberately: wrong *type* entirely → `NotImplemented` (lets Python try other strategies); right type but mismatched *currency* → a hard `raise ValueError`, because there's no sensible fallback for that — it's a real user error, not a "maybe someone else knows how" situation.

## `main()` (lines 91-127)

```python
    playlist = Playlist(["Song A", "Song B", "Song C", "Song D"])
    playlist.__len__()
    playlist.__getitem__(1)
```

These two lines call the dunder methods *directly* — proving they're just regular methods that can technically be called by name. Their results aren't printed or stored anywhere, so these two lines currently do nothing visible. Useful to try once, but not idiomatic — the convention is `len(playlist)` and `playlist[1]`, letting Python call the dunder methods for you, which the very next lines do correctly.

The rest of `main()` exercises each class and prints results matching the expected-output comments next to each line.
