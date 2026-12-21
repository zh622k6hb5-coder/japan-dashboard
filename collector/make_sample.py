"""画面確認用のサンプルデータ（実データではない）を data/sample に作る。"""

import json
import math
import random
from pathlib import Path

import yaml

random.seed(1)
root = Path(__file__).resolve().parents[1]
config = yaml.safe_load((root / "collector/config/indicators.yaml").read_text(encoding="utf-8"))

# 形だけそれらしい合成データ（値は実際の統計ではありません）
shapes = {
    "jgb10y": ("monthly", 0.2, 0.045, 0.05),
    "policy_rate": ("monthly", 0.0, 0.012, 0.0),
    "cabinet_approval": ("monthly", 45, -0.25, 3.0),
    "land_price_tokyo": ("yearly", 90, 6.0, 2.0),
    "cpi_total": ("monthly", 0.5, 0.06, 0.3),
    "cpi_food": ("monthly", 1.0, 0.09, 0.6),
    "population_total": ("yearly", 12600, -55, 5),
    "aging_rate": ("yearly", 28.0, 0.35, 0.05),
}


def series(kind, start, slope, noise):
    out = []
    if kind == "monthly":
        for n in range(60):
            y, m = 2022 + n // 12, n % 12 + 1
            v = start + slope * n + noise * math.sin(n / 3) + random.uniform(-noise, noise) / 2
            out.append({"date": f"{y}-{m:02d}", "value": round(v, 2)})
    else:
        for n in range(10):
            out.append({"date": str(2017 + n), "value": round(start + slope * n + random.uniform(-noise, noise), 1)})
    return out


inds = []
for i in config["indicators"]:
    hist = series(*shapes[i["id"]])
    latest, prev = hist[-1], hist[-2]
    ago = next((p for p in hist if p["date"] == f"{int(latest['date'][:4]) - 1}{latest['date'][4:]}"), None)
    inds.append({
        **{k: i[k] for k in ("id", "category", "name", "unit", "description")},
        "related": i.get("related", []), "source": "サンプル", "history": hist,
        "latest": latest, "previous": prev, "change": round(latest["value"] - prev["value"], 2),
        **({"year_ago": ago, "change_yoy": round(latest["value"] - ago["value"], 2)} if ago else {}),
        "fetched_at": "2026-12-21T07:00:00+09:00", "error": None,
    })

out = root / "data/sample"
(out / "news").mkdir(parents=True, exist_ok=True)
w = lambda p, d: (out / p).write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
w("indicators.json", {"generated_at": "2026-12-21T07:00:00+09:00", "sample": True,
                      "categories": config["categories"], "indicators": inds})
w("brief.json", {
    "date": "2026-12-21", "sample": True, "news_count": 2,
    "headline": "（サンプル）金利と物価がじわりと上昇",
    "overview": "これは画面の見た目を確認するためのサンプル文です。実際には毎朝、指標データとその日のニュースから自動で作られます。",
    "categories": [
        {"id": c["id"], "summary": f"{c['name']}のまとめがここに入ります（サンプル）。", "points": ["ポイント1（サンプル）", "ポイント2（サンプル）"]}
        for c in config["categories"]
    ],
    "connections": [
        {"from": "金利", "to": "不動産", "explanation": "金利が上がると住宅ローンの返済額が増え、住宅を買う人が減りやすくなる（サンプル）。"},
        {"from": "円安", "to": "食品価格", "explanation": "輸入する小麦や飼料が高くなり、食品の値上げにつながりやすい（サンプル）。"},
    ],
    "watch": ["次回の日銀金融政策決定会合（サンプル）", "来月発表の消費者物価指数（サンプル）"],
})
w("news/2026-12-21.json", {"date": "2026-12-21", "articles": [
    {"id": "s1", "title": "（サンプル）記事タイトル：金利に関するニュース", "url": None, "source": "サンプル",
     "published": "2026-12-21", "origin": "inbox", "summary": "記事の要約がここに入ります。", "category": "finance",
     "importance": 4, "why_it_matters": "住宅ローンを組む人に影響します（サンプル）。",
     "related_indicators": ["policy_rate", "jgb10y"], "keywords": ["金利"]},
    {"id": "s2", "title": "（サンプル）記事タイトル：食品の値上げ", "url": None, "source": "サンプル",
     "published": "2026-12-21", "origin": "rss", "summary": "記事の要約がここに入ります。", "category": "food",
     "importance": 3, "why_it_matters": "毎日の食費に関係します（サンプル）。",
     "related_indicators": ["cpi_food"], "keywords": ["値上げ"]},
]})
w("news/index.json", {"dates": ["2026-12-21"]})
print("data/sample を作成しました")
