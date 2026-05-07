from typing import List

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.schemas.rag import RetrievedChunk
from app.services.rag_service import retrieve_relevant_chunks, reload_kb_index


router = APIRouter(prefix="/rag", tags=["RAG"])


class RagSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="检索问题")
    top_k: int = Field(default=3, ge=1, le=10, description="返回片段数量")
    min_score: float = Field(default=0.55, ge=0.0, le=1.0, description="最低相似度分数")


@router.post("/search", response_model=List[RetrievedChunk])
def rag_search(req: RagSearchRequest):
    chunks = retrieve_relevant_chunks(
        query=req.query,
        top_k=req.top_k,
        min_score=req.min_score
    )
    return [RetrievedChunk(**item) for item in chunks]


@router.post("/reload")
def rag_reload():
    chunks, _ = reload_kb_index()
    return {
        "status": "ok",
        "chunk_count": len(chunks)
    }