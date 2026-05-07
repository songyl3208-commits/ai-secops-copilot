import re
from typing import Literal

from app.services.rag_service import retrieve_relevant_chunks


RouteType = Literal["cve", "rag", "agent"]

CVE_PATTERN = re.compile(r"CVE-\d{4}-\d{4,}", re.IGNORECASE)

GENERAL_PLAN_KEYWORDS = [
    "思路",
    "方案",
    "规划",
    "怎么设计",
    "如何设计",
    "整体方案",
    "通用",
    "最佳实践",
    "体系",
    "流程",
    "方法论",
]

SECURITY_PRODUCT_KEYWORDS = [
    "Tomcat",
    "Log4j",
    "Log4Shell",
    "RocketMQ",
    "Spring",
    "Nacos",
    "Zookeeper",
    "XXL-JOB",
    "Jenkins",
    "GitLab",
]


def extract_cve_id(query: str) -> str:
    match = CVE_PATTERN.search(query)
    if not match:
        return ""
    return match.group(0).upper()


def has_general_plan_intent(query: str) -> bool:
    return any(keyword.lower() in query.lower() for keyword in GENERAL_PLAN_KEYWORDS)


def has_security_product_keyword(query: str) -> bool:
    return any(keyword.lower() in query.lower() for keyword in SECURITY_PRODUCT_KEYWORDS)


def route_query(query: str) -> RouteType:
    """
    规则路由：
    1. 如果包含 CVE 编号，强制走 cve
    2. 如果是泛化方案/规划类问题，优先交给 Agent
    3. 如果包含明确安全产品/组件关键词，且知识库命中，走 rag
    4. 否则交给 Agent 自主判断
    """
    if extract_cve_id(query):
        return "cve"

    if has_general_plan_intent(query):
        return "agent"

    if has_security_product_keyword(query):
        chunks = retrieve_relevant_chunks(
            query=query,
            top_k=1,
            min_score=0.60,
            score_gap=0.10
        )
        if chunks:
            return "rag"

    return "agent"