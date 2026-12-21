import type { Metadata } from "next";
import Link from "next/link";
import { getIndicators } from "@/lib/data";
import "./globals.css";

export const metadata: Metadata = {
  title: "いまの日本がわかるダッシュボード",
  description: "金融・政治・不動産・食品・人口の指標とニュースを、毎日わかりやすくまとめます。",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const { categories } = getIndicators();
  return (
    <html lang="ja">
      <body>
        <header className="site">
          <div className="inner">
            <Link href="/" className="logo">
              いまの日本
            </Link>
            <nav>
              {categories.map((c) => (
                <Link key={c.id} href={`/category/${c.id}/`}>
                  {c.name}
                </Link>
              ))}
              <Link href="/news/">ニュース</Link>
            </nav>
          </div>
        </header>
        <main>{children}</main>
      </body>
    </html>
  );
}
