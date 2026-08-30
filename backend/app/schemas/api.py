from pydantic import BaseModel, Field


class ReviewRequest(BaseModel):
    decision: str = Field(pattern="^(APPROVE|REJECT|UNRESOLVED|approve|reject|unresolved)$")
    note: str = ""
    reviewer: str = "demo_reviewer"


class ChatMessage(BaseModel):
    role: str
    content: str


class AssistantRequest(BaseModel):
    question: str
    history: list[ChatMessage] | None = None
