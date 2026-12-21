"""指標の時系列データの共通形式。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Point:
    date: str  # "YYYY" / "YYYY-MM" / "YYYY-MM-DD"
    value: float


@dataclass
class Series:
    points: list[Point] = field(default_factory=list)

    def sorted(self) -> "Series":
        return Series(sorted(self.points, key=lambda p: p.date))

    def to_list(self) -> list[dict]:
        return [{"date": p.date, "value": p.value} for p in self.sorted().points]


class SourceError(RuntimeError):
    """データ源からの取得に失敗したとき。"""
