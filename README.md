# いまの日本 ― 日本の情勢ダッシュボード

金融・政治・不動産・食品・人口の **公的統計** と **毎日のニュース** を集めて、
AI（Claude）がわかりやすい解説を付けて表示するアプリです。

```
collector/   Python：データ収集・ニュース要約・解説生成
  config/indicators.yaml     表示する指標の定義（ここを編集して指標を増やす）
  config/news_sources.yaml   ニュースの取り込み元
web/         Next.js：画面（静的サイトとして書き出し）
data/        生成されたデータ（JSON）
  manual/    APIがない指標を手で入力する CSV
  inbox/     自分で読んだ記事を置く場所（Git には入らない）
  sample/    画面確認用のサンプル（実データではない）
.github/workflows/daily.yml  毎朝の自動更新
```

## 1. まず画面を見る（サンプルデータ）

```bash
cd web
npm install
npm run dev        # http://localhost:3000
```

## 2. 実データを取る

### 必要なキー（すべて無料）

| 環境変数 | 取得先 | 用途 |
|---|---|---|
| `ESTAT_APP_ID` | e-Stat API の利用登録 https://www.e-stat.go.jp/api/ | 物価・人口など |
| `REINFOLIB_API_KEY` | 不動産情報ライブラリ API の利用申請 https://www.reinfolib.mlit.go.jp/api/request/ | 不動産取引価格 |
| Claude の認証 | 手元では `ant auth login`（または `ANTHROPIC_API_KEY`） | ニュース要約・解説（有料・従量課金） |

### 実行

```bash
cd collector
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python -m jpdash indicators   # 指標を取得 → data/indicators.json
python -m jpdash news         # ニュースを要約 → data/news/<日付>.json
python -m jpdash brief        # 今日の解説 → data/brief.json
python -m jpdash daily        # 上の3つをまとめて実行
```

`data/indicators.json` ができると、画面はサンプルではなく実データを表示します。

### e-Stat の統計表 ID を確かめる

`indicators.yaml` の「要確認」の ID・コードは未検証です。次のコマンドで正しいものを探して書き換えてください。

```bash
python -m jpdash estat-search "消費者物価指数 2020年基準"
python -m jpdash estat-meta 0003427113    # cdTab / cdCat01 などのコード一覧
```

### 手入力の指標

政策金利・内閣支持率・高齢化率は今は API を使っていません。
`data/manual/<指標id>.csv` に `date,value,note` の形で追記してください（例：`2026-12,0.75,12月会合`）。

## 3. ニュース（日経新聞など）の取り込み

日経電子版の記事を **自動で取得（スクレイピング）することは利用規約で禁止されています**。
そのため、次の2つの方法を用意しています。

1. **inbox（おすすめ）**：自分で読んだ記事を `data/inbox/` にテキストで保存しておくと、
   毎日の実行で要約・分類されます。本文は保存せず要約だけを残し、inbox は Git に入りません。
   書式は `data/inbox/README.md` を参照。
2. **RSS**：利用規約で RSS の利用が認められている媒体を `collector/config/news_sources.yaml` に追加します。
   見出しと配信元の要約だけを使います。

日経の記事を正式に自動取得したい場合は、日経の法人向けデータ提供サービスの契約が必要です。
その場合は `collector/jpdash/news/collect.py` に取り込み関数を1つ追加すれば、あとの処理はそのまま使えます。

> サイトを一般公開する場合、記事の要約の掲載にも配慮が必要です。
> 公開する前に、出典の表示方法や掲載範囲を確認してください。

## 4. 毎朝の自動更新（GitHub Actions）

1. このフォルダを GitHub のリポジトリにする
2. Settings → Secrets に `ESTAT_APP_ID`・`REINFOLIB_API_KEY`・`ANTHROPIC_API_KEY` を登録
3. Settings → Pages で「GitHub Actions」を選ぶ

毎朝 7時すぎに、指標の取得 → ニュース要約 → 解説生成 → サイト公開 が自動で行われます。
（inbox の記事は手元にしかないので、日経の記事を使う日は手元で `python -m jpdash news` を実行して
`data/news` をコミットしてください。）

## 指標を増やす

`collector/config/indicators.yaml` に1件追加するだけで、取得・グラフ・AI 解説の対象になります。
新しいデータ源（日本銀行の時系列統計、株価など）は `collector/jpdash/sources/` に `fetch()` を1つ書き、
`indicators.py` の `fetch_series` に登録します。

## テスト

```bash
cd collector && python -m pytest
```
