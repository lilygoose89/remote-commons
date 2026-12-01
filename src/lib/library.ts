import {
  type LibraryItem,
  type LibraryQuery,
  libraryAccessSchema,
} from "./schemas";

export const LIBRARY_CSV_COLUMNS = [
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
] as const;

export const LIBRARY_ACCESS = libraryAccessSchema.options;

export const NOT_FOUND_STATUS =
  "DRAFT: copy pending approval. No official source URL has been found.";

export const RECORD_LABEL =
  "DRAFT: copy pending approval. Publisher or DOI record";

export const CATALOGUE_ENTRY = "DRAFT: copy pending approval. Catalogue entry";

type LibraryPatch = {
  topic?: string | null;
  year?: number | null;
  access?: LibraryQuery["access"] | null;
};

export function libraryHref(
  current: LibraryQuery,
  patch: LibraryPatch = {},
): string {
  const topic =
    patch.topic === undefined ? current.topic : (patch.topic ?? undefined);
  const year =
    patch.year === undefined ? current.year : (patch.year ?? undefined);
  const access =
    patch.access === undefined ? current.access : (patch.access ?? undefined);
  const params = new URLSearchParams();
  if (topic) params.set("topic", topic);
  if (year !== undefined) params.set("year", String(year));
  if (access) params.set("access", access);
  const query = params.toString();
  return query ? `/library?${query}` : "/library";
}

/** Free copy when listed, otherwise the official PDF when that file is already free. */
export function primaryReadingUrl(
  item: Pick<LibraryItem, "access" | "free_url" | "official_url">,
): string | null {
  if (item.free_url) return item.free_url;
  if (
    item.access === "free" &&
    item.official_url &&
    /\.pdf(?:$|[?#])/i.test(item.official_url)
  ) {
    return item.official_url;
  }
  return null;
}

export function libraryFacets(
  items: readonly Pick<LibraryItem, "topics" | "year">[],
): { topics: string[]; years: number[] } {
  const topics = [...new Set(items.flatMap((item) => item.topics))].sort(
    (a, b) => a.localeCompare(b),
  );
  const years = [
    ...new Set(
      items.flatMap((item) => (item.year === null ? [] : [item.year])),
    ),
  ].sort((a, b) => b - a);
  return { topics, years };
}
