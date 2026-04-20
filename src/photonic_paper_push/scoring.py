from __future__ import annotations

import math
from datetime import date

from photonic_paper_push.constants import NEGATIVE_TERMS, POSITIVE_TERMS, RELEVANT_TOPICS
from photonic_paper_push.models import PaperCandidate, PaperScore


def _build_text_blob(paper: PaperCandidate) -> str:
    parts = [
        paper.title,
        paper.abstract,
        paper.primary_topic,
        " ".join(paper.keywords),
        " ".join(sorted(paper.matched_queries)),
    ]
    return " ".join(part for part in parts if part).lower()


def _normalize(values: list[float]) -> list[float]:
    if not values:
        return []
    low = min(values)
    high = max(values)
    if math.isclose(low, high):
        return [1.0 if high > 0 else 0.0 for _ in values]
    return [(value - low) / (high - low) for value in values]


def base_score_paper(paper: PaperCandidate, bucket_start: date, bucket_end: date, bucket: str) -> PaperScore:
    text = _build_text_blob(paper)
    positive_hits: list[str] = []
    negative_hits: list[str] = []
    relevance_raw = 0.0
    hit_groups: dict[str, int] = {}

    for group_name, terms in POSITIVE_TERMS.items():
        for phrase, weight in terms.items():
            if phrase in text:
                relevance_raw += weight
                positive_hits.append(phrase)
                hit_groups[group_name] = hit_groups.get(group_name, 0) + 1

    for phrase, weight in NEGATIVE_TERMS.items():
        if phrase in text:
            relevance_raw -= weight
            negative_hits.append(phrase)

    if paper.primary_topic.lower() in RELEVANT_TOPICS:
        relevance_raw += 1.5

    has_strong = hit_groups.get("strong", 0) > 0
    has_integration = hit_groups.get("integration", 0) > 0
    has_compute = hit_groups.get("compute_ai", 0) > 0
    has_hardware = hit_groups.get("hardware", 0) > 0
    gated_in = has_strong or ((has_integration or has_hardware) and has_compute)

    if has_integration and has_compute:
        relevance_raw += 3.0
    if "photonics" in text:
        relevance_raw += 1.0
    if "ai" in text or "artificial intelligence" in text:
        relevance_raw += 1.0
    if not gated_in:
        relevance_raw -= 8.0

    metrics = paper.journal_metrics
    journal_h = metrics.h_index if metrics else 0.0
    journal_two_year = metrics.two_year_mean_citedness if metrics else 0.0
    journal_component = math.log1p(journal_h) * 1.4 + journal_two_year * 1.6
    article_component = (
        math.log1p(max(paper.cited_by_count, 0.0)) * 2.2
        + math.log1p(max(paper.fwci, 0.0)) * 2.4
        + max(paper.citation_percentile, 0.0) * 3.0
    )
    if bucket == "recent":
        impact_raw = journal_component * 0.7 + article_component * 0.3
    else:
        impact_raw = journal_component * 0.45 + article_component * 0.55

    total_days = max((bucket_end - bucket_start).days, 1)
    age_days = max((bucket_end - paper.publication_date).days, 0)
    recency_raw = max(0.0, 1.0 - (age_days / total_days))

    reason_bits = positive_hits[:4]
    reason = ", ".join(reason_bits)
    return PaperScore(
        relevance_raw=relevance_raw,
        impact_raw=impact_raw,
        recency_raw=recency_raw,
        positive_hits=positive_hits,
        negative_hits=negative_hits,
        gated_in=gated_in,
        reason=reason,
    )


def score_bucket(
    papers: list[PaperCandidate],
    bucket_start: date,
    bucket_end: date,
    bucket: str,
) -> list[tuple[PaperCandidate, PaperScore]]:
    scored_pairs: list[tuple[PaperCandidate, PaperScore]] = []
    for paper in papers:
        score = base_score_paper(paper, bucket_start, bucket_end, bucket)
        if score.gated_in:
            scored_pairs.append((paper, score))

    if not scored_pairs:
        return []

    relevance_values = [score.relevance_raw for _, score in scored_pairs]
    impact_values = [score.impact_raw for _, score in scored_pairs]
    recency_values = [score.recency_raw for _, score in scored_pairs]

    relevance_norm = _normalize(relevance_values)
    impact_norm = _normalize(impact_values)
    recency_norm = _normalize(recency_values)

    for index, (_, score) in enumerate(scored_pairs):
        if bucket == "recent":
            score.final_score = (
                relevance_norm[index] * 0.62
                + impact_norm[index] * 0.23
                + recency_norm[index] * 0.15
            )
        else:
            score.final_score = (
                relevance_norm[index] * 0.58
                + impact_norm[index] * 0.34
                + recency_norm[index] * 0.08
            )

    scored_pairs.sort(key=lambda item: item[1].final_score, reverse=True)
    return scored_pairs

