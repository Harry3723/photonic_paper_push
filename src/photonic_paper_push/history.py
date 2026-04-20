from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from photonic_paper_push.models import PaperCandidate


class HistoryStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def _default(self) -> dict:
        return {"schema_version": 1, "sent_ids": [], "runs": []}

    def load(self) -> dict:
        if not self.path.exists():
            return self._default()
        return json.loads(self.path.read_text(encoding="utf-8"))

    def sent_ids(self) -> set[str]:
        payload = self.load()
        return set(payload.get("sent_ids", []))

    def record_run(
        self,
        generated_at: datetime,
        recent_papers: list[PaperCandidate],
        archive_papers: list[PaperCandidate],
        report_path: Path,
    ) -> None:
        payload = self.load()
        sent_ids = set(payload.get("sent_ids", []))
        current_ids = {paper.unique_id for paper in recent_papers + archive_papers}
        sent_ids.update(current_ids)

        payload["sent_ids"] = sorted(sent_ids)
        payload.setdefault("runs", []).append(
            {
                "generated_at": generated_at.isoformat(),
                "report_path": str(report_path),
                "recent_titles": [paper.title for paper in recent_papers],
                "archive_titles": [paper.title for paper in archive_papers],
                "recent_ids": [paper.unique_id for paper in recent_papers],
                "archive_ids": [paper.unique_id for paper in archive_papers],
            }
        )
        payload["runs"] = payload["runs"][-200:]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

