"""指標と今日のニュースから「今日の日本」の解説を作る（data/brief.json）。"""

from __future__ import annotations

import datetime as dt
import json

from jpdash import claude, store

JST = dt.timezone(dt.timedelta(hours=9))

SYSTEM = """あなたは日本の情勢を、ふだんニュースを読まない人にもわかるように解説する編集者です。
渡される「指標データ」と「今日のニュース」だけを材料に、今日の日本の状況を整理してください。

方針:
- 数字は渡されたデータにあるものだけを使い、時点（何年何月の値か）を添える。推測で数字を作らない。
- データの取得に失敗している指標（error がある）や値がない指標には触れないか、「データ未取得」と書く。
- 専門用語は言い換えるか、かっこで短く説明する。1文は短く。
- 分野どうしのつながり（例: 金利 → 住宅ローン → 不動産価格）を、根拠となるデータやニュースがあるときだけ示す。
- 政治の話題は事実と主な論点だけを書き、特定の政党・政治家への評価はしない。
- watch には、今後の発表予定や注目点など「次に何を見ればよいか」を書く（データやニュースから言えることだけ）。
"""


def _schema(category_ids: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "headline": {"type": "string", "description": "今日の日本をひとことで（30字程度）"},
            "overview": {"type": "string", "description": "全体のまとめ（3〜4文）"},
            "categories": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "enum": category_ids},
                        "summary": {"type": "string"},
                        "points": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["id", "summary", "points"],
                    "additionalProperties": False,
                },
            },
            "connections": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "from": {"type": "string"},
                        "to": {"type": "string"},
                        "explanation": {"type": "string"},
                    },
                    "required": ["from", "to", "explanation"],
                    "additionalProperties": False,
                },
            },
            "watch": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["headline", "overview", "categories", "connections", "watch"],
        "additionalProperties": False,
    }


def _compact_indicators(data: dict) -> list[dict]:
    out = []
    for i in data.get("indicators", []):
        out.append(
            {
                "id": i["id"],
                "category": i["category"],
                "name": i["name"],
                "unit": i["unit"],
                "latest": i.get("latest"),
                "previous": i.get("previous"),
                "year_ago": i.get("year_ago"),
                "recent": i.get("history", [])[-13:],
                "error": i.get("error"),
            }
        )
    return out


def run(today: dt.date | None = None) -> dict:
    today = today or dt.datetime.now(JST).date()
    indicators = store.read_json("indicators.json", {})
    news = store.read_json(f"news/{today.isoformat()}.json", {"articles": []})["articles"]
    news_brief = [
        {k: a[k] for k in ("title", "source", "category", "importance", "summary", "related_indicators")}
        for a in news[:40]
    ]
    user = (
        f"今日の日付: {today.isoformat()}\n\n"
        f"## 指標データ\n{json.dumps(_compact_indicators(indicators), ensure_ascii=False)}\n\n"
        f"## 今日のニュース（重要度順）\n{json.dumps(news_brief, ensure_ascii=False)}"
    )
    category_ids = [c["id"] for c in indicators.get("categories", [])]
    result = claude.ask_json(SYSTEM, user, _schema(category_ids), effort="high")
    brief = {"date": today.isoformat(), "sample": False, "news_count": len(news), **result}
    store.write_json("brief.json", brief)
    return brief
