"""
Exercises for the "encoding/decoding vs. encryption/decryption" side note.

See encoding_vs_encryption.md for the explanation these exercises build on.
"""

import base64
import hashlib
import string


# ---------------------------------------------------------------------------
# Exercise 1 — prove Base64 has no "key" to crack
#
# Encode a message with base64.b64encode(). Write crack_base64(encoded)
# that recovers the original using nothing but base64.b64decode() -- no
# password, no guessing.
# ---------------------------------------------------------------------------

def crack_base64(encoded):
    return base64.b64decode(encoded)


def exercise_1():
    message = b"meet at midnight"
    encoded = base64.b64encode(message)
    print("Original message:", message)
    print("Base64 encoded:  ", encoded)

    cracked = crack_base64(encoded)
    print('"Cracked" (just decoded, no key needed):', cracked)
    print("Matches original:", cracked == message)


# ---------------------------------------------------------------------------
# Exercise 2 — a toy encryption that actually needs a key
#
# Implement a Caesar cipher: caesar_encrypt(text, shift) / caesar_decrypt.
# Then brute_force_decrypt(ciphertext) tries all 26 shifts, showing that
# recovering the message WITHOUT the key means trying every possibility.
# ---------------------------------------------------------------------------

ALPHABET = string.ascii_lowercase   # 'abcdefghijklmnopqrstuvwxyz'


def caesar_encrypt(text, shift):
    result = []
    for ch in text.lower():
        if ch in ALPHABET:
            index = (ALPHABET.index(ch) + shift) % 26
            result.append(ALPHABET[index])
        else:
            result.append(ch)   # leave spaces/punctuation unchanged
    return "".join(result)


def caesar_decrypt(text, shift):
    return caesar_encrypt(text, -shift)


def brute_force_decrypt(ciphertext):
    candidates = {}
    for shift in range(26):
        candidate = caesar_decrypt(ciphertext, shift)
        candidates[shift] = candidate
        print(f"  shift={shift:2d}: {candidate}")
    return candidates


def exercise_2():
    secret_shift = 7
    message = "meet at midnight"
    ciphertext = caesar_encrypt(message, secret_shift)

    print("Original message:", message)
    print("Encrypted (shift unknown to an attacker):", ciphertext)
    print()

    print("Brute forcing all 26 possible shifts:")
    brute_force_decrypt(ciphertext)
    print()
    print(f"(The real shift was {secret_shift} -- readable English is what picks it")
    print(" out from the 26 candidates; a computer could do this instantly, which")
    print(" is exactly why a Caesar cipher is considered a toy, not real security.)")


# ---------------------------------------------------------------------------
# Exercise 3 — hashing can't be decoded, only verified
#
# Hash a 4-digit PIN with hashlib.sha256(). Confirm hashing it again gives
# the same digest. Then crack_pin(target_digest) brute-forces 0000-9999,
# hashing each candidate and comparing -- the only way to reverse a hash.
# ---------------------------------------------------------------------------

def hash_pin(pin):
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()


def crack_pin(target_digest):
    for n in range(10000):
        candidate = f"{n:04d}"   # zero-padded 4-digit string: "0000".."9999"
        if hash_pin(candidate) == target_digest:
            return candidate
    return None   # not found -- shouldn't happen for a real 4-digit PIN


def exercise_3():
    real_pin = "4821"
    digest = hash_pin(real_pin)
    print("PIN:", real_pin)
    print("SHA-256 digest:", digest)

    digest_again = hash_pin(real_pin)
    print("Hashing again gives the identical digest:", digest == digest_again)
    print()

    print("Brute-forcing the PIN from only the digest (no sha256_decode exists)...")
    cracked = crack_pin(digest)
    print("Cracked PIN:", cracked)
    print("Matches original:", cracked == real_pin)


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
