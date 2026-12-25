
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey
)

from cryptography.hazmat.primitives import serialization


def generate_key_pair():
    """
    Generate an Ed25519 private-public key pair.
    """

    # Generate a private key
    private_key = Ed25519PrivateKey.generate()

    # Derive the corresponding public key
    public_key = private_key.public_key()

    return private_key, public_key


def sign_data(data, private_key):
    """
    Sign data using the institution's private key.
    """

    # Generate a digital signature for the supplied data
    signature = private_key.sign(data)

    return signature


def verify_signature(data, signature, public_key):
    """
    Verify a digital signature using the institution's public key.
    """

    try:
        # Verify that the signature matches the data and public key
        public_key.verify(signature, data)

        return True

    except Exception:
        # Verification fails if the data or signature is modified
        return False
