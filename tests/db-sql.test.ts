import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  buildLibraryQuery,
  buildVisaQuery,
  CONTRIBUTION_INSERT,
  LIBRARY_BY_ID,
  LIBRARY_IDS,
  LIBRARY_SELECT,
  READ_SQL,
} from "../src/lib/db";

describe("sql", () => {
  it("binds visa filters and does not interpolate them", () => {
    const query = buildVisaQuery({
      country: "XX",
      category: "remote_work",
      status: "active",
    });
    expect(query.sql).toContain("country_iso2 = ?");
    expect(query.sql).not.toContain("XX");
    expect(query.params).toEqual(["XX", "remote_work", "active"]);
  });

  it("never selects contact_email", () => {
    for (const sql of READ_SQL) {
      expect(sql.toLowerCase()).not.toContain("contact_email");
    }
    const returning = CONTRIBUTION_INSERT.split(/returning/i)[1] ?? "";
    expect(returning.toLowerCase()).not.toContain("contact_email");
    expect(CONTRIBUTION_INSERT.toLowerCase()).toContain("contact_email");
    expect(CONTRIBUTION_INSERT).toContain("'pending'");
  });

  it("ships no seed rows in the migration", () => {
    const sql = readFileSync("migrations/0001_init.sql", "utf8");
    expect(sql.toLowerCase()).not.toContain("insert");
    expect(sql).not.toContain("Testland");
    expect(sql.toLowerCase()).not.toContain("easy");
  });

  it("binds library filters and keeps the catalogue columns public", () => {
    const query = buildLibraryQuery({
      topic: "visas",
      year: 2022,
      access: "free",
    });
    expect(query.sql).toContain("json_each(library_items.topics)");
    expect(query.sql).toContain("WHEN 'free' THEN 0");
    expect(query.sql).not.toContain("visas");
    expect(query.params).toEqual(["visas", 2022, "free"]);
    for (const sql of [LIBRARY_SELECT, LIBRARY_BY_ID, LIBRARY_IDS, query.sql]) {
      const lower = sql.toLowerCase();
      expect(lower).not.toContain("summary");
      expect(lower).not.toContain("notes");
      expect(lower).not.toContain("drive_file");
      expect(lower).not.toContain("contact_email");
    }
  });
});
