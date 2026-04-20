from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class JournalMetrics:
    source_id: str
    display_name: str
    h_index: float = 0.0
    two_year_mean_citedness: float = 0.0
    cited_by_count: float = 0.0


@dataclass
class PaperCandidate:
    openalex_id: str
    unique_id: str
    doi: str | None
    title: str
    publication_date: date
    journal_name: str
    journal_id: str
    landing_page_url: str | None
    cited_by_count: float
    fwci: float
    citation_percentile: float
    abstract: str
    keywords: list[str]
    primary_topic: str
    matched_queries: set[str] = field(default_factory=set)
    journal_metrics: JournalMetrics | None = None


@dataclass
class PaperScore:
    relevance_raw: float
    impact_raw: float
    recency_raw: float
    final_score: float = 0.0
    positive_hits: list[str] = field(default_factory=list)
    negative_hits: list[str] = field(default_factory=list)
    gated_in: bool = False
    reason: str = ""


@dataclass
class RunResult:
    success: bool
    skipped: bool
    message: str
    report: str
    report_path: str

