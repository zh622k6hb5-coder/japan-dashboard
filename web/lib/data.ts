// data/ の JSON をビルド時に読む。実データがなければ data/sample を使う。
import fs from "node:fs";
import path from "node:path";

export type Point = { date: string; value: number };
export type Indicator = {
  id: string;
  category: string;
  name: string;
  unit: string;
  description: string;
  related: string[];
  source: string;
  history: Point[];
  latest?: Point;
  previous?: Point;
  change?: number;
  year_ago?: Point;
  change_yoy?: number;
  fetched_at?: string | null;
  error?: string | null;
};
export type Category = { id: string; name: string };
export type IndicatorsFile = {
  generated_at: string;
  sample: boolean;
  categories: Category[];
  indicators: Indicator[];
};
export type Article = {
  id: string;
  title: string;
  url: string | null;
  source: string;
  published: string | null;
  origin: string;
  summary: string;
  category: string;
  importance: number;
  why_it_matters: string;
  related_indicators: string[];
  keywords: string[];
  pending?: boolean;
};
export type Brief = {
  date: string;
  sample: boolean;
  news_count: number;
  headline: string;
  overview: string;
  categories: { id: string; summary: string; points: string[] }[];
  connections: { from: string; to: string; explanation: string }[];
  watch: string[];
};

const DATA = path.resolve(process.cwd(), "..", "data");

// 実データ（data/indicators.json）があれば data/ だけを使い、サンプルとは混ぜない
const DIR = fs.existsSync(path.join(DATA, "indicators.json")) ? DATA : path.join(DATA, "sample");

function read<T>(name: string): T | null {
  const p = path.join(DIR, name);
  return fs.existsSync(p) ? (JSON.parse(fs.readFileSync(p, "utf-8")) as T) : null;
}

export function getIndicators(): IndicatorsFile {
  const d = read<IndicatorsFile>("indicators.json");
  if (!d) throw new Error("data/indicators.json がありません");
  return d;
}

export function getBrief(): Brief | null {
  return read<Brief>("brief.json");
}

export function getNewsDates(): string[] {
  return read<{ dates: string[] }>("news/index.json")?.dates ?? [];
}

export function getNews(date: string): Article[] {
  return read<{ articles: Article[] }>(`news/${date}.json`)?.articles ?? [];
}

export function getRecentNews(days = 7): (Article & { date: string })[] {
  return getNewsDates()
    .slice(0, days)
    .flatMap((d) => getNews(d).map((a) => ({ ...a, date: d })));
}

export function isSample(): boolean {
  return getIndicators().sample || !!getBrief()?.sample;
}

export function formatDate(d: string): string {
  const [y, m, day] = d.split("-");
  if (day) return `${y}年${Number(m)}月${Number(day.slice(0, 2))}日`;
  if (m) return `${y}年${Number(m)}月`;
  return `${y}年`;
}

export function formatValue(v: number, unit: string): string {
  const digits = Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2;
  return v.toLocaleString("ja-JP", { maximumFractionDigits: digits }) + (unit === "" ? "" : unit === "%" ? "%" : ` ${unit}`);
}

export function formatDelta(v: number, unit: string): string {
  const sign = v > 0 ? "+" : v < 0 ? "−" : "±";
  const u = unit === "%" ? "ポイント" : ` ${unit}`;
  return sign + Math.abs(v).toLocaleString("ja-JP", { maximumFractionDigits: 2 }) + u;
}
