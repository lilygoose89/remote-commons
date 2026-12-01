import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseLibraryCsv } from "./library-csv.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const PORT = 8787;
const BASE = `http://127.0.0.1:${PORT}`;
let logs = "";

const persist = await mkdtemp(path.join(tmpdir(), "remote-commons-smoke-"));
let child;

function run(args) {
  return new Promise((resolve, reject) => {
    const proc = spawn("npx", ["wrangler", ...args], {
      cwd: ROOT,
      env: { ...process.env, CI: "true", WRANGLER_SEND_METRICS: "false" },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let out = "";
    proc.stdout.on("data", (chunk) => {
      out += chunk;
    });
    proc.stderr.on("data", (chunk) => {
      out += chunk;
    });
    proc.on("close", (code) => {
      if (code === 0) resolve(out);
      else
        reject(new Error(`wrangler ${args.join(" ")} exited ${code}\n${out}`));
    });
  });
}

async function stop() {
  if (!child?.pid) return;
  try {
    process.kill(-child.pid, "SIGTERM");
  } catch {
    child.kill("SIGTERM");
  }
  await new Promise((resolve) => child.on("close", resolve));
}

try {
  await run([
    "d1",
    "migrations",
    "apply",
    "remote-commons",
    "--local",
    "--persist-to",
    persist,
  ]);
  await run([
    "d1",
    "execute",
    "remote-commons",
    "--local",
    "--yes",
    "--persist-to",
    persist,
    "--file",
    "seeds/library.sql",
  ]);

  child = spawn(
    "npx",
    [
      "wrangler",
      "dev",
      "--local",
      "--no-latest",
      "--ip",
      "127.0.0.1",
      "--port",
      String(PORT),
      "--inspector-port",
      "0",
      "--persist-to",
      persist,
      "--show-interactive-dev-session",
      "false",
      "--log-level",
      "error",
    ],
    {
      cwd: ROOT,
      detached: true,
      env: { ...process.env, CI: "true", WRANGLER_SEND_METRICS: "false" },
      stdio: ["ignore", "pipe", "pipe"],
    },
  );
  child.stdout?.on("data", (chunk) => {
    logs += chunk;
  });
  child.stderr?.on("data", (chunk) => {
    logs += chunk;
  });

  await waitForReady();
  await checkApi();
  await checkPages();
  console.log("Smoke passed.");
} finally {
  await stop();
  await rm(persist, { recursive: true, force: true });
}

async function waitForReady() {
  const deadline = Date.now() + 45_000;
  let last = "";
  while (Date.now() < deadline) {
    try {
      const response = await fetch(`${BASE}/api/v1/countries`);
      if (response.ok) return;
      last = `status ${response.status}`;
    } catch (error) {
      last = error instanceof Error ? error.message : String(error);
    }
    await new Promise((resolve) => setTimeout(resolve, 400));
  }
  throw new Error(`worker did not become ready: ${last}\n${logs}`);
}

async function checkApi() {
  const countries = await getJson("/api/v1/countries");
  assert.deepEqual(countries.data, []);
  assert.equal(countries.meta.count, 0);

  const missing = await fetch(`${BASE}/api/v1/countries/XX`);
  assert.equal(missing.status, 404);

  const visas = await getJson("/api/v1/visas");
  assert.deepEqual(visas.data, []);
  const filtered = await getJson(
    "/api/v1/visas?country=XX&category=remote_work&status=active",
  );
  assert.deepEqual(filtered.data, []);
  const bad = await fetch(`${BASE}/api/v1/visas?category=nope`);
  assert.equal(bad.status, 400);

  const sources = await getJson("/api/v1/sources");
  assert.deepEqual(sources.data, []);

  for (const path of [
    "/api/v1/countries.csv",
    "/api/v1/visas.csv",
    "/api/v1/sources.csv",
  ]) {
    const response = await fetch(`${BASE}${path}`);
    assert.equal(response.status, 200);
    const text = await response.text();
    assert.match(response.headers.get("content-type") ?? "", /text\/csv/);
    assert.equal(text.trim().split("\n").length, 1);
  }

  const specResponse = await fetch(`${BASE}/api/openapi.json`);
  assert.equal(specResponse.status, 200);
  const spec = await specResponse.json();
  assert.equal(spec.openapi, "3.1.0");
  for (const path of [
    "/api/v1/countries",
    "/api/v1/countries/{iso2}",
    "/api/v1/visas",
    "/api/v1/sources",
    "/api/v1/library",
    "/api/v1/library/{id}",
    "/api/v1/contributions",
  ]) {
    assert.ok(spec.paths[path], path);
  }
  const libraryKeys = Object.keys(
    spec.components.schemas.LibraryItem.properties,
  );
  for (const forbidden of ["summary", "notes", "drive_file_name"]) {
    assert.equal(libraryKeys.includes(forbidden), false, forbidden);
  }
  assert.equal(
    JSON.stringify(spec.paths["/api/v1/contributions"].post.responses).includes(
      "contact_email",
    ),
    false,
  );

  const email = "person@example.invalid";
  const created = await fetch(`${BASE}/api/v1/contributions`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      kind: "other",
      body: "XX Testland fixture note",
      contact_email: email,
    }),
  });
  const createdBody = await created.json();
  assert.equal(created.status, 201);
  assert.equal(createdBody.data.status, "pending");
  assert.equal(JSON.stringify(createdBody).includes("contact_email"), false);
  assert.equal(JSON.stringify(createdBody).includes(email), false);

  const stillEmpty = await getJson("/api/v1/visas");
  assert.deepEqual(stillEmpty.data, []);

  const listContributions = await fetch(`${BASE}/api/v1/contributions`);
  assert.equal(listContributions.status, 405);

  const robots = await fetch(`${BASE}/api/v1/countries`);
  assert.match(robots.headers.get("x-robots-tag") ?? "", /noindex/);

  await checkLibrary();
}

function publicKeys(value, found = new Set()) {
  if (Array.isArray(value)) {
    for (const item of value) publicKeys(item, found);
  } else if (value && typeof value === "object") {
    for (const [key, child] of Object.entries(value)) {
      found.add(key);
      publicKeys(child, found);
    }
  }
  return found;
}

function assertFreeFirst(rows) {
  let phase = "free";
  let lastYear = Number.POSITIVE_INFINITY;
  let sawEmptyYear = false;
  for (const row of rows) {
    if (phase === "free" && row.access !== "free") {
      phase = "rest";
      lastYear = Number.POSITIVE_INFINITY;
      sawEmptyYear = false;
    }
    if (phase === "free") assert.equal(row.access, "free");
    if (row.year === "") {
      sawEmptyYear = true;
      continue;
    }
    assert.equal(sawEmptyYear, false);
    const year = Number(row.year);
    assert.ok(year <= lastYear);
    lastYear = year;
  }
}

async function checkLibrary() {
  const seed = parseLibraryCsv(
    readFileSync(path.join(ROOT, "seeds", "library-public-seed.csv"), "utf8"),
  );
  const listed = await getJson("/api/v1/library");
  assert.equal(listed.meta.count, 71);
  assert.equal(listed.data.length, 71);
  assert.equal(listed.data.filter((item) => item.access === "free").length, 58);
  assert.equal(listed.data.filter((item) => item.access === "paid").length, 8);
  assert.equal(
    listed.data.filter((item) => item.access === "registration").length,
    3,
  );
  assert.equal(listed.data.filter((item) => item.free_url).length, 6);
  const keys = publicKeys(listed);
  for (const forbidden of ["summary", "notes", "drive_file_name"]) {
    assert.equal(keys.has(forbidden), false, forbidden);
  }

  const csvResponse = await fetch(`${BASE}/api/v1/library.csv`);
  assert.equal(csvResponse.status, 200);
  assert.match(csvResponse.headers.get("content-type") ?? "", /text\/csv/);
  const csvText = await csvResponse.text();
  const exported = parseLibraryCsv(csvText);
  assert.equal(exported.length, 71);
  assert.deepEqual(
    Object.fromEntries(exported.map((row) => [row.id, row])),
    Object.fromEntries(seed.map((row) => [row.id, row])),
  );
  assertFreeFirst(exported);

  const free = await getJson(
    "/api/v1/library?access=free&year=2022&topic=visas",
  );
  assert.ok(free.data.length > 0);
  assert.ok(free.data.length < 71);
  for (const item of free.data) {
    assert.equal(item.access, "free");
    assert.equal(item.year, 2022);
    assert.ok(item.topics.includes("visas"));
  }
  const missing = await getJson("/api/v1/library?access=not_found");
  assert.equal(missing.data.length, 2);
  for (const item of missing.data) assert.equal(item.official_url, null);

  const bad = await fetch(`${BASE}/api/v1/library?access=open`);
  assert.equal(bad.status, 400);
  const unknown = await fetch(`${BASE}/api/v1/library/xx-no-such-item`);
  assert.equal(unknown.status, 404);
  const invalid = await fetch(`${BASE}/api/v1/library/NOT-A-SLUG`);
  assert.equal(invalid.status, 400);

  const cook = await getJson("/api/v1/library/cook-breaking-the-contract-2022");
  assert.equal(cook.data.access, "free");
  assert.equal(
    cook.data.official_url,
    "https://doi.org/10.1177/0308275X221120172",
  );
  assert.equal(cook.data.last_checked, "2026-12-01");
  const floerke = await getJson(
    "/api/v1/library/floerke-successful-destinations-madeira-2025",
  );
  assert.equal(floerke.data.access, "not_found");
  assert.equal(floerke.data.official_url, null);
}

async function checkPages() {
  const home = await fetch(`${BASE}/`);
  const homeHtml = await home.text();
  assert.equal(home.status, 200);
  assert.match(homeHtml, /DRAFT: copy pending approval/);
  assert.match(homeHtml, /application\/ld\+json/);
  assert.match(homeHtml, /noindex, nofollow/);
  assert.match(homeHtml, /research, not legal or immigration advice/);
  assert.match(home.headers.get("x-robots-tag") ?? "", /noindex/);
  assert.equal(homeHtml.includes("EASY"), false);

  const index = await text("/index");
  assert.match(index.html, /Policymaker view/);
  assert.match(index.html, /Nomad view/);
  assert.match(index.html, /Plumia \(organization\)/);
  assert.match(index.html, /application\/ld\+json/);
  const script = index.html.slice(index.html.lastIndexOf("<script"));
  assert.match(script, /fetch\("\/api\/v1\/countries"\)/);
  assert.match(script, /fetch\("\/api\/v1\/visas"\)/);

  const contribute = await text("/contribute");
  assert.match(contribute.html, /action="\/api\/v1\/contributions"/);
  assert.match(contribute.html, /name="contact_email"/);
  assert.match(contribute.html, /stored as pending/);

  const methodology = await text("/methodology");
  assert.match(methodology.html, /Plumia \(organization\)/);
  const about = await text("/about");
  assert.equal(about.html.includes("Plumia"), false);

  const paper = await text("/whitepaper");
  assert.match(paper.html, /Lily Bruns and Leanna Lee/);
  assert.match(paper.html, /No\s+PDF is published/);
  assert.equal(paper.html.includes("EASY"), false);

  const robots = await (await fetch(`${BASE}/robots.txt`)).text();
  assert.match(robots, /Disallow: \//);
  const sitemap = await (await fetch(`${BASE}/sitemap.xml`)).text();
  assert.match(sitemap, /https:\/\/remotecommons\.org\/index/);
  assert.match(sitemap, /https:\/\/remotecommons\.org\/library</);
  assert.match(
    sitemap,
    /https:\/\/remotecommons\.org\/library\/cook-breaking-the-contract-2022/,
  );
  const llms = await (await fetch(`${BASE}/llms.txt`)).text();
  assert.match(llms, /DRAFT: copy pending approval/);
  assert.match(llms, /contact_email is write-only/);
  assert.match(llms, /\/api\/v1\/library/);

  const library = await text("/library");
  assert.match(library.html, /DRAFT: copy pending approval/);
  assert.match(library.html, /71 entries/);
  assert.match(library.html, /Breaking the Contract/);
  assert.match(library.html, /href="\/library"/);
  assert.match(library.html, /https:\/\/doi\.org\/10\.1177\/0308275X221120172/);
  assert.match(library.html, /target="_blank"/);
  assert.match(library.html, /research, not legal or immigration advice/);
  const paidOnly = await text("/library?access=paid");
  assert.match(paidOnly.html, /8 entries/);
  assert.equal(paidOnly.html.includes("Breaking the Contract"), false);
  const freeOnly = await text("/library?access=free");
  assert.match(freeOnly.html, /58 entries/);

  const copies = [
    {
      id: "sanchez-vergara-home-office-here-and-now-2023",
      freeUrl: "https://hdl.handle.net/20.500.11797/imarina9290331",
      officialUrl: "https://doi.org/10.1080/16078055.2023.2165142",
    },
    {
      id: "hermann-paris-digital-nomadism-nexus-2020",
      freeUrl: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7561234/",
      officialUrl: "https://doi.org/10.1007/s40558-020-00188-w",
    },
    {
      id: "aroles-becoming-mainstream-2020",
      freeUrl:
        "https://research.birmingham.ac.uk/en/publications/becoming-mainstream-the-professionalisation-and-corporatisation-o/",
      officialUrl: "https://doi.org/10.1111/ntwe.12158",
    },
    {
      id: "bednorz-orel-solvak-digital-nomad-destination-small-states-2026",
      freeUrl:
        "https://d.cobiss.net/repository/si/files/257872131/169468/What-makes-a-digital-nomad-destination-The-case-of-small-sta.pdf",
      officialUrl: "https://doi.org/10.1080/14616688.2025.2586685",
    },
    {
      id: "orel-divergent-temporalities-belonging-2026",
      freeUrl: "https://journals.sagepub.com/eprint/7ZKS7X6R5XWT4FGVS25W/full",
      officialUrl: "https://doi.org/10.1177/19427786251374144",
    },
    {
      id: "arslan-from-tourists-to-nomads-2024",
      freeUrl:
        "https://www.emerald.com/whatt/article-pdf/16/3/269/9573390/whatt-03-2024-0046.pdf",
      officialUrl: "https://doi.org/10.1108/WHATT-03-2024-0046",
    },
  ];
  for (const copy of copies) {
    const body = await getJson(`/api/v1/library/${copy.id}`);
    assert.equal(body.data.access, "free");
    assert.equal(body.data.free_url, copy.freeUrl);
    assert.equal(body.data.official_url, copy.officialUrl);
    const page = await text(`/library/${copy.id}`);
    assert.match(page.html, /class="access access-free">free/);
    assert.match(page.html, /Publisher or DOI record/);
    const heading = page.html.slice(
      page.html.indexOf("<h1"),
      page.html.indexOf("</h1>"),
    );
    assert.ok(heading.includes(`href="${copy.freeUrl}"`), copy.id);
    assert.ok(heading.includes('target="_blank"'), copy.id);
    assert.ok(page.html.includes(copy.officialUrl), copy.id);
    assert.equal(page.html.includes("?ft="), false, copy.id);
  }

  const remotePdf =
    "https://go.remote.com/hubfs/email%20marketing/Gated%20Content/Best%20Destinations%202024/Best_Destinations_for_Remote_Work_2024.pdf";
  const remoteBody = await getJson(
    "/api/v1/library/remote-best-destinations-for-remote-work-2024",
  );
  assert.equal(remoteBody.data.access, "free");
  assert.equal(remoteBody.data.free_url, null);
  assert.equal(remoteBody.data.official_url, remotePdf);
  const remotePage = await text(
    "/library/remote-best-destinations-for-remote-work-2024",
  );
  const remoteHeading = remotePage.html.slice(
    remotePage.html.indexOf("<h1"),
    remotePage.html.indexOf("</h1>"),
  );
  assert.ok(remoteHeading.includes(`href="${remotePdf}"`));
  assert.match(remotePage.html, /class="access access-free">free/);
  assert.ok(remotePage.html.includes(remotePdf));

  const cook = await text("/library/cook-breaking-the-contract-2022");
  assert.match(cook.html, /class="access access-free">free/);
  assert.match(cook.html, /target="_blank"/);
  assert.match(cook.html, /2026-12-01/);
  assert.match(cook.html, /https:\/\/doi\.org\/10\.1177\/0308275X221120172/);

  for (const id of [
    "floerke-successful-destinations-madeira-2025",
    "sherstneva-typology-digital-nomad-hubs-southeast-asia-2023",
  ]) {
    const page = await text(`/library/${id}`);
    assert.match(page.html, /No official source URL has been found/);
    assert.equal(page.html.includes('target="_blank"'), false);
    assert.equal(page.html.includes('rel="noopener noreferrer"'), false);
  }
}

async function getJson(pathname) {
  const response = await fetch(`${BASE}${pathname}`);
  assert.equal(response.status, 200, pathname);
  return response.json();
}

async function text(pathname) {
  const response = await fetch(`${BASE}${pathname}`);
  assert.equal(response.status, 200, pathname);
  return { response, html: await response.text() };
}
