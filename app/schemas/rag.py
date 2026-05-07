from pydantic import BaseModel


class RetrievedChunk(BaseModel):
    source: str = ""
    chunk_id: str = ""
    text: str = ""
    score: float = 0.0