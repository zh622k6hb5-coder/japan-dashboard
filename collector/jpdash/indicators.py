"""設定ファイルの指標をすべて取得して data/indicators.json にまとめる。"""

from __future__ import annotations

import datetime as dt
import logging

import yaml

from jpdash import store
from jpdash.models import Series, SourceError
from jpdash.sources import estat, manual, mof_jgb, reinfolib

log = logging.getLogger(__name__)

SOURCE_NAMES = {
    "estat": "e-Stat（政府統計の総合窓口）",
    "mof_jgb": "財務省 国債金利情報",
    "reinfolib": "国土交通省 不動産情報ライブラリ",
    "manual": "手入力（data/manual）",
}


def load_config() -> dict:
    return yaml.safe_load(store.CONFIG_PATH.read_text(encoding="utf-8"))


def fetch_series(ind: dict) -> Series:
    src = ind["source"]
    kind = src["type"]
    if kind == "estat":
        return estat.fetch(src)
    if kind == "mof_jgb":
        return mof_jgb.fetch(src)
    if kind == "reinfolib":
        return reinfolib.fetch(src)
    if kind == "manual":
        return manual.fetch(ind["id"])
    raise SourceError(f"未対応の source.type: {kind}")


def summarize(history: list[dict]) -> dict:
    """最新値・前回比・前年比を計算する。"""
    if not history:
        return {}
    latest = history[-1]
    out = {"latest": latest}
    if len(history) >= 2:
        prev = history[-2]
        out["previous"] = prev
        out["change"] = round(latest["value"] - prev["value"], 4)
    # 前年同期（同じ月、または前年）
    d = latest["date"]
    target = f"{int(d[:4]) - 1}{d[4:]}"
    year_ago = next((p for p in history if p["date"] == target), None)
    if year_ago:
        out["year_ago"] = year_ago
        out["change_yoy"] = round(latest["value"] - year_ago["value"], 4)
    return out


def collect() -> dict:
    config = load_config()
    old = {i["id"]: i for i in (store.read_json("indicators.json", {}) or {}).get("indicators", [])}
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec="seconds")
    results = []
    for ind in config["indicators"]:
        entry = {k: ind[k] for k in ("id", "category", "name", "unit", "description")}
        entry["related"] = ind.get("related", [])
        entry["source"] = SOURCE_NAMES.get(ind["source"]["type"], ind["source"]["type"])
        try:
            history = fetch_series(ind).to_list()
            entry.update(history=history, fetched_at=now, error=None, **summarize(history))
            log.info("OK   %s (%d件)", ind["id"], len(history))
        except Exception as e:  # 1つ失敗しても他は続ける
            prev = old.get(ind["id"], {})
            history = prev.get("history", [])
            entry.update(
                history=history, fetched_at=prev.get("fetched_at"), error=str(e), **summarize(history)
            )
            log.warning("FAIL %s: %s", ind["id"], e)
        results.append(entry)
    data = {"generated_at": now, "sample": False, "categories": config["categories"], "indicators": results}
    store.write_json("indicators.json", data)
    return data
