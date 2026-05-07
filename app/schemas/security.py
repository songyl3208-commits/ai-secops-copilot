from typing import List, Literal, Optional
from pydantic import BaseModel, Field

from app.schemas.rag import RetrievedChunk


class RiskItem(BaseModel):
    title: str = Field(default="", description="风险点标题")
    description: str = Field(default="", description="风险点描述")
    remediation: str = Field(default="", description="修复建议")


class NvdRecord(BaseModel):
    cve_id: str = ""
    source_identifier: str = ""
    published: str = ""
    last_modified: str = ""
    vuln_status: str = ""
    description: str = ""
    base_score: Optional[float] = None
    severity: str = ""


class AnalysisResult(BaseModel):
    result_type: Literal["single_vulnerability", "risk_summary"] = "single_vulnerability"
    cve_id: str = ""
    vuln_name: str = ""
    vuln_type: str = ""
    severity: str = ""
    description: str = ""
    impact: str = ""
    remediation: str = ""
    risk_items: List[RiskItem] = Field(default_factory=list)
    official_record: Optional[NvdRecord] = None
    retrieved_chunks: List[RetrievedChunk] = Field(default_factory=list)