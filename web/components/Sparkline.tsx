// 小さな推移線（SVG、サーバー側で描画）。
type Point = { date: string; value: number };

export default function Sparkline({ data, width = 120, height = 32 }: { data: Point[]; width?: number; height?: number }) {
  const pts = data.slice(-36);
  if (pts.length < 2) return null;
  const vs = pts.map((p) => p.value);
  const min = Math.min(...vs);
  const max = Math.max(...vs);
  const span = max - min || 1;
  const d = pts
    .map((p, i) => {
      const x = (i / (pts.length - 1)) * (width - 4) + 2;
      const y = height - 2 - ((p.value - min) / span) * (height - 4);
      return `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
  return (
    <svg width={width} height={height} aria-hidden="true" className="spark">
      <path d={d} fill="none" stroke="var(--series-1)" strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />
    </svg>
  );
}
