import collections

# namedtuple gives us a lightweight "value object" for free: it comes
# with __repr__, __eq__, and attribute access already implemented —
# a small preview of "honoring a protocol buys you behavior".
Card = collections.namedtuple("Card", ["rank", "suit"])


class FrenchDeck:
    ranks = [str(n) for n in range(2, 11)] + list("JQKA")
    suits = "spades diamonds clubs hearts".split()

    def __init__(self):
        # Build all 52 cards once; every dunder method below just
        # delegates to this plain list — there's no "magic" storage.
        self._cards = [Card(rank, suit) for suit in self.suits for rank in self.ranks]

    def __len__(self):
        # Called by len(deck). Lets len() work on our object.
        return len(self._cards)

    def __getitem__(self, position):
        # Called by deck[i] and deck[i:j], and INDIRECTLY by `for`,
        # `in`, and random.choice() — none of which we wrote ourselves.
        return self._cards[position]
