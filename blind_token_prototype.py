import random
import math

# ==========================================
# SYSTEM SETUP: The Cryptographic Backbone
# ==========================================
# In a real system, these would be 2048-bit or 4096-bit numbers.
# We use small integers here so you can trace the math mentally.

# 1. Select two prime numbers
p = 61
q = 53

# 2. Compute Modulus (n)
# This is the "lock" size. Used in Public and Private keys.
n = p * q  # 3233

# 3. Compute Euler's Totient (phi)
# This keeps the math workings secret.
phi = (p - 1) * (q - 1) # 3120

# 4. Public Exponent (e)
# Standard choice is usually 65537, we use 17 for readability.
e = 17 

# 5. Private Exponent (d)
# Calculated using Modular Inverse: (d * e) % phi == 1
# This effectively 'undoes' the public exponent.
d = pow(e, -1, phi) # 2753

# Public Key: (e, n) -> Known to everyone (Gateway)
# Private Key: (d, n) -> Known only to the Signer (Payment Server)

print(f"--- SYSTEM INIT ---")
print(f"Public Key (e, n):  ({e}, {n})")
print(f"Private Key (d):    {d}")
print("-" * 50)


# ==========================================
# STEP 1: CLIENT GENERATION & BLINDING
# ==========================================
# The client generates a random token (like a serial number).
# They want the server to sign it, but don't want the server to know the number.

token_message = 123  # The "Time Token" ID
print(f"1. CLIENT: Generated Token ID: {token_message}")

# Generate Blinding Factor (r)
# 'r' is a random number that mathematically masks the token.
# It must be coprime to 'n' to be reversible.
while True:
    r = random.randint(2, n - 1)
    if math.gcd(r, n) == 1:
        break

print(f"   CLIENT: Generated Blinding Factor (r): {r}")

# Blind the message
# Formula: m' = (m * r^e) % n
# We multiply the token by the encrypted blinding factor.
blinded_token = (token_message * pow(r, e, n)) % n
print(f"   CLIENT: Blinded Token (sent to server): {blinded_token}")


# ==========================================
# STEP 2: SERVER BLIND SIGNING
# ==========================================
# The server receives the Blinded Token. 
# It checks payment, then signs the blob.
# It has NO IDEA that the underlying token is "123".

# Sign the blinded message
# Formula: s' = (m')^d % n
blind_signature = pow(blinded_token, d, n)

print(f"\n2. SERVER: Received blinded request. Signing...")
print(f"   SERVER: Issued Blind Signature: {blind_signature}")


# ==========================================
# STEP 3: CLIENT UNBLINDING
# ==========================================
# The client receives the blind signature.
# They apply math to remove the 'r' factor, leaving a clean signature valid for '123'.

# Calculate inverse of r
# This allows us to divide out 'r' in modular arithmetic.
r_inverse = pow(r, -1, n)

# Unblind
# Formula: s = (s' * r^-1) % n
# Math Magic: The 'r' inside the signature and the 'r^-1' cancel out.
real_signature = (blind_signature * r_inverse) % n

print(f"\n3. CLIENT: Unblinding the signature...")
print(f"   CLIENT: Real Signature obtained: {real_signature}")


# ==========================================
# STEP 4: ACCESS GATEWAY VERIFICATION
# ==========================================
# The user connects to the Ghost Gateway.
# They present the Token ID (123) and the Real Signature.
# They do NOT present the blinding factor or the blinded token.

print(f"\n4. GATEWAY: Verifying Access Request...")
print(f"   Input Token: {token_message}")
print(f"   Input Sig:   {real_signature}")

# Verify
# Formula: check = s^e % n
# If the signature is valid, this calculation must equal the token message.
check = pow(real_signature, e, n)

print(f"   Calculated Check Value: {check}")

if check == token_message:
    print("\n✅ ACCESS GRANTED: Signature is mathematically valid.")
    print("   The server verified the signature without knowing WHEN it signed this specific token.")
else:
    print("\n❌ ACCESS DENIED: Signature mismatch.")