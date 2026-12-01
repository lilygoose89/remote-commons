declare module "../scripts/library-csv.mjs" {
  export const LIBRARY_COLUMNS: string[];
  export const LIBRARY_ROW_COUNT: number;
  export function parseLibraryCsv(text: string): Array<Record<string, string>>;
  export function librarySeedSql(text: string): string;
}

declare module "../scripts/scan-secrets.mjs" {
  export function scanText(
    filename: string,
    text: string,
  ): Array<{ filename: string; name: string; line: number }>;
  export function scanRepository(
    cwd?: string,
  ): Array<{ filename: string; name: string; line: number }>;
}
