import NewsItem from "@/components/NewsItem";
import SampleBanner from "@/components/SampleBanner";
import { formatDate, getIndicators, getNews, getNewsDates } from "@/lib/data";

export default function NewsPage() {
  const catName = Object.fromEntries(getIndicators().categories.map((c) => [c.id, c.name]));
  const dates = getNewsDates().slice(0, 14);
  return (
    <>
      <SampleBanner />
      <h1>ニュース</h1>
      <p className="muted">記事は AI が要約・分類したものです。くわしくは元の記事を読んでください。</p>
      {dates.length === 0 && <p>まだニュースがありません。</p>}
      {dates.map((d) => (
        <section key={d}>
          <h2>{formatDate(d)}</h2>
          <div className="card">
            {getNews(d).map((a) => (
              <NewsItem key={a.id} a={a} categoryName={catName[a.category] ?? "その他"} />
            ))}
          </div>
        </section>
      ))}
    </>
  );
}
