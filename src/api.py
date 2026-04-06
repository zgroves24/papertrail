from fastapi import FastAPI, HTTPException, Query

from . import database as db
from .arxiv import fetch_papers
from .models import Paper, Topic
from .summarizer import summarize_batch

app = FastAPI(
    title="papertrail",
    description="ArXiv paper tracker with AI-powered summaries",
    version="0.1.0",
)


@app.on_event("startup")
async def startup() -> None:
    db.init_db()


@app.get("/papers", response_model=list[Paper])
async def list_papers(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Paper]:
    """List tracked papers, newest first."""
    return db.get_papers(limit=limit, offset=offset)


@app.post("/papers/fetch", response_model=list[Paper])
async def fetch_new_papers(query: str, max_results: int = 10) -> list[Paper]:
    """Fetch papers from ArXiv and store them."""
    papers = await fetch_papers(query, max_results)
    for paper in papers:
        db.upsert_paper(paper)
    return papers


@app.post("/papers/summarize", response_model=list[Paper])
async def summarize_unsummarized() -> list[Paper]:
    """Generate AI summaries for all unsummarized papers."""
    papers = db.get_unsummarized_papers()
    if not papers:
        return []

    summarized = await summarize_batch(papers)
    for paper in summarized:
        db.upsert_paper(paper)
    return summarized


@app.get("/topics", response_model=list[Topic])
async def list_topics() -> list[Topic]:
    """List tracked topics."""
    return db.get_topics()


@app.post("/topics", response_model=Topic)
async def create_topic(topic: Topic) -> Topic:
    """Add a new topic to track."""
    db.save_topic(topic)
    return topic


@app.post("/digest", response_model=list[Paper])
async def run_digest() -> list[Paper]:
    """Fetch papers for all topics, summarize, and return."""
    topics = db.get_topics()
    if not topics:
        raise HTTPException(status_code=400, detail="No topics configured")

    all_papers: list[Paper] = []
    for topic in topics:
        papers = await fetch_papers(topic.query, max_results=5)
        for paper in papers:
            db.upsert_paper(paper)
        all_papers.extend(papers)

    summarized = await summarize_batch(all_papers)
    for paper in summarized:
        db.upsert_paper(paper)

    return summarized
