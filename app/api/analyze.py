import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.schemas.security import AnalysisResult
from app.services.analysis_service import analyze_security


logger = logging.getLogger("ai-secops-copilot")

router = APIRouter(prefix="/analyze", tags=["Analysis"])


class AnalyzeRequest(BaseModel):
    query: str = Field(..., min_length=1, description="待分析的漏洞编号、漏洞名称或风险描述")


@router.post("", response_model=AnalysisResult)
def analyze(req: AnalyzeRequest):
    logger.info("收到分析请求 query=%s", req.query)

    try:
        result = analyze_security(req.query)
        logger.info("分析完成 result_type=%s cve_id=%s", result.result_type, result.cve_id)
        return result
    except ValueError as e:
        logger.warning("请求处理失败: %s", str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("服务内部异常")
        raise HTTPException(status_code=500, detail="内部服务异常，请稍后重试")