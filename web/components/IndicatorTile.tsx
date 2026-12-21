import Link from "next/link";
import { formatDate, formatDelta, formatValue, type Indicator } from "@/lib/data";
import Sparkline from "./Sparkline";

export default function IndicatorTile({ ind }: { ind: Indicator }) {
  return (
    <Link href={`/category/${ind.category}/#${ind.id}`} className="tile">
      <div className="tile-name">{ind.name}</div>
      {ind.latest ? (
        <>
          <div className="tile-row">
            <span className="tile-value">
              {formatValue(ind.latest.value, "")}
              <small>{ind.unit}</small>
            </span>
            <Sparkline data={ind.history} />
          </div>
          <div className="tile-meta">
            {formatDate(ind.latest.date)}
            {ind.change_yoy !== undefined && <> ・ <span className="nowrap">前年から {formatDelta(ind.change_yoy, ind.unit)}</span></>}
          </div>
        </>
      ) : (
        <div className="tile-meta">データ未取得</div>
      )}
      {ind.error && <div className="tile-warn">⚠ 最新の取得に失敗（前回の値を表示）</div>}
    </Link>
  );
}
