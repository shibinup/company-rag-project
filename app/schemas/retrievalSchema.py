from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class RetrievalRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    chat_history: list[ChatMessage] | None = None
