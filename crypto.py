
import hashlib
import hmac
import secrets


def _keystream(key, nonce, length):
    """Generate a pseudorandom keystream."""
    stream = bytearray()
    counter = 0

    while len(stream) < length:
        block = hashlib.sha256(
            key + nonce + counter.to_bytes(8, "big")
        ).digest()

        stream.extend(block)
        counter += 1

    return bytes(stream[:length])


def encrypt(key, plaintext):
    """Encrypt bytes and return (nonce, ciphertext, tag)."""
    if isinstance(plaintext, str):
        plaintext = plaintext.encode("utf-8")

    nonce = secrets.token_bytes(16)
    encryption_key = hashlib.sha256(key + b"encryption").digest()
    authentication_key = hashlib.sha256(key + b"authentication").digest()

    stream = _keystream(encryption_key, nonce, len(plaintext))
    ciphertext = bytes(a ^ b for a, b in zip(plaintext, stream))

    tag = hmac.new(
        authentication_key,
        nonce + ciphertext,
        hashlib.sha256
    ).digest()

    return nonce, ciphertext, tag


def decrypt(key, nonce, ciphertext, tag):
    """Verify and decrypt ciphertext."""
    encryption_key = hashlib.sha256(key + b"encryption").digest()
    authentication_key = hashlib.sha256(key + b"authentication").digest()

    expected_tag = hmac.new(
        authentication_key,
        nonce + ciphertext,
        hashlib.sha256
    ).digest()

    if not hmac.compare_digest(tag, expected_tag):
        raise ValueError("Message authentication failed")

    stream = _keystream(encryption_key, nonce, len(ciphertext))
    plaintext = bytes(a ^ b for a, b in zip(ciphertext, stream))

    return plaintext
