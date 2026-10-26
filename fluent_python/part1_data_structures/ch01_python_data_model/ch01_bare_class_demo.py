"""
Ch01 — what happens WITHOUT __len__ and __getitem__.

Companion demo to ch01_data_model.py and Ch01_bare_class_demo.md. Proves
that len(), indexing, for, in, and random.choice() are not "free" on any
object — each one depends on a specific dunder method being present.
"""

import random


class BareDeck:
    def __init__(self):
        self._cards = list(range(52))   # same 52 items, no dunder methods at all


def main():
    deck = BareDeck()

    print("Trying len(deck):")
    try:
        len(deck)
    except TypeError as e:
        print("  TypeError:", e)

    print("Trying deck[0]:")
    try:
        deck[0]
    except TypeError as e:
        print("  TypeError:", e)

    print("Trying for card in deck:")
    try:
        for card in deck:
            pass
    except TypeError as e:
        print("  TypeError:", e)

    print("Trying 5 in deck:")
    try:
        5 in deck
    except TypeError as e:
        print("  TypeError:", e)

    print("Trying random.choice(deck):")
    try:
        random.choice(deck)
    except TypeError as e:
        print("  TypeError:", e)


if __name__ == "__main__":
    main()
