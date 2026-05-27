# Changelog

All notable changes to open-vision live here.

---

## [0.1.0] - 2026-05-26

### Added

- **VisionManager** core: unified OpenAI Chat Completions + `image_url` protocol, zero vendor-specific code paths
- **Config-driven architecture**: all model defaults, sampling params, and vendor extensions live in `config.json` — no hardcoded fallbacks in source
- **PDF built-in**: auto-expands PDF pages to PNG via `pymupdf`, transparently fed to vision models
- **Three-form distribution**: Python SDK (`pip install`), CLI (`open-vision analyze`), Claude Code Skill — all sharing one `manager.py`
- **Minimal CLI**: only 3 params (`--image` / `--prompt` / `--config`), behavior controlled by config
- **Provider-agnostic**: add any OpenAI-compatible vision provider by appending a JSON block — zero code changes
- **`extra_body` support**: vendor-specific extensions (e.g. zhipu `thinking`) merged into payload at request time
- **Auto endpoint resolution**: `base_url` can omit `/chat/completions`, auto-completed
- **Fail-loud design**: missing config fields raise `ValueError` immediately, no silent defaults
- **Unit tests**: 7 tests covering config validation, endpoint resolution, and text extraction
- **Example**: FastAPI integration for the "ZhiHuiDian" (智惠电) power-grid project
- **Skill form**: `skills/open-vision/SKILL.md` with full config guide and usage examples
