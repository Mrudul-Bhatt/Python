"""
Chapter 4 exercises — Unicode Text Versus Bytes (Fluent Python, Part I).

See ch04_unicode_text_versus_bytes.md for the chapter lesson these build on.
"""

import unicodedata


# ---------------------------------------------------------------------------
# Exercise 1 — encode/decode round trip & the length mismatch
#
# Encode a string to UTF-8 bytes. Print len() of the original string and
# len() of the resulting bytes to show they differ. Decode back and
# confirm it matches the original exactly.
# ---------------------------------------------------------------------------

def exercise_1():
    text = "café ☕"
    encoded = text.encode("utf-8")

    print("Original string:", text)
    print("len(string):", len(text))
    print("Encoded bytes:", encoded)
    print("len(bytes):", len(encoded))

    decoded = encoded.decode("utf-8")
    print("Decoded back:", decoded)
    print("Matches original:", decoded == text)


# ---------------------------------------------------------------------------
# Exercise 2 — the silent wrong-decode trap
#
# Encode "café" to UTF-8 bytes. Decode with 'iso8859-1' -- observe garbled
# text with no exception. Then decode with 'ascii' inside a try/except --
# observe a loud UnicodeDecodeError instead.
# ---------------------------------------------------------------------------

def exercise_2():
    text = "café"
    encoded = text.encode("utf-8")

    wrong_decode = encoded.decode("iso8859-1")
    print("Decoded with iso8859-1 (WRONG, but no error raised):", wrong_decode)

    try:
        encoded.decode("ascii")
    except UnicodeDecodeError as e:
        print("Decoded with ascii -- raises UnicodeDecodeError:", e)


# ---------------------------------------------------------------------------
# Exercise 3 — normalization & caseless comparison
#
# Build "café" two ways (single code point vs. combining accent). Show ==
# is False before normalization, True after NFC normalization. Then show
# .lower() fails to match "Straße"/"STRASSE" while .casefold() succeeds.
# ---------------------------------------------------------------------------

def exercise_3():
    s1 = "café"          # é as one code point (U+00E9)
    s2 = "café"    # e + combining acute accent (U+0065 U+0301)

    print("s1:", s1, "| s2:", s2, "-- look identical when printed")
    print("s1 == s2 (before normalization):", s1 == s2)

    n1 = unicodedata.normalize("NFC", s1)
    n2 = unicodedata.normalize("NFC", s2)
    print("s1 == s2 (after NFC normalization):", n1 == n2)

    print()

    straße_lower = "Straße".lower()
    strasse_lower = "STRASSE".lower()
    print(f"'Straße'.lower()  = {straße_lower!r}")
    print(f"'STRASSE'.lower() = {strasse_lower!r}")
    print("Equal with .lower():   ", straße_lower == strasse_lower)

    straße_fold = "Straße".casefold()
    strasse_fold = "STRASSE".casefold()
    print(f"'Straße'.casefold()  = {straße_fold!r}")
    print(f"'STRASSE'.casefold() = {strasse_fold!r}")
    print("Equal with .casefold():", straße_fold == strasse_fold)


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
