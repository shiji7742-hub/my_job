from pydantic import BaseModel


class ChatRequest(BaseModel):
    analysis_id: int
    question: str


class CitationOut(BaseModel):
    source: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    citations: list[CitationOut]
    mode: str
