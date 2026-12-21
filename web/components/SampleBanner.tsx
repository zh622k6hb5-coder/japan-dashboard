import { isSample } from "@/lib/data";

export default function SampleBanner() {
  if (!isSample()) return null;
  return (
    <div className="banner" role="note">
      表示中の数値と文章は<strong>画面確認用のサンプル</strong>で、実際の統計ではありません。
      <code>python -m jpdash daily</code> を実行すると実データに置き換わります。
    </div>
  );
}
