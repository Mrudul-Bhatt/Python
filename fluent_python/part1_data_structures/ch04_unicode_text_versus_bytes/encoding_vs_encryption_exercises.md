# Ch04 side note — Explanation of `encoding_vs_encryption_exercises.py`

Companion notes to [encoding_vs_encryption_exercises.py](encoding_vs_encryption_exercises.py). See [encoding_vs_encryption.md](encoding_vs_encryption.md) for the concept these exercises build on.

## Exercise 1 — `crack_base64()`: proving Base64 has no key

```python
def crack_base64(encoded):
    return base64.b64decode(encoded)
```

There's nothing to "crack" here at all — `base64.b64decode()` is the same public, standard function anyone would use to decode Base64 normally. Calling it `crack_base64` is almost a joke: the function body is identical to what you'd write if you had full, legitimate knowledge of the scheme, because Base64 *has* no secret component. The exercise output (`Matches original: True`) just confirms the round trip works, with zero "attacker effort" involved.

## Exercise 2 — Caesar cipher: `caesar_encrypt`, `caesar_decrypt`, `brute_force_decrypt`

```python
ALPHABET = string.ascii_lowercase   # 'abcdefghijklmnopqrstuvwxyz'

def caesar_encrypt(text, shift):
    result = []
    for ch in text.lower():
        if ch in ALPHABET:
            index = (ALPHABET.index(ch) + shift) % 26
            result.append(ALPHABET[index])
        else:
            result.append(ch)
    return "".join(result)
```

For each character: if it's a lowercase letter, find its position in the alphabet (`ALPHABET.index(ch)`, 0-25), add `shift`, and wrap around with `% 26` so shifting past `'z'` loops back to `'a'`. Non-letters (spaces) are appended unchanged. `"".join(result)` turns the list of single characters back into one string — the standard idiom for building up a string character-by-character in Python, since strings themselves are immutable and can't be appended to in a loop efficiently.

```python
def caesar_decrypt(text, shift):
    return caesar_encrypt(text, -shift)
```

Decrypting is just encrypting with the *negative* of the same shift — shifting backward undoes shifting forward. This only works because whoever calls `caesar_decrypt` already knows `shift` — that number **is** the key.

```python
def brute_force_decrypt(ciphertext):
    candidates = {}
    for shift in range(26):
        candidate = caesar_decrypt(ciphertext, shift)
        candidates[shift] = candidate
        print(f"  shift={shift:2d}: {candidate}")
    return candidates
```

An attacker *without* the key can't just "decode" — there's no key-free reversal like Base64 had. Instead, they try **every** possible key (only 26 of them — the cipher's fatal weakness) and let a human (or in a real attack, a program checking against a dictionary of English words) pick out which result is actually readable. In the output, `shift=7: meet at midnight` is the only line that reads as real English — that's how the correct key gets identified without ever being told what it was.

## Exercise 3 — `hash_pin()` and `crack_pin()`: hashing has no reversal at all

```python
def hash_pin(pin):
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()
```

`pin.encode("utf-8")` first turns the PIN string into bytes (Chapter 4's own topic — `hashlib` works on bytes, not `str`, so this conversion is mandatory). `hashlib.sha256(...)` computes a cryptographic hash of those bytes, and `.hexdigest()` renders that hash as a human-readable hex string. Calling `hash_pin("4821")` twice produces the *exact same* digest both times — hashing is deterministic, which is what makes verification possible at all.

```python
def crack_pin(target_digest):
    for n in range(10000):
        candidate = f"{n:04d}"
        if hash_pin(candidate) == target_digest:
            return candidate
    return None
```

`f"{n:04d}"` formats a number with zero-padding to always be 4 digits (`7` becomes `"0007"`, `42` becomes `"0042"`) — necessary because a real PIN like `"0007"` is a different string than `"7"`, and would hash to a completely different digest. The function tries **every** possible 4-digit PIN (`0000` through `9999`, all 10,000 of them), hashing each candidate and comparing it to the target digest, returning the first (and only) match. This is the *only* way to go from a hash back to its input — there is no `sha256_decode()` function, and this is intentional: it's what makes hashing suitable for storing passwords. Even someone with full access to the stored digest can't reverse it directly; they can only guess-and-check, which is why real passwords need to be long/random enough that brute-forcing all possibilities is infeasible (a 4-digit numeric PIN, as this exercise shows, very much is not).

## `main()`

Calls the three exercise functions in order with separating headers/blank lines — nothing new syntactically.
