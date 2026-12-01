export function mountLibrary(doc: Document): void {
  const table = doc.querySelector("table[data-library]");
  if (!(table instanceof HTMLTableElement)) return;
  const tbody = table.tBodies[0];
  if (!tbody) return;
  const headers = [
    ...table.querySelectorAll<HTMLTableCellElement>("th[data-sort]"),
  ];
  for (const header of headers) {
    const button = header.querySelector("button");
    if (!button) continue;
    button.addEventListener("click", () => {
      const key = header.dataset.sort;
      if (!key) return;
      const next =
        header.getAttribute("aria-sort") === "ascending"
          ? "descending"
          : "ascending";
      const numeric = header.dataset.kind === "number";
      const rows = [...tbody.rows];
      rows.sort((a, b) =>
        compareRows(a.dataset[key] ?? "", b.dataset[key] ?? "", next, numeric),
      );
      for (const row of rows) tbody.appendChild(row);
      for (const cell of headers) {
        cell.setAttribute("aria-sort", cell === header ? next : "none");
      }
    });
  }
}

function compareRows(
  a: string,
  b: string,
  direction: "ascending" | "descending",
  numeric: boolean,
): number {
  if (a === "" || b === "") {
    if (a === b) return 0;
    return a === "" ? 1 : -1;
  }
  const result = numeric
    ? Number(a) - Number(b)
    : a.localeCompare(b, "en", { sensitivity: "base", numeric: true });
  return direction === "ascending" ? result : -result;
}
