#!/usr/bin/env python3
"""
生成 RSA 密钥对并保存到 sim_demo/keys/{username}_priv.pem 和 _pub.pem
"""
import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

OUT_DIR = os.path.join(os.path.dirname(__file__), "keys")
os.makedirs(OUT_DIR, exist_ok=True)

def gen_rsa(username: str, bits: int = 2048):
    priv = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    pub = priv.public_key()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    with open(os.path.join(OUT_DIR, f"{username}_priv.pem"), "wb") as f:
        f.write(priv_pem)
    with open(os.path.join(OUT_DIR, f"{username}_pub.pem"), "wb") as f:
        f.write(pub_pem)
    print(f"Generated keys for {username} -> {OUT_DIR}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: generate_keys.py username [username2 ...]")
        sys.exit(1)
    for user in sys.argv[1:]:
        gen_rsa(user)
