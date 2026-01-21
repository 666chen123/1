#!/usr/bin/env python3
"""
简化的邮件服务器（存储加密消息 + 每个收件人的封装密钥）
提供接口：
- POST /send  接受邮件上传
- GET  /fetch/<mail_id>?recipient=<recipient>  返回对该收件人的封装密钥和消息
"""
from flask import Flask, request, jsonify
import uuid
import base64

app = Flask(__name__)

# 内存存储：{mail_id: {"sender":..., "ciphertext":..., "nonce":..., "wrapped_keys": {recipient: base64wrapped}}}
STORAGE = {}

@app.route("/send", methods=["POST"])
def send_mail():
    data = request.get_json()
    # 必需字段：sender, subject, ciphertext (b64), nonce (b64), recipients (list), wrapped_keys (dict)
    mail_id = str(uuid.uuid4())
    STORAGE[mail_id] = {
        "sender": data.get("sender"),
        "subject": data.get("subject"),
        "ciphertext": data.get("ciphertext"),
        "nonce": data.get("nonce"),
        "recipients": data.get("recipients", []),
        "wrapped_keys": data.get("wrapped_keys", {})  # {recipient: base64wrappedkey}
    }
    return jsonify({"status": "ok", "mail_id": mail_id}), 201

@app.route("/fetch/<mail_id>", methods=["GET"])
def fetch(mail_id):
    recipient = request.args.get("recipient")
    if mail_id not in STORAGE:
        return jsonify({"error": "not found"}), 404
    entry = STORAGE[mail_id]
    # 返回 message + 该recipient对应的 wrapped key（如果存在）
    wrapped = entry["wrapped_keys"].get(recipient)
    return jsonify({
        "sender": entry["sender"],
        "subject": entry["subject"],
        "ciphertext": entry["ciphertext"],
        "nonce": entry["nonce"],
        "wrapped_key": wrapped
    })

if __name__ == "__main__":
    # 便于测试时直接运行
    app.run(port=5000, debug=True)
