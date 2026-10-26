"""
Chapter 3 exercises — Dictionaries and Sets (Fluent Python, Part I).

See ch03_dictionaries_and_sets.md for the chapter lesson these build on.
"""

from collections import defaultdict


# ---------------------------------------------------------------------------
# Exercise 1 — merging dicts & setdefault vs. defaultdict
#
# Merge defaults and user_prefs with | and confirm which value wins on the
# overlapping key. Write group_by_first_letter(words) using .setdefault(),
# then rewrite it using collections.defaultdict, and confirm both agree.
# ---------------------------------------------------------------------------

def group_by_first_letter_setdefault(words):
    groups = {}
    for word in words:
        groups.setdefault(word[0], []).append(word)
    return groups


def group_by_first_letter_defaultdict(words):
    groups = defaultdict(list)
    for word in words:
        groups[word[0]].append(word)
    return dict(groups)   # convert back to a plain dict for a clean comparison/print


def exercise_1():
    defaults = {"theme": "light", "retries": 3}
    user_prefs = {"retries": 5}
    config = defaults | user_prefs
    print("Merged config:", config)   # retries=5 wins -- the RIGHT-hand side wins on overlap

    words = ["cat", "car", "dog", "do", "ant", "ape"]

    setdefault_result = group_by_first_letter_setdefault(words)
    defaultdict_result = group_by_first_letter_defaultdict(words)

    print("setdefault version:  ", setdefault_result)
    print("defaultdict version: ", defaultdict_result)
    print("Both equal:", setdefault_result == defaultdict_result)


# ---------------------------------------------------------------------------
# Exercise 2 — hashability, and why frozenset exists
#
# Try using a list as a dict key and catch the TypeError. Build a price
# cache keyed by frozenset(toppings) so order doesn't matter, then show a
# plain set still can't be used as a key.
# ---------------------------------------------------------------------------

def price_for_toppings(toppings, price_cache):
    key = frozenset(toppings)   # order-independent, and hashable unlike a plain set
    if key not in price_cache:
        print(f"  (computing price for {sorted(toppings)}...)")
        price_cache[key] = 8 + len(toppings) * 1.5
    return price_cache[key]


def exercise_2():
    # Part A: a list as a dict key fails -- lists are mutable, so unhashable.
    cache = {}
    try:
        cache[[1, 2]] = "x"
    except TypeError as e:
        print("TypeError using a list as a key:", e)

    # Part B: frozenset as a key for order-independent lookups.
    price_cache = {}
    price_a = price_for_toppings({"cheese", "olives"}, price_cache)
    price_b = price_for_toppings({"olives", "cheese"}, price_cache)  # same combo, diff set object
    print("Price A:", price_a, "| Price B:", price_b, "| same cache hit:", price_a == price_b)
    print("Cache has only one entry:", len(price_cache) == 1)

    # Part C: a plain set still can't be used as a key -- same reason as the list above.
    try:
        price_cache[{"cheese", "olives"}] = 10
    except TypeError as e:
        print("TypeError using a set as a key:", e)


# ---------------------------------------------------------------------------
# Exercise 3 — set operations + live dict views
#
# Use set operators to find users both subscribed and active, subscribed
# but not active, and all unique users across both. Then grab a dict's
# .keys() view, mutate the dict afterward, and confirm the view updates
# live.
# ---------------------------------------------------------------------------

def exercise_3():
    subscribed = {"alice", "bob", "carol"}
    active_today = {"bob", "carol", "dave"}

    print("Subscribed AND active today:", subscribed & active_today)
    print("Subscribed but NOT active:  ", subscribed - active_today)
    print("All unique users (union):   ", subscribed | active_today)

    print()

    scores = {"alice": 10, "bob": 20}
    live_keys = scores.keys()
    print("Keys before adding carol:", live_keys)
    scores["carol"] = 30
    print("Keys after adding carol: ", live_keys, "<- same view object, updated live")


def main():
    print("--- Exercise 1 ---")
    exercise_1()
    print()

    print("--- Exercise 2 ---")
    exercise_2()
    print()

    print("--- Exercise 3 ---")
    exercise_3()


if __name__ == "__main__":
    main()
