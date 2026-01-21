#!/usr/bin/env python3
"""
receive_mail.py - 接收端脚本
用法:
  python receive_mail.py <mail_id> <recipient_name>
密钥路径: sim_demo/keys/{recipient}_priv.pem
"""
import sys
import os
import base64
import requests
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAIL_SERVER = "http://127.0.0.1:5000"

def load_privkey(username):
    path = os.path.join(os.path.dirname(__file__), "keys", f"{username}_priv.pem")
    with open(path, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)

def unwrap_key(wrapped_b64: str, privkey):
    wrapped = base64.b64decode(wrapped_b64)
    aes_key = privkey.decrypt(
        wrapped,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return aes_key

def main():
    if len(sys.argv) != 3:
        print("Usage: receive_mail.py <mail_id> <recipient>")
        return
    mail_id = sys.argv[1]
    recipient = sys.argv[2]
    r = requests.get(f"{MAIL_SERVER}/fetch/{mail_id}", params={"recipient": recipient})
    if r.status_code != 200:
        print("Error fetching mail:", r.status_code, r.text)
        return
    data = r.json()
    wrapped = data.get("wrapped_key")
    if not wrapped:
        print("No wrapped key for recipient (no authorization).")
        return
    priv = load_privkey(recipient)
    aes_key = unwrap_key(wrapped, priv)
    ciphertext = base64.b64decode(data["ciphertext"])
    nonce = base64.b64decode(data["nonce"])
    aesgcm = AESGCM(aes_key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    print("From:", data["sender"])
    print("Subject:", data["subject"])
    print("Plaintext:", plaintext.decode())

if __name__ == "__main__":
    main()
