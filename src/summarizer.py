from datetime import datetime, timezone

import anthropic

from .config import settings
from .models import Paper


async def summarize_paper(paper: Paper) -> Paper:
    """Generate an AI summary for a paper's abstract."""
    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    prompt = (
        "Summarize this research paper in 2-3 sentences for a technical audience. "
        "Focus on: what problem it solves, the approach, and why it matters. "
        "No preamble, start directly.\n\n"
        f"Title: {paper.title}\n"
        f"Abstract: {paper.abstract}"
    )

    response = await client.messages.create(
        model=settings.summary_model,
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )

    summary = ""
    for block in response.content:
        if block.type == "text":
            summary += block.text

    return paper.model_copy(
        update={"summary": summary, "summarized_at": datetime.now(timezone.utc)}
    )


async def summarize_batch(papers: list[Paper]) -> list[Paper]:
    """Summarize a batch of papers sequentially to respect rate limits."""
    results: list[Paper] = []
    for paper in papers:
        if paper.summary is None:
            results.append(await summarize_paper(paper))
        else:
            results.append(paper)
    return results
