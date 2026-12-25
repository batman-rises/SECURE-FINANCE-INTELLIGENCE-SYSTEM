
from src.federated.secure_communication import (
    generate_encryption_key,
    encrypt_data,
    decrypt_data
)

# Generate a secret 256-bit encryption key
key = generate_encryption_key()

# Sample financial information
original_data = b"Bank A: Fraud Model Update"

# Encrypt the original information
nonce, ciphertext = encrypt_data(original_data, key)

# Decrypt the encrypted information
decrypted_data = decrypt_data(nonce, ciphertext, key)

# Verify that the original data is recovered
assert decrypted_data == original_data

print("Encryption test passed!")
print("Original data:", original_data)
print("Encrypted data:", ciphertext)
print("Decrypted data:", decrypted_data)


# Test whether AES-GCM detects modified ciphertext

tampered_ciphertext = bytearray(ciphertext)

# Modify one byte of the encrypted message -- Modifies one byte of ciphertext and verifies AES-GCM rejects it.
tampered_ciphertext[0] ^= 1

try:
    decrypt_data(nonce, bytes(tampered_ciphertext), key)
    print("WARNING: Tampered data was accepted!")

except Exception:
    print("Tampering detected successfully!")
