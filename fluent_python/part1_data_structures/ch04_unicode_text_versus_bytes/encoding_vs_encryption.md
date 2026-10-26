# Ch04 side note — Encoding/decoding vs. encryption/decryption

A digression from [ch04_unicode_text_versus_bytes.md](ch04_unicode_text_versus_bytes.md). Both "transform data into another form," but the *purpose* and *security property* are completely different.

## Encoding/decoding — no secrecy, reversible by anyone

**Purpose:** interoperability and compatibility — representing the *same* information in a different, standardized format that a specific system can handle. **Anyone** who knows the encoding scheme (which is always public and standardized — UTF-8, Base64, ASCII) can reverse it instantly. No secret key is involved at all.

That's exactly what Chapter 4 is about: `"café".encode('utf-8')` isn't hiding anything — UTF-8 is a public, documented standard. Anyone with the bytes and the knowledge "this is UTF-8" can decode it in microseconds.

## Encryption/decryption — secrecy is the entire point

**Purpose:** confidentiality — hiding information from anyone who doesn't possess a secret (a key or password). The algorithm itself (AES, RSA) is usually public knowledge too, but reversing it (decrypting) is designed to be computationally infeasible **without the key**, even if you know exactly which algorithm was used.

## Proof: Base64 "looks" secret but provides zero confidentiality

```python
import base64

secret_looking = base64.b64encode(b'my password is hunter2')
print('Base64 "encoded" text:', secret_looking)
print()
print('Decoded by ANYONE, with no key or password at all:')
print(base64.b64decode(secret_looking))
```

Output:
```
Base64 "encoded" text: b'bXkgcGFzc3dvcmQgaXMgaHVudGVyMg=='

Decoded by ANYONE, with no key or password at all:
b'my password is hunter2'
```

That Base64 text looks "scrambled" and secret-ish to a human eye — but it took **zero** secret knowledge to reverse it, just the public, standard Base64 algorithm that every programming language's standard library ships with. This is a genuinely common and dangerous mistake beginners make: *"I Base64-encoded the password, so it's secure now."* It is not — Base64 (and UTF-8, and every other encoding) provides **no confidentiality whatsoever**. It's only for making data compatible with a system that can't handle it in its original form (e.g., embedding binary data in JSON or a URL, which only allow text).

Encryption would require an actual secret key, and without it, recovering the original text should be computationally infeasible — not just "nobody bothered to run one library function."

## Comparison

| | Encoding/decoding | Encryption/decryption |
|---|---|---|
| Purpose | Compatibility between formats | Confidentiality / hiding data |
| Needs a secret key? | No | Yes |
| Who can reverse it? | Anyone who knows the scheme | Only someone with the key |
| Examples | UTF-8, ASCII, Base64 | AES, RSA |
| C# tools | `Encoding.UTF8`, `Convert.ToBase64String` | `System.Security.Cryptography` (`Aes`, `RSA`) |

## A third, related-but-distinct concept: hashing

Worth knowing exists, so these three don't get conflated: **hashing** (e.g., SHA-256, or `bcrypt` for passwords) is neither of the above — it's **one-way**, not reversible *at all*, not even with a key. It's used for integrity checks and password storage, where you never want the original value recoverable, only verifiable.
