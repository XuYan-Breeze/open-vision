"""基础使用示例"""
from open_vision import VisionManager, load_config


def main():
    config = load_config()
    manager = VisionManager(config)

    # 例 1: 单张图片描述
    result = manager.analyze(
        prompt="用一句话描述这张图片",
        images=["./test.png"],
    )
    print("=== 图片描述 ===")
    print(VisionManager.extract_text(result))

    # 例 2: OCR 文字提取
    result = manager.analyze(
        prompt="提取图片中的所有文字，按原始排版输出",
        images=["./screenshot.png"],
    )
    print("\n=== OCR 结果 ===")
    print(VisionManager.extract_text(result))

    # 例 3: 多图对比
    result = manager.analyze(
        prompt="对比这两张图的差异，列出 3 点",
        images=["./before.jpg", "./after.jpg"],
    )
    print("\n=== 对比结果 ===")
    print(VisionManager.extract_text(result))

    # 例 4: 切换 provider
    result = manager.analyze(
        prompt="详细分析这张工程图纸",
        images=["./drawing.png"],
        provider="zhipu",  # 临时使用智谱
    )
    print("\n=== 智谱分析 ===")
    print(VisionManager.extract_text(result))


if __name__ == '__main__':
    main()
