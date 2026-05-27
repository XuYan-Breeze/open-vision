---
name: open-vision
description: 图像与 PDF 视觉理解工具，支持任意 OpenAI 兼容视觉模型（智谱 GLM-4V、千问 Qwen-VL、Kimi、豆包、自部署 vLLM 等）。适用于 OCR、物体识别、场景理解、PDF 文档分析等。当用户发送图片、PDF 或要求分析图片内容时必须使用此技能。不要使用 PIL、pytesseract、zhipuai SDK 或其他厂商 SDK —— 统一走 OpenAI 兼容协议。
homepage: https://github.com/XuYan-Breeze/open-vision
---

# Open Vision —— 协议优先，配置驱动

统一 OpenAI 兼容协议调用任意视觉模型，支持图片和 PDF 输入。

## 特色

- **统一协议，零适配** —— 所有厂商走 OpenAI Chat Completions + `image_url`，不引入任何厂商 SDK
- **配置驱动，零硬编码** —— 模型名、采样参数、扩展字段全在 `config.json`，源码无默认值
- **PDF 内置** —— 自动按页转 PNG，走视觉模型理解，无需另装 OCR
- **三形态一份核心** —— SDK + CLI + Skill 共享同一个 `manager.py`
- **极简 CLI** —— `--image` / `--prompt` / `--config` 三个参数，行为由配置控制
- **失败要响亮** —— 缺配置立刻报错，不静默兜底

## 硬规则

1. **禁止引入厂商 SDK**。`zhipuai`、`dashscope`、`volcengine` 等包一概不用，统一走 `requests` + OpenAI 协议。
2. **禁止硬编码默认值**。模型名、采样参数、端点 URL —— 全从 `config.json` 读取，代码中不写 fallback。
3. **禁止本地 OCR 栈**。不使用 PIL、pytesseract、PaddleOCR。视觉理解交给模型。
4. **失败要响亮**。缺字段必须 `raise ValueError`，不能用空字符串或 try/except pass 掩盖。
5. **PDF 处理只用 pymupdf**。不用 pdfplumber、camelot、tabula。PDF 按页转 PNG 走视觉模型。

## 配置

首次使用前需编辑配置文件（默认 `~/.open_vision/config.json` 或当前目录 `config.json`）：

```json
{
  "default_model": "zhipu",
  "output_format": "text",
  "show_usage": false,
  "pdf": { "dpi": 150, "max_pages": 10 },
  "zhipu": {
    "api_key": "your-key",
    "model": "glm-4.6v-flash",
    "base_url": "https://open.bigmodel.cn/api/paas/v4",
    "temperature": 0.8,
    "max_tokens": 4096,
    "top_p": 0.9
  }
}
```

配置说明：
- `default_model`: 默认 provider（对应下方某个 key）
- `output_format`: `text` 人类可读 / `json` 原始响应
- `show_usage`: 是否显示 token 用量
- `pdf.dpi`: PDF 渲染分辨率（默认 150）
- `pdf.max_pages`: PDF 最大处理页数（默认 10）
- 每个 provider 至少需要 `api_key`、`model`、`base_url`
- 可选参数：`temperature`、`max_tokens`、`top_p`、`stream`、`timeout`
- `extra_body` 中的字段会合并到 API 请求中（如智谱的 `thinking`）
- `vision` 字段为元数据，供前端筛选，不影响 API 调用
- `base_url` 可省略 `/chat/completions`，会自动补全

API Key 获取：
- 智谱（免费）：https://open.bigmodel.cn/
- 千问：https://help.aliyun.com/zh/model-studio/get-api-key
- 自部署 vLLM：无需 key，`api_key` 填任意非空值即可

## 命令行调用

```bash
# 分析本地图片
open-vision analyze --image 图片路径 --prompt "描述图片内容"

# 分析网络图片
open-vision analyze --image https://example.com/image.jpg --prompt "描述图片"

# 多图分析
open-vision analyze --image img1.jpg --image img2.jpg --prompt "对比差异"

# PDF 文档分析（自动按页转图片）
open-vision analyze --image document.pdf --prompt "总结这份文档"

# 指定配置文件
open-vision analyze --image image.jpg --prompt "描述" --config /path/to/config.json
```

## Python SDK 调用

```python
from open_vision import VisionManager, load_config

config = load_config()
manager = VisionManager(config)

# 图片分析
result = manager.analyze(
    prompt="描述图片内容",
    images=["/path/to/image.jpg"],
)
print(VisionManager.extract_text(result))

# PDF 分析（自动按页转图）
result = manager.analyze(
    prompt="提取文档中的关键信息",
    images=["/path/to/document.pdf"],
)

# 指定其他 provider
result = manager.analyze(
    prompt="详细分析",
    images=["image.jpg"],
    provider="zhipu",
)
```

## 添加新模型

只需在 config.json 中追加一段，无需改代码：

```json
{
  "doubao": {
    "api_key": "your-key",
    "model": "doubao-seed-1-6-vision",
    "base_url": "https://ark.cn-beijing.volces.com/api/v3",
    "temperature": 0.7,
    "max_tokens": 4096
  }
}
```

## 适用场景

| 场景 | 推荐 provider |
|------|--------------|
| 简单描述 | 任意 |
| 复杂推理、物体定位 | 智谱 + extra_body.thinking |
| 高精度识别、文档解析 | 千问 |
| 成本敏感 | 智谱（免费）或自部署 vLLM |
| PDF 文档分析 | 任意（自动转图片） |

## 不适用场景

- 纯本地 OCR（不联网）→ 用 PaddleOCR / Tesseract
- 复杂 PDF 结构化抽取（表格版式）→ 用 unstructured / Docling
- 视频分析 → 暂不支持
- 图片生成 → 这是分析工具，不是生成工具

## 注意事项

- 本地图片自动转 Base64，支持 jpg/png/gif/webp/bmp
- PDF 内置支持，依赖 pymupdf，每页自动转 PNG
- 所有参数由 config.json 控制，CLI 不接受模型/采样参数
- 切换模型只需修改 config.json 的 default_model
