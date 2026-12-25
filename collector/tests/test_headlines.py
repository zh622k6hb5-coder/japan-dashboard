from jpdash.news.headlines import parse_list

SITE = {"url": "https://www.re-port.net/", "link_pattern": r"^/article/news/(\d+)/$", "recent_window": 300}


def test_parse_list_keeps_recent_and_strips_dates():
    html = """
    <a href="/article/news/0000083730/">「大阪梅田」駅周辺の大規模再開発、概要が決定</a>
    <a href="/article/news/0000083730/">「大阪梅田」駅周辺の大規模再開発、概要が決定</a>
    <a href="/article/news/0000083584/">船橋で商業施設を通過し駅につながる大規模マンション2026/12/8</a>
    <a href="/article/news/0000050748/">民間の空き家・空き室を活用。改正法案が閣議決定2017/2/3　10 users</a>
    <a href="/article/topics/0000083628/">記者の目「どこでごはん食べる？」</a>
    """
    items = parse_list(html, SITE)
    assert [i["num"] for i in items] == ["0000083730", "0000083584"]
    assert items[1]["title"] == "船橋で商業施設を通過し駅につながる大規模マンション"
    assert items[0]["url"] == "https://www.re-port.net/article/news/0000083730/"
