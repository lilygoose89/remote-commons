import type { APIRoute } from "astro";
import { listLibraryIds } from "../lib/db";
import { SITEMAP_PATHS, sitemapXml } from "../lib/sitemap";

export const prerender = false;

export const GET: APIRoute = async ({ locals }) => {
  const paths: string[] = [...SITEMAP_PATHS];
  const db = locals.runtime?.env?.DB;
  if (db) {
    try {
      const ids = await listLibraryIds(db);
      for (const id of ids) paths.push(`/library/${id}`);
    } catch (error) {
      console.error(error);
    }
  }
  return new Response(sitemapXml(paths), {
    headers: { "content-type": "application/xml; charset=utf-8" },
  });
};
