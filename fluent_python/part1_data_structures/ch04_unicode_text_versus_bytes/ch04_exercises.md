# Ch04 — Explanation of `ch04_exercises.py`

Companion notes to [ch04_exercises.py](ch04_exercises.py) (Fluent Python Part I, Chapter 4 exercises). See [ch04_unicode_text_versus_bytes.md](ch04_unicode_text_versus_bytes.md) for the chapter lesson these build on.

## Exercise 1 — encode/decode round trip & the length mismatch

```python
text = "café ☕"
encoded = text.encode("utf-8")

print(len(text))      # 6
print(len(encoded))    # 9
```

`len(text)` counts **code points** — `c`, `a`, `f`, `é`, `' '`, `☕` is 6 characters, no matter how many bytes each one needs once encoded. `len(encoded)` counts **bytes** — `é` takes 2 bytes in UTF-8, and `☕` (an uncommon symbol, outside the Latin alphabet) takes 3 bytes, so the total grows to 9. This is the concrete proof that "length in characters" and "length in bytes" are two different numbers the moment non-ASCII characters are involved — a C# equivalent gotcha exists too (`string.Length` counts UTF-16 code units, not bytes, and not even always real characters once surrogate pairs are involved).

```python
decoded = encoded.decode("utf-8")
print(decoded == text)   # True
```

Decoding with the *same* encoding used to encode always round-trips correctly back to an equal string.

## Exercise 2 — the silent wrong-decode trap

```python
encoded = "café".encode("utf-8")
wrong_decode = encoded.decode("iso8859-1")
print(wrong_decode)   # 'cafÃ©'
```

`iso8859-1` (Latin-1) assigns a valid character to *every* possible byte value, 0-255. So when it's handed UTF-8 bytes it was never meant to read, it doesn't fail — it just maps each individual byte to whatever Latin-1 character that byte happens to represent, producing readable-looking but wrong text (`Ã©` instead of `é`). No exception is raised because, from Latin-1's point of view, nothing went wrong at all.

```python
try:
    encoded.decode("ascii")
except UnicodeDecodeError as e:
    print(e)   # 'ascii' codec can't decode byte 0xc3 in position 3: ordinal not in range(128)
```

ASCII, unlike Latin-1, only defines characters for byte values 0-127. Byte `0xc3` (195) has no ASCII meaning at all, so decoding fails loudly and immediately — this is the "lucky" failure mode, compared to Latin-1's silent corruption.

## Exercise 3 — normalization & caseless comparison

```python
s1 = "café"          # é as ONE code point (U+00E9)
s2 = "café"    # e + a COMBINING accent (U+0065, U+0301) stacked on top
print(s1 == s2)        # False
```

Both render identically when printed, but they're different sequences of code points under the hood — `==` on strings compares code points directly, not rendered appearance, so it correctly (if surprisingly) reports them as different.

```python
n1 = unicodedata.normalize("NFC", s1)
n2 = unicodedata.normalize("NFC", s2)
print(n1 == n2)   # True
```

`NFC` ("Normalization Form C" — Composed) rewrites a string so that, wherever possible, a base character plus combining marks gets collapsed into a single pre-composed code point. Normalizing *both* strings the same way before comparing means they land on the identical code point sequence, and `==` then correctly reports them as equal.

```python
"Straße".lower()    # 'straße'   -- ß stays as-is
"STRASSE".lower()     # 'strasse'  -- already all lowercase ASCII
"Straße".lower() == "STRASSE".lower()   # False
```

`.lower()` only lowercases — it has no concept of `ß` being "the same letter family" as `ss`, so the two strings end up genuinely different (`straße` vs `strasse`) and compare unequal.

```python
"Straße".casefold()     # 'strasse'  -- ß folds to "ss"
"STRASSE".casefold()      # 'strasse'
"Straße".casefold() == "STRASSE".casefold()   # True
```

`.casefold()` is aware of this specific German rule (and other similar Unicode case-folding quirks) and converts `ß` to `ss`, so both strings converge to the identical result and compare equal — proving `.casefold()` is the correct tool whenever the goal is "are these the same text, ignoring case," rather than `.lower()`.

## `main()`

Calls the three exercise functions in order with separating headers/blank lines — nothing new syntactically.
