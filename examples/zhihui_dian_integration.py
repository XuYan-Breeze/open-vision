"""智惠电后端集成示例

展示如何在 FastAPI 后端中复用 open-vision，替代分散的视觉模型调用代码。
对应原项目的 backend/app/agents/llm.py 中处理多模态消息的逻辑。
"""
from typing import List, Optional
from open_vision import VisionManager, load_config


# 单例：进程启动时加载一次配置
_manager: Optional[VisionManager] = None


def get_vision_manager() -> VisionManager:
    """FastAPI 依赖注入：获取 VisionManager 单例"""
    global _manager
    if _manager is None:
        # 复用智惠电项目的 model.json，无需新建配置
        _manager = VisionManager(load_config('/path/to/zhihui-dian/backend/model.json'))
    return _manager


# ──────────────────────────────────────────────────────────────
# 场景 1: 用户上传图片 + 文本问题
# ──────────────────────────────────────────────────────────────
async def handle_image_question(
    user_question: str,
    image_paths: List[str],
    provider: Optional[str] = None,
) -> str:
    """处理用户的"图片+问题"请求"""
    manager = get_vision_manager()
    result = manager.analyze(
        prompt=user_question,
        images=image_paths,
        provider=provider,  # None 时用 default_model
    )
    return VisionManager.extract_text(result)


# ──────────────────────────────────────────────────────────────
# 场景 2: 用户上传 PDF 文档
# ──────────────────────────────────────────────────────────────
async def handle_pdf_upload(
    user_question: str,
    pdf_path: str,
) -> str:
    """处理 PDF 文档上传 —— open-vision 自动按页转图，无需手写 pdf_to_images"""
    manager = get_vision_manager()
    result = manager.analyze(
        prompt=user_question,
        images=[pdf_path],
    )
    return VisionManager.extract_text(result)


# ──────────────────────────────────────────────────────────────
# 场景 3: 配合 LangGraph 的多模态消息
# ──────────────────────────────────────────────────────────────
def build_human_message_content(text: str, images: List[str]) -> list:
    """构造 LangChain HumanMessage 的 content 字段

    open-vision 内部已经把 PDF/本地图片处理成 data URL，
    可以直接拿来给 LangChain 的 ChatOpenAI 用。
    """
    manager = get_vision_manager()
    expanded_urls = manager._expand_inputs(images)

    content = [{"type": "text", "text": text}]
    for url in expanded_urls:
        content.append({
            "type": "image_url",
            "image_url": {"url": url},
        })
    return content


# ──────────────────────────────────────────────────────────────
# 场景 4: FastAPI 路由示例
# ──────────────────────────────────────────────────────────────
"""
from fastapi import FastAPI, UploadFile, File, Depends

app = FastAPI()

@app.post("/api/vision/analyze")
async def analyze_endpoint(
    question: str,
    files: List[UploadFile] = File(...),
    manager: VisionManager = Depends(get_vision_manager),
):
    # 保存上传文件
    paths = []
    for f in files:
        path = f"/tmp/{f.filename}"
        with open(path, "wb") as out:
            out.write(await f.read())
        paths.append(path)

    # 直接调用 —— 图片和 PDF 一视同仁
    result = manager.analyze(prompt=question, images=paths)

    return {
        "answer": VisionManager.extract_text(result),
        "usage": result.get("usage", {}),
    }
"""


if __name__ == '__main__':
    import asyncio

    answer = asyncio.run(handle_image_question(
        user_question="电网拓扑图中有几个变电站？标注它们的位置",
        image_paths=["./grid_topology.png"],
        provider="zhipu",
    ))
    print(answer)
