import json
import time
from typing import List, Dict

from openai import OpenAI

from app.core.config import settings


if not settings.DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY 未配置")

client = OpenAI(
    api_key=settings.DEEPSEEK_API_KEY,
    base_url=settings.LLM_BASE_URL
)


def call_llm_json(
    messages: List[Dict[str, str]],
    max_tokens: int = 1200,
    temperature: float = 0.2,
    max_retries: int = 3
) -> dict:
    """
    调用大模型，并要求返回 JSON 对象。
    DeepSeek 支持 OpenAI 兼容 Chat Completions 和 JSON Output。 
    """
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=temperature,
                max_tokens=max_tokens
            )

            content = response.choices[0].message.content
            if not content:
                raise ValueError("模型返回为空")

            return json.loads(content)

        except Exception as e:
            last_error = e
            if attempt < max_retries:
                time.sleep(attempt * 2)
            else:
                raise last_error