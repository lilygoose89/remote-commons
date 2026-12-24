#!/usr/bin/env python3
"""Pull the latest saved copy versions into the copy sources.

Usage:
  python3 site/pull_copy.py
  python3 site/pull_copy.py --dry-run
  python3 site/pull_copy.py --from-json saved.json

Reads Convex query copy:latestAll from https://calm-hare-950.convex.cloud
unless --from-json is given. Writes the latest wording into:
  site/copy/*.md
  site/copy/page-extras.json
  codebook/copy/methodology.json
  codebook/columns/*.json methodology fields
and, if those strings still exist, matching methodology strings in
index/nci_port.py, index/rev81.py and index/rev104_111.py.

Does not rebuild the site. After a successful pull, run:
  python3 site/build_site.py OUT_DIR
"""
from __future__ import annotations

import argparse
import html as htmlmod
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CONVEX = "https://calm-hare-950.convex.cloud"
COPY = HERE / "copy"

PAGE_MD = {
    "/": "home.md",
    "/about/": "about.md",
    "/contribute/": "contribute.md",
    "/experts/": "experts.md",
    "/nomad-visas/": "visas.md",
    "/relocation-programs/": "relocation-programs.md",
    "/editorials/why-remote-commons/": "why-remote-commons.md",
}


def convex_query(path: str, args: dict):
    req = urllib.request.Request(
        CONVEX + "/api/query",
        data=json.dumps({"path": path, "args": args, "format": "json"}).encode(),
        headers={"content-type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode())
    except urllib.error.URLError as exc:
        raise SystemExit("Could not read saved copy from Convex: %s" % exc) from exc
    if body.get("status") != "success":
        raise SystemExit(
            "Convex query %s failed: %s"
            % (path, body.get("errorMessage") or "unknown error")
        )
    return body.get("value")


def html_to_inline_md(fragment: str) -> str:
    s = fragment or ""
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(
        r'<a\s+[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
        lambda m: "[%s](%s)" % (html_to_inline_md(m.group(2)), htmlmod.unescape(m.group(1))),
        s,
        flags=re.I | re.S,
    )
    s = re.sub(r"</?(strong|b)>", "**", s, flags=re.I)
    s = re.sub(r"</?(em|i)>", "*", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = htmlmod.unescape(s)
    s = s.replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", s).strip()


def strip_cue_arrow(text: str) -> str:
    return re.sub(r"\s*→\s*$", "", text).strip()


def split_md(path: Path):
    raw = path.read_text(encoding="utf-8")
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        if end < 0:
            raise SystemExit("%s: unclosed front matter" % path)
        return raw[: end + 4], raw[end + 4 :]
    return "", raw


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if old == new:
        return text
    n = text.count(old)
    if n != 1:
        raise SystemExit("%s: expected one match for %r, found %d" % (label, old[:80], n))
    return text.replace(old, new, 1)


def apply_md_unit(body: str, key: str, unit_html: str, unit_text: str, filename: str) -> str:
    md = html_to_inline_md(unit_html)
    if key.endswith(".cue"):
        md = strip_cue_arrow(md)
        # Home cues render as a label, sometimes with a following arrow.
        if md.startswith("[") and "](" in md:
            return body
        # Keep the original markdown link target when the page only showed the label.
        m = re.search(r"\[([^\]]+)\]\(([^)]+)\)", body)
        # Fall through to heading/paragraph handling below if this is not a cue-only replacement.
        cue_label = md
        pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
        matches = list(pattern.finditer(body))
        # Replace the cue whose label matches the previous wording if possible.
        old_label = strip_cue_arrow(html_to_inline_md(unit_html))
        for hit in matches:
            if hit.group(1) == cue_label or hit.group(1) == old_label:
                return body[: hit.start()] + "[%s](%s)" % (cue_label, hit.group(2)) + body[hit.end() :]
        return body
    if key == "h1":
        return re.sub(r"^# .+$", "# " + md, body, count=1, flags=re.M)
    if key.startswith("lead."):
        return replace_lead_or_para(body, md, filename, key)
    if ".h" in key and key.startswith("sec."):
        heading = md
        return re.sub(r"^## .+$", lambda m: m.group(0), body, count=0) or body
    return body


def paragraphs_in_order(body: str):
    lines = body.splitlines()
    blocks = []
    buf = []
    for line in lines:
        if line.startswith("#"):
            if buf:
                blocks.append("\n".join(buf).strip())
                buf = []
            blocks.append(line)
            continue
        if not line.strip():
            if buf:
                blocks.append("\n".join(buf).strip())
                buf = []
            continue
        buf.append(line)
    if buf:
        blocks.append("\n".join(buf).strip())
    return blocks


def write_md_from_units(path: Path, units: list[dict], dry: bool) -> bool:
    front, body = split_md(path)
    original = body
    filename = path.name
    # Apply units from last to first so earlier replacements do not shift later text.
    keyed = {u["key"].split("#", 1)[-1]: u for u in units if u.get("key", "").startswith(filename + "#") or u.get("key", "").startswith("site/copy/" + filename + "#")}
    if not keyed:
        keyed = {u["key"].split("#", 1)[-1]: u for u in units if "#" in u.get("key", "") and u["key"].split("#", 1)[0].endswith(filename)}
    if not keyed:
        return False

    # Headings
    if "h1" in keyed:
        new = html_to_inline_md(keyed["h1"]["html"])
        body = re.sub(r"^# .+$", "# " + new, body, count=1, flags=re.M)

    # Parse current markdown structure with the same loader the build uses.
    sys.path.insert(0, str(HERE))
    import copymd

    doc = copymd.parse(body.lstrip("\n"))
    if filename != "why-remote-commons.md":
        doc = copymd.take_cues(doc)

    def swap_para(old: str, new: str):
        nonlocal body
        if old and old != new:
            body = replace_once(body, old, new, str(path))

    for n, para in enumerate(doc["lead"]):
        unit = keyed.get("lead.%d" % n)
        if unit:
            swap_para(para, html_to_inline_md(unit["html"]))
    for sec in doc["sections"]:
        unit = keyed.get("sec.%s.h" % sec["id"])
        if unit:
            new_h = html_to_inline_md(unit["html"])
            body = replace_once(body, "## " + sec["heading"], "## " + new_h, str(path))
        for n, para in enumerate(sec["paras"]):
            unit = keyed.get("sec.%s.p.%d" % (sec["id"], n))
            if unit:
                swap_para(para, html_to_inline_md(unit["html"]))
        unit = keyed.get("sec.%s.cue" % sec["id"])
        if unit and sec.get("cue"):
            label, href = sec["cue"]
            new_label = strip_cue_arrow(html_to_inline_md(unit["html"]))
            if new_label.startswith("[") and "](" in new_label:
                swap_para("[%s](%s)" % (label, href), new_label)
            else:
                swap_para("[%s](%s)" % (label, href), "[%s](%s)" % (new_label, href))

    if body == original:
        return False
    if not dry:
        path.write_text(front + body if front else body, encoding="utf-8")
        if not (front + body).endswith("\n"):
            path.write_text((front + body).rstrip() + "\n", encoding="utf-8")
    return True


def restore_tokens(html: str) -> str:
    # Put codebook tokens back so the next build can still fill current numbers.
    tokens = methodology_tokens()
    # Longest values first so 100 does not eat 1000.
    for name, value in sorted(tokens.items(), key=lambda kv: -len(str(kv[1]))):
        if not value:
            continue
        html = html.replace(str(value), "{%s}" % name)
    html = html.replace('href="data.json"', 'href="../data.json"')
    return html


def methodology_tokens() -> dict:
    tokens = {}
    try:
        views = json.loads((ROOT / "codebook" / "views.json").read_text(encoding="utf-8"))
        tokens["threshold"] = "%g" % views.get("provisional_threshold", 80)
        inet = views.get("internet") or {}
        if "zero_mbps" in inet:
            tokens["zero"] = tokens["zero_mbps"] = "%g" % inet["zero_mbps"]
        if "full_mbps" in inet:
            tokens["full"] = tokens["full_mbps"] = "%g" % inet["full_mbps"]
    except OSError:
        pass
    return tokens


def write_json_path(path: Path, dotted: str, value, dry: bool) -> bool:
    data = json.loads(path.read_text(encoding="utf-8"))
    cur = data
    parts = dotted.split(".")
    for p in parts[:-1]:
        cur = cur[int(p)] if p.isdigit() else cur[p]
    last = parts[-1]
    old = cur[int(last)] if last.isdigit() else cur[last]
    if old == value:
        return False
    if last.isdigit():
        cur[int(last)] = value
    else:
        cur[last] = value
    if not dry:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return True


def apply_methodology_unit(key: str, unit_html: str, dry: bool) -> bool:
    html = restore_tokens(unit_html)
    html = re.sub(r'<h3 id="[^"]+">', "<h3>", html)
    if key.startswith("codebook/columns/") and key.endswith("#text.methodology"):
        rel = key.split("#", 1)[0]
        path = ROOT / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        title = (data.get("text") or {}).get("methodology_title") or ""
        body = html
        m = re.match(r"<h3>(.*?)</h3>(.*)$", html, flags=re.S)
        if m:
            new_title, body = m.group(1), m.group(2)
            changed = False
            if new_title != title:
                data["text"]["methodology_title"] = htmlmod.unescape(re.sub(r"<[^>]+>", "", new_title))
                changed = True
        else:
            changed = False
        old = data["text"].get("methodology", "")
        # Keep a plain methodology string plain if the source was plain.
        if old and not old.lstrip().startswith("<") and body.startswith('<p class="measure">') and body.endswith("</p>"):
            body = body[len('<p class="measure">') : -4]
        if body != old:
            data["text"]["methodology"] = body
            changed = True
        if changed and not dry:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return changed
    if key.startswith("codebook/copy/methodology.json#"):
        path = ROOT / "codebook" / "copy" / "methodology.json"
        field = key.split("#", 1)[1]
        data = json.loads(path.read_text(encoding="utf-8"))
        if field.endswith(".html"):
            idx = int(field.split(".")[1])
            old = data["sections"][idx].get("html", "")
            new = html
            if "{weights_table}" in old and "{weights_table}" not in new:
                # Keep the generated weights table token if the editor left the table in place.
                new = re.sub(r"<table[\s\S]*?</table>", "{weights_table}", new, count=1)
            if new == old:
                return False
            data["sections"][idx]["html"] = new
        elif field.startswith("sections."):
            idx = int(field.split(".")[1])
            # Source-group sections are stored as structured fields, not one html blob.
            # Write the edited intro back when the source has an intro field.
            sec = data["sections"][idx]
            if "intro" in sec:
                intro = html
                m = re.search(r"</h3>([\s\S]*?)(?:<div class=\"nci-src-wrap\">|$)", html)
                if m:
                    intro = m.group(1)
                if intro == sec.get("intro", ""):
                    return False
                sec["intro"] = intro
            else:
                return False
        else:
            return False
        if not dry:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return True
    return False


def apply_extra_unit(key: str, unit_html: str, dry: bool) -> bool:
    if not key.startswith("site/copy/page-extras.json#edits.") or not key.endswith(".replace"):
        return False
    idx = int(key.split(".")[1])
    path = COPY / "page-extras.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    old = data["edits"][idx]["replace"]
    if unit_html == old:
        return False
    data["edits"][idx]["replace"] = unit_html
    if not dry:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return True


def apply_python_strings(units: list[dict], dry: bool) -> list[str]:
    notes = []
    files = [
        ROOT / "index" / "nci_port.py",
        ROOT / "index" / "rev81.py",
        ROOT / "index" / "rev104_111.py",
    ]
    for unit in units:
        key = unit.get("key") or ""
        if not key.startswith("index/"):
            continue
        rel, _, needle = key.partition("#")
        path = ROOT / rel
        if path not in files or not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new = unit.get("html") or unit.get("text") or ""
        if needle and needle in text and new and needle != new:
            if text.count(needle) == 1:
                if not dry:
                    path.write_text(text.replace(needle, new, 1), encoding="utf-8")
                notes.append("updated %s" % rel)
    return notes


def latest_versions(from_json: str | None):
    if from_json:
        data = json.loads(Path(from_json).read_text(encoding="utf-8"))
        if isinstance(data, dict) and "value" in data:
            data = data["value"]
        if isinstance(data, dict):
            data = list(data.values())
        return data
    rows = convex_query("copy:latestAll", {})
    if rows is None:
        raise SystemExit("Convex returned no copy versions. Deploy copy:latestAll first.")
    return rows


def main():
    ap = argparse.ArgumentParser(description="Write the latest saved copy versions into the copy sources.")
    ap.add_argument("--dry-run", action="store_true", help="Show what would change without writing files")
    ap.add_argument("--from-json", help="Read saved versions from a JSON file instead of Convex")
    args = ap.parse_args()

    rows = latest_versions(args.from_json)
    if not rows:
        print("No saved copy versions.")
        return

    changed = []
    skipped = []
    for row in rows:
        page = row.get("page") or ""
        units = row.get("unitsAfter") or []
        writer = row.get("writer") or ""
        saved = row.get("savedAt") or ""
        md_name = PAGE_MD.get(page)
        page_changed = False
        if md_name:
            if write_md_from_units(COPY / md_name, units, args.dry_run):
                changed.append("%s -> site/copy/%s" % (page, md_name))
                page_changed = True
        for unit in units:
            key = unit.get("key") or ""
            html = unit.get("html") or ""
            if apply_extra_unit(key, html, args.dry_run):
                changed.append("%s -> %s" % (page, key))
                page_changed = True
            elif apply_methodology_unit(key, html, args.dry_run):
                changed.append("%s -> %s" % (page, key))
                page_changed = True
        py_notes = apply_python_strings(units, args.dry_run)
        changed.extend(py_notes)
        if py_notes:
            page_changed = True
        if not page_changed:
            skipped.append("%s (saved %s by %s; no copy-source units to write)" % (page, saved, writer))

    print("Latest saved versions: %d" % len(rows))
    if changed:
        print("Wrote:" if not args.dry_run else "Would write:")
        for line in changed:
            print("  " + line)
    else:
        print("No copy sources changed.")
    if skipped:
        print("Saved pages with no copy-file writeback:")
        for line in skipped:
            print("  " + line)
    if args.dry_run:
        print("Dry run: no files written.")
    else:
        print("Next build: python3 site/build_site.py OUT_DIR")


if __name__ == "__main__":
    main()
