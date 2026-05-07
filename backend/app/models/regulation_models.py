from pydantic import BaseModel


class RegulationSnippet(BaseModel):
    title: str
    text: str
    source_url: str


class RegulationQueryResponse(BaseModel):
    verified: bool
    snippets: list[RegulationSnippet]
    warnings: list[str]
