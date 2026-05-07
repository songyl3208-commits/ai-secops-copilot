import json
from typing import Dict, Any, List

from app.services.nvd_service import fetch_nvd_cve
from app.services.rag_service import retrieve_relevant_chunks


def tool_nvd_lookup(cve_id: str) -> Dict[str, Any]:
    """
    查询 NVD 官方 CVE 信息。
    """
    record = fetch_nvd_cve(cve_id.strip().upper())
    if not record:
        return {
            "found": False,
            "message": f"未查询到 {cve_id} 的 NVD 记录"
        }

    return {
        "found": True,
        "record": record.model_dump()
    }


def tool_rag_search(query: str, top_k: int = 3) -> Dict[str, Any]:
    """
    查询本地安全知识库。
    """
    chunks = retrieve_relevant_chunks(query=query, top_k=top_k)

    return {
        "found": len(chunks) > 0,
        "chunks": chunks
    }


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "nvd_lookup",
            "description": "根据 CVE 编号查询 NVD 官方漏洞信息，适合处理明确的 CVE 查询。",
            "parameters": {
                "type": "object",
                "properties": {
                    "cve_id": {
                        "type": "string",
                        "description": "CVE 编号，例如 CVE-2021-44228"
                    }
                },
                "required": ["cve_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rag_search",
            "description": "检索本地安全知识库，适合处理组件风险、修复建议、通用安全问题。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "用户的安全问题或检索问题"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "返回的知识片段数量，默认 3"
                    }
                },
                "required": ["query"]
            }
        }
    }
]


def execute_tool(tool_name: str, arguments: str) -> Dict[str, Any]:
    """
    根据模型返回的 tool_call 执行本地工具。
    """
    try:
        args = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        return {
            "error": "工具参数不是合法 JSON",
            "raw_arguments": arguments
        }

    if tool_name == "nvd_lookup":
        return tool_nvd_lookup(args.get("cve_id", ""))

    if tool_name == "rag_search":
        return tool_rag_search(
            query=args.get("query", ""),
            top_k=args.get("top_k", 3)
        )

    return {
        "error": f"未知工具: {tool_name}"
    }