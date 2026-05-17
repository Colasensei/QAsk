# QAsk / tellme — 终端 AI 问答工具

> **问得快，答得准。一条命令，一个问题，一个答案。**

QAsk 是一个轻量级的终端 AI 问答工具。它的设计哲学源自一个朴素的想法：**我就想问一个问题，立刻得到答案，然后继续干活**。不需要打开浏览器，不需要登录网页，不需要维护漫长的对话列表——终端里敲完，答案出来，走人。

---

## 目录

- [理解 `tellme` 命令](#理解-tellme-命令)
- [快速开始](#快速开始)
- [安装与部署](#安装与部署)
- [使用指南](#使用指南)
- [命令参考](#命令参考)
- [配置文件](#配置文件)
- [项目架构](#项目架构)
- [技术栈](#技术栈)
- [常见问题](#常见问题)

---

## 理解 `tellme` 命令

`tellme` 是这个项目的灵魂。它名字本身就是一条指令——**"告诉我"**，简洁、直接、不绕弯子。

### 设计理念

```bash
tellme 中国的首都是什么？
# → 北京
```

这就是 `tellme` 的全部。它和 `echo`、`cat`、`ls` 这些 Unix 哲学工具站在同一边：

| 原则 | 体现 |
|------|------|
| **做一件事，做好** | 只回答问题，不建聊天室（除非你主动 `talk`） |
| **简单直接** | `tellme <问题>`，没有多余的 flag 和 wizard |
| **可组合** | 输出是纯 Markdown，可以 pipe 给其他命令 |
| **无状态（默认）** | 问完即忘，每次都是干净的对话 |
| **可配置** | 通过 `config` 子命令管理模型和密钥 |

### 为什么有两个名字？

`tellme` 和 `QAsk` 是同一个程序的两个入口，完全等价。

- **`tellme`** — 动词式命名，像在跟终端说话："告诉我 xxx"
- **`QAsk`** — 项目名，Q（Quick/Question）+ Ask，快速提问

你喜欢哪个就用哪个。

### 参数设计的直觉

```
tellme [LLM:<提供商>] [Mode:<模型>] <问题>
```

参数之所以用 `LLM:` 和 `Mode:` 这种带冒号的前缀而不是传统 `--llm` 和 `--model`，是因为：

1. **视觉上自解释** — 一眼就能看出 `LLM:deepseek` 是在选 AI，`Mode:deepseek-v4-flash` 是在选模型
2. **打字少** — 不需要额外的 `=` 或空格
3. **位置自由** — 可以放在问题前面或后面，解析器会自动识别

```
# 下面这些写法都能正确解析：
tellme 中国的首都是什么？
tellme Mode:gpt-4o-mini 用Python写一个快排
tellme LLM:openai Mode:gpt-4o 解释量子纠缠
```

### 三种模式

| 模式 | 命令 | 场景 |
|------|------|------|
| **单次问答** | `tellme <问题>` | 查个概念、翻译一句话、问个公式 —— 日常 80% 的场景 |
| **对话模式** | `tellme talk` | 需要多轮讨论、逐步深入一个话题 |
| **延续对话** | `tellme talk-last` | 上次没聊完，接着聊 |

"单次问答"是默认模式，也是这个工具存在的首要理由。`talk` 和 `talk-last` 是附加功能，服务于那些"不小心聊起来了"的时刻。

---

## 快速开始

### 前置条件

- Python 3.10+
- 一个兼容 OpenAI API 的 LLM 服务（DeepSeek、OpenAI 等）

### 1. 安装

```bash
# 克隆项目
git clone <repo-url> ~/QAsk
cd ~/QAsk

# 安装依赖
pip install openai rich

# 注册包
pip install -e .
```

### 2. 配置 API 密钥

```bash
tellme config set api_key "sk-你的密钥"
tellme config set api_url "https://api.deepseek.com"   # 以 DeepSeek 为例
tellme config set model_name "deepseek-v4-flash"
```

### 3. 开问

```bash
tellme 用一句话解释什么是递归
```

---

## 安装与部署

### 方式一：pip 安装（推荐）

```bash
pip install -e /path/to/QAsk
```

这会注册 `qask` 包到 Python 环境，使 `python -m qask` 可全局调用。

### 方式二：批处理脚本 + PATH

项目自带了 `scripts/tellme.bat` 和 `scripts/QAsk.bat`，内容只有一行：

```batch
@echo off
python -m qask %*
echo.
pause
```

将其所在目录添加到系统 PATH 环境变量即可：

```powershell
# PowerShell（管理员）
$dir = "$env:USERPROFILE\.qask\bin"
mkdir -Force $dir
Copy-Item scripts/*.bat $dir
[Environment]::SetEnvironmentVariable("Path", "$dir;$env:Path", "User")
```

### 多 Python 版本注意事项

如果系统中有多个 Python 版本（常见于 Windows），`python` 命令可能指向旧版本。确保 `qask` 在所有使用的 Python 版本下都安装过：

```bash
# 对每个版本的 Python 都执行一次
python3.10 -m pip install -e .
python3.14 -m pip install -e .
```

---

## 使用指南

### 单次问答

```bash
# 基础用法
tellme 什么是快速排序？

# 指定模型
tellme Mode:deepseek-chat 解释量子纠缠

# 带空格的复杂问题用引号包裹
tellme "请用Python写一个web服务器，使用异步IO"
```

### 对话模式

```bash
# 开始新对话
tellme talk

# 输出示例：
# 进入对话模式。输入 exit 或 quit 退出，Ctrl+C 也可退出。
#
# >>> 请用Python写一个快速排序
# [AI 回答...]
# >>> 改成非递归版本
# [AI 回答...]
# >>> exit
```

### 延续上次对话

```bash
tellme talk-last
# → 载入上一次会话的消息历史，继续对话
```

### 配置管理

```bash
# 查看当前配置
tellme config

# 设置配置项
tellme config set model_name gpt-4o
tellme config set api_url https://api.openai.com/v1

# API 密钥设置后显示会自动脱敏
tellme config
#   API 密钥: sk-abcde...fghij
```

### 帮助与版本

```bash
tellme --help       # 查看帮助
tellme -h           # 同上
tellme --version    # 查看版本
tellme -V           # 同上
```

---

## 命令参考

```
tellme <问题>
       [LLM:<提供商>]         指定 LLM 提供商（当前仅作标记，未来扩展）
       [Mode:<模型>]          指定模型名，覆盖配置文件中的 model_name

tellme talk
       [LLM:<提供商>]
       [Mode:<模型>]

tellme talk-last
       [LLM:<提供商>]
       [Mode:<模型>]

tellme config                 查看当前配置
tellme config set <key> <val> 设置配置项

tellme --help / -h            显示帮助
tellme --version / -V         显示版本
```

---

## 配置文件

配置文件位于 `~/.qask/config.json`，JSON 格式：

```json
{
  "api_key": "sk-xxx",
  "api_url": "https://api.deepseek.com",
  "model_name": "deepseek-v4-flash"
}
```

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `api_key` | API 密钥 | `""` |
| `api_url` | API 端点地址 | `https://api.openai.com/v1` |
| `model_name` | 默认模型名 | `gpt-4o` |

配置项可通过 `tellme config set <key> <value>` 修改，也可直接编辑 JSON 文件。

### 支持的 API 服务

QAsk 兼容任何实现了 OpenAI Chat Completions 格式的 API 服务：

| 服务 | API 地址 | 示例模型 |
|------|----------|----------|
| OpenAI | `https://api.openai.com/v1` | `gpt-4o`, `gpt-4o-mini` |
| DeepSeek | `https://api.deepseek.com` | `deepseek-v4-flash`, `deepseek-chat` |
| 通义千问 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-turbo`, `qwen-plus` |
| 任何兼容服务 | 自定义地址 | 取决于服务商 |

---

## 项目架构

```
QAsk/
├── qask/                        # 核心包
│   ├── __init__.py              # 包标记
│   ├── __main__.py              # 入口：参数解析 → 分发 → 输出
│   ├── cli.py                   # 命令行参数解析器
│   ├── config.py                # ~/.qask/config.json 读写
│   ├── history.py               # ~/.qask/history.json 会话管理
│   ├── llm.py                   # LLM API 调用（OpenAI 兼容格式）
│   └── formatting.py            # 终端 Markdown 渲染（rich）
├── scripts/
│   ├── tellme.bat               # Windows 批处理入口
│   └── QAsk.bat                 # 同上
├── setup.py                     # Python 包注册
├── README.md                    # 本文件
└── .gitignore
```

### 数据流

```
终端输入
    │
    ▼
cli.py (解析 LLM:/Mode:/talk/config/问句)
    │
    ▼
__main__.py (根据 mode 分发)
    │
    ├── ask ──────► history.new_session()
    │                   │
    │                   ▼
    │               llm.ask_stream() ────► formatting.stream_with_markdown()
    │                   │                       │
    │                   ▼                       ▼
    │               history.add_message()    终端彩色输出
    │
    ├── talk ──────► history.new_session()
    │                   │
    │                   ▼
    │               REPL 循环
    │               input() → llm.ask_stream() → formatting → history.add_message()
    │
    ├── talk-last ──► history.get_last_session()
    │                    │
    │                    ▼
    │                REPL 循环（同上，但带有历史消息）
    │
    └── config ────► config.load_config() / config.set_()
                        │
                        ▼
                    formatting.console.print()
```

### 各模块职责

| 模块 | 职责 | 关键依赖 |
|------|------|----------|
| `__main__.py` | 主控逻辑，模式分发 | 所有其他模块 |
| `cli.py` | 纯解析，不涉业务逻辑 | `rich`（仅帮助输出） |
| `config.py` | JSON 文件读写，无状态 | 无 |
| `history.py` | JSON 文件读写，50 轮自动裁剪 | 无 |
| `llm.py` | API 调用，流式响应生成器 | `openai` |
| `formatting.py` | 终端渲染，Live display | `rich` |

---

## 技术栈

| 技术 | 用途 |
|------|------|
| **Python 3.10+** | 运行时 |
| **openai** | LLM API 调用（兼容 DeepSeek 等第三方服务） |
| **rich** | 终端 Markdown 渲染、Live Display、语法高亮 |

---

## 常见问题

### 为什么用 `LLM:` 和 `Mode:` 而不是 `--llm` 和 `--model`？

见上方 [参数设计的直觉](#参数设计的直觉)。简单说：更短的打字距离，更直观的视觉识别。

### 如何切换不同的 AI 模型？

```bash
# 临时切换（仅本次有效）
tellme Mode:gpt-4o-mini 你好

# 永久切换
tellme config set model_name gpt-4o
```

### 如何切换 API 服务商？

```bash
# 切换到 DeepSeek
tellme config set api_url https://api.deepseek.com
tellme config set api_key sk-deepseek-key
tellme config set model_name deepseek-chat

# 切换回 OpenAI
tellme config set api_url https://api.openai.com/v1
tellme config set api_key sk-openai-key
tellme config set model_name gpt-4o
```

### 如何清除对话历史？

```powershell
# 直接删除历史文件
Remove-Item ~\.qask\history.json
```

### 为什么输出完后要按任意键？

`pause` 命令在批处理脚本末尾，确保在独立的终端窗口中运行（如双击脚本）时，窗口不会立即关闭。如果你从已有的终端中运行，按任意键后会正常返回提示符。

如果不想要这个行为，可以编辑 `scripts/tellme.bat` 删除最后两行 `echo.` 和 `pause`。

### 对话历史存在哪里？安全吗？

历史保存在 `~/.qask/history.json`，纯本地文件。所有数据都在你自己的机器上。API 密钥保存在 `~/.qask/config.json`，`tellme config` 显示时会自动脱敏。

---
