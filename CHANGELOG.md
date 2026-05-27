# Changelog

All notable changes to open-vision live here.

---

## [0.1.1] - 2026-05-27

### Changed

- **CLI UI 重设计**：采用 block art ASCII 大字标题 + 蓝绿渐变，统一浅紫蓝边框色
- **CLI 参数简化**：去掉 `analyze` 子命令和 `-c/--config` 参数，改为 `open-vision -i <image> -p <prompt>`
- **结果面板自适应**：上下横线根据终端宽度自动撑满
- **配置默认路径**：CLI 默认读取 `~/.open_vision/config.json`，无需显式指定

---

## [0.1.0] - 2026-05-26

### Added

- **VisionManager** core: unified OpenAI Chat Completions + `image_url` protocol, zero vendor-specific code paths
- **Config-driven architecture**: all model defaults, sampling params, and vendor extensions live in `config.json` — no hardcoded fallbacks in source
- **PDF built-in**: auto-expands PDF pages to PNG via `pymupdf`, transparently fed to vision models
- **Three-form distribution**: Python SDK (`pip install`), CLI (`open-vision`), Claude Code Skill — all sharing one `manager.py`
- **Minimal CLI**: only 3 params (`--image` / `--prompt` / `--config`), behavior controlled by config
- **Provider-agnostic**: add any OpenAI-compatible vision provider by appending a JSON block — zero code changes
- **`extra_body` support**: vendor-specific extensions (e.g. zhipu `thinking`) merged into payload at request time
- **Auto endpoint resolution**: `base_url` can omit `/chat/completions`, auto-completed
- **Fail-loud design**: missing config fields raise `ValueError` immediately, no silent defaults
- **Unit tests**: 7 tests covering config validation, endpoint resolution, and text extraction
- **Example**: FastAPI integration for the "ZhiHuiDian" (智惠电) power-grid project
- **Skill form**: `skills/open-vision/SKILL.md` with full config guide and usage examples
