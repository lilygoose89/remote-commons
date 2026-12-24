"""Load Home and About copy from copy/*.md so wording can be swapped without editing templates."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COPY = ROOT / 'copy'


ANCHOR_KEEP = {'Nomad Visa Database': 'nomad-visa-directory'}  # published anchor kept when the heading was renamed from Directory (rev99p); nothing links to it

def load(name: str):
    path = COPY / name
    text = path.read_text(encoding='utf-8')
    meta = {}
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end < 0:
            raise ValueError(f'{path}: unclosed front matter')
        for line in text[3:end].splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            key, _, val = line.partition(':')
            meta[key.strip()] = val.strip().strip('"').strip("'")
        text = text[end + 4:].lstrip('\n')
    return meta, text


def copy_attr(filename: str, key: str) -> str:
    """Mark a rendered copy node so a later pull can write edits back. Visible wording is unchanged."""
    return ' data-copy="%s"' % html.escape(f'{filename}#{key}', quote=True)


def slug(s: str) -> str:
    s = s.lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s or 'section'


def inline(text: str, href_fn=None) -> str:
    token = re.compile(r'\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*')
    out = []
    pos = 0
    for m in token.finditer(text):
        out.append(html.escape(text[pos:m.start()]))
        if m.group(1) is not None:
            raw = href_fn(m.group(2)) if href_fn else m.group(2)
            href = html.escape(raw, quote=True)
            rel = ' rel="noopener"' if raw.startswith(('http://', 'https://')) else ''
            out.append(f'<a href="{href}"{rel}>{html.escape(m.group(1))}</a>')
        else:
            out.append(f'<strong>{html.escape(m.group(3))}</strong>')
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return ''.join(out)


_LINK_ONLY = re.compile(r'^\[([^\]]+)\]\(([^)]+)\)\s*$')
_COMING_SOON = re.compile(r'^Coming soon\.?\s*$', re.I)


def _parse_list_item(raw: str, works: bool) -> str:
    lines = [ln.strip() for ln in raw.split('\n') if ln.strip()]
    if not lines:
        return ''
    if works:
        first = lines[0]
        # bare title, bold title, or linked title
        if _LINK_ONLY.match(first):
            m = _LINK_ONLY.match(first)
            title = f'<a class="pt" href="{html.escape(m.group(2), quote=True)}">{html.escape(m.group(1))}</a>'
        elif first.startswith('**') and first.endswith('**'):
            title = f'<span class="pt">{html.escape(first[2:-2])}</span>'
        else:
            title = f'<span class="pt">{inline(first)}</span>'
        rest = ''.join(f'<span class="meta">{inline(ln)}</span>' for ln in lines[1:])
        return f'<li>{title}{rest}</li>'
    return '<li>' + '<br>'.join(inline(ln) for ln in lines) + '</li>'


def parse(text: str):
    lines = text.splitlines()
    h1 = ''
    lead = []
    sections = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('# ') and not h1:
            h1 = line[2:].strip()
            i += 1
            continue
        if line.startswith('## '):
            break
        if line.strip():
            lead.append(line.strip())
        i += 1

    current = None
    buf = []

    def flush_buf():
        if current is None or not buf:
            buf.clear()
            return
        # paragraph vs list
        if buf[0].startswith('- '):
            items, item = [], []
            for ln in buf:
                if ln.startswith('- '):
                    if item:
                        items.append('\n'.join(item))
                    item = [ln[2:]]
                else:
                    item.append(ln.lstrip())
            if item:
                items.append('\n'.join(item))
            if current['lists'] and current.get('_tail') == 'list':
                current['lists'][-1].extend(items)
            else:
                current['lists'].append(items)
            current['_tail'] = 'list'
        else:
            for para in buf:
                current['paras'].append(para)
            current['_tail'] = 'para'
        buf.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith('## '):
            flush_buf()
            heading = line[3:].strip()
            current = {'heading': heading, 'id': ANCHOR_KEEP.get(heading, slug(heading)), 'paras': [], 'lists': [], 'cue': None}
            sections.append(current)
            i += 1
            continue
        if current is None:
            i += 1
            continue
        if not line.strip():
            flush_buf()
            i += 1
            continue
        buf.append(line)
        i += 1
    flush_buf()
    return {'h1': h1, 'lead': lead, 'sections': sections}


def take_cues(doc):
    """Last paragraph of a section that is only a markdown link becomes its cue."""
    for sec in doc['sections']:
        if sec['paras'] and _LINK_ONLY.match(sec['paras'][-1]):
            m = _LINK_ONLY.match(sec['paras'][-1])
            sec['cue'] = (m.group(1), m.group(2))
            sec['paras'] = sec['paras'][:-1]
    return doc


def hero(inner: str) -> str:
    return (
        f'<section class="hero"><div class="in">{inner}</div>'
        '<span class="hero-sentinel" aria-hidden="true"></span></section>'
    )


def render_home(start_items: list[str] | None = None, nworks: int = 0, peek: list[dict] | None = None, count_label: str = '', shelf_html: str = '') -> tuple[str, str, str]:
    meta, text = load('home.md')
    doc = take_cues(parse(text))
    opener = [f'<h1{copy_attr("home.md", "h1")}>{html.escape(doc["h1"])}</h1>']
    for n, para in enumerate(doc['lead']):
        cls = ' class="lede"' if n == 0 else ''
        opener.append(f'<p{cls}{copy_attr("home.md", f"lead.{n}")}>{inline(para)}</p>')

    sketches = {
        'index/': (
            'assets/sketches/index.svg', 800, 480,
            'Sketch wireframe of the planned Nomad Countries Index page, not the real site or data.',
        ),
        'nomad-visas/': (
            'assets/sketches/visas.svg', 800, 490,
            'Sketch wireframe of the planned Nomad Visa Database page, not the real site or data.',
        ),
        'relocation-programs/': (
            'assets/sketches/relocation-programs.svg', 800, 492,
            'Sketch wireframe of the planned Relocation Programs page, not the real site or data.',
        ),
    }
    _draft = re.compile(r'^Draft\.?\s*$', re.I)

    lib_feat = ''
    soon, people = [], []
    invite = ''

    peek_html = shelf_html or ''

    def cell_label(html_label: str) -> str:
        if html_label:
            return html_label
        return '<span class="cell-label" aria-hidden="true"></span>'

    for sec in doc['sections']:
        key = sec['heading'].lower()
        indexed = list(enumerate(sec['paras']))
        paras = [p for _, p in indexed]
        status = ''
        if paras and _COMING_SOON.match(paras[0]):
            status = '<p class="cell-label label">Under Construction</p>'
            indexed = indexed[1:]
            paras = paras[1:]
        elif paras and _draft.match(paras[0]):
            status = '<p class="cell-label label">Draft</p>'
            indexed = indexed[1:]
            paras = paras[1:]
        body = ''.join(
            f'<p{copy_attr("home.md", f"sec.{sec["id"]}.p.{n}")}>{inline(p)}</p>'
            for n, p in indexed
        )
        cue, href, label = '', '#', ''
        if sec['cue']:
            label, href = sec['cue']
            cue = f'<span class="go"{copy_attr("home.md", f"sec.{sec["id"]}.cue")}>{html.escape(label)} →</span>'
        heading = html.escape(sec['heading'])
        sid = html.escape(sec['id'])
        href_e = html.escape(href, quote=True)
        title = f'<h2 id="{sid}"{copy_attr("home.md", f"sec.{sec["id"]}.h")}>{heading}</h2>'

        if key in ('contribute', 'add to the commons'):
            invite = (
                f'<section class="home-invite" aria-labelledby="{sid}">'
                f'<div class="in home-grid">'
                f'<div class="span-6 invite-copy">'
                f'<h2 id="{sid}">{heading}</h2>{body}</div>'
                f'<div class="span-6 invite-action">'
                f'<a class="btn" href="{href_e}"{copy_attr("home.md", f"sec.{sec["id"]}.cue")}>{html.escape(label or "Get in Touch")}</a>'
                f'</div></div></section>'
            )
            continue

        if 'whitepaper' in key:
            # Rev21: whitepaper is not on Home. It stays in the nav, at /whitepaper/,
            # and as the featured Start-here card on the library page.
            continue

        if key in ('research library', 'library'):
            # rev51: the library cell's CTA is a coral solid button (no arrow); same label.
            go = (f'<p class="lib-cta"><a class="btn" href="{href_e}"{copy_attr("home.md", f"sec.{sec["id"]}.cue")}>{html.escape(label or "Browse the Library")}</a></p>'
                  if sec['cue'] else '')
            lib_feat = (
                f'<div class="home-cell span-12 home-library">'
                f'{title}<div class="cell-body">{body}{peek_html}</div>{go}</div>'
            )
            continue

        if href in sketches or (status and 'under construction' in status.lower()):
            src, w, h, alt = sketches.get(href, ('', 0, 0, ''))
            thumb = ''
            if src:
                thumb = (
                    f'<figure class="soon-thumb">'
                    f'<img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" '
                    f'width="{w}" height="{h}">'
                    f'</figure>'
                )
            soon.append(
                f'<a class="home-cell span-4 soon-link" href="{href_e}">'
                f'{thumb}{title}{status}<div class="cell-body">{body}</div>{cue}</a>'
            )
            continue

        people.append(
            f'<a class="home-cell span-6 people-link" href="{href_e}">'
            f'{cell_label(status)}{title}<div class="cell-body">{body}</div>{cue}</a>'
        )

    parts = [hero(f'<section class="opener home-grid"><div class="span-12 opener-copy">{"".join(opener)}</div></section>')]
    if lib_feat:
        # rev52: single full-width block (its rev20 partner, the whitepaper cell, left Home in rev21).
        parts.append(
            f'<nav class="home-grid home-research" aria-label="Research">{lib_feat}</nav>'
        )
    if soon:
        parts.append(
            f'<nav class="home-grid home-soon" aria-label="Resources">{"".join(soon)}</nav>'
        )
    if people:
        parts.append(
            f'<nav class="home-grid home-people" aria-label="About and experts">{"".join(people)}</nav>'
        )
    if invite:
        parts.append(invite)
    return meta.get('title', doc['h1']), meta.get('description', ''), ''.join(parts)


def render_about(works_html: str = '') -> tuple[str, str, str]:
    meta, text = load('about.md')
    doc = take_cues(parse(text))
    lead = ''.join(
        f'<p class="lede"{copy_attr("about.md", f"lead.{n}")}>{inline(p)}</p>'
        for n, p in enumerate(doc['lead'])
    )
    profile = hero(
        # rev51: hero-scale version of the Experts portrait treatment (make-about-portrait.py).
        '<div class="profile about-hero">'
        '<div class="portrait-frame"><img src="../assets/lily-about.jpg" alt="Lily Szabo" width="1200" height="1500"></div>'
        f'<div class="profile-copy"><h1{copy_attr("about.md", "h1")}>{html.escape(doc["h1"])}</h1>{lead}'
        '<p class="profile-cta"><a class="btn" href="../contribute/?type=speaking">Get in Touch</a></p></div>'
        '</div>'
    )
    blocks = []
    inserted_works = False
    for sec in doc['sections']:
        if sec['heading'].lower() == 'work with me' and not inserted_works:
            if works_html:
                blocks.append(works_html)
            inserted_works = True
        hid = 'work-with-me' if sec['heading'].lower() == 'work with me' else sec['id']
        heading = html.escape(sec['heading'])
        html_sec = [f'<h2 id="{html.escape(hid)}"{copy_attr("about.md", f"sec.{sec["id"]}.h")}>{heading}</h2>']
        for n, para in enumerate(sec['paras']):
            cls = '' if _LINK_ONLY.match(para) else ' class="measure"'
            html_sec.append(f'<p{cls}{copy_attr("about.md", f"sec.{sec["id"]}.p.{n}")}>{inline(para)}</p>')
        if sec['cue']:
            label, href = sec['cue']
            html_sec.append(f'<p{copy_attr("about.md", f"sec.{sec["id"]}.cue")}>{inline(f"[{label}]({href})")}</p>')
        for items in sec['lists']:
            lis = ''.join(_parse_list_item(it, False) for it in items)
            html_sec.append(f'<ul>{lis}</ul>')
        blocks.append(''.join(html_sec))
    if not inserted_works and works_html:
        blocks.append(works_html)
    return meta.get('title', doc['h1']), meta.get('description', ''), profile+'<article>'+''.join(blocks)+'</article>'

def render_contribute() -> tuple[str, str, str]:
    """First lead paragraph is the complete hero lede; later lead paragraphs start the body."""
    meta, text = load('contribute.md')
    doc = take_cues(parse(text))
    paras = list(doc['lead'])
    hero_line = paras[0] if paras else 'Remote Commons is an open invitation to contribute to research on nomad policy.'
    below = paras[1:]
    head = hero(
        f'<h1{copy_attr("contribute.md", "h1")}>{html.escape(doc["h1"])}</h1>'
        f'<p class="lede"{copy_attr("contribute.md", "lead.0")}>{inline(hero_line)}</p>'
    )
    blocks = [''.join(
        f'<p class="measure"{copy_attr("contribute.md", f"lead.{n}")}>{inline(p)}</p>'
        for n, p in enumerate(below, start=1)
    )]
    for sec in doc['sections']:
        hid = sec['id']
        html_sec = [f'<h2 id="{html.escape(hid)}"{copy_attr("contribute.md", f"sec.{sec["id"]}.h")}>{html.escape(sec["heading"])}</h2>']
        for n, para in enumerate(sec['paras']):
            html_sec.append(f'<p class="measure"{copy_attr("contribute.md", f"sec.{sec["id"]}.p.{n}")}>{inline(para)}</p>')
        if sec['cue']:
            label, href = sec['cue']
            html_sec.append(f'<p{copy_attr("contribute.md", f"sec.{sec["id"]}.cue")}>{inline(f"[{label}]({href})")}</p>')
        blocks.append(''.join(html_sec))
    return meta.get('title', doc['h1']), meta.get('description', ''), head+'<article>'+''.join(blocks)+'</article>'


def render_why(up: str = '../../', byline: str = 'Lily Szabo',
               date_iso: str = '2026-12-04', date_display: str = '4 December 2026',
               author_href: str = '../../about/') -> tuple[str, str, str]:
    """Render the Why essay as an editorial. Markdown copy is not edited;
    relative links written for a root-level page are rebased with up."""
    meta, raw = load('why-remote-commons.md')
    doc = parse(raw)

    def href_fn(href: str) -> str:
        if href.startswith(('http://', 'https://', '/', '#', 'mailto:')):
            return href
        # copy/why-remote-commons.md uses ../… for a one-segment path
        extra = up.count('../') - 1
        return (('../' * extra) + href) if extra > 0 else href

    def inlin(text: str) -> str:
        return inline(text, href_fn=href_fn)

    def cite_inlin(text: str) -> str:
        """Mark source links and the RUNOMI brief mention as citations. Wording unchanged."""
        s = inlin(text)
        s = s.replace('<a href="', '<a class="citation" href="')
        brief = 'a policy brief for the Radboud University Network on Migrant Inclusion (RUNOMI)'
        if brief in s:
            s = s.replace(brief, f'<span class="citation">{brief}</span>', 1)
        return s

    lead = doc['lead'][0] if doc['lead'] else ''
    rest = doc['lead'][1:]
    paras = ''
    for i, p in enumerate(rest):
        # A trailing markdown-only link is a next-step cue, not a citation.
        fn = inlin if (i == len(rest)-1 and p.startswith('[')) else cite_inlin
        paras += f'<p class="measure"{copy_attr("why-remote-commons.md", f"lead.{i+1}")}>{fn(p)}</p>'
    for sec in doc['sections']:
        if sec['heading']:
            paras += f'<h2 id="{html.escape(sec["id"])}"{copy_attr("why-remote-commons.md", f"sec.{sec["id"]}.h")}>{html.escape(sec["heading"])}</h2>'
        for i, para in enumerate(sec['paras']):
            # A closing cue that is only a markdown link is a next-step, not a citation.
            fn = inlin if (i == len(sec['paras'])-1 and para.startswith('[')) else cite_inlin
            paras += f'<p class="measure"{copy_attr("why-remote-commons.md", f"sec.{sec["id"]}.p.{i}")}>{fn(para)}</p>'
    by = (
        f'<p class="by"><a href="{html.escape(author_href, quote=True)}">{html.escape(byline)}</a>'
        f' · <time datetime="{html.escape(date_iso, quote=True)}">{html.escape(date_display)}</time></p>'
    )
    body = (
        '<article>'
        + hero(
            f'<h1{copy_attr("why-remote-commons.md", "h1")}>Why Remote Commons</h1>'
            + by
            + f'<p class="lede"{copy_attr("why-remote-commons.md", "lead.0")}>{inlin(lead)}</p>'
        )
        + f'<div class="wrap">{paras}</div>'
        + '</article>'
    )
    title = meta.get('title') or 'Why Remote Commons · Remote Commons'
    desc = meta.get('description') or lead
    return title, desc, body
