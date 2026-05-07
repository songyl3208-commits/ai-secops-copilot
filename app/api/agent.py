import logging
from typing import Any, Dict
from app.services.agent_service import run_hybrid_security_agent
from app.schemas.agent import AgentRunResult
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.agent_service import run_security_agent


logger = logging.getLogger("ai-secops-copilot")

router = APIRouter(prefix="/agent", tags=["Agent"])


class AgentRunRequest(BaseModel):
    query: str = Field(..., min_length=1, description="用户安全问题")


@router.post("/run", response_model=AgentRunResult)
def agent_run(req: AgentRunRequest) -> AgentRunResult:
    logger.info("收到 Agent 请求 query=%s", req.query)

    try:
        return run_hybrid_security_agent(req.query)
    except Exception:
        logger.exception("Agent 执行失败")
        raise HTTPException(status_code=500, detail="Agent 执行失败")