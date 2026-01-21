#!/usr/bin/env python3
"""
send_mail.py - 将加密后的邮件 + 每个收件人的封装密钥上传到 mail_server。
用法:
  python send_mail.py sender_name recipient1 recipient2 ...
密钥文件位置参考: sim_demo/keys/{username}_pub.pem
"""
import sys
import os
import requests
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization

MAIL_SERVER = "http://127.0.0.1:5000"

def load_pubkey(username):
    path = os.path.join(os.path.dirname(__file__), "keys", f"{username}_pub.pem")
    with open(path, "rb") as f:
        return serialization.load_pem_public_key(f.read())

def wrap_key_for_recipient(aes_key: bytes, recipient_pub):
    # 使用 RSA-OAEP 包装对称密钥
    wrapped = recipient_pub.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return base64.b64encode(wrapped).decode()

def main():
    if len(sys.argv) < 3:
        print("Usage: send_mail.py sender recipient1 [recipient2 ...]")
        return
    sender = sys.argv[1]
    recipients = sys.argv[2:]
    # 示例消息
    subject = "测试邮件 - bPRE 模拟演示"
    plaintext = b"这是通过模拟代理重加密（广播）发送的邮件正文。"

    # 1) AES-GCM 加密正文
    aes_key = AESGCM.generate_key(bit_length=256)
    aesgcm = AESGCM(aes_key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)

    # 2) 为每个收件人用其公钥包装 aes_key（模拟授权/代理保存的封装）
    wrapped_keys = {}
    for r in recipients:
        pub = load_pubkey(r)
        wrapped_keys[r] = wrap_key_for_recipient(aes_key, pub)

    payload = {
        "sender": sender,
        "subject": subject,
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "recipients": recipients,
        "wrapped_keys": wrapped_keys
    }

    r = requests.post(MAIL_SERVER + "/send", json=payload)
    print("Server response:", r.status_code, r.text)

if __name__ == "__main__":
    main()
