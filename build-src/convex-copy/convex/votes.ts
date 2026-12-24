import { mutation, query } from "./_generated/server";
import { v } from "convex/values";
// Known factor keys. Weights are 0-100 (the site sends slider value x 10).
const LEVERS = ["nomad_visa","long_stay","startup_visa","bank_account","business_registration","tax_clarity","nomad_event","community","internet","safety","healthcare","air","english","cost","tourism","startup_eco","lgbtq"];
export const submitVote = mutation({
  args: { weights: v.record(v.string(), v.number()), goal: v.optional(v.string()) },
  handler: async (ctx, { weights, goal }) => {
    const clean: Record<string, number> = {};
    for (const [k, x] of Object.entries(weights)) {
      if (!/^[a-z0-9_]{1,40}$/.test(k)) throw new Error("Bad factor key: " + k);
      if (typeof x !== "number" || !Number.isFinite(x) || x < 0 || x > 100) throw new Error("Weight out of range 0-100: " + k);
      clean[k] = x;
    }
    if (Object.keys(clean).length > 60) throw new Error("Too many factors");
    if (Object.keys(clean).length === 0) throw new Error("No weights");
    return await ctx.db.insert("votes", { weights: clean, goal: (goal ?? "all").slice(0, 40), createdAt: Date.now() });
  },
});
export const aggregate = query({
  args: {},
  handler: async (ctx) => {
    const votes = await ctx.db.query("votes").take(5000);
    const sum: Record<string, number> = {}, n: Record<string, number> = {};
    for (const vote of votes) for (const [k, x] of Object.entries(vote.weights)) { sum[k] = (sum[k] ?? 0) + x; n[k] = (n[k] ?? 0) + 1; }
    const mean: Record<string, number> = {};
    for (const k of Object.keys(sum)) mean[k] = Math.round((sum[k] / n[k]) * 10) / 10;
    return { count: votes.length, mean };
  },
});
