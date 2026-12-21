"use client";
// 1系列の折れ線（ホバーで値を表示）。凡例は不要なのでなし。
import { CartesianGrid, Line, LineChart as RLineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Point = { date: string; value: number };

export default function LineChart({ data, unit, height = 240 }: { data: Point[]; unit: string; height?: number }) {
  const fmt = (v: number) => v.toLocaleString("ja-JP", { maximumFractionDigits: 2 }) + (unit === "%" ? "%" : "");
  return (
    <div className="chart" role="img" aria-label="推移のグラフ">
      <ResponsiveContainer width="100%" height={height}>
        <RLineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid stroke="var(--grid)" vertical={false} />
          <XAxis dataKey="date" tick={{ fill: "var(--text-2)", fontSize: 12 }} stroke="var(--axis)" minTickGap={40} />
          <YAxis
            tick={{ fill: "var(--text-2)", fontSize: 12 }}
            stroke="var(--axis)"
            width={56}
            domain={["auto", "auto"]}
            tickFormatter={fmt}
          />
          <Tooltip
            cursor={{ stroke: "var(--axis)" }}
            contentStyle={{ background: "var(--surface)", border: "1px solid var(--border)", borderRadius: 8, color: "var(--text-1)" }}
            labelStyle={{ color: "var(--text-2)" }}
            formatter={(v) => [fmt(Number(v)) + (unit === "%" ? "" : ` ${unit}`), "値"]}
          />
          <Line type="monotone" dataKey="value" stroke="var(--series-1)" strokeWidth={2} dot={false} activeDot={{ r: 5 }} isAnimationActive={false} />
        </RLineChart>
      </ResponsiveContainer>
    </div>
  );
}
