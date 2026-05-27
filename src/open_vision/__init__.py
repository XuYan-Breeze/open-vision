"""open-vision —— 统一 OpenAI 兼容协议的视觉模型 SDK 与 CLI"""

from .manager import VisionManager, load_config

__version__ = "0.1.0"
__all__ = ["VisionManager", "load_config"]
