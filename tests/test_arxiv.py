from src.arxiv import _parse_feed

SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2401.00001v1</id>
    <title>Test Paper: A Novel Approach</title>
    <summary>This paper presents a novel approach to testing XML parsers in Python.</summary>
    <published>2024-01-01T00:00:00Z</published>
    <author><name>Test Author</name></author>
    <arxiv:primary_category term="cs.CL" />
    <category term="cs.CL" />
    <category term="cs.AI" />
    <link type="text/html" href="https://arxiv.org/abs/2401.00001v1" />
  </entry>
</feed>
"""


def test_parse_feed_extracts_paper() -> None:
    papers = _parse_feed(SAMPLE_FEED)
    assert len(papers) == 1

    paper = papers[0]
    assert paper.arxiv_id == "2401.00001v1"
    assert "Novel Approach" in paper.title
    assert paper.authors == ["Test Author"]
    assert "cs.CL" in paper.categories
    assert "cs.AI" in paper.categories


def test_parse_feed_handles_empty() -> None:
    empty = '<feed xmlns="http://www.w3.org/2005/Atom"></feed>'
    papers = _parse_feed(empty)
    assert papers == []
