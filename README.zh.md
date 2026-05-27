<p align="center">
  <img src="assets/open-vision.png" alt="Open Vision Logo" width="900" />
</p>

# Open Vision

## 1. 项目简介

**项目目的：** Open Vision 旨在解决强推理模型无法看图、分析 PDF 图片的痛点。GLM-5.1、DeepSeek-V4-pro、MiniMax-M2.7、MiMo-V2.5-pro 等顶尖推理模型没有原生视觉能力，而 MiniCPM-V-4.6、GLM-V、Qwen-VL 等视觉模型又缺少推理深度。

**项目简介：** Open Vision 通过统一的 OpenAI 兼容协议中间层，让两者协同工作：视觉模型负责「看」，推理模型负责「想」，图片与文档分析体验一致。零厂商 SDK 依赖，一份配置即可在不同模型间无缝切换。

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org)[![pip install](https://img.shields.io/badge/pip-install-green.svg)](#安装)[![Claude Skill](https://img.shields.io/badge/claude-skill-orange.svg)](#作为-ai-编程智能体插件)[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/XuYan-Breeze/open-vision/pulls)

📖 [English Documentation](README.md)

---

## 2. 设计理念

- **让推理模型看得见** —— GLM-5.1、DeepSeek-V4-pro、MiniMax-M2.7 等强推理模型没有原生视觉能力，Open Vision 通过统一协议层让它们能够调用视觉模型「看图」，实现推理 + 视觉的协同
- **协议优先于厂商** —— OpenAI Chat Completions + `image_url` 是视觉模型的事实标准，一套代码即可适配所有厂商，切换模型只改配置
- **配置驱动** —— 模型名、采样参数、扩展字段全由 `config.json` 控制，新增厂商零代码改动
- **PDF 即图片** —— 视觉理解 PDF 的最佳路径是按页转图交给模型，不引入复杂文档解析栈
- **三形态一份核心** —— Python SDK + CLI + AI 智能体插件共享同一个 `manager.py`，避免实现漂移

## 3. 核心工作原理

```
                ┌─────────────────────────┐
                │   src/open_vision       │
                │   ├─ manager.py         │  ← 唯一的核心
                │   ├─ extensions/pdf.py  │
                │   └─ cli.py             │
                └────────────┬────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
  ┌─────────────┐    ┌──────────────┐    ┌──────────────────┐
  │  Python SDK │    │     CLI      │    │  AI 智能体插件   │
  │ import 即用 │    │ open-vision  │    │ skills/open-vision│
  └─────────────┘    └──────────────┘    └──────────────────┘
        │                    │                    │
        ▼                    ▼                    ▼
   嵌入业务后端          脚本/调试           Agent 自动调用
   (FastAPI 等)          手工分析           (Claude/Cursor 等)
```

## 4. 安装

### 4.1 下载安装

```bash
# 从 GitHub 克隆项目
git clone https://github.com/XuYan-Breeze/open-vision
cd open-vision
pip install -e .

# 或直接安装：
pip install git+https://github.com/XuYan-Breeze/open-vision.git
```
![open-vision-h](assets/open-vision-h.png)

### 4.2 安装 Claude Code / Codex CLI Skill

```bash
# 通过 npx skills 安装（同时支持 Claude Code 和 Codex CLI）
npx skills add https://github.com/XuYan-Breeze/open-vision

# 或手动复制
cp -r skills/open-vision ~/.claude/skills/      # Claude Code
cp -r skills/open-vision ~/.codex/skills/        # Codex CLI
```

---

## 5. 快速开始

### 5.1 编写配置文件 config.json

```bash
mkdir -p ~/.open_vision
cp config.example.json ~/.open_vision/config.json
```

**示例：**

- [智谱免费 Key](https://open.bigmodel.cn)
- [MiniCPM-V 4.6 免费 Key](https://github.com/OpenBMB/MiniCPM-V/blob/main/docs/api.md)
- [英伟达 免费 Kimi-K2.6 key（不稳定）](https://build.nvidia.com/settings/api-keys)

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

**配置说明：**

| 字段 | 作用 | 默认值 |
|---|---|---|
| `default_model` | provider 使用的 key | `minicpm` |
| `output_format` | `text`（人类可读）/ `json`（原始响应） | `text` |
| `show_usage` | 是否在末尾附 token 用量 | `false` |
| `pdf.dpi` | PDF 渲染 DPI | `150` |
| `pdf.max_pages` | PDF 最多处理页数 | `10` |
| `api_key` | API key | 需根据厂商获取 |
| `model` | 模型 ID | 需根据厂商获取 |
| `base_url` | API 端点（自动补 `/chat/completions`） | 需根据厂商获取 |
| `temperature` | 温度参数 | `1` |
| `max_tokens` | 最大 token 数 | `4096` |
| `top_p` | nucleus sampling 参数 | `0.9` |
| `stream` | 是否流式返回 | `false` |
| `timeout` | 请求超时秒数 | `120` |
| `extra_body` | 扩展思考模式 | `{"thinking": true}` |
| `vision` | 视觉开启 | `true` |

---

## 5. 使用示例

### 5.1 CLI使用方法

- **基础图片分析**

  ```bash
  open-vision -i photo.jpg -p "描述这张图片"
  ```
  ![pythonCIL示例](assets/pythonCIL示例.png)

- **PDF 文档分析**

  ```bash
  open-vision -i report.pdf -p "总结这份报告"
  ```

- **多图对比**

  ```bash
  open-vision -i a.png -i b.png -p "找出两张图的差异"
  ```
  ![图片区别示例](assets/图片区别示例.png)
### 5.2 Python SDK 使用方法

- **基础图片分析**

  ```python
  from open_vision import VisionManager, load_config

  manager = VisionManager(load_config())
  result = manager.analyze(prompt="描述图片内容", images=["photo.jpg"])
  print(VisionManager.extract_text(result))
  ```

- **指定模型**

  ```python
  result = manager.analyze(
      prompt="详细分析这张图",
      images=["photo.jpg"],
      provider="zhipu",  # 覆盖 default_model
  )
  ```

- **多图对比分析**

  ```python
  result = manager.analyze(
      prompt="找出两张图的所有差异",
      images=["screenshot_a.png", "screenshot_b.png"],
  )
  print(VisionManager.extract_text(result))
  ```

- **PDF 文档分析**

  ```python
  result = manager.analyze(
      prompt="提取这份合同的关键条款",
      images=["contract.pdf"],  # 自动按页转图
  )
  print(VisionManager.extract_text(result))
  ```

- **获取原始 JSON 响应**

  ```python
  import json
  result = manager.analyze(prompt="描述图片内容", images=["photo.jpg"])
  print(json.dumps(result, ensure_ascii=False, indent=2))
  ```

### 5.3 Skills 中的 JSON 配置

- **切换默认模型**

  ```json
  { "default_model": "minicpm" }
  ```

- **新增模型**

  在 `config.json` 中追加 provider 即可，无需改代码：

  ```json
  {
    "deepseek-vl": {
      "api_key": "your-deepseek-key",
      "model": "deepseek-vl2",
      "base_url": "http://your-vllm:8000/v1"
    }
  }
  ```

- **启用思考模式**

  `extra_body` 中的字段会自动合并到 API 请求 payload 的顶层：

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

- **接入自部署 vLLM**

  ```json
  {
    "vllm-local": {
      "api_key": "not-used",
      "model": "your-model",
      "base_url": "http://localhost:8000/v1"
    }
  }
  ```
----

## 6. 项目结构

```
open-vision/
├── src/open_vision/         # 核心 Python 包（SDK + CLI 入口）
│   ├── manager.py           # VisionManager —— 唯一核心
│   ├── cli.py               # open-vision 命令
│   └── extensions/pdf.py    # PDF → PNG 内置扩展
├── skills/open-vision/      # Claude Code Skill 形态
│   └── SKILL.md
├── examples/                # 业务集成示例
├── tests/                   # 单元测试
├── config.example.json      # 多厂商配置范例
├── skill.sh                 # Skill 注册表
├── CHANGELOG.md             # 版本变更记录
└── pyproject.toml           # Python 包配置
```
---
## 7. 视觉模型整理

| 模型系列 | 厂商 / 平台 | 是否开源 | 官方 API 端点 |
|---|---|---|---|
| MiniCPM-V-4.6 | OpenBMB | ✅ [🤗 HuggingFace](https://huggingface.co/openbmb/MiniCPM-V-4.6) · [🤖 魔搭](https://modelscope.cn/models/OpenBMB/MiniCPM-V-4.6-Thinking) | `https://api.modelbest.cn/v1` |
| GLM-V 系列 | 智谱 AI | ✅ [🤗 HuggingFace](https://huggingface.co/ZhipuAI/GLM-4.6V-Flash) · [🤖 魔搭](https://modelscope.cn/models/ZhipuAI/GLM-4.6V-Flash) | `https://open.bigmodel.cn/api/paas/v4` |
| Qwen-VL 系列 | 阿里百炼 | ✅ [🤗 HuggingFace](https://huggingface.co/Qwen/Qwen3-VL-235B-A22B-Instruct) · [🤖 魔搭](https://modelscope.cn/models/Qwen/Qwen3-VL-235B-A22B-Instruct) | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Kimi-K 系列 | Moonshot AI | ✅ [🤗 HuggingFace](https://huggingface.co/moonshotai/Kimi-VL-A3B-Instruct) · [🤖 魔搭](https://modelscope.cn/models/moonshotai/Kimi-VL-A3B-Instruct) | `https://api.moonshot.cn/v1` |
| Kimi-K2.6 | NVIDIA Build | ❌ | `https://integrate.api.nvidia.com/v1` |
| DeepSeek-VL2 | DeepSeek | ✅ [🤗 HuggingFace](https://huggingface.co/deepseek-ai/deepseek-vl2) · [🤖 魔搭](https://modelscope.cn/models/deepseek-ai/deepseek-vl2) | 暂无官方 API |
| InternVL3 | OpenGVLab | ✅ [🤗 HuggingFace](https://huggingface.co/OpenGVLab/InternVL3-78B) · [🤖 魔搭](https://modelscope.cn/models/OpenGVLab/InternVL3-78B) | 暂无官方 API |
| 豆包视觉模型 | 火山引擎方舟 | ❌ | `https://ark.cn-beijing.volces.com/api/v3` |
| MiMo-v2.5 | Xiaomi | ✅ [🤗 HuggingFace](https://huggingface.co/XiaomiMiMo/MiMo-V2.5) · [🤖 魔搭](https://modelscope.cn/models/XiaomiMiMo/MiMo-V2.5) | 暂无官方 API |
| Gemma-4 | Google DeepMind | ✅ [🤗 HuggingFace](https://huggingface.co/collections/google/gemma-4) | 暂无官方 API |
| Gemini | Google AI | ❌ | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| GPT-4o / GPT-4.1 / GPT-4o-mini | OpenAI | ❌ | `https://api.openai.com/v1` |
| Claude Vision | Anthropic | ❌ | 通过 [OpenRouter](https://openrouter.ai/api/v1) / 网关 |
| Llama-4 | Meta | ✅ [🤗 HuggingFace](https://huggingface.co/collections/meta-llama/llama-4-67f6c65c1350ae8e9e6f2a67) | 暂无官方 API |
| 任意视觉模型 | vLLM / SGLang / LMDeploy | — | `http://localhost:8000/v1` |

开源模型均可通过 vLLM / SGLang / LMDeploy / Ollama 自部署，自部署后填 `http://localhost:8000/v1` 即可接入。
新增模型无需改代码 —— 在 `config.json` 加一段配置即可。

---

## 许可证

[MIT License](LICENSE) © XuYan-Breeze

---

<div align="center">

如果这个项目对你有帮助，欢迎 ⭐ Star

</div>
