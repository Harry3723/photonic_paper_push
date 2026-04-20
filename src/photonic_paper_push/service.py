from __future__ import annotations

from collections import OrderedDict
from datetime import datetime, timedelta
from pathlib import Path

from photonic_paper_push.config import Config
from photonic_paper_push.constants import ALLOWED_SOURCES, SEARCH_TERMS
from photonic_paper_push.email_sender import EmailSender
from photonic_paper_push.history import HistoryStore
from photonic_paper_push.models import JournalMetrics, PaperCandidate, RunResult
from photonic_paper_push.openalex import OpenAlexClient
from photonic_paper_push.pushplus import PushplusSender
from photonic_paper_push.reporting import render_report
from photonic_paper_push.scoring import score_bucket


class PaperPushService:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.client = OpenAlexClient(mailto=config.openalex_mailto)
        self.history = HistoryStore(config.history_path)
        self.pushplus_sender = PushplusSender(
            token=config.pushplus_token,
            topic=config.pushplus_topic,
            api_url=config.pushplus_api_url,
            max_bytes=config.pushplus_max_bytes,
        )
        self.email_sender = EmailSender(
            smtp_host=config.smtp_host,
            smtp_port=config.smtp_port,
            smtp_username=config.smtp_username,
            smtp_password=config.smtp_password,
            smtp_use_starttls=config.smtp_use_starttls,
            smtp_use_ssl=config.smtp_use_ssl,
            email_from=config.email_from,
            email_to=config.email_to,
        )

    def _load_journal_metrics(self) -> dict[str, JournalMetrics]:
        metrics: dict[str, JournalMetrics] = {}
        for item in ALLOWED_SOURCES:
            metrics[item["id"]] = self.client.get_source_metrics(item["id"])
        return metrics

    def _collect_candidates(
        self,
        start_date: datetime,
        end_date: datetime,
        journal_metrics: dict[str, JournalMetrics],
    ) -> list[PaperCandidate]:
        source_ids = [item["id"] for item in ALLOWED_SOURCES]
        unique: OrderedDict[str, PaperCandidate] = OrderedDict()

        for term in SEARCH_TERMS:
            for page in range(1, self.config.max_pages_per_query + 1):
                works = self.client.search_works(
                    search_term=term,
                    start_date=start_date.date(),
                    end_date=end_date.date(),
                    source_ids=source_ids,
                    page=page,
                    per_page=self.config.per_page,
                )
                if not works:
                    break
                for raw in works:
                    source = (raw.get("primary_location") or {}).get("source") or {}
                    source_id = source.get("id")
                    if source_id not in journal_metrics:
                        continue
                    candidate = self.client.to_candidate(raw, journal_metrics[source_id])
                    if not candidate:
                        continue
                    if candidate.unique_id in unique:
                        unique[candidate.unique_id].matched_queries.add(term)
                    else:
                        candidate.matched_queries.add(term)
                        unique[candidate.unique_id] = candidate
        return list(unique.values())

    def _select_top(
        self,
        candidates: list[PaperCandidate],
        start_date: datetime,
        end_date: datetime,
        bucket: str,
        count: int,
        exclude_ids: set[str],
    ) -> list[tuple[PaperCandidate, object]]:
        filtered = [paper for paper in candidates if paper.unique_id not in exclude_ids]
        scored = score_bucket(filtered, start_date.date(), end_date.date(), bucket)
        return scored[:count]

    def _write_report(self, report: str, now: datetime) -> Path:
        self.config.report_dir.mkdir(parents=True, exist_ok=True)
        report_path = self.config.report_dir / f"photonic_paper_report_{now.strftime('%Y%m%d_%H%M%S')}.md"
        report_path.write_text(report, encoding="utf-8")
        latest_path = self.config.report_dir / "latest_report.md"
        latest_path.write_text(report, encoding="utf-8")
        return report_path

    def run(self, force: bool = False, dry_run: bool = False) -> RunResult:
        now = datetime.now(self.config.tzinfo)
        if not force and not self.config.should_run_now(now):
            return RunResult(
                success=True,
                skipped=True,
                message=(
                    f"Current time is outside the configured push window. timezone={self.config.timezone}, "
                    f"local_time={now.strftime('%Y-%m-%d %H:%M')}, "
                    f"schedule=weekday {self.config.push_weekday} "
                    f"{self.config.push_hour:02d}:{self.config.push_minute:02d}, "
                    f"window={self.config.push_window_minutes} minutes."
                ),
                report="",
                report_path="",
            )

        recent_end = now
        recent_start = now - timedelta(days=self.config.recent_days)
        archive_end = recent_start
        archive_start = now - timedelta(days=self.config.archive_lookback_days)

        journal_metrics = self._load_journal_metrics()
        recent_candidates = self._collect_candidates(recent_start, recent_end, journal_metrics)
        archive_candidates = self._collect_candidates(archive_start, archive_end, journal_metrics)

        historical_ids = self.history.sent_ids()
        recent_selected = self._select_top(
            candidates=recent_candidates,
            start_date=recent_start,
            end_date=recent_end,
            bucket="recent",
            count=self.config.recent_paper_count,
            exclude_ids=set(),
        )
        current_ids = {paper.unique_id for paper, _ in recent_selected}
        archive_selected = self._select_top(
            candidates=archive_candidates,
            start_date=archive_start,
            end_date=archive_end,
            bucket="archive",
            count=self.config.archive_paper_count,
            exclude_ids=historical_ids | current_ids,
        )

        report = render_report(now, recent_selected, archive_selected)
        report_path = self._write_report(report, now)

        if dry_run:
            message = (
                f"dry-run completed. recent_bucket_candidates={len(recent_candidates)}, "
                f"archive_bucket_candidates={len(archive_candidates)}, "
                f"selected={len(recent_selected) + len(archive_selected)}."
            )
            return RunResult(
                success=True,
                skipped=False,
                message=message,
                report=report,
                report_path=str(report_path),
            )

        title = f"Photonic Paper Weekly Push - {now.strftime('%Y-%m-%d')}"
        delivered = False
        channel_results: list[str] = []

        if self.pushplus_sender.is_available():
            try:
                self.pushplus_sender.send(report, title)
                delivered = True
                channel_results.append("pushplus:ok")
            except Exception as exc:
                channel_results.append(f"pushplus:error:{exc}")
        else:
            channel_results.append("pushplus:skipped")

        if self.email_sender.is_available():
            try:
                self.email_sender.send(report, title)
                delivered = True
                channel_results.append("email:ok")
            except Exception as exc:
                channel_results.append(f"email:error:{exc}")
        else:
            channel_results.append("email:skipped")

        if delivered:
            self.history.record_run(
                generated_at=now,
                recent_papers=[paper for paper, _ in recent_selected],
                archive_papers=[paper for paper, _ in archive_selected],
                report_path=report_path,
            )

        message = (
            f"Run completed. recent_bucket_candidates={len(recent_candidates)}, "
            f"archive_bucket_candidates={len(archive_candidates)}, "
            f"selected={len(recent_selected) + len(archive_selected)}. "
            f"channels={','.join(channel_results)}."
        )
        if not delivered:
            message += " No delivery channel succeeded."

        return RunResult(
            success=delivered,
            skipped=False,
            message=message,
            report=report,
            report_path=str(report_path),
        )
