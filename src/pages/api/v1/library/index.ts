import type { APIRoute } from "astro";
import { libraryJson } from "../../../../lib/respond";
import { withDb } from "../../../../lib/runtime";

export const prerender = false;

export const GET: APIRoute = ({ locals, url }) =>
  withDb(locals, (db) => libraryJson(db, url));
