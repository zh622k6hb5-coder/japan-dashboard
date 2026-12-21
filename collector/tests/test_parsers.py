from pathlib import Path

from jpdash.indicators import summarize
from jpdash.news.collect import parse_inbox_file
from jpdash.sources import estat, mof_jgb, reinfolib


def test_estat_time_code():
    assert estat.parse_time_code("2024000000") == "2024"
    assert estat.parse_time_code("2024000303") == "2024-03"
    assert estat.parse_time_code("2024001212") == "2024-12"
    assert estat.parse_time_code("bad") is None


def test_estat_parse_skips_missing_values():
    payload = {
        "GET_STATS_DATA": {
            "RESULT": {"STATUS": 0},
            "STATISTICAL_DATA": {
                "DATA_INF": {
                    "VALUE": [
                        {"@time": "2024000202", "$": "2.8"},
                        {"@time": "2024000101", "$": "2.2"},
                        {"@time": "2024000303", "$": "-"},
                    ]
                }
            },
        }
    }
    s = estat.parse_stats_data(payload).to_list()
    assert s == [{"date": "2024-01", "value": 2.2}, {"date": "2024-02", "value": 2.8}]


def test_mof_wareki_and_csv():
    assert mof_jgb.parse_date("R6.1.4") == "2024-01-04"
    assert mof_jgb.parse_date("H31.4.26") == "2019-04-26"
    text = "国債金利情報,,\n基準日,1年,10年\nR6.1.4,0.0,0.6\nR6.1.31,0.0,0.7\nR6.2.1,-,0.71\n"
    s = mof_jgb.parse_csv(text, "10年")
    assert [p.value for p in s.points] == [0.6, 0.7, 0.71]
    assert mof_jgb.monthly_last(s).to_list() == [
        {"date": "2024-01", "value": 0.7},
        {"date": "2024-02", "value": 0.71},
    ]


def test_reinfolib_unit_price():
    recs = [
        {"Type": "中古マンション等", "TradePrice": "50000000", "Area": "50"},
        {"Type": "中古マンション等", "TradePrice": "1", "Area": "2000㎡以上"},
        {"Type": "宅地(土地)", "TradePrice": "10000000", "Area": "100"},
    ]
    assert reinfolib.unit_prices(recs, "中古マンション等") == [100.0]


def test_summarize_yoy():
    hist = [{"date": "2023-05", "value": 1.0}, {"date": "2024-04", "value": 1.5}, {"date": "2024-05", "value": 2.0}]
    s = summarize(hist)
    assert s["change"] == 0.5 and s["change_yoy"] == 1.0


def test_inbox_file(tmp_path: Path):
    f = tmp_path / "a.txt"
    f.write_text("タイトル: 日銀が利上げ\nURL: https://example.com/x\n出典: 日本経済新聞\n\n本文です。\n", encoding="utf-8")
    a = parse_inbox_file(f)
    assert (a.title, a.url, a.source, a.body) == ("日銀が利上げ", "https://example.com/x", "日本経済新聞", "本文です。")
