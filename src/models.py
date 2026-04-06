from datetime import datetime
from pydantic import BaseModel


class Paper(BaseModel):
    arxiv_id: str
    title: str
    authors: list[str]
    abstract: str
    categories: list[str]
    published: datetime
    url: str
    summary: str | None = None
    summarized_at: datetime | None = None


class Topic(BaseModel):
    name: str
    query: str  # ArXiv search query
    enabled: bool = True


class DigestEntry(BaseModel):
    paper: Paper
    relevance_note: str
