import Link from "next/link";
import IndicatorTile from "@/components/IndicatorTile";
import NewsItem from "@/components/NewsItem";
import SampleBanner from "@/components/SampleBanner";
import { formatDate, getBrief, getIndicators, getNews, getNewsDates } from "@/lib/data";

export default function Home() {
  const { categories, indicators, generated_at } = getIndicators();
  const brief = getBrief();
  const catName = Object.fromEntries(categories.map((c) => [c.id, c.name]));
  const latestDate = getNewsDates()[0];
  const topNews = latestDate ? getNews(latestDate).slice(0, 5) : [];

  return (
    <>
      <SampleBanner />
      {brief ? (
        <section className="card">
          <div className="muted">{formatDate(brief.date)}の日本</div>
          <h1>{brief.headline}</h1>
          <p style={{ margin: 0 }}>{brief.overview}</p>
        </section>
      ) : (
        <h1>いまの日本</h1>
      )}

      {categories.map((c) => {
        const inds = indicators.filter((i) => i.category === c.id);
        const b = brief?.categories.find((x) => x.id === c.id);
        return (
          <section key={c.id}>
            <div className="cat-head">
              <h2>{c.name}</h2>
              <Link href={`/category/${c.id}/`}>くわしく見る →</Link>
            </div>
            {b && (
              <>
                <p className="cat-summary">{b.summary}</p>
                {b.points.length > 0 && (
                  <ul className="points">
                    {b.points.map((p, i) => (
                      <li key={i}>{p}</li>
                    ))}
                  </ul>
                )}
              </>
            )}
            <div className="grid">
              {inds.map((i) => (
                <IndicatorTile key={i.id} ind={i} />
              ))}
            </div>
          </section>
        );
      })}

      {brief && brief.connections.length > 0 && (
        <section>
          <h2>分野どうしのつながり</h2>
          <div className="card connections">
            {brief.connections.map((c, i) => (
              <div key={i} className="conn">
                <span className="chip">{c.from}</span>
                <span className="arrow">→</span>
                <span className="chip">{c.to}</span>
                <p style={{ margin: 0 }}>{c.explanation}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {brief && brief.watch.length > 0 && (
        <section>
          <h2>これから注目すること</h2>
          <ul className="points">
            {brief.watch.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </section>
      )}

      {topNews.length > 0 && (
        <section>
          <div className="cat-head">
            <h2>今日の重要ニュース</h2>
            <Link href="/news/">すべて見る →</Link>
          </div>
          <div className="card">
            {topNews.map((a) => (
              <NewsItem key={a.id} a={a} categoryName={catName[a.category]} />
            ))}
          </div>
        </section>
      )}

      <p className="muted" style={{ marginTop: 40 }}>
        データ更新: {generated_at.replace("T", " ").slice(0, 16)}。解説文は AI が指標とニュースから自動で作成しています。
        数値は各指標の出典で確認してください。
      </p>
    </>
  );
}
