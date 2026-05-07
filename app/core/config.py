import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "deepseek-v4-pro")

    KB_DIR: str = os.getenv("KB_DIR", "app/knowledge_base")
    EMBED_MODEL_NAME: str = os.getenv("EMBED_MODEL_NAME", "BAAI/bge-small-zh-v1.5")

    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "3"))
    RAG_MIN_SCORE: float = float(os.getenv("RAG_MIN_SCORE", "0.55"))
    RAG_SCORE_GAP: float = float(os.getenv("RAG_SCORE_GAP", "0.10"))


settings = Settings()