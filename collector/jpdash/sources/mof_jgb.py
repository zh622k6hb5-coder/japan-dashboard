"""財務省「国債金利情報」CSV（Shift_JIS、日付は和暦）。"""

from __future__ import annotations

import csv
import io
import re

import requests

from jpdash.models import Point, Series, SourceError

URLS = [
    "https://www.mof.go.jp/jgbs/reference/interest_rate/data/jgbcm_all.csv",  # 過去分
    "https://www.mof.go.jp/jgbs/reference/interest_rate/jgbcm.csv",  # 当月分
]

ERA_START = {"S": 1925, "H": 1988, "R": 2018}


def parse_date(s: str) -> str | None:
    """'R6.1.4' / 'H31.4.26' / '2024/1/4' → '2024-01-04'"""
    s = s.strip()
    m = re.fullmatch(r"([SHR])(\d+)\.(\d+)\.(\d+)", s)
    if m:
        year = ERA_START[m.group(1)] + int(m.group(2))
        return f"{year:04d}-{int(m.group(3)):02d}-{int(m.group(4)):02d}"
    m = re.fullmatch(r"(\d{4})[/-](\d+)[/-](\d+)", s)
    if m:
        return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return None


def parse_csv(text: str, maturity: str) -> Series:
    rows = list(csv.reader(io.StringIO(text)))
    header_idx = next((i for i, r in enumerate(rows) if r and maturity in r), None)
    if header_idx is None:
        raise SourceError(f"国債金利CSVに列 {maturity} が見つかりません")
    col = rows[header_idx].index(maturity)
    points = []
    for r in rows[header_idx + 1 :]:
        if len(r) <= col:
            continue
        date = parse_date(r[0])
        try:
            value = float(r[col])
        except ValueError:
            continue
        if date:
            points.append(Point(date, value))
    return Series(points).sorted()


def monthly_last(series: Series) -> Series:
    by_month: dict[str, float] = {}
    for p in series.sorted().points:
        by_month[p.date[:7]] = p.value
    return Series([Point(m, v) for m, v in by_month.items()])


def fetch(source: dict) -> Series:
    maturity = source.get("maturity", "10年")
    merged: dict[str, float] = {}
    for url in URLS:
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        for p in parse_csv(resp.content.decode("cp932", errors="replace"), maturity).points:
            merged[p.date] = p.value
    series = Series([Point(d, v) for d, v in merged.items()]).sorted()
    if source.get("aggregate") == "monthly_last":
        series = monthly_last(series)
    return series
