import type { Article } from "@/lib/data";

const STARS = ["", "★", "★★", "★★★", "★★★★", "★★★★★"];

export default function NewsItem({ a, categoryName }: { a: Article; categoryName?: string }) {
  return (
    <article className="news">
      <div className="news-meta">
        {categoryName && <span className="chip">{categoryName}</span>}
        {!a.pending && <span aria-label={`重要度 ${a.importance}`}>重要度 {STARS[a.importance] ?? a.importance}</span>}
        <span>{a.source}</span>
      </div>
      <h3 className="news-title">
        {a.url ? (
          <a href={a.url} target="_blank" rel="noreferrer">
            {a.title}
          </a>
        ) : (
          a.title
        )}
      </h3>
      {a.pending ? (
        <p className="news-why">要約を準備中です。</p>
      ) : (
        <>
          <p>{a.summary}</p>
          <p className="news-why">
            <strong>暮らしへの関係：</strong>
            {a.why_it_matters}
          </p>
        </>
      )}
    </article>
  );
}
