from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from photonic_paper_push.history import HistoryStore
from photonic_paper_push.models import JournalMetrics, PaperCandidate


def _paper(unique_id: str) -> PaperCandidate:
    return PaperCandidate(
        openalex_id=unique_id,
        unique_id=unique_id,
        doi=None,
        title=f"title-{unique_id}",
        publication_date=date(2025, 1, 1),
        journal_name="Nature Photonics",
        journal_id="S120392215",
        landing_page_url=None,
        cited_by_count=1,
        fwci=1.0,
        citation_percentile=0.5,
        abstract="photonic tensor core",
        keywords=["photonics"],
        primary_topic="Photonic and Optical Devices",
        journal_metrics=JournalMetrics(source_id="S120392215", display_name="Nature Photonics"),
    )


def test_history_store_records_and_recovers_sent_ids(tmp_path: Path) -> None:
    history = HistoryStore(tmp_path / "push_history.json")
    history.record_run(
        generated_at=datetime(2026, 4, 20, 9, 0, 0),
        recent_papers=[_paper("paper-1")],
        archive_papers=[_paper("paper-2")],
        report_path=tmp_path / "report.md",
    )

    sent_ids = history.sent_ids()
    assert sent_ids == {"paper-1", "paper-2"}

