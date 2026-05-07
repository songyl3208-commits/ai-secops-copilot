from typing import Any, Dict, List
from pydantic import BaseModel, Field


class AgentToolResult(BaseModel):
    tool_name: str = Field(default="", description="工具名称")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="工具调用参数")
    result: Dict[str, Any] = Field(default_factory=dict, description="工具执行结果")


class AgentRunResult(BaseModel):
    query: str = Field(default="", description="用户原始问题")
    route_type: str = Field(default="", description="路由类型：cve / rag / agent")
    tool_results: List[AgentToolResult] = Field(default_factory=list, description="工具调用结果")
    answer: str = Field(default="", description="Agent 最终回答")