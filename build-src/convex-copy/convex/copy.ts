import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

const MAX_PAGE = 300;
const MAX_WRITER = 120;
const MAX_TEXT = 400000;
const MAX_HTML = 700000;

const unit = v.object({
  key: v.string(),
  html: v.string(),
  text: v.string(),
});

function clip(s: string, n: number, label: string) {
  if (s.length > n) throw new Error(label + " is too long to store");
  return s;
}

// Append-only: every save inserts a new row. Older versions are never patched or deleted.
export const save = mutation({
  args: {
    page: v.string(),
    textBefore: v.string(),
    textAfter: v.string(),
    htmlBefore: v.optional(v.string()),
    htmlAfter: v.optional(v.string()),
    unitsAfter: v.optional(v.array(unit)),
    writer: v.string(),
    savedAt: v.string(),
  },
  handler: async (ctx, a) => {
    const page = a.page.trim();
    const writer = a.writer.trim();
    if (!page || page.length > MAX_PAGE) throw new Error("Page path is missing or too long");
    if (!writer) throw new Error("Please add your name.");
    if (writer.length > MAX_WRITER) throw new Error("Name is too long");
    const savedAtMs = Date.now();
    const savedAt = a.savedAt && a.savedAt.length <= 40 ? a.savedAt : new Date(savedAtMs).toISOString();
    const id = await ctx.db.insert("copyVersions", {
      page,
      textBefore: clip(a.textBefore, MAX_TEXT, "Text before"),
      textAfter: clip(a.textAfter, MAX_TEXT, "Text after"),
      htmlBefore: clip(a.htmlBefore ?? "", MAX_HTML, "HTML before"),
      htmlAfter: clip(a.htmlAfter ?? "", MAX_HTML, "HTML after"),
      unitsAfter: a.unitsAfter,
      writer,
      savedAt,
      savedAtMs,
    });
    return { id, page, writer, savedAt, savedAtMs };
  },
});

export const latest = query({
  args: { page: v.string() },
  handler: async (ctx, { page }) => {
    const rows = await ctx.db
      .query("copyVersions")
      .withIndex("by_page_savedAt", (q) => q.eq("page", page))
      .order("desc")
      .take(1);
    return rows[0] ?? null;
  },
});

export const list = query({
  args: { page: v.string() },
  handler: async (ctx, { page }) => {
    return await ctx.db
      .query("copyVersions")
      .withIndex("by_page_savedAt", (q) => q.eq("page", page))
      .order("desc")
      .take(500);
  },
});

export const latestAll = query({
  args: {},
  handler: async (ctx) => {
    const rows = await ctx.db.query("copyVersions").take(5000);
    const best: Record<string, (typeof rows)[number]> = {};
    for (const row of rows) {
      const prev = best[row.page];
      if (
        !prev ||
        row.savedAtMs > prev.savedAtMs ||
        (row.savedAtMs === prev.savedAtMs && row._creationTime > prev._creationTime)
      ) {
        best[row.page] = row;
      }
    }
    return Object.values(best);
  },
});
