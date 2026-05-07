import json
from typing import List, Dict, Any
from app.schemas.agent import AgentRunResult, AgentToolResult
from openai import OpenAI
from app.services.router_service import route_query, extract_cve_id
from app.services.agent_tools import tool_nvd_lookup, tool_rag_search
from app.schemas.agent import AgentRunResult, AgentToolResult
from app.core.config import settings
from app.services.agent_tools import TOOL_DEFINITIONS, execute_tool


client = OpenAI(
    api_key=settings.DEEPSEEK_API_KEY,
    base_url=settings.LLM_BASE_URL
)


AGENT_SYSTEM_PROMPT = """
你是一个安全分析 Agent。

你可以根据用户问题选择合适的工具：
1. 如果用户输入明确 CVE 编号，优先调用 nvd_lookup 获取官方漏洞信息。
2. 如果用户询问组件风险点、修复建议、排查方法，优先调用 rag_search 检索本地安全知识库。
3. 如果工具返回的信息不足，请如实说明，不要编造。
4. 最终回答需要用中文，结构清晰，给出结论、依据和建议。
"""


def run_security_agent(query: str) -> AgentRunResult:
    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": AGENT_SYSTEM_PROMPT},
        {"role": "user", "content": query}
    ]

    # 第一次调用：让模型决定是否需要调用工具
    first_response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        tools=TOOL_DEFINITIONS,
        tool_choice="auto",
        temperature=0.2,
        max_tokens=1000
    )

    assistant_message = first_response.choices[0].message
    messages.append(assistant_message.model_dump())

    tool_results = []

    # 如果模型决定调用工具
    if assistant_message.tool_calls:
        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            result = execute_tool(tool_name, arguments)

            tool_results.append({
                "tool_name": tool_name,
                "arguments": json.loads(arguments or "{}"),
                "result": result
            })

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, ensure_ascii=False)
            })

        # 第二次调用：让模型基于工具结果生成最终答案
        final_response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            temperature=0.2,
            max_tokens=1200
        )

        final_answer = final_response.choices[0].message.content

    else:
        final_answer = assistant_message.content

    return AgentRunResult(
    query=query,
    tool_results=[
        AgentToolResult(
            tool_name=item["tool_name"],
            arguments=item["arguments"],
            result=item["result"]
        )
        for item in tool_results
    ],
    answer=final_answer or ""
)

def generate_final_answer_with_context(query: str, context: dict) -> str:
    """
    基于规则工具结果生成最终中文答案。
    """
    messages = [
        {
            "role": "system",
            "content": """
你是一个安全分析专家。
请基于给定工具结果回答用户问题。
要求：
1. 用中文回答
2. 结构清晰
3. 不要编造工具结果中不存在的事实
4. 如果信息不足，请明确说明
"""
        },
        {
            "role": "user",
            "content": f"""
用户问题：
{query}

工具结果：
{context}
"""
        }
    ]

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=1200
    )

    return response.choices[0].message.content or ""


def run_hybrid_security_agent(query: str) -> AgentRunResult:
    route_type = route_query(query)
    tool_results = []

    if route_type == "cve":
        cve_id = extract_cve_id(query)
        nvd_result = tool_nvd_lookup(cve_id)

        tool_results.append(
            AgentToolResult(
                tool_name="nvd_lookup",
                arguments={"cve_id": cve_id},
                result=nvd_result
            )
        )

        # 对 CVE 问题额外尝试 RAG，补充本地修复知识
        rag_result = tool_rag_search(query=query, top_k=3)
        if rag_result.get("found"):
            tool_results.append(
                AgentToolResult(
                    tool_name="rag_search",
                    arguments={"query": query, "top_k": 3},
                    result=rag_result
                )
            )

        answer = generate_final_answer_with_context(
            query=query,
            context={
                "route_type": route_type,
                "tool_results": [item.model_dump() for item in tool_results]
            }
        )

        return AgentRunResult(
            query=query,
            route_type=route_type,
            tool_results=tool_results,
            answer=answer
        )

    if route_type == "rag":
        rag_result = tool_rag_search(query=query, top_k=3)

        tool_results.append(
            AgentToolResult(
                tool_name="rag_search",
                arguments={"query": query, "top_k": 3},
                result=rag_result
            )
        )

        answer = generate_final_answer_with_context(
            query=query,
            context={
                "route_type": route_type,
                "tool_results": [item.model_dump() for item in tool_results]
            }
        )

        return AgentRunResult(
            query=query,
            route_type=route_type,
            tool_results=tool_results,
            answer=answer
        )

    # 规则无法判断时，退回原生 Tool Calling Agent
    result = run_security_agent(query)
    result.route_type = "agent"
    return result