import { SITE_ORIGIN } from "./site";

export const SITEMAP_PATHS = [
  "/",
  "/index",
  "/library",
  "/whitepaper",
  "/methodology",
  "/about",
  "/contribute",
  "/llms.txt",
] as const;

export function sitemapXml(paths: readonly string[] = SITEMAP_PATHS): string {
  const urls = paths
    .map((path) => `  <url><loc>${SITE_ORIGIN}${escapeXml(path)}</loc></url>`)
    .join("\n");
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`;
}

function escapeXml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}
