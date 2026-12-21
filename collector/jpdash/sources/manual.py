"""data/manual/<id>.csv（date,value,note）を読む。API がない指標用。"""

from __future__ import annotations

import csv

from jpdash.models import Point, Series, SourceError
from jpdash.store import DATA_DIR


def fetch(indicator_id: str) -> Series:
    path = DATA_DIR / "manual" / f"{indicator_id}.csv"
    if not path.exists():
        raise SourceError(f"{path} がありません（date,value の CSV を作ってください）")
    with path.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("date") and r.get("value")]
    return Series([Point(r["date"].strip(), float(r["value"])) for r in rows]).sorted()
