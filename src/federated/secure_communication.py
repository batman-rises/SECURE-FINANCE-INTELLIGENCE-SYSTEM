
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_encryption_key():
    """
    Generate a secure random 256-bit (32-byte) encryption key.
    """
    return AESGCM.generate_key(bit_length=256)


def encrypt_data(data, key):
    """
    Encrypt data using AES-256-GCM.

    Returns:
        nonce: Random value required for decryption.
        ciphertext: Encrypted data with authentication tag.
    """

    # Create an AES-GCM encryption object using the secret key
    aesgcm = AESGCM(key)

    # Generate a unique 12-byte nonce for this encryption
    nonce = os.urandom(12)

    # Encrypt the data and generate an authentication tag
    ciphertext = aesgcm.encrypt(nonce, data, None)

    return nonce, ciphertext


def decrypt_data(nonce, ciphertext, key):
    """
    Decrypt data and verify its integrity and authenticity.
    """

    # Create an AES-GCM object using the same secret key
    aesgcm = AESGCM(key)

    # Decrypt the ciphertext and verify its authentication tag
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)

    return plaintext
