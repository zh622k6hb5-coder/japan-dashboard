"""ニュースの取り込み（RSS と inbox）。"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import feedparser
import yaml

from jpdash import store


@dataclass
class RawArticle:
    id: str
    title: str
    body: str  # 解析にだけ使い、保存しない
    url: str | None
    source: str
    published: str | None
    origin: str  # "rss" / "inbox"
    path: Path | None = None


def _id(*parts: str) -> str:
    return hashlib.sha1("|".join(p or "" for p in parts).encode()).hexdigest()[:12]


def load_sources() -> dict:
    if not store.SOURCES_PATH.exists():
        return {"rss": [], "inbox": True}
    return yaml.safe_load(store.SOURCES_PATH.read_text(encoding="utf-8")) or {}


def from_rss(feeds: list[dict]) -> list[RawArticle]:
    out = []
    for feed in feeds or []:
        parsed = feedparser.parse(feed["url"])
        for e in parsed.entries[: int(feed.get("max_items", 20))]:
            summary = re.sub(r"<[^>]+>", "", e.get("summary", ""))
            out.append(
                RawArticle(
                    id=_id(e.get("link"), e.get("title")),
                    title=e.get("title", ""),
                    body=summary,
                    url=e.get("link"),
                    source=feed.get("name", parsed.feed.get("title", "RSS")),
                    published=e.get("published"),
                    origin="rss",
                )
            )
    return out


HEADER = re.compile(r"^(タイトル|title|URL|url|出典|source|日付|date)\s*[:：]\s*(.*)$")
ALIASES = {"タイトル": "title", "url": "url", "出典": "source", "日付": "date"}


def parse_inbox_file(path: Path) -> RawArticle:
    """先頭に「タイトル: 」「URL: 」「出典: 」「日付: 」（どれも任意）、そのあとに本文。"""
    lines = path.read_text(encoding="utf-8").splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines) and (m := HEADER.match(lines[i].strip())):
        key = m.group(1).lower()
        meta[ALIASES.get(key, key)] = m.group(2).strip()
        i += 1
    body = "\n".join(lines[i:]).strip()
    title = meta.get("title") or (body.splitlines()[0][:80] if body else path.stem)
    return RawArticle(
        id=_id(meta.get("url", ""), title),
        title=title,
        body=body,
        url=meta.get("url"),
        source=meta.get("source", "自分で保存した記事"),
        published=meta.get("date"),
        origin="inbox",
        path=path,
    )


def from_inbox() -> list[RawArticle]:
    inbox = store.DATA_DIR / "inbox"
    files = sorted(p for p in inbox.glob("*") if p.suffix in (".txt", ".md") and p.name != "README.md")
    return [parse_inbox_file(p) for p in files]


def collect() -> list[RawArticle]:
    cfg = load_sources()
    articles = from_rss(cfg.get("rss", []))
    if cfg.get("inbox", True):
        articles += from_inbox()
    return articles
