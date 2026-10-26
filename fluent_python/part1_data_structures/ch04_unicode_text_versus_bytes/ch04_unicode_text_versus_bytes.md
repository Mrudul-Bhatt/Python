## Chapter 4: Unicode Text Versus Bytes

### The core distinction: `str` is text, `bytes` is raw numbers

This is the most important mental model in the chapter. Python has two genuinely different things that look similar at a glance:

- **`str`** — a sequence of **Unicode code points** (abstract "characters" — think of a code point as an identity/ID number, not a visual shape or a specific byte layout).
- **`bytes`** / **`bytearray`** — a sequence of raw integers, 0-255 each. No "meaning" attached at all — just numbers.

```python
s = "café"        # str — 4 code points: c, a, f, é
b = b"caf\xc3\xa9"  # bytes literal (the `b` prefix) — raw numbers, no inherent meaning
```

**C# comparison:** Python's `str` plays the same conceptual role as C#'s `string`. Python's `bytes`/`bytearray` play the role of C#'s `byte[]`. One genuinely interesting difference, though: C#'s `string` is internally a sequence of UTF-16 *code units* (`char`), so some Unicode characters outside the "Basic Multilingual Plane" (many emoji, for instance) take **two** C# `char`s (a "surrogate pair") to represent **one** real character. Python's `str` indexes by actual Unicode code point, so one emoji is one `str` character, full stop — no surrogate-pair leakage into your code.

### Encoding and decoding — converting between the two

**Encoding** = `str` → `bytes` (turning text into a specific byte representation). **Decoding** = `bytes` → `str` (interpreting raw bytes back as text). Neither direction works without specifying *which encoding scheme* to use — UTF-8, UTF-16, Latin-1, ASCII, etc. are all different rules for "which numbers represent which code points."

```python
s = "café"
b = s.encode('utf-8')     # b'caf\xc3\xa9'
b.decode('utf-8')          # 'café'  -- back to the original str
```

Notice `"café"` is **4 characters** but its UTF-8 encoding is **5 bytes** — `é` alone takes 2 bytes in UTF-8 (`\xc3\xa9`), because UTF-8 represents most non-ASCII characters using multiple bytes. This is exactly analogous to calling `Encoding.UTF8.GetBytes(str)` / `Encoding.UTF8.GetString(bytes)` in C# — same two-step relationship, same "length in characters ≠ length in bytes" trap.

### The dangerous failure mode: decoding with the *wrong* encoding doesn't always crash

```python
"café".encode('utf-8').decode('iso8859-1')
# 'cafÃ©'  -- no error at all, just SILENTLY WRONG text (classic "mojibake")
```

Sometimes a wrong encoding guess raises a clear, loud error:

```python
"café".encode('utf-8').decode('ascii')
# UnicodeDecodeError: 'ascii' codec can't decode byte 0xc3 in position 3...
```

...but sometimes, like the `iso8859-1` example, every byte happens to be a *valid* (just wrong) character in that encoding, so Python happily decodes it into garbled text with no exception raised at all. This is why "it didn't crash" is not proof your encoding assumption was correct — this is the single most common real-world Unicode bug.

### The practice that avoids most of this: the "Unicode sandwich"

Decode bytes to `str` as early as possible (right when data enters your program — reading a file, a network response, a request body), do **all** your actual logic on `str`, and encode back to `bytes` as late as possible (right when data leaves — writing a file, sending a response). Avoid letting raw `bytes` wander deep into business logic.

```python
# Good: decode immediately at the boundary
with open("data.txt", encoding="utf-8") as f:
    text = f.read()          # already a str -- work with this everywhere

# Avoid: passing bytes around and decoding ad-hoc in the middle of logic
```

**Always pass `encoding=` explicitly** when opening text files. `open(path)` without it falls back to a platform-dependent default (can differ between your machine and a teammate's, or between dev and prod) — a classic "works on my machine" bug source. If you genuinely want raw bytes (e.g. an image file), open in binary mode instead: `open(path, "rb")`/`"wb"` — no `encoding=` there at all, since you're explicitly opting out of text interpretation.

### A subtler gotcha: the same text can have multiple code-point representations

Unicode allows `é` to be represented two different ways: as **one** code point (`U+00E9`), or as **two** code points — a plain `e` (`U+0065`) followed by a "combining acute accent" (`U+0301`) stacked on top of it. Visually identical, but:

```python
s1 = "café"                       # é as one code point
s2 = "café"                 # e + combining accent -- renders identically!
s1 == s2                           # False!  Different code point sequences.
```

This bites you when comparing strings that came from different sources (user input vs. a database, say). Fix with normalization before comparing:

```python
import unicodedata
unicodedata.normalize('NFC', s1) == unicodedata.normalize('NFC', s2)   # True
```

### Caseless comparison: prefer `.casefold()` over `.lower()`

```python
"STRASSE".casefold()   # 'strasse'
"Straße".casefold()      # 'strasse'  -- casefold knows ß folds to "ss"
"Straße".lower()          # 'straße'  -- lower() alone doesn't do this
```

`.casefold()` is specifically designed for caseless *comparison*; `.lower()` is just "make it lowercase" and misses some of these Unicode-specific edge cases.

### Sorting text — a brief heads-up

Default sorting (`sorted()`, `<`) compares `str`s by raw code point value, which doesn't match human expectations — accented letters can sort after `z` instead of next to their unaccented version. Proper locale-aware sorting needs the `locale` module or a library like `pyuca`. Not going deep on this now — just worth knowing default sort order isn't "alphabetical" in the human sense once accented characters are involved.
