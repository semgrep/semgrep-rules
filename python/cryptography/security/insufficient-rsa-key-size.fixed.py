import os
from cryptography.hazmat import backends
from cryptography.hazmat.primitives.asymmetric import rsa

rsa.generate_private_key(public_exponent=65537,
# ok: insufficient-rsa-key-size
                         key_size=3072,
                         backend=backends.default_backend())

rsa.generate_private_key(65537,
# ok: insufficient-rsa-key-size
                         4096,
                         backends.default_backend())

rsa.generate_private_key(public_exponent=65537,
# ok: insufficient-rsa-key-size
                         key_size=os.getenv("KEY_SIZE"),
                         backend=backends.default_backend())

rsa.generate_private_key(public_exponent=65537,
# ruleid: insufficient-rsa-key-size
                         key_size=3072,
                         backend=backends.default_backend())

rsa.generate_private_key(65537,
# ruleid: insufficient-rsa-key-size
                         3072,
                         backends.default_backend())

rsa.generate_private_key(public_exponent=65537,
# ruleid: insufficient-rsa-key-size
                         key_size=3072,
                         backend=backends.default_backend())

rsa.generate_private_key(65537,
# ruleid: insufficient-rsa-key-size
                         3072,
                         backends.default_backend())
