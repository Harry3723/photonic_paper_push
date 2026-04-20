from __future__ import annotations

from datetime import date
from typing import Any

import requests

from photonic_paper_push.models import JournalMetrics, PaperCandidate


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    if not inverted_index:
        return ""
    max_index = 0
    for positions in inverted_index.values():
        if positions:
            max_index = max(max_index, max(positions))
    words = [""] * (max_index + 1)
    for word, positions in inverted_index.items():
        for position in positions:
            words[position] = word
    return " ".join(part for part in words if part).strip()


class OpenAlexClient:
    def __init__(self, mailto: str | None = None, base_url: str = "https://api.openalex.org") -> None:
        self.base_url = base_url.rstrip("/")
        self.mailto = mailto
        self.session = requests.Session()
        # Keep the header ASCII-safe on Windows. The optional mailto is still
        # sent as a query parameter in _get for OpenAlex polite-pool usage.
        self.session.headers.update({"User-Agent": "photonic-paper-push/1.0"})

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        query = dict(params or {})
        if self.mailto:
            query.setdefault("mailto", self.mailto)
        response = self.session.get(f"{self.base_url}{path}", params=query, timeout=30)
        response.raise_for_status()
        return response.json()

    def get_source_metrics(self, source_id: str) -> JournalMetrics:
        short_id = source_id.rsplit("/", 1)[-1]
        payload = self._get(f"/sources/{short_id}")
        stats = payload.get("summary_stats", {})
        return JournalMetrics(
            source_id=source_id,
            display_name=payload.get("display_name", short_id),
            h_index=float(stats.get("h_index") or 0.0),
            two_year_mean_citedness=float(stats.get("2yr_mean_citedness") or 0.0),
            cited_by_count=float(payload.get("cited_by_count") or 0.0),
        )

    def search_works(
        self,
        search_term: str,
        start_date: date,
        end_date: date,
        source_ids: list[str],
        page: int,
        per_page: int,
    ) -> list[dict[str, Any]]:
        filter_parts = [
            f"primary_location.source.id:{'|'.join(source_ids)}",
            f"from_publication_date:{start_date.isoformat()}",
            f"to_publication_date:{end_date.isoformat()}",
            f"title_and_abstract.search:{search_term}",
            "type:article",
            "is_retracted:false",
            "is_paratext:false",
        ]
        payload = self._get(
            "/works",
            params={
                "filter": ",".join(filter_parts),
                "page": page,
                "per-page": per_page,
            },
        )
        return payload.get("results", [])

    def to_candidate(self, raw: dict[str, Any], journal_metrics: JournalMetrics) -> PaperCandidate | None:
        primary_location = raw.get("primary_location") or {}
        source = primary_location.get("source") or {}
        publication_date = raw.get("publication_date")
        if not publication_date or not source:
            return None
        doi = raw.get("doi")
        landing_page_url = primary_location.get("landing_page_url") or doi
        citation_percentile = 0.0
        percentile_payload = raw.get("citation_normalized_percentile") or {}
        if isinstance(percentile_payload, dict):
            citation_percentile = float(percentile_payload.get("value") or 0.0)
        keywords = [item.get("display_name", "") for item in raw.get("keywords", []) if item.get("display_name")]
        primary_topic = (raw.get("primary_topic") or {}).get("display_name", "")
        abstract = reconstruct_abstract(raw.get("abstract_inverted_index"))
        unique_id = doi or raw.get("id") or raw.get("ids", {}).get("openalex")
        return PaperCandidate(
            openalex_id=raw.get("id", ""),
            unique_id=unique_id,
            doi=doi,
            title=raw.get("display_name") or raw.get("title") or "",
            publication_date=date.fromisoformat(publication_date),
            journal_name=source.get("display_name", journal_metrics.display_name),
            journal_id=source.get("id", journal_metrics.source_id),
            landing_page_url=landing_page_url,
            cited_by_count=float(raw.get("cited_by_count") or 0.0),
            fwci=float(raw.get("fwci") or 0.0),
            citation_percentile=citation_percentile,
            abstract=abstract,
            keywords=keywords,
            primary_topic=primary_topic,
            journal_metrics=journal_metrics,
        )
