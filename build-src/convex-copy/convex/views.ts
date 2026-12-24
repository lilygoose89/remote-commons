import { internalMutation, mutation, query } from "./_generated/server";
import { v } from "convex/values";

// Live Save Your View backend. Tables are members and savedViews.
// Existing member rows are not overwritten when the same email saves again.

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
    const emailKey = email.toLowerCase();
    const members = await ctx.db.query("members").collect();
    let memberId = members.find((m) => m.email.trim().toLowerCase() === emailKey)?._id;
    if (!memberId) {
      memberId = await ctx.db.insert("members", {
        name,
        email,
        createdAt: Date.now(),
      });
    }
    return await ctx.db.insert("savedViews", {
      memberId,
      name,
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
    const nid = ctx.db.normalizeId("savedViews", id);
    if (!nid) return null;
    const row = await ctx.db.get(nid);
    if (!row) return null;
    return {
      first: firstName(String(row.name || "")),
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
    const nid = ctx.db.normalizeId("savedViews", id);
    if (!nid) return null;
    const mine = await ctx.db.get(nid);
    if (!mine) return null;
    const rows = await ctx.db.query("savedViews").take(5000);
    const latest = new Map<string, (typeof rows)[number]>();
    for (const row of rows) {
      if (row.memberId === mine.memberId) continue;
      const prev = latest.get(row.memberId);
      if (!prev || row.createdAt > prev.createdAt || (row.createdAt === prev.createdAt && row._creationTime > prev._creationTime)) {
        latest.set(row.memberId, row);
      }
    }
    const others = [...latest.values()];
    const min = 5;
    if (others.length < min) return { n: others.length, min, avg: null };
    const sum: Record<string, number> = {};
    const count: Record<string, number> = {};
    for (const row of others) {
      const weights = (row.weights || {}) as Record<string, number>;
      const total = Object.values(weights).reduce((s, x) => s + (typeof x === "number" ? x : 0), 0);
      for (const [k, x] of Object.entries(weights)) {
        if (typeof x !== "number") continue;
        const scaled = total > 0 ? (x / total) * 100 : x;
        sum[k] = (sum[k] ?? 0) + scaled;
        count[k] = (count[k] ?? 0) + 1;
      }
    }
    const avg: Record<string, number> = {};
    for (const k of Object.keys(sum)) avg[k] = Math.round((sum[k] / count[k]) * 10) / 10;
    return { n: others.length, min, avg };
  },
});

export const removeTestMembers = internalMutation({
  args: { emailSuffix: v.string() },
  handler: async (ctx, { emailSuffix }) => {
    const suffix = emailSuffix.trim().toLowerCase();
    if (!suffix) return { removedMembers: 0, removedViews: 0 };
    const members = await ctx.db.query("members").collect();
    const doomed = members.filter((m) => m.email.trim().toLowerCase().endsWith(suffix));
    const ids = new Set(doomed.map((m) => m._id));
    const views = await ctx.db.query("savedViews").collect();
    let removedViews = 0;
    for (const row of views) {
      if (ids.has(row.memberId)) {
        await ctx.db.delete(row._id);
        removedViews++;
      }
    }
    for (const m of doomed) await ctx.db.delete(m._id);
    return { removedMembers: doomed.length, removedViews };
  },
});
