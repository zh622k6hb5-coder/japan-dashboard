/** @type {import('next').NextConfig} */
export default {
  output: "export", // 静的サイトとして書き出す（GitHub Pages などに置ける）
  basePath: process.env.BASE_PATH || "",
  trailingSlash: true,
};
