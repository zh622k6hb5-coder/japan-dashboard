"""使い方:
  python -m jpdash indicators          指標を取得して data/indicators.json を更新
  python -m jpdash news                ニュースを取り込み・要約して data/news/<日付>.json を更新
  python -m jpdash brief               今日の解説 data/brief.json を作る
  python -m jpdash headlines           RSS のないサイトから新着の見出しを集める
  python -m jpdash daily               見出し・指標・（AIキーがあれば）要約と解説を順に実行
  python -m jpdash estat-search 語句   e-Stat の統計表を探す
  python -m jpdash estat-meta ID       統計表の絞り込みコードを表示
"""

from __future__ import annotations

import argparse
import logging
import os
import sys


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="jpdash", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["indicators", "news", "brief", "daily", "headlines", "estat-search", "estat-meta"])
    p.add_argument("arg", nargs="?")
    a = p.parse_args(argv)

    if a.command in ("indicators", "daily"):
        from jpdash import indicators

        data = indicators.collect()
        failed = [i["id"] for i in data["indicators"] if i["error"]]
        if failed:
            logging.warning("取得できなかった指標: %s（前回の値を残しています）", ", ".join(failed))
    if a.command in ("headlines", "daily"):
        from jpdash.news import headlines

        logging.info("新着見出し: %d件", headlines.run())
    use_ai = a.command in ("news", "brief") or bool(os.environ.get("ANTHROPIC_API_KEY"))
    if a.command == "daily" and not use_ai:
        logging.info("ANTHROPIC_API_KEY がないので、ニュース要約と解説は飛ばします（統計データだけ更新）")
    if a.command == "news" or (a.command == "daily" and use_ai):
        from jpdash.news import analyze

        day = analyze.run()
        logging.info("今日の記事: %d件", len(day["articles"]))
    if a.command == "brief" or (a.command == "daily" and use_ai):
        from jpdash import brief

        logging.info("解説: %s", brief.run()["headline"])
    if a.command == "estat-search":
        from jpdash.sources import estat

        for t in estat.search(a.arg or sys.exit("検索語を指定してください")):
            print(f"{t['id']}  {t['stat']} / {t['title']}（周期:{t['cycle']} 更新:{t['updated']}）")
    if a.command == "estat-meta":
        from jpdash.sources import estat

        for key, codes in estat.meta(a.arg or sys.exit("統計表IDを指定してください")).items():
            print(f"\n{key}")
            for code, name in codes[:50]:
                print(f"  {code}  {name}")
            if len(codes) > 50:
                print(f"  …ほか {len(codes) - 50} 件")
