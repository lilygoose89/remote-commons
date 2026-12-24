import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

// Reconstructs the live Save-your-view API used by saveview.js and myview.js
// (views:save, views:get, views:compare). The original module is not in this
// repository. Compare this file with the Convex dashboard before any deploy
// so a later push does not change the live functions.

const topRow = v.object({ n: v.string(), s: v.number() });

function firstName(name: string) {
  const part = name.trim().split(/\s+/)[0] || "";
  return part.slice(0, 40);
}

function cleanWeights(w: Record<string, number>) {
  const out: Record<string, number> = {};
  for (const [k, x] of Object.entries(w)) {
    if (!/^[A-Za-z0-9_]{1,40}$/.test(k)) throw new Error("Bad weight key");
    if (typeof x !== "number" || !Number.isFinite(x)) throw new Error("Bad weight");
    out[k] = x;
  }
  return out;
}

export const save = mutation({
  args: {
    name: v.string(),
    email: v.string(),
    view: v.string(),
    weights: v.record(v.string(), v.number()),
    defaults: v.record(v.string(), v.number()),
    top: v.array(topRow),
    defaultTop: v.array(topRow),
    hash: v.string(),
    asOf: v.string(),
  },
  handler: async (ctx, a) => {
    const name = a.name.trim();
    const email = a.email.trim();
    if (!name || name.length > 60) throw new Error("Please add your name.");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 120) {
      throw new Error("Please add a valid email.");
    }
    if (!["visit", "stay", "settle"].includes(a.view)) throw new Error("Unknown view");
    return await ctx.db.insert("views", {
      name,
      email,
      first: firstName(name),
      view: a.view,
      weights: cleanWeights(a.weights),
      defaults: cleanWeights(a.defaults),
      top: a.top.slice(0, 10),
      defaultTop: a.defaultTop.slice(0, 10),
      hash: a.hash.slice(0, 800),
      asOf: a.asOf.slice(0, 10),
      createdAt: Date.now(),
    });
  },
});

export const get = query({
  args: { id: v.string() },
  handler: async (ctx, { id }) => {
    const nid = ctx.db.normalizeId("views", id);
    if (!nid) return null;
    const row = await ctx.db.get(nid);
    if (!row) return null;
    return {
      first: row.first || firstName(String(row.name || "")),
      createdAt: row.createdAt,
      view: row.view,
      asOf: row.asOf,
      weights: row.weights,
      defaults: row.defaults,
      top: row.top,
      defaultTop: row.defaultTop,
      hash: row.hash,
    };
  },
});

export const compare = query({
  args: { id: v.string() },
  handler: async (ctx, { id }) => {
    const nid = ctx.db.normalizeId("views", id);
    if (!nid) return null;
    const mine = await ctx.db.get(nid);
    if (!mine) return null;
    const rows = await ctx.db.query("views").take(5000);
    const others = rows.filter((r) => r._id !== mine._id);
    const min = 5;
    if (others.length < min) return { n: others.length, min, avg: null };
    const sum: Record<string, number> = {};
    const count: Record<string, number> = {};
    for (const row of others) {
      const weights = (row.weights || {}) as Record<string, number>;
      for (const [k, x] of Object.entries(weights)) {
        if (typeof x !== "number") continue;
        sum[k] = (sum[k] ?? 0) + x;
        count[k] = (count[k] ?? 0) + 1;
      }
    }
    const avg: Record<string, number> = {};
    for (const k of Object.keys(sum)) avg[k] = Math.round((sum[k] / count[k]) * 10) / 10;
    return { n: others.length, min, avg };
  },
});
