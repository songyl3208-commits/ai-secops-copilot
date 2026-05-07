import logging

from fastapi import FastAPI
from app.api.agent import router as agent_router
from app.api.analyze import router as analyze_router
from app.api.rag import router as rag_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

app = FastAPI(
    title="AI-SecOps Copilot",
    description="基于 DeepSeek + NVD + RAG 的 AI 漏洞分析与安全知识检索服务",
    version="0.3.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "ai-secops-copilot"
    }


app.include_router(analyze_router)
app.include_router(rag_router)
app.include_router(agent_router)