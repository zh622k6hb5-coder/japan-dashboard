"""記事を Claude で要約・分類し、data/news/<日付>.json に保存する。"""

from __future__ import annotations

import datetime as dt
import logging
import shutil

from jpdash import claude, store
from jpdash.indicators import load_config
from jpdash.news.collect import RawArticle, collect

log = logging.getLogger(__name__)

JST = dt.timezone(dt.timedelta(hours=9))
MAX_BODY_CHARS = 20_000

SYSTEM = """あなたは日本の経済・社会ニュースを、専門知識のない人に向けて整理する編集者です。
渡された記事1本について、次の方針で JSON を返してください。

- summary: 記事の要点を、中学生にもわかる言葉で3文以内。専門用語は言い換えるか短く説明する。
- category: 最も近い分野。どれにも当たらなければ other。
- importance: 日本の暮らしや経済への影響の大きさを 1（小）〜5（大）で。
- why_it_matters: 「自分の生活にどう関係するか」を1〜2文で。
- related_indicators: 記事の内容と関係が深い指標の id（下の一覧から。なければ空）。
- keywords: 記事の中心となる語を最大5つ。

守ること:
- 記事に書かれていないことを事実として書かない。数字は記事にあるものだけ使う。
- 政治の話題では特定の政党・政治家を評価する言い方をせず、事実と、賛否それぞれの主な論点だけを書く。
- 記事の文章をそのまま長く引用しない。自分の言葉で要約する。
"""


def _schema(categories: list[str], indicator_ids: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "category": {"type": "string", "enum": categories + ["other"]},
            "importance": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
            "why_it_matters": {"type": "string"},
            "related_indicators": {"type": "array", "items": {"type": "string", "enum": indicator_ids}},
            "keywords": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["summary", "category", "importance", "why_it_matters", "related_indicators", "keywords"],
        "additionalProperties": False,
    }


def _system_with_indicators(config: dict) -> str:
    cats = "\n".join(f"- {c['id']}: {c['name']}" for c in config["categories"])
    inds = "\n".join(f"- {i['id']}: {i['name']}（{i['category']}）" for i in config["indicators"])
    return f"{SYSTEM}\n分野:\n{cats}\n\n指標の一覧:\n{inds}\n"


def analyze_article(a: RawArticle, config: dict) -> dict:
    schema = _schema([c["id"] for c in config["categories"]], [i["id"] for i in config["indicators"]])
    user = f"タイトル: {a.title}\n出典: {a.source}\n日付: {a.published or '不明'}\n\n本文:\n{a.body[:MAX_BODY_CHARS]}"
    result = claude.ask_json(_system_with_indicators(config), user, schema, effort="low")
    return {
        "id": a.id,
        "title": a.title,
        "url": a.url,
        "source": a.source,
        "published": a.published,
        "origin": a.origin,
        **result,
    }


def _seen_ids(today: dt.date, days: int = 7) -> set[str]:
    seen = set()
    for n in range(days):
        d = today - dt.timedelta(days=n)
        for item in store.read_json(f"news/{d.isoformat()}.json", {"articles": []})["articles"]:
            seen.add(item["id"])
    return seen


def run(today: dt.date | None = None) -> dict:
    today = today or dt.datetime.now(JST).date()
    config = load_config()
    name = f"news/{today.isoformat()}.json"
    day = store.read_json(name, {"date": today.isoformat(), "articles": []})
    seen = _seen_ids(today)
    processed_dir = store.DATA_DIR / "inbox" / "processed" / today.isoformat()

    for a in collect():
        if a.id in seen:
            log.info("skip (既読) %s", a.title)
        else:
            try:
                day["articles"].append(analyze_article(a, config))
                seen.add(a.id)
                log.info("OK   %s", a.title)
            except Exception as e:
                log.warning("FAIL %s: %s", a.title, e)
                continue
        if a.path:  # 処理済みの inbox ファイルは手元にだけ残す（git には入れない）
            processed_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(a.path), processed_dir / a.path.name)

    day["articles"].sort(key=lambda x: -x["importance"])
    store.write_json(name, day)
    _update_index()
    return day


def _update_index() -> None:
    files = sorted((store.DATA_DIR / "news").glob("????-??-??.json"), reverse=True)
    store.write_json("news/index.json", {"dates": [f.stem for f in files]})
