"""PDF 文档分析示例"""
from open_vision import VisionManager, load_config


def analyze_pdf(pdf_path: str, question: str) -> str:
    """分析 PDF 文档并回答问题

    open-vision 会自动按页转 PNG，每页作为独立图片送入视觉模型。
    页数受 config.json 中 pdf.max_pages 控制（默认 10 页）。
    """
    config = load_config()
    manager = VisionManager(config)

    result = manager.analyze(
        prompt=question,
        images=[pdf_path],  # PDF 路径直接传，无需手动转换
    )
    return VisionManager.extract_text(result)


def main():
    # 例 1: 文档摘要
    summary = analyze_pdf(
        "./report.pdf",
        "总结这份文档的核心内容，列出主要章节和关键结论",
    )
    print("=== 文档摘要 ===")
    print(summary)

    # 例 2: 信息抽取
    info = analyze_pdf(
        "./invoice.pdf",
        "提取发票信息：发票号、开票日期、金额、卖方、买方",
    )
    print("\n=== 发票信息 ===")
    print(info)

    # 例 3: 图表分析
    analysis = analyze_pdf(
        "./financial_report.pdf",
        "分析文档中的图表和数据，识别趋势变化",
    )
    print("\n=== 图表分析 ===")
    print(analysis)


if __name__ == '__main__':
    main()
