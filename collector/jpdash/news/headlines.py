"""RSS がないニュースサイトのトップページから、新着記事の見出しとリンクだけを集める。

本文は取得しない。要約はあとで（Claude の予約作業や API で）付ける。
"""

from __future__ import annotations

import datetime as dt
import logging
import re
from html import unescape
from urllib.parse import urljoin

import requests

from jpdash import store
from jpdash.news.collect import load_sources

log = logging.getLogger(__name__)
JST = dt.timezone(dt.timedelta(hours=9))
UA = "Mozilla/5.0 (compatible; japan-dashboard/1.0; personal news digest)"
ANCHOR = re.compile(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', re.S)


def parse_list(html: str, site: dict) -> list[dict]:
    pattern = re.compile(site["link_pattern"])
    found: dict[str, dict] = {}
    for href, inner in ANCHOR.findall(html):
        m = pattern.search(href)
        if not m:
            continue
        title = unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        title = re.sub(r"\d{4}/\d{1,2}/\d{1,2}.*$", "", title).strip()  # 末尾の日付などを除く
        for prefix in site.get("strip_prefixes", []):
            if title.startswith(prefix):
                title = title[len(prefix) :].strip()
        if len(title) < 8:
            continue
        num = m.group(1) if m.groups() else href
        found.setdefault(num, {"num": num, "title": title, "url": urljoin(site["url"], href)})
    items = list(found.values())
    # トップページには古い人気記事も並ぶので、いちばん新しい番号に近いものだけを使う
    nums = [int(i["num"]) for i in items if str(i["num"]).isdigit()]
    if nums and site.get("recent_window"):
        newest = max(nums)
        items = [i for i in items if not str(i["num"]).isdigit() or newest - int(i["num"]) <= site["recent_window"]]
    return items[: int(site.get("max_items", 20))]


def _seen(today: dt.date, days: int = 14) -> set[str]:
    seen = set()
    for n in range(days):
        d = (today - dt.timedelta(days=n)).isoformat()
        for a in store.read_json(f"news/{d}.json", {"articles": []})["articles"]:
            seen.add(a["id"])
            if a.get("url"):
                seen.add(a["url"])
    return seen


def run(today: dt.date | None = None) -> int:
    today = today or dt.datetime.now(JST).date()
    name = f"news/{today.isoformat()}.json"
    day = store.read_json(name, {"date": today.isoformat(), "articles": []})
    seen = _seen(today)
    added = 0
    for site in load_sources().get("html_lists", []) or []:
        try:
            resp = requests.get(site["url"], headers={"User-Agent": UA}, timeout=60)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding if resp.encoding is None else resp.encoding
            items = parse_list(resp.text, site)
        except Exception as e:
            log.warning("FAIL %s: %s", site["name"], e)
            continue
        for it in items:
            aid = f"{site['id_prefix']}{it['num']}"
            if aid in seen or it["url"] in seen:
                continue
            day["articles"].append(
                {
                    "id": aid,
                    "title": it["title"],
                    "url": it["url"],
                    "source": site["name"],
                    "published": today.isoformat(),
                    "origin": "headline",
                    "pending": True,  # 要約がまだ
                    "summary": "",
                    "category": site.get("category", "other"),
                    "importance": 1,
                    "why_it_matters": "",
                    "related_indicators": [],
                    "keywords": [],
                }
            )
            seen.add(aid)
            added += 1
        log.info("%s: 新着 %d 件", site["name"], added)
    if added or store.read_json(name) is not None:
        day["articles"].sort(key=lambda x: -x["importance"])
        store.write_json(name, day)
        files = sorted((store.DATA_DIR / "news").glob("????-??-??.json"), reverse=True)
        store.write_json("news/index.json", {"dates": [f.stem for f in files]})
    return added
