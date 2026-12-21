"""国土交通省「不動産情報ライブラリ」API（不動産取引価格情報 XIT001）。

APIキー（無料・要申請）を https://www.reinfolib.mlit.go.jp/api/request/ で取得し、
環境変数 REINFOLIB_API_KEY に設定してください。
"""

from __future__ import annotations

import datetime as dt
import os
import statistics

import requests

from jpdash.models import Point, Series, SourceError

URL = "https://www.reinfolib.mlit.go.jp/ex-api/external/XIT001"


def _num(x) -> float | None:
    try:
        return float(str(x).replace(",", ""))
    except (TypeError, ValueError):
        return None  # "2000㎡以上" など


def unit_prices(records: list[dict], property_type: str) -> list[float]:
    """1件ごとの㎡単価（万円/㎡）。"""
    out = []
    for r in records:
        if property_type and r.get("Type") != property_type:
            continue
        price, area = _num(r.get("TradePrice")), _num(r.get("Area"))
        if price and area:
            out.append(price / area / 10_000)
    return out


def fetch(source: dict) -> Series:
    key = os.environ.get("REINFOLIB_API_KEY")
    if not key:
        raise SourceError("REINFOLIB_API_KEY が設定されていません")
    this_year = dt.date.today().year
    points = []
    for year in range(this_year - int(source.get("years_back", 5)), this_year + 1):
        resp = requests.get(
            URL,
            params={"year": year, "area": source["area"]},
            headers={"Ocp-Apim-Subscription-Key": key},
            timeout=120,
        )
        if resp.status_code == 404:
            continue  # その年のデータがまだない
        resp.raise_for_status()
        prices = unit_prices(resp.json().get("data", []), source.get("property_type", ""))
        if prices:
            points.append(Point(str(year), round(statistics.median(prices), 1)))
    if not points:
        raise SourceError("不動産情報ライブラリから値を取得できませんでした")
    return Series(points)
