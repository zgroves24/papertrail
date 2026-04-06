import xml.etree.ElementTree as ET
from datetime import datetime

import httpx

from .config import settings
from .models import Paper

ATOM_NS = "http://www.w3.org/2005/Atom"
ARXIV_NS = "http://arxiv.org/schemas/atom"


async def fetch_papers(query: str, max_results: int | None = None) -> list[Paper]:
    """Fetch recent papers from ArXiv matching the query."""
    max_results = max_results or settings.max_papers_per_fetch

    async with httpx.AsyncClient() as client:
        response = await client.get(
            settings.arxiv_base_url,
            params={
                "search_query": query,
                "start": 0,
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            },
            timeout=30.0,
        )
        response.raise_for_status()

    return _parse_feed(response.text)


def _parse_feed(xml_text: str) -> list[Paper]:
    root = ET.fromstring(xml_text)
    papers: list[Paper] = []

    for entry in root.findall(f"{{{ATOM_NS}}}entry"):
        arxiv_id = _text(entry, f"{{{ATOM_NS}}}id").split("/abs/")[-1]
        title = _text(entry, f"{{{ATOM_NS}}}title").replace("\n", " ").strip()
        abstract = _text(entry, f"{{{ATOM_NS}}}summary").strip()
        published = datetime.fromisoformat(
            _text(entry, f"{{{ATOM_NS}}}published").replace("Z", "+00:00")
        )

        authors = [
            _text(author, f"{{{ATOM_NS}}}name")
            for author in entry.findall(f"{{{ATOM_NS}}}author")
        ]

        categories = [
            cat.get("term", "")
            for cat in entry.findall(f"{{{ARXIV_NS}}}primary_category")
        ] + [
            cat.get("term", "")
            for cat in entry.findall(f"{{{ATOM_NS}}}category")
        ]
        categories = list(dict.fromkeys(c for c in categories if c))

        link = entry.find(f"{{{ATOM_NS}}}link[@type='text/html']")
        url = link.get("href", "") if link is not None else f"https://arxiv.org/abs/{arxiv_id}"

        papers.append(
            Paper(
                arxiv_id=arxiv_id,
                title=title,
                authors=authors,
                abstract=abstract,
                categories=categories,
                published=published,
                url=url,
            )
        )

    return papers


def _text(element: ET.Element, tag: str) -> str:
    child = element.find(tag)
    return child.text if child is not None and child.text else ""
