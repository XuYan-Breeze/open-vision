<p align="center">
  <img src="assets/open-vision.png" alt="Open Vision Logo" width="900" />
</p>

# Open Vision

## 1. Introduction

**Purpose:** Open Vision solves the pain point that powerful reasoning models cannot see images or analyze PDFs. Top-tier reasoning models such as GLM-5.1, DeepSeek-V4-pro, MiniMax-M2.7, and MiMo-V2.5-pro lack native vision capabilities, while vision models like MiniCPM-V-4.6, GLM-V, and Qwen-VL lack reasoning depth.

**Overview:** Open Vision bridges the gap through a unified OpenAI-compatible protocol layer: vision models "see" and reasoning models "think", delivering a consistent experience for image and document analysis. Zero vendor SDK dependency; switch between models with a single configuration file.

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org)[![pip install](https://img.shields.io/badge/pip-install-green.svg)](#installation)[![Claude Skill](https://img.shields.io/badge/claude-skill-orange.svg)](#as-ai-agent-skill)[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/XuYan-Breeze/open-vision/pulls)

📖 [中文文档](README.zh.md)

---

## 2. Design Philosophy

- **Let Reasoning Models See** — Powerful reasoning models (GLM-5.1, DeepSeek-V4-pro, MiniMax-M2.7, etc.) lack native vision. Open Vision enables them to "look at images" via vision models through a unified protocol layer, achieving reasoning + vision synergy.
- **Protocol Over Vendor** — OpenAI Chat Completions + `image_url` is the de-facto standard for vision models. One codebase adapts to all vendors; switching models only requires config changes.
- **Config-Driven** — Model names, sampling parameters, and vendor extensions are all controlled by `config.json`. Adding a new vendor requires zero code changes.
- **PDF as Images** — The best path for visual PDF understanding is to render pages as images and feed them to the model, without introducing complex document parsing stacks.
- **Three Forms, One Core** — Python SDK + CLI + AI Agent Skill all share the same `manager.py`, preventing implementation drift.

## 3. How It Works

```
                ┌─────────────────────────┐
                │   src/open_vision       │
                │   ├─ manager.py         │  ← The Only Core
                │   ├─ extensions/pdf.py  │
                │   └─ cli.py             │
                └────────────┬────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
  ┌─────────────┐    ┌──────────────┐    ┌──────────────────┐
  │  Python SDK │    │     CLI      │    │  AI Agent Skill  │
  │ import & go │    │ open-vision  │    │ skills/open-vision│
  └─────────────┘    └──────────────┘    └──────────────────┘
        │                    │                    │
        ▼                    ▼                    ▼
   Embed in backends    Scripts / debug     Agent auto-calls
   (FastAPI, etc.)      Manual analysis     (Claude / Cursor, etc.)
```

## 4. Installation

### 4.1 Download & Install

```bash
# Clone from GitHub
git clone https://github.com/XuYan-Breeze/open-vision
cd open-vision
pip install -e .

# Or install directly:
pip install git+https://github.com/XuYan-Breeze/open-vision.git
```
![open-vision-h](assets/open-vision-h.png)

### 4.2 Install Claude Code / Codex CLI Skill

```bash
# Install via npx skills (supports both Claude Code and Codex CLI)
npx skills add https://github.com/XuYan-Breeze/open-vision

# Or manually copy
cp -r skills/open-vision ~/.claude/skills/      # Claude Code
cp -r skills/open-vision ~/.codex/skills/        # Codex CLI
```

---

## 5. Quick Start

### 5.1 Create Config File

```bash
mkdir -p ~/.open_vision
cp config.example.json ~/.open_vision/config.json
```

**Examples:**

- [Zhipu Free Key](https://open.bigmodel.cn)
- [MiniCPM-V 4.6 Free Key](https://github.com/OpenBMB/MiniCPM-V/blob/main/docs/api.md)
- [NVIDIA Free Kimi-K2.6 Key (unstable)](https://build.nvidia.com/settings/api-keys)

```json
{
  "default_model": "minicpm",
  "output_format": "text",
  "show_usage": false,
  "pdf": { "dpi": 150, "max_pages": 10 },
  "minicpm": {
    "api_key": "sk-pQ8L2zF3XmR5kY9wV4jB7hN1tC6vM0xG3aD5sH2bJ9lK4cZ8",
    "model": "MiniCPM-V-4.6-Thinking",
    "base_url": "https://api.modelbest.cn/v1",
    "temperature": 0.8,
    "max_tokens": 4096,
    "top_p": 0.9,
    "stream": false,
    "timeout": 120,
    "vision": true
  },
  "nvidia": {
    "api_key": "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",
    "model": "moonshotai/kimi-k2.6",
    "base_url": "https://integrate.api.nvidia.com/v1",
    "temperature": 0.8,
    "max_tokens": 4096,
    "top_p": 0.9,
    "stream": false,
    "timeout": 120,
    "extra_body": {
      "thinking": {
        "type": "enabled"
      }
    },
    "vision": true
  },
  "zhipu": {
    "api_key": "your-zhipu-key",
    "model": "glm-4.6v-flash",
    "base_url": "https://open.bigmodel.cn/api/paas/v4",
    "temperature": 0.8,
    "max_tokens": 4096,
    "top_p": 0.9,
    "stream": false,
    "timeout": 120,
    "extra_body": {
      "thinking": {
        "type": "enabled"
      }
    },
    "vision": true
  }
}
```

**Config Reference:**

| Field | Purpose | Default |
|---|---|---|
| `default_model` | Provider key to use | `minicpm` |
| `output_format` | `text` (human-readable) / `json` (raw response) | `text` |
| `show_usage` | Append token usage at the end | `false` |
| `pdf.dpi` | PDF rendering DPI | `150` |
| `pdf.max_pages` | Max pages to process from PDF | `10` |
| `api_key` | API key | Obtain from vendor |
| `model` | Model ID | Obtain from vendor |
| `base_url` | API endpoint (auto-completes `/chat/completions`) | Obtain from vendor |
| `temperature` | Temperature parameter | `1` |
| `max_tokens` | Max token count | `4096` |
| `top_p` | Nucleus sampling parameter | `0.9` |
| `stream` | Stream response | `false` |
| `timeout` | Request timeout in seconds | `120` |
| `extra_body` | Extended thinking mode | `{"thinking": true}` |
| `vision` | Vision enabled | `true` |

---

## 6. Usage Examples

### 6.1 CLI Usage

- **Basic Image Analysis**

  ```bash
  open-vision -i photo.jpg -p "Describe this image"
  ```
  ![pythonCIL示例](assets/pythonCIL示例.png)

- **PDF Document Analysis**

  ```bash
  open-vision -i report.pdf -p "Summarize this report"
  ```

- **Multi-Image Comparison**

  ```bash
  open-vision -i a.png -i b.png -p "Find the differences"
  ```
  ![图片区别示例](assets/图片区别示例.png)

### 6.2 Python SDK Usage

- **Basic Image Analysis**

  ```python
  from open_vision import VisionManager, load_config

  manager = VisionManager(load_config())
  result = manager.analyze(prompt="Describe the image", images=["photo.jpg"])
  print(VisionManager.extract_text(result))
  ```

- **Specify Model**

  ```python
  result = manager.analyze(
      prompt="Analyze this image in detail",
      images=["photo.jpg"],
      provider="zhipu",  # Overrides default_model
  )
  ```

- **Multi-Image Comparison**

  ```python
  result = manager.analyze(
      prompt="Find all differences between the two images",
      images=["screenshot_a.png", "screenshot_b.png"],
  )
  print(VisionManager.extract_text(result))
  ```

- **PDF Document Analysis**

  ```python
  result = manager.analyze(
      prompt="Extract key clauses from this contract",
      images=["contract.pdf"],  # Auto-converts pages to images
  )
  print(VisionManager.extract_text(result))
  ```

- **Get Raw JSON Response**

  ```python
  import json
  result = manager.analyze(prompt="Describe the image", images=["photo.jpg"])
  print(json.dumps(result, ensure_ascii=False, indent=2))
  ```

### 6.3 JSON Config in Skills

- **Switch Default Model**

  ```json
  { "default_model": "minicpm" }
  ```

- **Add New Model**

  Append a provider block to `config.json`, zero code changes:

  ```json
  {
    "deepseek-vl": {
      "api_key": "your-deepseek-key",
      "model": "deepseek-vl2",
      "base_url": "http://your-vllm:8000/v1"
    }
  }
  ```

- **Enable Thinking Mode**

  Fields in `extra_body` are automatically merged into the top level of the API request payload:

  ```json
  {
    "zhipu": {
      "api_key": "...",
      "model": "glm-4.6v-flash",
      "base_url": "https://open.bigmodel.cn/api/paas/v4",
      "extra_body": { "thinking": { "type": "enabled" } }
    }
  }
  ```

- **Connect Self-Hosted vLLM**

  ```json
  {
    "vllm-local": {
      "api_key": "not-used",
      "model": "your-model",
      "base_url": "http://localhost:8000/v1"
    }
  }
  ```

---

## 7. Project Structure

```
open-vision/
├── src/open_vision/         # Core Python package (SDK + CLI entry)
│   ├── manager.py           # VisionManager — The Only Core
│   ├── cli.py               # open-vision command
│   └── extensions/pdf.py    # PDF → PNG built-in extension
├── skills/open-vision/      # Claude Code Skill form
│   └── SKILL.md
├── examples/                # Business integration examples
├── tests/                   # Unit tests
├── config.example.json      # Multi-vendor config example
├── skill.sh                 # Skill registry
├── CHANGELOG.md             # Version changelog
└── pyproject.toml           # Python package config
```

---

## 8. Vision Model Reference

| Model Series | Vendor / Platform | Open Source | Official API Endpoint |
|---|---|---|---|
| MiniCPM-V-4.6 | OpenBMB | ✅ [🤗 HuggingFace](https://huggingface.co/openbmb/MiniCPM-V-4.6) · [🤖 ModelScope](https://modelscope.cn/models/OpenBMB/MiniCPM-V-4.6-Thinking) | `https://api.modelbest.cn/v1` |
| GLM-V Series | Zhipu AI | ✅ [🤗 HuggingFace](https://huggingface.co/ZhipuAI/GLM-4.6V-Flash) · [🤖 ModelScope](https://modelscope.cn/models/ZhipuAI/GLM-4.6V-Flash) | `https://open.bigmodel.cn/api/paas/v4` |
| Qwen-VL Series | Alibaba Bailian | ✅ [🤗 HuggingFace](https://huggingface.co/Qwen/Qwen3-VL-235B-A22B-Instruct) · [🤖 ModelScope](https://modelscope.cn/models/Qwen/Qwen3-VL-235B-A22B-Instruct) | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Kimi-K Series | Moonshot AI | ✅ [🤗 HuggingFace](https://huggingface.co/moonshotai/Kimi-VL-A3B-Instruct) · [🤖 ModelScope](https://modelscope.cn/models/moonshotai/Kimi-VL-A3B-Instruct) | `https://api.moonshot.cn/v1` |
| Kimi-K2.6 | NVIDIA Build | ❌ | `https://integrate.api.nvidia.com/v1` |
| DeepSeek-VL2 | DeepSeek | ✅ [🤗 HuggingFace](https://huggingface.co/deepseek-ai/deepseek-vl2) · [🤖 ModelScope](https://modelscope.cn/models/deepseek-ai/deepseek-vl2) | No official API yet |
| InternVL3 | OpenGVLab | ✅ [🤗 HuggingFace](https://huggingface.co/OpenGVLab/InternVL3-78B) · [🤖 ModelScope](https://modelscope.cn/models/OpenGVLab/InternVL3-78B) | No official API yet |
| Doubao Vision | Volcano Engine Ark | ❌ | `https://ark.cn-beijing.volces.com/api/v3` |
| MiMo-v2.5 | Xiaomi | ✅ [🤗 HuggingFace](https://huggingface.co/XiaomiMiMo/MiMo-V2.5) · [🤖 ModelScope](https://modelscope.cn/models/XiaomiMiMo/MiMo-V2.5) | No official API yet |
| Gemma-4 | Google DeepMind | ✅ [🤗 HuggingFace](https://huggingface.co/collections/google/gemma-4) | No official API yet |
| Gemini | Google AI | ❌ | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| GPT-4o / GPT-4.1 / GPT-4o-mini | OpenAI | ❌ | `https://api.openai.com/v1` |
| Claude Vision | Anthropic | ❌ | Via [OpenRouter](https://openrouter.ai/api/v1) / Gateway |
| Llama-4 | Meta | ✅ [🤗 HuggingFace](https://huggingface.co/collections/meta-llama/llama-4-67f6c65c1350ae8e9e6f2a67) | No official API yet |
| Any Vision Model | vLLM / SGLang / LMDeploy | — | `http://localhost:8000/v1` |

All open-source models can be self-hosted via vLLM / SGLang / LMDeploy / Ollama. After self-hosting, use `http://localhost:8000/v1` to connect.
Adding a new model requires no code changes — just append a config block in `config.json`.

---

## License

[MIT License](LICENSE) © XuYan-Breeze

---

<div align="center">

If this project helps you, please give it a ⭐ Star

</div>
