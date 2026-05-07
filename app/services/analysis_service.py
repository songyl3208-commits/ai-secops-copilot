from app.schemas.rag import RetrievedChunk
from app.schemas.security import AnalysisResult
from app.services.llm_service import call_llm_json
from app.services.nvd_service import is_cve_query, fetch_nvd_cve
from app.services.rag_service import retrieve_relevant_chunks


SYSTEM_PROMPT = """
你是一个漏洞分析专家。
请始终以 json 格式输出，不要输出 markdown，不要输出额外解释文字。

根据用户输入内容，选择以下两种结果类型之一：

1. single_vulnerability
适用于：明确的 CVE 编号、具体漏洞名称
输出格式：
{
  "result_type": "single_vulnerability",
  "cve_id": "",
  "vuln_name": "",
  "vuln_type": "",
  "severity": "",
  "description": "",
  "impact": "",
  "remediation": "",
  "risk_items": []
}

2. risk_summary
适用于：某产品/组件/版本的常见风险点、通用风险分析
输出格式：
{
  "result_type": "risk_summary",
  "cve_id": "",
  "vuln_name": "",
  "vuln_type": "",
  "severity": "",
  "description": "",
  "impact": "",
  "remediation": "",
  "risk_items": [
    {
      "title": "",
      "description": "",
      "remediation": ""
    }
  ]
}
"""


def analyze_security(query: str) -> AnalysisResult:
    official_record = None

    if is_cve_query(query):
        try:
            official_record = fetch_nvd_cve(query.strip().upper())
        except Exception:
            official_record = None

    rag_chunks = retrieve_relevant_chunks(query)

    rag_context = "\n\n".join(
        [
            f"[来源: {item['source']} | score={item['score']:.4f}]\n{item['text']}"
            for item in rag_chunks
        ]
    )

    if official_record:
        user_prompt = f"""
请基于以下官方漏洞信息和检索到的知识片段做分析，并严格按 json 返回。
注意：
1. 不要捏造不存在的漏洞编号或产品信息
2. description 可以参考官方描述
3. remediation 和 impact 可以做合理补充，但必须与官方描述一致
4. 如果检索片段与官方信息冲突，以官方信息为准

官方信息：
- cve_id: {official_record.cve_id}
- description: {official_record.description}
- severity: {official_record.severity}
- base_score: {official_record.base_score}

检索到的相关知识：
{rag_context}
"""
    else:
        user_prompt = f"""
请基于以下检索到的知识片段分析安全问题，并严格按 json 返回。
注意：
1. 优先依据检索片段回答
2. 不要编造检索片段中不存在的具体版本号、CVE 编号或修复命令
3. 如果检索信息不足，可以给出保守建议，但要避免过度肯定

用户问题：
{query}

检索到的相关知识：
{rag_context}
"""

    data = call_llm_json(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    result = AnalysisResult(**data)
    result.official_record = official_record
    result.retrieved_chunks = [RetrievedChunk(**item) for item in rag_chunks]
    return result