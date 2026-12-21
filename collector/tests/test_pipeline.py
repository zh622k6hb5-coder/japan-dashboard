"""Claude 呼び出しを差し替えて、ニュース取り込み〜解説生成の流れを確かめる。"""

import datetime as dt
import json

from jpdash import brief, claude, store
from jpdash.news import analyze


def test_news_and_brief(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DATA_DIR", tmp_path)
    monkeypatch.setattr(store, "SOURCES_PATH", tmp_path / "none.yaml")
    (tmp_path / "inbox").mkdir()
    (tmp_path / "inbox" / "a.txt").write_text("タイトル: 米価が上昇\n出典: 日本経済新聞\n\n本文", encoding="utf-8")
    store.write_json("indicators.json", {"categories": [{"id": "food", "name": "食品"}], "indicators": []})

    calls = []

    def fake(system, user, schema, effort="medium", max_tokens=16000):
        calls.append(schema)
        if "summary" in schema["properties"]:
            return {"summary": "要約", "category": "food", "importance": 4, "why_it_matters": "食費",
                    "related_indicators": ["cpi_food"], "keywords": ["米"]}
        return {"headline": "見出し", "overview": "まとめ", "categories": [], "connections": [], "watch": []}

    monkeypatch.setattr(claude, "ask_json", fake)
    day = dt.date(2026, 12, 21)
    out = analyze.run(day)
    assert out["articles"][0]["title"] == "米価が上昇"
    assert "body" not in out["articles"][0]  # 本文は保存しない
    assert (tmp_path / "inbox" / "processed" / "2026-12-21" / "a.txt").exists()
    assert analyze.run(day)["articles"].__len__() == 1  # 2回目は重複しない
    assert json.loads((tmp_path / "news" / "index.json").read_text())["dates"] == ["2026-12-21"]

    b = brief.run(day)
    assert b["headline"] == "見出し" and b["news_count"] == 1
    # 構造化出力のスキーマは追加プロパティ禁止になっていること
    assert all(s["additionalProperties"] is False for s in calls)
