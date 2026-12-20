from cryptography.hazmat import backends
from cryptography.hazmat.primitives.asymmetric import dsa, ec, rsa

# ruleid: insufficient-dsa-key-size
dsa.generate_private_key(key_size=2048,
                         backend=backends.default_backend())

# ruleid: insufficient-dsa-key-size
dsa.generate_private_key(3072,
                         backend=backends.default_backend())

# ruleid: insufficient-dsa-key-size
dsa.generate_private_key(key_size=1024,
                         backend=backends.default_backend())

# ruleid: insufficient-dsa-key-size
dsa.generate_private_key(1024,
                         backend=backends.default_backend())

# ok: insufficient-dsa-key-size
ec.generate_private_key(ec.SECP384R1())

# ok: insufficient-dsa-key-size
rsa.generate_private_key(public_exponent=65537, key_size=3072)
