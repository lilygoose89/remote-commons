import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { librarySeedSql } from "./library-csv.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const csvPath = path.join(root, "seeds", "library-public-seed.csv");
const sqlPath = path.join(root, "seeds", "library.sql");
writeFileSync(sqlPath, librarySeedSql(readFileSync(csvPath, "utf8")));
console.log(`Wrote ${sqlPath}`);
