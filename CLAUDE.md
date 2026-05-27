# CLAUDE.md — Open Vision 项目

## 项目定位

Open Vision 是一个统一 OpenAI 兼容协议的视觉模型 SDK / CLI / Skill 开源项目（MIT 协议）。

核心主张：**协议优先于厂商，配置优先于代码，PDF 即图片，失败要响亮。**

## 硬规则（不可违反）

1. **禁止引入厂商 SDK**。`zhipuai`、`dashscope`、`volcengine`、`openai` 等包一概不用，统一走 `requests` + OpenAI Chat Completions 协议
2. **禁止硬编码默认值**。模型名、采样参数、端点 URL 全从 `config.json` 读取，代码中不写 fallback
3. **禁止本地 OCR 栈**。不使用 PIL、pytesseract、PaddleOCR。视觉理解交给模型
4. **失败要响亮**。缺字段必须 `raise ValueError`，不能用空字符串或 try/except pass 掩盖
5. **PDF 处理只用 pymupdf**。不用 pdfplumber、camelot、tabula

## 架构

三形态共享一份核心 `src/open_vision/manager.py`（~140 行）：

```
src/open_vision/manager.py    ← VisionManager 唯一核心
src/open_vision/cli.py        ← CLI 入口（3 个参数：--image / --prompt / --config）
src/open_vision/extensions/pdf.py  ← PDF → PNG（pymupdf）
skills/open-vision/SKILL.md   ← Claude Code Skill 形态
```

- 所有厂商走同一套 `POST /chat/completions` + `image_url` 协议
- 本地图片自动 base64 编码，网络 URL 直接传递
- PDF 自动按页转 PNG（150 DPI，默认最多 10 页）
- `base_url` 自动补全 `/chat/completions`
- `extra_body` 合并到 payload 顶层（如智谱的 `thinking`）

## 配置体系

- 查找顺序：`OPEN_VISION_CONFIG` 环境变量 → `~/.open_vision/config.json` → `./config.json`
- 每个 provider 至少需要：`api_key`、`model`、`base_url`
- 可选参数：`temperature`、`max_tokens`、`top_p`、`stream`、`timeout`
- `extra_body`：厂商专属字段
- `vision`：元数据标记，运行时忽略
- 顶层控制：`default_model`、`output_format`、`show_usage`、`pdf.dpi`、`pdf.max_pages`
- 示例配置：`config.example.json`

## 版本

当前版本：`0.1.0`（见 `pyproject.toml` 和 `src/open_vision/__init__.py`）

## Git 信息

- 仓库：https://github.com/XuYan-Breeze/open-vision
- 作者：XuYan-Breeze
- 提交信息不添加 Claude 署名行

## 测试

```bash
python -m pytest tests/ -q
```

7 个单元测试覆盖：config 缺字段校验、endpoint 自动补全、文本提取。

## 相关项目

- 智惠电（ZhiHuiDian）：电力调度大模型项目，使用 open-vision 作为视觉理解依赖
  - 集成示例：`examples/zhihui_dian_integration.py`
  - 智惠电项目路径：`/home/zbnyai/breeze/zbny-bianwei/AgentWeb`

## 不适用的场景

- 纯本地 OCR（不联网）→ PaddleOCR / Tesseract
- 复杂 PDF 结构化抽取 → unstructured / Docling
- 视频分析 → 暂不支持
- 图片生成 → 这是分析工具
