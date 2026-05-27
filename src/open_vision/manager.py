"""VisionManager —— 统一 OpenAI 兼容协议的视觉模型调用核心"""
import os
import json
import base64
import requests
from typing import Dict, List, Optional, Union
from pathlib import Path

from .extensions.pdf import pdf_to_data_urls, is_pdf


class VisionManager:
    """视觉模型管理器

    所有 provider 走同一套 OpenAI 兼容协议（chat/completions + image_url）。
    模型行为、采样参数、扩展字段全部由 config.json 控制，代码不做硬编码。
    """

    IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}
    MIME_MAP = {
        '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
        '.png': 'image/png', '.gif': 'image/gif',
        '.webp': 'image/webp', '.bmp': 'image/bmp',
    }

    def __init__(self, config: Dict):
        self.config = config
        self.default_model = config.get('default_model')
        if not self.default_model:
            raise ValueError("config 缺少 default_model 字段")

    def _encode_image(self, image_path: str) -> str:
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')

    def _is_local_file(self, path: str) -> bool:
        return os.path.exists(path) or (not path.startswith(('http://', 'https://')))

    def _prepare_image_url(self, image_path: str) -> str:
        """本地文件转 Base64 Data URL，网络 URL 直接返回"""
        if not self._is_local_file(image_path):
            return image_path
        ext = Path(image_path).suffix.lower()
        mime = self.MIME_MAP.get(ext, 'image/jpeg')
        return f"data:{mime};base64,{self._encode_image(image_path)}"

    def _expand_inputs(self, images: List[str]) -> List[str]:
        """展开输入：PDF 自动转多页 PNG，图片原样返回（保持顺序）"""
        if not images:
            return []
        expanded = []
        for path in images:
            if is_pdf(path):
                pdf_config = self.config.get('pdf', {})
                expanded.extend(pdf_to_data_urls(
                    path,
                    dpi=pdf_config.get('dpi', 150),
                    max_pages=pdf_config.get('max_pages', 10),
                ))
            else:
                expanded.append(self._prepare_image_url(path))
        return expanded

    def _resolve_endpoint(self, base_url: str) -> str:
        url = base_url.rstrip('/')
        if not url.endswith('/chat/completions'):
            url += '/chat/completions'
        return url

    def analyze(
        self,
        prompt: str,
        images: Optional[List[str]] = None,
        provider: Optional[str] = None,
    ) -> Dict:
        """调用视觉模型分析图片

        Args:
            prompt: 文本提示词
            images: 图片路径或 URL 列表，PDF 也会被自动按页转换
            provider: 指定 provider 名（覆盖 default_model）

        Returns:
            模型 API 的原始 JSON 响应
        """
        provider_name = provider or self.default_model
        provider_config = self.config.get(provider_name)

        if not isinstance(provider_config, dict):
            raise ValueError(f"config 中未找到 provider '{provider_name}' 的配置")

        api_key = provider_config.get('api_key')
        model_name = provider_config.get('model')
        base_url = provider_config.get('base_url')

        if not api_key:
            raise ValueError(f"{provider_name} 的 api_key 未配置")
        if not model_name:
            raise ValueError(f"{provider_name} 的 model 未配置")
        if not base_url:
            raise ValueError(f"{provider_name} 的 base_url 未配置")

        content = []
        for url in self._expand_inputs(images or []):
            content.append({"type": "image_url", "image_url": {"url": url}})
        content.append({"type": "text", "text": prompt})

        payload = {
            "model": model_name,
            "messages": [{"role": "user", "content": content}],
        }

        for key in ('temperature', 'max_tokens', 'top_p', 'stream'):
            if key in provider_config:
                payload[key] = provider_config[key]

        extra_body = provider_config.get('extra_body')
        if isinstance(extra_body, dict):
            payload.update(extra_body)

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        timeout = provider_config.get('timeout', 120)
        response = requests.post(
            self._resolve_endpoint(base_url),
            headers=headers,
            json=payload,
            timeout=timeout,
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def extract_text(result: Dict) -> str:
        """从 API 响应中提取文本内容"""
        return result['choices'][0]['message']['content']

    @staticmethod
    def format_result(result: Dict, show_usage: bool = False) -> str:
        """人类可读的输出格式"""
        try:
            content = result['choices'][0]['message']['content']
            output = f"分析结果：\n{content}"
            if show_usage and 'usage' in result:
                u = result['usage']
                output += (
                    f"\n\nToken 使用：输入 {u.get('prompt_tokens', 0)} | "
                    f"输出 {u.get('completion_tokens', 0)} | "
                    f"总计 {u.get('total_tokens', 0)}"
                )
            return output
        except (KeyError, IndexError) as e:
            return f"解析结果失败: {e}\n原始: {json.dumps(result, ensure_ascii=False, indent=2)}"


def load_config(config_path: Optional[Union[str, Path]] = None) -> Dict:
    """加载配置文件。未指定时按顺序查找：
    1. 环境变量 OPEN_VISION_CONFIG
    2. ~/.open_vision/config.json
    3. ./config.json
    """
    if config_path is None:
        config_path = (
            os.environ.get('OPEN_VISION_CONFIG')
            or os.path.expanduser('~/.open_vision/config.json')
        )
        if not os.path.exists(config_path):
            config_path = os.path.join(os.getcwd(), 'config.json')

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)
