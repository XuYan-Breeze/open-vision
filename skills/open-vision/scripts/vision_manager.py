"""Skill 形态的 manager 模块 —— 薄包装，导出核心包的 VisionManager"""
from open_vision.manager import VisionManager, load_config

__all__ = ["VisionManager", "load_config"]
