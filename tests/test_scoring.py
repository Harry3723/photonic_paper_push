from __future__ import annotations

from datetime import date

from photonic_paper_push.models import JournalMetrics, PaperCandidate
from photonic_paper_push.scoring import base_score_paper


def _paper(title: str, abstract: str) -> PaperCandidate:
    return PaperCandidate(
        openalex_id=title,
        unique_id=title,
        doi=None,
        title=title,
        publication_date=date(2025, 4, 1),
        journal_name="Nature Photonics",
        journal_id="S120392215",
        landing_page_url=None,
        cited_by_count=20,
        fwci=2.0,
        citation_percentile=0.8,
        abstract=abstract,
        keywords=["photonics", "neural network"],
        primary_topic="Photonic and Optical Devices",
        journal_metrics=JournalMetrics(
            source_id="S120392215",
            display_name="Nature Photonics",
            h_index=454,
            two_year_mean_citedness=22.0,
            cited_by_count=748782,
        ),
    )


def test_relevant_paper_is_gated_in() -> None:
    paper = _paper(
        "120 GOPS Photonic tensor core in thin-film lithium niobate",
        "An integrated photonic tensor core for inference and training in optical neural networks.",
    )
    score = base_score_paper(paper, date(2025, 3, 20), date(2025, 4, 20), "recent")
    assert score.gated_in is True
    assert score.relevance_raw > 0


def test_off_topic_quantum_paper_is_penalized() -> None:
    paper = _paper(
        "A manufacturable platform for photonic quantum computing",
        "This work focuses on scalable quantum photonic systems rather than AI acceleration.",
    )
    score = base_score_paper(paper, date(2025, 3, 20), date(2025, 4, 20), "recent")
    assert "quantum" in score.negative_hits
    assert score.relevance_raw < 5

