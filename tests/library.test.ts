import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  LIBRARY_ROW_COUNT,
  librarySeedSql,
  parseLibraryCsv,
} from "../scripts/library-csv.mjs";
import { trackedFiles } from "../scripts/scan-secrets.mjs";
import { LIBRARY_ORDER } from "../src/lib/db";
import {
  libraryFacets,
  libraryHref,
  primaryReadingUrl,
} from "../src/lib/library";
import { llmsTxt } from "../src/lib/llms";
import {
  libraryItemRecordSchema,
  libraryItemSchema,
  libraryQuerySchema,
} from "../src/lib/schemas";
import { SITEMAP_PATHS, sitemapXml } from "../src/lib/sitemap";

const csv = readFileSync("seeds/library-public-seed.csv", "utf8");
const rows = parseLibraryCsv(csv);

const fixture = {
  id: "xx-library-fixture",
  title: "XX Testland library fixture",
  authors: null,
  organization: null,
  year: 2020,
  pub_date: "2020-01",
  official_url: "https://example.invalid/xx",
  free_url: null,
  access: "free" as const,
  topics: ["policy"],
  last_checked: "2020-01-01",
};

describe("library schema", () => {
  it("accepts a fixture and rejects fields outside the public columns", () => {
    expect(libraryItemSchema.parse(fixture).access).toBe("free");
    expect(
      libraryItemSchema.safeParse({ ...fixture, summary: "no" }).success,
    ).toBe(false);
    expect(
      libraryItemSchema.safeParse({ ...fixture, notes: "no" }).success,
    ).toBe(false);
    expect(
      libraryItemSchema.safeParse({ ...fixture, drive_file_name: "no" })
        .success,
    ).toBe(false);
    expect(Object.keys(libraryItemSchema.shape).sort()).toEqual(
      [
        "access",
        "authors",
        "id",
        "free_url",
        "last_checked",
        "official_url",
        "organization",
        "pub_date",
        "title",
        "topics",
        "year",
      ].sort(),
    );
  });

  it("allows an empty official url only for not_found", () => {
    expect(
      libraryItemRecordSchema.safeParse({
        ...fixture,
        official_url: null,
        access: "free",
      }).success,
    ).toBe(false);
    expect(
      libraryItemRecordSchema.safeParse({
        ...fixture,
        official_url: null,
        access: "not_found",
      }).success,
    ).toBe(true);
    expect(
      libraryItemRecordSchema.safeParse({ ...fixture, access: "open" }).success,
    ).toBe(false);
    expect(
      libraryItemRecordSchema.safeParse({
        ...fixture,
        access: "paid",
        free_url: "https://example.invalid/xx-free",
      }).success,
    ).toBe(false);
  });

  it("reads topic, year, and access filters", () => {
    expect(
      libraryQuerySchema.parse({
        topic: "visas",
        year: "2022",
        access: "free",
      }),
    ).toEqual({ topic: "visas", year: 2022, access: "free" });
    expect(
      libraryQuerySchema.parse({ topic: null, year: "", access: null }),
    ).toEqual({});
    expect(libraryQuerySchema.safeParse({ access: "open" }).success).toBe(
      false,
    );
  });
});

describe("library catalogue", () => {
  it("keeps the attached public seed and the generated sql in step", () => {
    expect(rows).toHaveLength(LIBRARY_ROW_COUNT);
    expect(new Set(rows.map((row) => row.id)).size).toBe(LIBRARY_ROW_COUNT);
    expect(csv.split("\n")[0].replace(/\r$/, "")).toBe(
      "id,title,authors,organization,year,pub_date,official_url,free_url,access,topics,last_checked",
    );
    expect(readFileSync("seeds/library.sql", "utf8")).toBe(librarySeedSql(csv));
    const lower =
      `${csv}\n${readFileSync("seeds/library.sql", "utf8")}\n${readFileSync("migrations/0002_library.sql", "utf8")}\n${readFileSync("migrations/0003_library_free_url.sql", "utf8")}`.toLowerCase();
    expect(lower).not.toContain("summary");
    expect(lower).not.toContain("notes");
    expect(lower).not.toContain("drive_file");
    const migration = readFileSync("migrations/0002_library.sql", "utf8");
    const table = migration.slice(
      migration.indexOf("CREATE TABLE"),
      migration.indexOf("CREATE INDEX"),
    );
    expect(table.toLowerCase()).not.toContain("select");
    expect(table.toLowerCase()).not.toContain("json_each");
  });

  it("preserves the rows the pages have to show", () => {
    const byId = new Map(rows.map((row) => [row.id, row]));
    const cook = byId.get("cook-breaking-the-contract-2022");
    expect(cook?.access).toBe("free");
    expect(cook?.official_url).toBe(
      "https://doi.org/10.1177/0308275X221120172",
    );
    expect(cook?.year).toBe("2022");
    for (const id of [
      "floerke-successful-destinations-madeira-2025",
      "sherstneva-typology-digital-nomad-hubs-southeast-asia-2023",
    ]) {
      expect(byId.get(id)?.access).toBe("not_found");
      expect(byId.get(id)?.official_url).toBe("");
    }
    expect(byId.get("fragomen-digital-nomads-and-hybrid-work")?.year).toBe("");
    const withFreeUrl = rows.filter((row) => row.free_url !== "");
    expect(withFreeUrl.map((row) => row.id).sort()).toEqual([
      "aroles-becoming-mainstream-2020",
      "arslan-from-tourists-to-nomads-2024",
      "bednorz-orel-solvak-digital-nomad-destination-small-states-2026",
      "hermann-paris-digital-nomadism-nexus-2020",
      "orel-divergent-temporalities-belonging-2026",
      "sanchez-vergara-home-office-here-and-now-2023",
    ]);
    expect(withFreeUrl.map((row) => row.free_url).sort()).toEqual(
      [
        "https://d.cobiss.net/repository/si/files/257872131/169468/What-makes-a-digital-nomad-destination-The-case-of-small-sta.pdf",
        "https://hdl.handle.net/20.500.11797/imarina9290331",
        "https://journals.sagepub.com/eprint/7ZKS7X6R5XWT4FGVS25W/full",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC7561234/",
        "https://research.birmingham.ac.uk/en/publications/becoming-mainstream-the-professionalisation-and-corporatisation-o/",
        "https://www.emerald.com/whatt/article-pdf/16/3/269/9573390/whatt-03-2024-0046.pdf",
      ].sort(),
    );
    expect(withFreeUrl.some((row) => row.free_url.includes("?ft="))).toBe(
      false,
    );
    for (const row of withFreeUrl) {
      expect(row.access).toBe("free");
      expect(row.official_url.startsWith("https://doi.org/")).toBe(true);
    }
    const counts = Object.fromEntries(
      ["free", "paid", "registration", "not_found"].map((access) => [
        access,
        rows.filter((row) => row.access === access).length,
      ]),
    );
    expect(counts).toEqual({
      free: 58,
      paid: 8,
      registration: 3,
      not_found: 2,
    });
    const remote = byId.get("remote-best-destinations-for-remote-work-2024");
    expect(remote?.access).toBe("free");
    expect(remote?.free_url).toBe("");
    expect(remote?.official_url).toBe(
      "https://go.remote.com/hubfs/email%20marketing/Gated%20Content/Best%20Destinations%202024/Best_Destinations_for_Remote_Work_2024.pdf",
    );
    expect(
      primaryReadingUrl({
        access: "free",
        free_url: null,
        official_url: remote?.official_url ?? null,
      }),
    ).toBe(remote?.official_url);
    expect(byId.get("statista-digital-nomads-dossier")?.year).toBe("");
    expect(byId.get("zhou-attracting-digital-nomads-2024")?.title).toBe(
      "Attracting digital nomads: Smart destination strategies, innovation and competitiveness",
    );
  });

  it("does not ship a pdf", () => {
    expect(
      trackedFiles().filter((file) => file.toLowerCase().endsWith(".pdf")),
    ).toEqual([]);
  });
});

describe("library pages", () => {
  it("builds filter links without dropping the other filters", () => {
    expect(libraryHref({}, {})).toBe("/library");
    expect(
      libraryHref({ access: "free", year: 2022 }, { topic: "visas" }),
    ).toBe("/library?topic=visas&year=2022&access=free");
    expect(
      libraryHref(
        { topic: "visas", year: 2022, access: "paid" },
        { topic: null },
      ),
    ).toBe("/library?year=2022&access=paid");
  });

  it("lists every topic and year that appears", () => {
    const facets = libraryFacets([
      { topics: ["visas", "tax"], year: 2022 },
      { topics: ["tax"], year: null },
      { topics: ["policy"], year: 2024 },
    ]);
    expect(facets.topics).toEqual(["policy", "tax", "visas"]);
    expect(facets.years).toEqual([2024, 2022]);
  });

  it("publishes the library in llms.txt and the sitemap", () => {
    expect(llmsTxt()).toContain("/library");
    expect(llmsTxt()).toContain("/api/v1/library");
    expect(SITEMAP_PATHS).toContain("/library");
    expect(sitemapXml()).toContain("https://remotecommons.org/library");
    expect(LIBRARY_ORDER).toContain("WHEN 'free' THEN 0");
  });
});
