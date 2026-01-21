````markdown
```markdown
bPRE 邮件系统 - 模拟演示 (simulated broadcast PRE)

说明
- 此演示用一个简化的“代理/服务器”模型来模拟广播授权：
  - 邮件正文使用 AES-GCM 加密。
  - 发件人在发送时用每个收件人的公钥分别封装（encrypt）AES 对称密钥，形成对每个收件人的“包装密钥”（wrapped_key）。
  - mail_server 存储密文与每个收件人的包装密钥（模拟代理保存的 re-encryption 产物）。
  - 收件人向 mail_server 请求邮件并获取对应的包装密钥，用私钥解包后解密正文。
- 该版本不是严格的 PRE（不做真正的无明文代理重加密），但可以在架构层面展示“发件人无需在线直接把私钥给代理、代理能为多个收件人提供不同的授权产物”的工作流。
- 若你想要真正在代理不见明文的条件下做重加密，我可以继续把 Umbral（pyUmbral）示例补全为真实代理演示。

准备与运行
1) 创建虚拟环境并安装依赖:
   python -m venv venv
   source venv/bin/activate     # Windows: venv\\Scripts\\activate
   pip install -r requirements.txt

2) 生成测试用户密钥（示例：alice, bob, carol）
   cd sim_demo
   python generate_keys.py alice bob carol

3) 启动邮件服务器
   python mail_server.py
   (默认监听 http://127.0.0.1:5000)

4) 从 alice 向 bob 和 carol 发送邮件（在另一个终端）
   python send_mail.py alice bob carol
   终端会返回服务器响应，mail_id 可在服务器端日志或响应中看到（当前实现简单，/send 返回 mail_id）

   注意：当前 send_mail.py 打印服务器响应，但若你想得到 mail_id，请把服务器响应解析出来（server 返回 JSON 包含 mail_id）。

5) 收件人获取并解密邮件
   假设 mail_id 为 abc...（查看 /send 返回），使用：
   python receive_mail.py <mail_id> bob
   python receive_mail.py <mail_id> carol

后续（可选）
- 我可以把“真正的 PRE（Umbral）”演示补全为另一个目录 umbral_demo/，实现真正的 kfrag/cfrag 流程（需要安装并配置 pyUmbral）。
- 我也可以把这些文件推到你的仓库 666chen123/1（新分支 bpre-prototype）并在 PR 中加入更多测试脚本与 CI。
```
```