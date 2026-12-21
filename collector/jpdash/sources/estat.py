"""e-Stat API（政府統計の総合窓口） v3.0。

アプリケーションID（無料）を https://www.e-stat.go.jp/api/ で取得し、
環境変数 ESTAT_APP_ID に設定してください。
"""

from __future__ import annotations

import os

import requests

from jpdash.models import Point, Series, SourceError

BASE = "https://api.e-stat.go.jp/rest/3.0/app/json"


def _app_id() -> str:
    app_id = os.environ.get("ESTAT_APP_ID")
    if not app_id:
        raise SourceError("ESTAT_APP_ID が設定されていません")
    return app_id


def _get(endpoint: str, params: dict) -> dict:
    resp = requests.get(f"{BASE}/{endpoint}", params={"appId": _app_id(), **params}, timeout=60)
    resp.raise_for_status()
    return resp.json()


def _as_list(x) -> list:
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def parse_time_code(code: str) -> str | None:
    """e-Stat の時間コードを "YYYY" / "YYYY-MM" に変換する。

    例: 2024000000 → 2024（年）、2024000303 → 2024-03（月）、
        2024000103 → 2024-03（1〜3月の期間。終わりの月で表す）
    """
    if len(code) != 10 or not code.isdigit():
        return None
    year, start, end = code[:4], code[6:8], code[8:10]
    if start == "00" and end == "00":
        return year
    if 1 <= int(end) <= 12:
        return f"{year}-{end}"
    return year


def parse_stats_data(payload: dict, scale: float = 1.0) -> Series:
    root = payload.get("GET_STATS_DATA", {})
    result = root.get("RESULT", {})
    if str(result.get("STATUS")) not in ("0", "1"):  # 1 = 該当データなし（警告）
        raise SourceError(f"e-Stat エラー: {result.get('ERROR_MSG')}")
    values = _as_list(root.get("STATISTICAL_DATA", {}).get("DATA_INF", {}).get("VALUE"))
    points: dict[str, float] = {}
    for v in values:
        date = parse_time_code(str(v.get("@time", "")))
        raw = v.get("$")
        try:
            value = float(raw) * scale
        except (TypeError, ValueError):
            continue  # "-" や "…" などの欠測値
        if date:
            points[date] = round(value, 4)
    return Series([Point(d, val) for d, val in points.items()]).sorted()


def fetch(source: dict) -> Series:
    params = {"statsDataId": source["stats_data_id"], **source.get("filters", {})}
    payload = _get("getStatsData", params)
    series = parse_stats_data(payload, scale=float(source.get("scale", 1.0)))
    if not series.points:
        raise SourceError(
            f"e-Stat {source['stats_data_id']}: 値が0件でした。filters のコードを estat-meta で確認してください"
        )
    return series


def search(keyword: str, limit: int = 20) -> list[dict]:
    payload = _get("getStatsList", {"searchWord": keyword, "limit": limit})
    tables = _as_list(payload.get("GET_STATS_LIST", {}).get("DATALIST_INF", {}).get("TABLE_INF"))
    out = []
    for t in tables:
        title = t.get("TITLE")
        out.append(
            {
                "id": t.get("@id"),
                "stat": (t.get("STAT_NAME") or {}).get("$"),
                "title": title.get("$") if isinstance(title, dict) else title,
                "cycle": t.get("CYCLE"),
                "updated": t.get("UPDATED_DATE"),
            }
        )
    return out


def meta(stats_data_id: str) -> dict[str, list[tuple[str, str]]]:
    """絞り込みに使えるコード（cdTab, cdCat01 など）の一覧。"""
    payload = _get("getMetaInfo", {"statsDataId": stats_data_id})
    objs = _as_list(payload.get("GET_META_INFO", {}).get("METADATA_INF", {}).get("CLASS_INF", {}).get("CLASS_OBJ"))
    out = {}
    for obj in objs:
        key = "cd" + obj["@id"][0].upper() + obj["@id"][1:]
        out[f"{key}（{obj.get('@name')}）"] = [(c.get("@code"), c.get("@name")) for c in _as_list(obj.get("CLASS"))]
    return out
