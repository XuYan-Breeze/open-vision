"""VisionManager 基础测试"""
import pytest
from open_vision.manager import VisionManager, load_config


def test_missing_default_model():
    """缺少 default_model 应报错"""
    with pytest.raises(ValueError, match="default_model"):
        VisionManager({})


def test_unknown_provider():
    """未配置的 provider 应报错"""
    mgr = VisionManager({"default_model": "xxx"})
    with pytest.raises(ValueError, match="未找到"):
        mgr.analyze(prompt="test", images=["x.png"])


def test_missing_api_key():
    """缺少 api_key 应报错"""
    mgr = VisionManager({
        "default_model": "test",
        "test": {"model": "m", "base_url": "http://x"},
    })
    with pytest.raises(ValueError, match="api_key"):
        mgr.analyze(prompt="test", images=["x.png"])


def test_missing_model():
    """缺少 model 应报错"""
    mgr = VisionManager({
        "default_model": "test",
        "test": {"api_key": "k", "base_url": "http://x"},
    })
    with pytest.raises(ValueError, match="model"):
        mgr.analyze(prompt="test", images=["x.png"])


def test_missing_base_url():
    """缺少 base_url 应报错"""
    mgr = VisionManager({
        "default_model": "test",
        "test": {"api_key": "k", "model": "m"},
    })
    with pytest.raises(ValueError, match="base_url"):
        mgr.analyze(prompt="test", images=["x.png"])


def test_resolve_endpoint():
    """base_url 自动补全 /chat/completions"""
    mgr = VisionManager({"default_model": "x"})
    assert mgr._resolve_endpoint("http://localhost:8000/v1") == "http://localhost:8000/v1/chat/completions"
    assert mgr._resolve_endpoint("http://localhost:8000/v1/chat/completions") == "http://localhost:8000/v1/chat/completions"


def test_extract_text():
    """extract_text 正常提取"""
    result = {"choices": [{"message": {"content": "hello"}}]}
    assert VisionManager.extract_text(result) == "hello"
