"""PDF → PNG 图片转换（内置扩展）"""
import base64
from pathlib import Path
from typing import List


def is_pdf(path: str) -> bool:
    """判断文件是否为 PDF"""
    return Path(path).suffix.lower() == '.pdf'


def pdf_to_data_urls(
    pdf_path: str,
    dpi: int = 150,
    max_pages: int = 10,
) -> List[str]:
    """将 PDF 每页转为 PNG base64 Data URL 列表

    Args:
        pdf_path: PDF 文件路径
        dpi: 渲染分辨率，默认 150
        max_pages: 最大页数，默认 10

    Returns:
        data:image/png;base64,... 格式的 URL 列表
    """
    try:
        import pymupdf
    except ImportError:
        raise ImportError(
            "PDF 支持需要安装 pymupdf：pip install pymupdf"
        )

    doc = pymupdf.open(pdf_path)
    results = []
    for i in range(min(len(doc), max_pages)):
        page = doc[i]
        mat = pymupdf.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat)
        img_bytes = pix.tobytes("png")
        b64 = base64.b64encode(img_bytes).decode("utf-8")
        results.append(f"data:image/png;base64,{b64}")
    doc.close()
    return results
