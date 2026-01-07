# OpenManus 交互模式使用指南

## 🎯 三种运行模式

### 1️⃣ 交互模式（Interactive Mode）- **推荐** ⭐

持续对话，无需重启程序：

```bash
python main.py
```

或显式指定：

```bash
python main.py --interactive
python main.py -i
```

**功能特性：**
- ✅ 连续输入多个问题
- ✅ 保留对话历史（Agent 可以记住上下文）
- ✅ 随时退出（输入 `exit`, `quit`, 或 `q`）
- ✅ 清除历史（输入 `clear`）
- ✅ Ctrl+C 中断当前任务，继续下一个

**使用示例：**

```
$ python main.py

🚀 OpenManus Interactive Mode
==================================================
输入你的问题，我会帮你完成任务
输入 'exit', 'quit', 'q' 退出
输入 'clear' 清除对话历史
==================================================

👤 You: 帮我创建一个 test.txt 文件
🤖 Processing your request...
[Agent 执行任务...]
✅ Request processing completed.

👤 You: 再创建一个 hello.py 文件
🤖 Processing your request...
[Agent 执行任务...]
✅ Request processing completed.

👤 You: exit
👋 再见！
```

---

### 2️⃣ 单次模式（Single-shot Mode）

执行一个任务后自动退出：

```bash
python main.py --prompt "你的问题"
```

**使用场景：**
- 脚本调用
- 自动化任务
- CI/CD 集成

**示例：**

```bash
python main.py --prompt "帮我分析 data.csv 文件"
```

---

### 3️⃣ 交互模式 + 自动清除历史

每次任务完成后自动清除对话历史：

```bash
python main.py --clear-history
```

**适用场景：**
- 独立任务，不需要上下文关联
- 避免历史记录干扰新任务
- 节省 Token 消耗

---

## 💡 交互命令

在交互模式下，支持以下特殊命令：

| 命令 | 说明 |
|------|------|
| `exit`, `quit`, `q` | 退出程序 |
| `clear` | 清除对话历史 |
| `Ctrl+C` | 中断当前任务（不退出程序）|

---

## 🔥 使用技巧

### 1. **保留上下文的对话**

```
👤 You: 帮我创建一个 Python 项目
✅ [创建完成]

👤 You: 给这个项目添加一个 README
✅ [Agent 记得是哪个项目，直接添加]

👤 You: 再添加一个 requirements.txt
✅ [继续在同一个项目中操作]
```

### 2. **清除历史重新开始**

```
👤 You: 分析 data1.csv
✅ [分析完成]

👤 You: clear
🧹 对话历史已清除

👤 You: 分析 data2.csv
✅ [全新开始，不受之前影响]
```

### 3. **中断长时间任务**

```
👤 You: 爬取 1000 个网页
🤖 Processing...
[等了很久...]
^C  ← 按 Ctrl+C
⚠️  操作被中断，输入新问题继续，或输入 'exit' 退出

👤 You: 改成只爬取 10 个网页
✅ [重新执行]
```

---

## ⚙️ 高级配置

### 自定义最大步数

修改 `app/agent/manus.py`：

```python
class Manus(ToolCallAgent):
    max_steps: int = 20  # 改成你想要的值
```

### 禁用对话历史

每次都以全新状态运行：

```bash
python main.py --clear-history
```

---

## 🆚 模式对比

| 特性 | 交互模式 | 单次模式 | 交互+清除历史 |
|------|---------|---------|--------------|
| **连续对话** | ✅ | ❌ | ✅ |
| **保留上下文** | ✅ | N/A | ❌ |
| **脚本友好** | ❌ | ✅ | ❌ |
| **Token 消耗** | 中等 | 低 | 低 |
| **适合场景** | 日常使用 | 自动化 | 独立任务 |

---

## 📝 注意事项

1. **对话历史会累积 Token**
   - 每次任务都会保留之前的对话
   - 长时间使用建议定期 `clear`

2. **状态重置**
   - 每次任务完成后，`current_step` 和 `state` 会自动重置
   - 但 `memory` 会保留（除非使用 `--clear-history` 或输入 `clear`）

3. **Ctrl+C 行为**
   - 在输入提示符时按 Ctrl+C：退出程序
   - 在任务执行时按 Ctrl+C：中断任务，返回输入提示符

4. **资源清理**
   - 退出时会自动清理所有资源（浏览器、文件句柄等）
   - 建议用 `exit` 正常退出，而不是强制关闭终端

---

## 🐛 常见问题

### Q: 如何让 Agent 忘记之前的对话？
**A:** 输入 `clear` 命令，或启动时加 `--clear-history` 参数

### Q: 为什么交互模式比单次模式慢？
**A:** 交互模式保留了对话历史，每次请求需要处理更多 Token

### Q: 能否在交互模式下执行多行输入？
**A:** 当前版本暂不支持，每次只能输入一行。可以用 `;` 或在 prompt 中描述多个任务

### Q: 交互模式会保存到文件吗？
**A:** 不会，对话历史只存在内存中，退出后清空

---

## 🚀 快速开始

**推荐用法（日常使用）：**

```bash
cd D:\OpenManus
.\.venv\Scripts\activate
python main.py
```

**自动化脚本：**

```bash
python main.py --prompt "执行任务X"
```

**独立任务模式：**

```bash
python main.py --clear-history
```

---

## 📞 反馈与贡献

如有问题或建议，欢迎提交 Issue 或 Pull Request！
