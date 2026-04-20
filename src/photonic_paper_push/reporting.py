from __future__ import annotations

from datetime import datetime

from photonic_paper_push.models import PaperCandidate, PaperScore


def _paper_block(index: int, paper: PaperCandidate, score: PaperScore) -> str:
    metrics = paper.journal_metrics
    link = paper.doi or paper.landing_page_url or paper.openalex_id
    summary = paper.abstract.replace("\n", " ").strip()
    if len(summary) > 220:
        summary = f"{summary[:217]}..."
    journal_signal = ""
    if metrics:
        journal_signal = f" | 期刊2年均引 {metrics.two_year_mean_citedness:.1f} | h-index {metrics.h_index:.0f}"
    matched = ", ".join(score.positive_hits[:4]) or ", ".join(sorted(paper.matched_queries)[:3])
    return "\n".join(
        [
            f"### {index}. [{paper.title}]({link})",
            f"- 期刊: {paper.journal_name} | 日期: {paper.publication_date.isoformat()}",
            f"- 指标: 引用 {paper.cited_by_count:.0f} | FWCI {paper.fwci:.2f} | 引用百分位 {paper.citation_percentile:.2f}{journal_signal}",
            f"- 入选原因: {matched}",
            f"- 摘要: {summary or 'OpenAlex 未提供摘要'}",
        ]
    )


def render_report(
    generated_at: datetime,
    recent_pairs: list[tuple[PaperCandidate, PaperScore]],
    archive_pairs: list[tuple[PaperCandidate, PaperScore]],
) -> str:
    header = [
        f"# 光计算论文周报 | {generated_at.strftime('%Y-%m-%d %H:%M')} ({generated_at.tzname()})",
        "",
        "> 主题：光子集成电路用于 AI 加速器 / photonic tensor core / on-chip analog photonic computing",
        "",
        f"> 本期共 {len(recent_pairs) + len(archive_pairs)} 篇：最近 30 天 {len(recent_pairs)} 篇，30 天到 2 年 {len(archive_pairs)} 篇",
    ]

    body: list[str] = []
    body.append("## 最近 30 天")
    if recent_pairs:
        for index, (paper, score) in enumerate(recent_pairs, start=1):
            body.append(_paper_block(index, paper, score))
    else:
        body.append("- 没有筛到满足阈值的论文")

    body.append("## 30 天到 2 年")
    if archive_pairs:
        for index, (paper, score) in enumerate(archive_pairs, start=1):
            body.append(_paper_block(index, paper, score))
    else:
        body.append("- 没有筛到满足阈值的论文")

    return "\n\n".join(header + [""] + body).strip() + "\n"

