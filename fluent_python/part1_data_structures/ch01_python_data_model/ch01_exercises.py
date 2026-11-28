"""
Chapter 1 exercises — The Python Data Model (Fluent Python, Part I).

See ../../../PLANNING_DOCS/03_PYTHON_PHASE_PLAN.md and ../../../syntax_foundations/ for the
preceding syntax crash course that these exercises assume.
"""

import random

# ---------------------------------------------------------------------------
# Exercise 1 — minimal protocol
#
# Write a Playlist class wrapping a list of song-name strings. Implement
# only __len__ and __getitem__. Confirm len(), indexing, slicing, for, in,
# and random.choice() all work without writing them.
# ---------------------------------------------------------------------------


class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)

    def __len__(self):
        # Called by len(playlist).
        return len(self._songs)

    def __getitem__(self, position):
        # Called by playlist[i] / playlist[i:j], and indirectly by `for`,
        # `in`, and random.choice() — none of which are written below.
        return self._songs[position]


# ---------------------------------------------------------------------------
# Exercise 2 — representations
#
# Add __repr__ to Playlist so it prints something useful in the REPL
# instead of the default <Playlist object at 0x...>. Add a __str__ that
# gives a friendlier message like "Playlist with 4 songs". Confirm print(p)
# uses __str__ while repr(p) uses __repr__.
# ---------------------------------------------------------------------------


class PlaylistWithRepr(Playlist):
    def __repr__(self):
        # Developer-facing: looks like valid Python that recreates the object.
        return f"Playlist({self._songs!r})"

    def __str__(self):
        # End-user-facing: what print()/str() show. Falls back to __repr__
        # if this isn't defined — here we give it a friendlier message.
        return f"Playlist with {len(self._songs)} songs"


# ---------------------------------------------------------------------------
# Exercise 3 — operators with guard rails
#
# Write a Money class with amount and currency. Implement __add__ so adding
# same-currency Money works but adding different currencies raises
# ValueError. Implement __eq__ so two Money objects with the same
# amount/currency compare equal. Implement __bool__ so zero amount is falsy.
# ---------------------------------------------------------------------------


class Money:
    def __init__(self, amount, currency):
        self.amount = amount
        self.currency = currency

    def __repr__(self):
        return f"Money({self.amount!r}, {self.currency!r})"

    def __eq__(self, other):
        # Returning NotImplemented (not raising) lets Python fall back to
        # other comparison strategies instead of hard-failing on bad types.
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __bool__(self):
        # Hook for `if money:` / bool(money) — zero amount is falsy.
        return self.amount != 0

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f"Cannot add {self.currency} to {other.currency}")
        return Money(self.amount + other.amount, self.currency)


def main():
    # --- Exercise 1 demo ---
    playlist = Playlist(["Song A", "Song B", "Song C", "Song D"])
    playlist.__len__()
    playlist.__getitem__(1)
    print(len(playlist))  # 4
    print(playlist[1])  # Song B
    print(playlist[1:3])  # ['Song B', 'Song C']
    for song in playlist:
        print(song)
    print("Song C" in playlist)  # True
    print(random.choice(playlist))  # a random song

    print()

    # --- Exercise 2 demo ---
    p = PlaylistWithRepr(["Song A", "Song B"])
    print(repr(p))  # Playlist(['Song A', 'Song B'])
    print(p)  # Playlist with 2 songs   <- print() calls __str__

    print()

    # --- Exercise 3 demo ---
    a, b = Money(5, "USD"), Money(10, "USD")
    print(a + b)  # Money(15, 'USD')
    print(a == Money(5, "USD"))  # True
    print(bool(Money(0, "USD")))  # False
    print(bool(a))  # True

    try:
        a + Money(10, "EUR")
    except ValueError as e:
        print(e)  # Cannot add USD to EUR


if __name__ == "__main__":
    main()
