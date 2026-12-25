from src.federated.digital_signatures import (
    generate_key_pair,
    sign_data,
    verify_signature
)

# Generate Bank A's private and public keys
private_key, public_key = generate_key_pair()

# Sample institutional model update
original_data = b"Bank A: Federated Model Update"

# Sign the data using Bank A's private key
signature = sign_data(original_data, private_key)

# Verify the original data using Bank A's public key
is_valid = verify_signature(original_data, signature, public_key)

assert is_valid is True

print("Digital signature test passed!")
print("Original message:", original_data)
print("Signature verified:", is_valid)


# Test signature verification against modified data
tampered_data = b"Bank B: Federated Model Update"

is_valid = verify_signature(tampered_data, signature, public_key)

assert is_valid is False

print("Tampering detection test passed!")
print("Modified message accepted:", is_valid)
