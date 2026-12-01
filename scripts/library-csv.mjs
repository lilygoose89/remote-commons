export const LIBRARY_COLUMNS = [
  "id",
  "title",
  "authors",
  "organization",
  "year",
  "pub_date",
  "official_url",
  "free_url",
  "access",
  "topics",
  "last_checked",
];

export const LIBRARY_ROW_COUNT = 71;

const ACCESS = new Set(["free", "registration", "paid", "not_found"]);
const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const YEAR = /^\d{4}$/;
const PUB_DATE = /^(?:\d{4}|\d{4}-\d{2}|\d{4}-\d{2}-\d{2})$/;
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

export function parseCsv(text) {
  const rows = [];
  let row = [];
  let cell = "";
  let quoted = false;
  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    if (quoted) {
      if (char === '"') {
        if (text[index + 1] === '"') {
          cell += '"';
          index += 1;
        } else {
          quoted = false;
        }
      } else {
        cell += char;
      }
      continue;
    }
    if (char === '"') {
      quoted = true;
    } else if (char === ",") {
      row.push(cell);
      cell = "";
    } else if (char === "\n") {
      row.push(cell);
      rows.push(row);
      row = [];
      cell = "";
    } else if (char !== "\r") {
      cell += char;
    }
  }
  if (cell.length > 0 || row.length > 0) {
    row.push(cell);
    rows.push(row);
  }
  return rows;
}

export function parseLibraryCsv(text) {
  const rows = parseCsv(text).filter((row) =>
    row.some((value) => value !== ""),
  );
  const header = rows[0];
  if (!header || header.join(",") !== LIBRARY_COLUMNS.join(",")) {
    throw new Error("library csv header does not match the public columns");
  }
  return rows.slice(1).map((row, index) => {
    if (row.length !== LIBRARY_COLUMNS.length) {
      throw new Error(`library csv row ${index + 1} has ${row.length} columns`);
    }
    return Object.fromEntries(
      LIBRARY_COLUMNS.map((column, i) => [column, row[i]]),
    );
  });
}

function sqlString(value) {
  return `'${value.replaceAll("'", "''")}'`;
}

function sqlNullable(value) {
  return value === "" ? "NULL" : sqlString(value);
}

function requireRow(row) {
  if (!SLUG.test(row.id) || row.id.length > 80) {
    throw new Error(`invalid library id ${row.id}`);
  }
  if (row.title.trim() === "" || row.title.length > 400) {
    throw new Error(`invalid title for ${row.id}`);
  }
  if (row.authors.length > 400 || row.organization.length > 400) {
    throw new Error(`invalid byline for ${row.id}`);
  }
  if (row.year !== "" && (!YEAR.test(row.year) || Number(row.year) < 1900)) {
    throw new Error(`invalid year for ${row.id}`);
  }
  if (row.pub_date !== "" && !PUB_DATE.test(row.pub_date)) {
    throw new Error(`invalid pub_date for ${row.id}`);
  }
  if (!ACCESS.has(row.access)) throw new Error(`invalid access for ${row.id}`);
  if (row.official_url === "") {
    if (row.access !== "not_found") {
      throw new Error(`missing official_url for ${row.id}`);
    }
  } else if (!/^https?:\/\//.test(row.official_url)) {
    throw new Error(`invalid official_url for ${row.id}`);
  }
  if (row.free_url !== "") {
    if (!/^https?:\/\//.test(row.free_url) || row.free_url.length > 500) {
      throw new Error(`invalid free_url for ${row.id}`);
    }
    if (row.access !== "free") {
      throw new Error(`free_url set while access is not free for ${row.id}`);
    }
  }
  const topics = row.topics.split(";");
  if (
    topics.length < 1 ||
    topics.length > 8 ||
    topics.some((topic) => !SLUG.test(topic))
  ) {
    throw new Error(`invalid topics for ${row.id}`);
  }
  if (!ISO_DATE.test(row.last_checked)) {
    throw new Error(`invalid last_checked for ${row.id}`);
  }
  return topics;
}

export function librarySeedSql(text) {
  const rows = parseLibraryCsv(text);
  if (rows.length !== LIBRARY_ROW_COUNT) {
    throw new Error(
      `expected ${LIBRARY_ROW_COUNT} library rows, found ${rows.length}`,
    );
  }
  const seen = new Set();
  const values = rows.map((row) => {
    if (seen.has(row.id)) throw new Error(`duplicate library id ${row.id}`);
    seen.add(row.id);
    const topics = JSON.stringify(requireRow(row));
    const year = row.year === "" ? "NULL" : row.year;
    return `  (${[
      sqlString(row.id),
      sqlString(row.title),
      sqlNullable(row.authors),
      sqlNullable(row.organization),
      year,
      sqlNullable(row.pub_date),
      sqlNullable(row.official_url),
      sqlNullable(row.free_url),
      sqlString(row.access),
      sqlString(topics),
      sqlString(row.last_checked),
    ].join(", ")})`;
  });
  return `-- Generated from seeds/library-public-seed.csv. Public columns only.
DELETE FROM library_items;

INSERT INTO library_items (
  id, title, authors, organization, year, pub_date, official_url, free_url, access, topics, last_checked
) VALUES
${values.join(",\n")};
`;
}
