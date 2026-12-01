import type { APIRoute } from "astro";
import { libraryItemJson } from "../../../../lib/respond";
import { withDb } from "../../../../lib/runtime";

export const prerender = false;

export const GET: APIRoute = ({ locals, params }) =>
  withDb(locals, (db) => libraryItemJson(db, params.id));
