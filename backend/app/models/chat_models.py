from pydantic import BaseModel, Field


class SourceItem(BaseModel):
    name: str
    url: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    lat: float | None = None
    lon: float | None = None
    licence_type: str | None = None
    date: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    confidence: str
    warnings: list[str]
