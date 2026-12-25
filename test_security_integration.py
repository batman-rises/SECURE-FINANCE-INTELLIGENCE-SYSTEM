
from src.federated.secure_communication import (
    generate_encryption_key,
    encrypt_data,
    decrypt_data
)

from src.federated.digital_signatures import (
    generate_key_pair,
    sign_data,
    verify_signature
)


# -----------------------------------------
# STEP 1: Simulate Bank A preparing a message
# -----------------------------------------

original_data = b"Bank A: Federated Learning Model Update"


# -----------------------------------------
# STEP 2: Generate cryptographic keys
# -----------------------------------------

# Bank A generates its own digital signature key pair
private_key, public_key = generate_key_pair()

# Generate a shared AES-256 encryption key
encryption_key = generate_encryption_key()


# -----------------------------------------
# STEP 3: Sign the original message
# -----------------------------------------

signature = sign_data(original_data, private_key)

print("Digital signature generated successfully!")


# -----------------------------------------
# STEP 4: Encrypt the message and signature
# -----------------------------------------

# Combine the original message and its signature
message = original_data + b"||" + signature

nonce, ciphertext = encrypt_data(message, encryption_key)

print("Message encrypted successfully!")


# -----------------------------------------
# STEP 5: Coordinator receives the message
# -----------------------------------------

# Decrypt the received ciphertext
decrypted_message = decrypt_data(
    nonce,
    ciphertext,
    encryption_key
)

print("Message decrypted successfully!")


# -----------------------------------------
# STEP 6: Verify the digital signature
# -----------------------------------------

# Separate the original data and signature
received_data, received_signature = decrypted_message.split(
    b"||", 1
)

# Verify using Bank A's registered public key
is_valid = verify_signature(
    received_data,
    received_signature,
    public_key
)

assert received_data == original_data
assert is_valid is True

print("Digital signature verified successfully!")
print("Original message:", received_data)
print("Message authenticity: VALID")


# -----------------------------------------
# STEP 7: Test tampering detection
# -----------------------------------------

tampered_data = received_data + b" MODIFIED"

is_valid = verify_signature(
    tampered_data,
    received_signature,
    public_key
)

assert is_valid is False

print("Tampering detection successful!")
