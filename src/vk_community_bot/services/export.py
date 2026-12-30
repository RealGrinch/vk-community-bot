"""CSV export helpers. Pure functions plus a filesystem writer."""

from __future__ import annotations

import csv
import io
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from vk_community_bot.storage.models import Lead

CSV_COLUMNS: tuple[str, ...] = (
    "id",
    "created_at",
    "vk_id",
    "name",
    "phone",
    "service",
    "comment",
)


def leads_to_csv(leads: Sequence[Lead]) -> str:
    """Return a UTF-8 CSV document with a header row."""

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for lead in leads:
        writer.writerow(
            {
                "id": lead.id,
                "created_at": lead.created_at.astimezone(UTC).isoformat(),
                "vk_id": lead.vk_id,
                "name": lead.name,
                "phone": lead.phone,
                "service": lead.service,
                "comment": lead.comment,
            }
        )
    return buffer.getvalue()


def write_leads_csv(leads: Sequence[Lead], directory: Path, *, now: datetime | None = None) -> Path:
    """Write an Excel-friendly UTF-8 BOM CSV file and return its path."""

    directory.mkdir(parents=True, exist_ok=True)
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d-%H%M%S")
    path = directory / f"leads-{stamp}.csv"
    path.write_text(leads_to_csv(leads), encoding="utf-8-sig")
    return path
