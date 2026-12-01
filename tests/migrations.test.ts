import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { afterAll, beforeAll, describe, expect, it } from "vitest";

const persist = mkdtempSync(path.join(tmpdir(), "remote-commons-d1-"));
const env = { ...process.env, CI: "true", WRANGLER_SEND_METRICS: "false" };

function wrangler(args: string[]) {
  return spawnSync("npx", ["wrangler", ...args], {
    cwd: process.cwd(),
    env,
    encoding: "utf8",
  });
}

function apply() {
  return wrangler([
    "d1",
    "migrations",
    "apply",
    "remote-commons",
    "--local",
    "--persist-to",
    persist,
  ]);
}

function execute(sql: string) {
  const file = path.join(persist, "statement.sql");
  writeFileSync(file, sql);
  return wrangler([
    "d1",
    "execute",
    "remote-commons",
    "--local",
    "--yes",
    "--json",
    "--persist-to",
    persist,
    "--file",
    file,
  ]);
}

function executeFile(file: string) {
  return wrangler([
    "d1",
    "execute",
    "remote-commons",
    "--local",
    "--yes",
    "--json",
    "--persist-to",
    persist,
    "--file",
    file,
  ]);
}

beforeAll(() => {
  const first = apply();
  expect(first.status, first.stderr || first.stdout).toBe(0);
  const second = apply();
  expect(second.status, second.stderr || second.stdout).toBe(0);
});

afterAll(() => {
  rmSync(persist, { recursive: true, force: true });
});

describe("local D1 migrations", () => {
  it("creates the dataset tables and no rows", () => {
    const result = execute(
      "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND name != '_cf_METADATA' AND name != 'd1_migrations' ORDER BY name;",
    );
    expect(result.status, result.stderr || result.stdout).toBe(0);
    const names = JSON.stringify(result.stdout);
    for (const table of [
      "sources",
      "countries",
      "country_metrics",
      "visas",
      "methods",
      "scores",
      "changelog",
      "contributions",
      "library_items",
    ]) {
      expect(names).toContain(table);
    }
    const count = execute("SELECT COUNT(*) AS n FROM countries;");
    expect(count.status, count.stderr || count.stdout).toBe(0);
    expect(count.stdout).toMatch(/"n":\s*0/);
    const library = execute("SELECT COUNT(*) AS n FROM library_items;");
    expect(library.status, library.stderr || library.stdout).toBe(0);
    expect(library.stdout).toMatch(/"n":\s*0/);
  });

  it("rejects a published figure without a source and a verified 2023 row", () => {
    const ok = execute(`
      INSERT INTO sources (id, url, title, kind, accessed_on)
      VALUES ('xx-test-source', 'https://example.invalid/xx', 'XX Testland fixture', 'other', '2020-01-01');
      INSERT INTO countries (iso2, name) VALUES ('XX', 'Testland');
    `);
    expect(ok.status, ok.stderr || ok.stdout).toBe(0);

    const missingSource = execute(`
      INSERT INTO visas (id, country_iso2, name, category, status, source_id, last_checked)
      VALUES ('xx-missing', 'XX', 'Missing source', 'other', 'unknown', 'xx-no-such-source', '2020-01-01');
    `);
    expect(missingSource.status).not.toBe(0);

    const historicalVerified = execute(`
      INSERT INTO visas (
        id, country_iso2, name, category, status, source_id, last_checked, dataset_version, verified
      ) VALUES (
        'xx-old', 'XX', 'Historical', 'other', 'unknown', 'xx-test-source', '2020-01-01', '2023', 1
      );
    `);
    expect(historicalVerified.status).not.toBe(0);

    const taxWithoutSource = execute(`
      UPDATE countries SET tax_residency_days = 1 WHERE iso2 = 'XX';
    `);
    expect(taxWithoutSource.status).not.toBe(0);
  });

  it("rejects a topics CHECK that subqueries json_each", () => {
    const probe = execute(`
      CREATE TABLE library_topics_check_probe (
        topics TEXT NOT NULL CHECK ((SELECT count(*) FROM json_each(topics)) >= 0)
      );
    `);
    expect(probe.status).not.toBe(0);
    expect(probe.stderr || probe.stdout).toMatch(
      /subqueries prohibited in CHECK/i,
    );
  });

  it("seeds 71 library rows and enforces the catalogue checks", () => {
    const seeded = executeFile("seeds/library.sql");
    expect(seeded.status, seeded.stderr || seeded.stdout).toBe(0);
    const again = executeFile("seeds/library.sql");
    expect(again.status, again.stderr || again.stdout).toBe(0);
    const count = execute("SELECT COUNT(*) AS n FROM library_items;");
    expect(count.status, count.stderr || count.stdout).toBe(0);
    expect(count.stdout).toMatch(/"n":\s*71/);

    const missingUrl = execute(`
      INSERT INTO library_items (id, title, access, topics, last_checked)
      VALUES ('xx-free-null', 'XX Testland library fixture', 'free', '["policy"]', '2020-01-01');
    `);
    expect(missingUrl.status).not.toBe(0);

    const badTopic = execute(`
      INSERT INTO library_items (id, title, official_url, access, topics, last_checked)
      VALUES ('xx-bad-topic', 'XX Testland library fixture', 'https://example.invalid/xx', 'free', '["Bad"]', '2020-01-01');
    `);
    expect(badTopic.status).not.toBe(0);

    const ok = execute(`
      INSERT INTO library_items (id, title, official_url, access, topics, last_checked)
      VALUES ('xx-library-free', 'XX Testland library fixture', 'https://example.invalid/xx', 'free', '["visas","tax"]', '2020-01-01');
      INSERT INTO library_items (id, title, access, topics, last_checked)
      VALUES ('xx-library-missing', 'XX Testland library fixture', 'not_found', '["policy"]', '2020-01-01');
    `);
    expect(ok.status, ok.stderr || ok.stdout).toBe(0);

    const badUpdate = execute(`
      UPDATE library_items SET topics = '["Bad"]' WHERE id = 'xx-library-free';
    `);
    expect(badUpdate.status).not.toBe(0);

    const cleanup = execute(`
      DELETE FROM library_items WHERE id LIKE 'xx-library-%';
    `);
    expect(cleanup.status, cleanup.stderr || cleanup.stdout).toBe(0);
    const after = execute("SELECT COUNT(*) AS n FROM library_items;");
    expect(after.stdout).toMatch(/"n":\s*71/);

    const cook = execute(`
      SELECT access, official_url FROM library_items WHERE id = 'cook-breaking-the-contract-2022';
    `);
    expect(cook.stdout).toContain("free");
    expect(cook.stdout).toContain("https://doi.org/10.1177/0308275X221120172");
    const missing = execute(`
      SELECT count(*) AS n FROM library_items
      WHERE id IN (
        'floerke-successful-destinations-madeira-2025',
        'sherstneva-typology-digital-nomad-hubs-southeast-asia-2023'
      ) AND official_url IS NULL AND access = 'not_found';
    `);
    expect(missing.stdout).toMatch(/"n":\s*2/);
    const free = execute(
      "SELECT COUNT(*) AS n FROM library_items WHERE access = 'free';",
    );
    expect(free.stdout).toMatch(/"n":\s*58/);
    const copies = execute(
      "SELECT COUNT(*) AS n FROM library_items WHERE free_url IS NOT NULL;",
    );
    expect(copies.stdout).toMatch(/"n":\s*6/);
    const paid = execute(
      "SELECT COUNT(*) AS n FROM library_items WHERE access = 'paid';",
    );
    expect(paid.stdout).toMatch(/"n":\s*8/);
    const registration = execute(
      "SELECT COUNT(*) AS n FROM library_items WHERE access = 'registration';",
    );
    expect(registration.stdout).toMatch(/"n":\s*3/);
    const aroles = execute(
      "SELECT access, free_url, official_url FROM library_items WHERE id = 'aroles-becoming-mainstream-2020';",
    );
    expect(aroles.stdout).toContain("free");
    expect(aroles.stdout).toContain(
      "https://research.birmingham.ac.uk/en/publications/becoming-mainstream-the-professionalisation-and-corporatisation-o/",
    );
    expect(aroles.stdout).toContain("https://doi.org/10.1111/ntwe.12158");
  });
});
