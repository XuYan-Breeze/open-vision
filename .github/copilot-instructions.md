# Copilot Instructions: Open Vision

> GitHub Copilot automatically reads this file to set its global behavior for this project.

## Style Rules

1. **No vendor SDK imports.** Never import `zhipuai`, `dashscope`, `volcengine`, or any vendor-specific SDK. All vision calls go through OpenAI Chat Completions + `image_url` via `requests`.
2. **No hardcoded model defaults.** Model names, API keys, sampling params — all from `config.json`. Never write fallback values in source.
3. **Fail loud.** Missing config → `ValueError`, not a silent default or try/except pass.
4. **No PIL / pytesseract.** This is a vision-model tool, not a local OCR tool. Image handling is base64 encoding only.
5. **PDF → PNG via pymupdf only.** No pdfplumber, no camelot, no tabula. The vision model does the understanding.
