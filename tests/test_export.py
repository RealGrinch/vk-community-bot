"""CSV export helpers. No VK uploads."""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from pathlib import Path

from vk_community_bot.services.export import CSV_COLUMNS, leads_to_csv, write_leads_csv
from vk_community_bot.storage.models import Lead
from vk_community_bot.storage.repositories import LeadRepository


def _lead(**overrides: object) -> Lead:
    payload = {
        "id": 1,
        "vk_id": 555,
        "name": "Анна",
        "phone": "+7 (999) 123-45-67",
        "service": "Сайт",
        "comment": "Нужен лендинг, срочно",
        "created_at": datetime(2026, 12, 30, 9, 15, tzinfo=UTC),
    }
    payload.update(overrides)
    return Lead(**payload)  # type: ignore[arg-type]


def test_leads_to_csv_writes_header_for_empty_list() -> None:
    document = leads_to_csv([])
    rows = list(csv.reader(io.StringIO(document)))
    assert rows == [list(CSV_COLUMNS)]


def test_leads_to_csv_escapes_commas_and_quotes() -> None:
    document = leads_to_csv(
        [
            _lead(comment='Нужен "премиум" пакет, срочно'),
        ]
    )
    rows = list(csv.DictReader(io.StringIO(document)))
    assert len(rows) == 1
    assert rows[0]["name"] == "Анна"
    assert rows[0]["comment"] == 'Нужен "премиум" пакет, срочно'
    assert rows[0]["created_at"] == "2026-12-30T09:15:00+00:00"


def test_write_leads_csv_uses_utf8_bom(tmp_path: Path) -> None:
    path = write_leads_csv(
        [_lead()],
        tmp_path / "exports",
        now=datetime(2026, 12, 30, 10, 0, tzinfo=UTC),
    )
    raw = path.read_bytes()
    assert path.name == "leads-20261230-100000.csv"
    assert raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    assert "Анна" in text
    assert "+7 (999) 123-45-67" in text


async def test_export_roundtrip_from_storage(leads: LeadRepository, tmp_path: Path) -> None:
    await leads.create(
        vk_id=777,
        name="Олег",
        phone="+7 (901) 111-22-33",
        service="Консультация",
        comment="",
        created_at=datetime(2026, 12, 29, 8, 0, tzinfo=UTC),
    )
    stored = await leads.list_all()
    path = write_leads_csv(stored, tmp_path)
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    assert len(rows) == 1
    assert rows[0]["vk_id"] == "777"
    assert rows[0]["service"] == "Консультация"
    assert rows[0]["comment"] == ""
