import { mutation, query, internalMutation } from "./_generated/server";
import { v } from "convex/values";
const GROUPS = ["cost", "internet", "safety", "nature", "visa", "cafe", "tax", "business"];
const ROLES = ["Nomad", "Policymaker", "Business", "Researcher"];
const norm = (s: string) => s.trim().toLowerCase().replace(/\s+/g, " ");
function cleanWeights(w: Record<string, number>) {
  const gw: Record<string, number> = {};
  for (const g of GROUPS) { const x = w[g]; if (typeof x !== "number" || !Number.isFinite(x) || x < 0 || x > 100) throw new Error("Weight 0-100 needed: " + g); gw[g] = Math.round(x); }
  return gw;
}
// Anonymous slider moves: counted in the room aggregate, never listed as people.
export const move = mutation({
  args: { sid: v.string(), groupWeights: v.record(v.string(), v.number()) },
  handler: async (ctx, a) => {
    if (a.sid.length < 8 || a.sid.length > 64) throw new Error("Bad session id");
    const gw = cleanWeights(a.groupWeights);
    const ex = await ctx.db.query("anon").withIndex("by_sid", (q) => q.eq("sid", a.sid)).first();
    if (ex) await ctx.db.patch(ex._id, { groupWeights: gw, updatedAt: Date.now() });
    else await ctx.db.insert("anon", { sid: a.sid, groupWeights: gw, updatedAt: Date.now() });
    return true;
  },
});
// Save: same normalised name + city updates the existing entry and returns the same id.
export const save = mutation({
  args: { sid: v.optional(v.string()), name: v.string(), city: v.string(), role: v.optional(v.string()), linkedin: v.optional(v.string()), missed: v.optional(v.string()), groupWeights: v.record(v.string(), v.number()) },
  handler: async (ctx, a) => {
    const name = a.name.trim(), city = a.city.trim(), linkedin = (a.linkedin ?? "").trim(), missed = (a.missed ?? "").trim();
    if (name.length < 1 || name.length > 60) throw new Error("Name must be 1-60 characters");
    if (city.length < 1 || city.length > 60) throw new Error("City must be 1-60 characters");
    const role = a.role && ROLES.includes(a.role) ? a.role : "Nomad";
    if (missed.length > 200) throw new Error("Missed note must be 200 characters or fewer");
    if (linkedin && (linkedin.length > 200 || !/^https?:\/\/([a-z]+\.)?linkedin\.com\//i.test(linkedin))) throw new Error("LinkedIn must be a linkedin.com URL");
    const gw = cleanWeights(a.groupWeights);
    const key = norm(name) + "|" + norm(city);
    if (a.sid) { const an = await ctx.db.query("anon").withIndex("by_sid", (q) => q.eq("sid", a.sid!)).first(); if (an) await ctx.db.delete(an._id); }
    const ex = await ctx.db.query("room").withIndex("by_key", (q) => q.eq("key", key)).first();
    const doc = { key, name, city, role, linkedin: linkedin || undefined, missed: missed || undefined, groupWeights: gw, updatedAt: Date.now() };
    if (ex) { await ctx.db.patch(ex._id, doc); return ex._id; }
    return await ctx.db.insert("room", { ...doc, createdAt: Date.now() });
  },
});
export const get = query({
  args: { id: v.string() },
  handler: async (ctx, { id }) => {
    const nid = ctx.db.normalizeId("room", id);
    if (!nid) return null;
    const r = await ctx.db.get(nid);
    return r ? { id: r._id, name: r.name, city: r.city, role: r.role, linkedin: r.linkedin ?? null, missed: r.missed ?? null, groupWeights: r.groupWeights } : null;
  },
});
export const state = query({
  args: {},
  handler: async (ctx) => {
    const rows = await ctx.db.query("room").order("desc").take(1000);
    const anon = await ctx.db.query("anon").take(3000);
    return { count: rows.length + anon.length, people: rows.map((r) => ({ id: r._id, name: r.name, city: r.city, role: r.role, linkedin: r.linkedin ?? null, missed: r.missed ?? null, groupWeights: r.groupWeights })), anon: anon.map((x) => ({ groupWeights: x.groupWeights })) };
  },
});
export const clearTests = internalMutation({
  args: { all: v.optional(v.boolean()) },
  handler: async (ctx, { all }) => {
    let n = 0;
    for (const r of await ctx.db.query("room").collect()) if (all || r.name === "Test") { await ctx.db.delete(r._id); n++; }
    if (all) { for (const r of await ctx.db.query("anon").collect()) { await ctx.db.delete(r._id); n++; } for (const r of await ctx.db.query("votes").collect()) { await ctx.db.delete(r._id); n++; } }
    return n;
  },
});
