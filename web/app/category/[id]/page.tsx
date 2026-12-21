import LineChart from "@/components/LineChart";
import NewsItem from "@/components/NewsItem";
import SampleBanner from "@/components/SampleBanner";
import { formatDate, formatDelta, formatValue, getBrief, getIndicators, getRecentNews } from "@/lib/data";

export function generateStaticParams() {
  return getIndicators().categories.map((c) => ({ id: c.id }));
}

export default async function CategoryPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const { categories, indicators } = getIndicators();
  const cat = categories.find((c) => c.id === id)!;
  const byId = Object.fromEntries(indicators.map((i) => [i.id, i]));
  const b = getBrief()?.categories.find((x) => x.id === id);
  const news = getRecentNews(7).filter((a) => a.category === id);

  return (
    <>
      <SampleBanner />
      <h1>{cat.name}</h1>
      {b && (
        <div className="card">
          <p style={{ marginTop: 0 }}>{b.summary}</p>
          <ul className="points">
            {b.points.map((p, i) => (
              <li key={i}>{p}</li>
            ))}
          </ul>
        </div>
      )}

      <h2>指標</h2>
      {indicators
        .filter((i) => i.category === id)
        .map((ind) => (
          <section key={ind.id} id={ind.id} className="card indicator">
            <h3>{ind.name}</h3>
            <p style={{ margin: 0 }}>{ind.description}</p>
            {ind.latest ? (
              <>
                <div className="stats">
                  <div>
                    <span>最新（{formatDate(ind.latest.date)}）</span>
                    <strong>{formatValue(ind.latest.value, ind.unit)}</strong>
                  </div>
                  {ind.change !== undefined && (
                    <div>
                      <span>前回から</span>
                      <strong>{formatDelta(ind.change, ind.unit)}</strong>
                    </div>
                  )}
                  {ind.change_yoy !== undefined && (
                    <div>
                      <span>1年前から</span>
                      <strong>{formatDelta(ind.change_yoy, ind.unit)}</strong>
                    </div>
                  )}
                </div>
                <LineChart data={ind.history} unit={ind.unit} />
                <details>
                  <summary>数値の表を見る</summary>
                  <table>
                    <thead>
                      <tr>
                        <th>時点</th>
                        <th>値</th>
                      </tr>
                    </thead>
                    <tbody>
                      {[...ind.history].reverse().slice(0, 24).map((p) => (
                        <tr key={p.date}>
                          <td>{formatDate(p.date)}</td>
                          <td>{formatValue(p.value, ind.unit)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </details>
              </>
            ) : (
              <p className="warn">データ未取得{ind.error ? `：${ind.error}` : ""}</p>
            )}
            {ind.latest && ind.error && <p className="warn">⚠ 最新の取得に失敗したため、前回の値を表示しています。</p>}
            {ind.related.length > 0 && (
              <p className="muted">
                関係する指標：
                {ind.related
                  .filter((r) => byId[r])
                  .map((r) => byId[r].name)
                  .join("、")}
              </p>
            )}
            <p className="muted" style={{ margin: 0 }}>
              出典：{ind.source}
            </p>
          </section>
        ))}

      {news.length > 0 && (
        <>
          <h2>この1週間のニュース</h2>
          <div className="card">
            {news.map((a) => (
              <NewsItem key={a.id} a={a} />
            ))}
          </div>
        </>
      )}
    </>
  );
}
