from __future__ import annotations

from datetime import datetime
from pathlib import Path

from photonic_paper_push.config import Config


def _config() -> Config:
    return Config(
        project_root=Path("."),
        history_path=Path("data/push_history.json"),
        report_dir=Path("reports"),
        pushplus_token=None,
        pushplus_topic=None,
        pushplus_api_url="https://www.pushplus.plus/send",
        pushplus_max_bytes=20000,
        smtp_host=None,
        smtp_port=587,
        smtp_username=None,
        smtp_password=None,
        smtp_use_starttls=True,
        smtp_use_ssl=False,
        email_from=None,
        email_to=[],
        openalex_mailto=None,
        push_frequency="weekly",
        push_weekday=0,
        timezone="America/Chicago",
        push_hour=10,
        push_minute=0,
        push_window_minutes=30,
        recent_days=30,
        archive_lookback_days=730,
        recent_paper_count=2,
        archive_paper_count=2,
        per_page=25,
        max_pages_per_query=2,
    )


def test_should_run_now_in_austin_window() -> None:
    config = _config()
    now = datetime(2026, 4, 20, 10, 5, tzinfo=config.tzinfo)
    assert config.should_run_now(now) is True


def test_should_not_run_outside_window() -> None:
    config = _config()
    now = datetime(2026, 4, 20, 11, 0, tzinfo=config.tzinfo)
    assert config.should_run_now(now) is False
