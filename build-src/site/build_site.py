# Builds the DRAFT Pages preview. Usage: python3 site/build_site.py OUT_DIR  (default ../out). Inputs are all under build-src/.
import csv, json, os, re, html, shutil, sys
from urllib.parse import urlparse
import copymd
_H=os.path.dirname(os.path.abspath(__file__)); R=_H; OUT=os.environ.get('RC_OUT') or (sys.argv[1] if len(sys.argv)>1 else os.path.join(_H,'..','out'))
rows=list(csv.DictReader(open(R+'/library-public-seed.csv',encoding='utf-8')))
def stype(i):
    if i.startswith(('mbo-','owl-labs','flatio','remote-','airbnb','statista','atta','lee-hennigan')): return 'Industry report'
    if i.startswith(('kpmg','ey-','fragomen','dowling')): return 'Advisory / law firm'
    if i.startswith(('oecd','hooper','koskela','plumia-global-standard','andino')): return 'Policy institute'
    if i.startswith(('heydarov','floerke')): return 'Thesis'
    if 'dataset' in i: return 'Dataset'
    if i.startswith(('celik','toivanen','rainoldi-digital-nomads-making','grider-digital-nomad-nation','razavi-global-natives')): return 'Book / chapter'
    return 'Journal article'
def series(i):
    if i.startswith('mbo-'): return 'MBO Partners digital nomad reports'
    if i.startswith('owl-labs'): return 'Owl Labs State of Remote / Hybrid Work'
    return ''
D=[]
for r in rows:
    u=r['free_url'] or r['official_url']
    D.append(dict(id=r['id'],title=r['title'],authors='' if r['id'].startswith('plumia-global-standard') else r['authors'],
      org=r['organization'],year=r['year'],pub=r['pub_date'],official=r['official_url'],free=r['free_url'],access=r['access'],
      topics=[t for t in r['topics'].split(';') if t],checked=r['last_checked'],type=r['type'],places=[p.strip() for p in r['places'].split(';') if p.strip()],series=series(r['id']),
      go=u if r['access']!='not_found' else '',where=urlparse(u).netloc.replace('www.','') if u else ''))
# Home peek keeps the previous four start-here titles (Home design is unchanged).
HOME_PEEK=['oecd-should-oecd-countries-develop-digital-nomad-visas-2022','hooper-benton-future-of-remote-work-mpi-2022',
 'koskela-szabo-digital-nomad-visas-runomi-2024','kc-triandafyllidou-digital-nomad-visas-policy-objectives-2025']
# Catalogue works in the library Must reads shelf (whitepaper is separate and not counted in D).
START=['plumia-global-standard-nomad-visas-2024','koskela-szabo-digital-nomad-visas-runomi-2024',
 'grider-digital-nomad-nation-2025','razavi-global-natives-2023']
assert len(D)==149 and all(any(d['id']==s for d in D) for s in START+HOME_PEEK)
e=lambda s:html.escape(str(s or ''),quote=True)

def cite_plain(cite_html):
    return html.unescape(re.sub(r'<[^>]+>', '', cite_html))
def cite_block(cite_html):
    plain = cite_plain(cite_html)
    return (
        f'<div class="cite-wrap" data-cite="{e(plain)}">'
        f'<p class="cite">{cite_html}</p>'
        f'<button type="button" class="cite-copy">Copy Citation'
        f'<span class="cite-status" aria-live="polite"></span></button></div>'
    )
TYPEL={'Journal article':'Journal Article','Book':'Book','Book chapter':'Book Chapter','Conference paper':'Conference Paper','Report':'Report','Working paper':'Working Paper','Thesis':'Thesis','Essays & articles':'Essays & Articles'}
TAGL={'citizenship':'Citizenship','community-impacts':'Community-Impacts','demographics':'Demographics','destinations':'Destinations','economics':'Economics','legal':'Legal','policy':'Policy','remote-work':'Remote-Work','tax':'Tax','tourism':'Tourism','visas':'Visas'}
AM={'free':'Free','registration':'Free after Sign-Up','paid':'Paid','not_found':'No Copy Found'}
RESOURCES=[('index/','Nomad Countries Index'),('nomad-visas/','Nomad Visa Database'),('relocation-programs/','Relocation Programs'),('experts/','Experts')]
FOOT_NAV=[('library/','Library'),('whitepaper/','Whitepaper')]+RESOURCES+[('about/','About'),('editorials/','Editorials'),('contribute/','Contribute')]
def _nav_link(up,h,t,cur):
    ac=' aria-current="page"' if h==cur else ''
    return f'<a href="{up}{h}"{ac}>{t}</a>'
def nav_wide_html(up,cur):
    parts=[_nav_link(up,'library/','Library',cur),_nav_link(up,'whitepaper/','Whitepaper',cur)]
    current=cur in {h for h,_ in RESOURCES}
    cls=' class="nav-drop is-current"' if current else ' class="nav-drop"'
    items=''.join(_nav_link(up,h,t,cur) for h,t in RESOURCES)
    parts.append(f'<details{cls}><summary>Resources <span class="nav-caret" aria-hidden="true">▾</span></summary><div class="nav-drop-panel">{items}</div></details>')
    parts+=[_nav_link(up,'about/','About',cur),_nav_link(up,'contribute/','Contribute',cur)]
    return ''.join(parts)
def nav_drawer_html(up,cur):
    pre=_nav_link(up,'library/','Library',cur)+_nav_link(up,'whitepaper/','Whitepaper',cur)
    group=('<div class="nav-group" role="group" aria-label="Resources">'
           '<p class="nav-group-label">Resources</p>'
           +''.join(_nav_link(up,h,t,cur) for h,t in RESOURCES)+'</div>')
    post=_nav_link(up,'about/','About',cur)+_nav_link(up,'contribute/','Contribute',cur)
    return pre+group+post
org=lambda o:__import__('re').sub(r'\s*\(.*?\)\s*',' ',o).strip()
FONTS='https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500&family=Instrument+Sans:ital,wght@0,400;0,600;1,400&display=swap'
MARK='<svg class="mk" viewBox="0 0 512 512" aria-hidden="true" focusable="false"><g class="mk-on-dark"><path d="M157.47 337.56L195.51 299.51L152.00 256.00L195.51 212.49L157.47 174.44L24.00 256.00ZM337.56 354.53L299.51 316.49L256.00 360.00L212.49 316.49L174.44 354.53L256.00 488.00ZM354.53 174.44L316.49 212.49L360.00 256.00L316.49 299.51L354.53 337.56L488.00 256.00Z" fill="#f8f5f0" fill-rule="evenodd"/><path d="M174.44 157.47L212.49 195.51L256.00 152.00L299.51 195.51L337.56 157.47L256.00 24.00Z" fill="#fe5f54"/></g><g class="mk-on-light"><path d="M157.47 337.56L195.51 299.51L152.00 256.00L195.51 212.49L157.47 174.44L24.00 256.00ZM337.56 354.53L299.51 316.49L256.00 360.00L212.49 316.49L174.44 354.53L256.00 488.00ZM354.53 174.44L316.49 212.49L360.00 256.00L316.49 299.51L354.53 337.56L488.00 256.00Z" fill="#00272b" fill-rule="evenodd"/><path d="M174.44 157.47L212.49 195.51L256.00 152.00L299.51 195.51L337.56 157.47L256.00 24.00Z" fill="#fe5f54"/></g></svg>'  # rev100a: 01b Solid Star, dark-ground and light-ground versions
SHARE_ICON='''
<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.7 10.6 6.6-3.8M8.7 13.4l6.6 3.8"/></svg>'''
# PDF links open in a new tab (Lily, 4 Dec): applied to every page this builder writes.
_PDF_RE=re.compile(r'(?:\.pdf(?:[?#].*)?$|/article/download/|/article-pdf/|frontiersin\.org/.*/pdf$)', re.I)
def is_pdf(u):
    return bool(_PDF_RE.search(html.unescape(u or '').strip()))
def _pdf_a(m):
    tag=m.group(0)
    h=re.search(r'\shref="([^"]*)"', tag)
    if not h or not is_pdf(h.group(1)) or ' target=' in tag: return tag
    if re.search(r'\srel="', tag):
        tag=re.sub(r'\srel="([^"]*)"', lambda r: ' rel="'+(r.group(1) if 'noopener' in r.group(1).split() else (r.group(1)+' noopener').strip())+'"', tag, count=1)
    else:
        tag=tag[:-1]+' rel="noopener">'
    return tag[:-1]+' target="_blank">'
def pdf_new_tab(s):
    return re.sub(r'<a\s[^>]*>', _pdf_a, s)
ASSET_V='?v=108'  # cache-busting query on the Index stylesheets (rev108); bump when index.css, country.css or tokens.css change
FAVICONS='<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml"><link rel="icon" href="{up}assets/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png" sizes="180x180">'
def page(path,title,desc,body,cur,extra='',canonical=None,head='',refresh=None):
    up='../'*path.count('/')
    nav_w=nav_wide_html(up,cur)
    nav_d=nav_drawer_html(up,cur)
    can=canonical if canonical is not None else 'https://remotecommons.org/'+(path if path else '')
    share=(f'<button type="button" class="share" data-share data-share-url="{e(can)}" data-share-title="{e(title)}" aria-label="Share this page">'
           f'{SHARE_ICON}<span class="share-label">Share</span><span class="share-status" aria-live="polite"></span></button>')
    foot_nav=' · '.join(f'<a href="{up}{h}">{t}</a>' for h,t in FOOT_NAV)
    foot=('<p>Remote Commons is research on digital nomads, remote work and mobility policy. It is not legal or immigration advice.</p>'
          f'<nav aria-label="Footer">{foot_nav}</nav>'
          '<p>© 2026 Lily Szabo</p>')
    doc=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(title)}</title>
{('<meta http-equiv="refresh" content="0; url='+e(refresh)+'">'+chr(10)) if refresh else ''}<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(can)}">
{head}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{e(FONTS)}">
<link rel="stylesheet" href="{up}assets/tokens.css{ASSET_V if path.startswith('index/') else ''}">
<link rel="stylesheet" href="{up}assets/site.css">{FAVICONS.format(up=up)}</head><body>
<a class="skip" href="#main">Skip to Content</a>
<div class="draft"><span><b>DRAFT PREVIEW</b> · Not the live site · Not approved · All wording is draft</span><button type="button" class="draft-edit" data-copy-edit>Edit</button><button type="button" class="draft-save" data-copy-save hidden>Save</button><button type="button" class="draft-cancel" data-copy-cancel hidden>Cancel</button><form class="draft-form" data-copy-form hidden><label>Who wrote this? <input type="text" data-copy-writer name="writer" maxlength="120" autocomplete="name"></label><button type="submit" class="draft-go">Save version</button></form><span class="draft-status" data-copy-status role="status" aria-live="polite"></span></div>
<header class="top"><div class="inner">
<a class="brand" href="{up or "./"}">{MARK}Remote Commons</a>
<div class="tools">
<nav class="nav-wide" aria-label="Main">{nav_w}</nav>
{share}
<details class="nav-drawer">
<summary class="nav-toggle"><span class="nav-toggle-icon" aria-hidden="true"></span><span class="vh">Menu</span></summary>
<nav aria-label="Main">{nav_d}</nav>
</details>
</div>
</div></header>
<main id="main">{body}</main>
<footer><div class="inner">{foot}</div></footer>{extra}
<script src="{up}assets/header.js" defer></script>
<script src="{up}assets/cite.js" defer></script>
<script src="{up}assets/copy-edit.js?v=2" defer></script>
</body></html>'''
    outp=os.path.join(OUT,path,'index.html') if path else os.path.join(OUT,'index.html')
    os.makedirs(os.path.dirname(outp),exist_ok=True)
    open(outp,'w',encoding='utf-8').write(pdf_new_tab(doc))
WP_LIVE='https://remotecommons.org/'
def golink(d,up):
    return f'href="{e(d["go"])}" rel="noopener"' if d['go'] else f'href="{up}library/{d["id"]}/"'
# HOME
def lastnames(a):
    if not a: return ''
    l=[s.strip().split(' ')[-1] for s in a.split(';') if s.strip()]
    return (l[0]+' et al.') if len(l)>2 else ' & '.join(l)
def byl(d):
    return lastnames(d['authors']) or org(d['org'])
def access_chip(d):
    if d['access'] not in AM or d['access']=='free': return ''
    return f'<span class="am {d["access"]}">{AM[d["access"]]}</span>'
def cta_label(d):
    if d['access']=='link':
        return "Go to the Author's Page ↗"
    lab={'paid':'Go to Publisher (Paid)','registration':'Get It (Free after Sign-Up)'}.get(d['access'],'Read the Free Copy')
    return lab+' ↗'
def access_line(d):
    if d['access']=='link':
        return 'Opens at '+e(d['where']) if d.get('where') else ''
    return AM[d['access']]+(', opens at '+e(d['where']) if d['where'] and d['go'] else '')
def work_card(d, href, details=False, extra_class=''):
    chip=access_chip(d)
    foot=chip+(f'<a href="{e(d["id"])}/">Details</a>' if details else '')
    foot=f'<div class="foot">{foot}</div>' if foot else ''
    cls='card'+(f' {extra_class}' if extra_class else '')
    return f'<a class="{cls}" href="{href}"><span class="ty">{e(TYPEL.get(d["type"],d["type"]))}</span><span class="ttl">{e(d["title"])}</span><div class="sub">{e(byl(d))}{(" · "+e(d["year"])) if d["year"] else ""}</div>{foot}</a>'
start_works=[next(x for x in D if x['id']==s) for s in START]
home_peek_works=[next(x for x in D if x['id']==s) for s in HOME_PEEK]
startrows=''.join(work_card(d, f'library/{d["id"]}/') for d in start_works)
def strand_item(d):
    year=(" · "+e(d["year"])) if d["year"] else ""
    return (f'<li><a href="library/{d["id"]}/"><span class="ttl">{e(d["title"])}</span>'
            f'<span class="sub">{e(byl(d))}{year}</span></a></li>')

# WHITEPAPER
DOWNLOAD_NOTE="Enter your email to get the PDF."
page('whitepaper/','The Digital Nomad Visa Whitepaper (2023) · Lily Szabo and Leanna Lee · Remote Commons',
 'The Digital Nomad Visa Whitepaper, December 2023, by Lily Szabo and Leanna Lee: an analysis of digital nomads and remote work visa programs for policymakers and advocates.',
 copymd.hero(
 f'''<div class="pub">
<div class="pubtext">
<h1>The Digital Nomad Visa Whitepaper</h1>
<p class="dek">An analysis of digital nomads and remote work visa programs for policymakers and advocates.</p>
<p class="by">Lily Szabo &amp; Leanna Lee · 2023</p>
<div class="actions"><button type="button" class="btn" data-download-note>Download the Whitepaper</button></div>
<p class="hero-note small" id="download-note" aria-live="polite">{DOWNLOAD_NOTE}</p>
</div>
<img class="cov" src="../assets/whitepaper-cover.jpg" alt="Cover of The Digital Nomad Visa Whitepaper, December 2023" width="735" height="951">
</div>''')+
 f'''
<h2>What It Covers</h2>
<p class="intro">It includes:</p>
<ol class="covers"><li>Demographic information about digital nomads, including their numbers, motivations, movement patterns and subcategories.</li>
<li>History of digital nomadism and trends on the rise.</li><li>A directory and analysis of visas for remote workers.</li>
<li>Policy recommendations and best practices.</li><li>Collected definitions, resources and policy experts on remote work and digital nomads.</li></ol>
<h2>Get the Whitepaper</h2>
<p>The whitepaper is free. For now the download is on the current Remote Commons site, where you enter your name and email and the link is sent to you.</p>
<h2>Cite</h2>
{cite_block("Bruns, L., &amp; Lee, L. (2023, December). <i>The Digital Nomad Visa Whitepaper: An analysis of digital nomads and remote work visa programs for policymakers and advocates</i>. Remote Commons.")}
<p class="small">Related: <a href="../library/">Research Library</a> · <a href="../about/">About the Authors' Work</a></p>''','whitepaper/')
# ABOUT (copy from copy/about.md)
def shelf_card(href, cover, size, title, sub, alt, rel=None):
    w,h=size
    rel_attr=f' rel="{e(rel)}"' if rel else ''
    return (f'<li><a class="shelf-card" href="{e(href)}"{rel_attr}>'
            f'<span class="shelf-cover"><img class="cov" src="{e(cover)}" alt="{e(alt)}" width="{w}" height="{h}"></span>'
            f'<span class="ttl">{e(title)}</span>'
            f'<span class="sub">{sub}</span></a></li>')
MY_WORK_LIVE='''<h2 id="my-work">My Work</h2>
<ul class="work-list">
<li class="work-item">
<div class="work-copy">
<a class="pt" href="../whitepaper/">The Digital Nomad Visa Whitepaper</a>
<p class="meta">With Leanna Lee · Remote Commons · 2023</p>
<p>An analysis of digital nomads and remote work visa programs for policymakers and advocates. The paper argued that there was no such thing as a true digital nomad visa.</p>
<p class="meta"><a href="../whitepaper/">Read the Whitepaper</a></p>
</div>
<a class="work-cover" href="../whitepaper/"><img class="cov" src="../assets/whitepaper-cover.jpg" alt="Cover of The Digital Nomad Visa Whitepaper, December 2023" width="735" height="951"></a>
</li>
<li class="work-item">
<div class="work-copy">
<a class="pt" href="../library/koskela-szabo-digital-nomad-visas-runomi-2024/">‘Digital Nomad Visas’: Critical Gaps in the Management and Facilitation of Transnational Remote Working Mobilities</a>
<p class="meta">Policy brief with Kaisu Koskela · Radboud University Network on Migrant Inclusion (RUNOMI) · 2024</p>
<p>The brief recommended a continuum of three policies covering transnational remote-working mobilities, from short visits through medium and long-term stays.</p>
<p class="meta"><a href="../library/koskela-szabo-digital-nomad-visas-runomi-2024/">Read the Brief</a></p>
</div>
<a class="work-cover" href="../library/koskela-szabo-digital-nomad-visas-runomi-2024/"><img class="cov" src="../assets/covers/koskela-szabo-runomi-2024.jpg" alt="Cover of the RUNOMI policy brief on digital nomad visas, by Kaisu Koskela and Lily Szabo" width="800" height="1035"></a>
</li>
<li class="work-item">
<div class="work-copy">
<a class="pt" href="../assets/talks/nomad-summit-deck.pdf">Becoming a Digital Nomad Won’t Make You Happy</a>
<p class="meta">Nomad Summit · Chiang Mai · January 2025</p>
<p>I argued that becoming a digital nomad might not actually make you happy: the lifestyle is overly romanticized, and the optimization trap does not change that wherever you go, there you are. The way through is to explore, experiment, and then commit.</p>
<p class="meta"><a href="../assets/talks/nomad-summit-deck.pdf">Slides (PDF)</a></p>
</div>
<a class="work-cover" href="../assets/talks/nomad-summit-deck.pdf"><img class="cov" src="../assets/covers/nomad-summit-2025.jpg" alt="Title slide of Becoming a Digital Nomad Won’t Make You Happy, Nomad Summit, Chiang Mai, January 2025" width="600" height="338"></a>
</li>
<li class="work-item">
<div class="work-copy">
<a class="pt" href="../assets/talks/what-nomad-visas-get-wrong-fukuoka.pdf">What Nomad Visas Get Wrong</a>
<p class="meta">Nomad University at Colive Fukuoka · 7 October 2025</p>
<p>My talk was meant to explore how nomads plug into countries&#39; policy objectives. It became a wider argument about what people with unusual freedom of movement are looking for, and what that means for the places they choose.</p>
<p class="meta"><a href="../assets/talks/what-nomad-visas-get-wrong-fukuoka.pdf">Slides (PDF)</a></p>
</div>
<a class="work-cover" href="../assets/talks/what-nomad-visas-get-wrong-fukuoka.pdf"><img class="cov" src="../assets/covers/what-nomad-visas-get-wrong-fukuoka-2025.jpg" alt="Title slide of What Nomad Visas Get Wrong, Nomad University at Colive Fukuoka, 7 October 2025" width="600" height="652"></a>
</li>
<li class="work-item">
<div class="work-copy">
<a class="pt" href="https://open.spotify.com/show/6KGJfBnSkoP2aPlh1vPmpT" rel="noopener">Amagi Village Podcast</a>
<p class="meta">Host · Amagi Life</p>
<p>The Amagi Village Podcast explores how we can redesign the village for the 21st century. Through conversations with innovators, entrepreneurs, and community builders, we document our journey of building a family-friendly eco-village in Koh Phangan, Thailand, with an intentional vision for the future of living, working, and education.</p>
<p class="meta"><a href="https://open.spotify.com/show/6KGJfBnSkoP2aPlh1vPmpT" rel="noopener">Listen on Spotify ↗</a></p>
</div>
<a class="work-cover" href="https://open.spotify.com/show/6KGJfBnSkoP2aPlh1vPmpT" rel="noopener"><img class="cov" src="../assets/covers/amagi-village-podcast.jpg" alt="Cover of the Amagi Village Podcast" width="640" height="360"></a>
</li>
</ul>'''
_about_title,_about_desc,_about_body=copymd.render_about(MY_WORK_LIVE)
page('about/', _about_title, _about_desc, _about_body, 'about/')
# CONTRIBUTE
_c_title,_c_desc,_c_body=copymd.render_contribute()
_c_form=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','contribute-form.html'),encoding='utf-8').read()
if _c_body.endswith('</article>'):
    _c_body=_c_body[:-len('</article>')]+_c_form+'</article>'
else:
    _c_body=_c_body+_c_form
page('contribute/', _c_title, _c_desc, _c_body, 'contribute/',
     extra='<script src="../assets/contribute-form.js" defer></script>')
# EDITORIALS (Why Remote Commons is the first post; quiet link from About)
# The Why markdown copy is not edited; only its URL and byline/date chrome change.
_ed_byline='Lily Szabo'
_ed_date_iso='2026-12-04'
_ed_date_display='4 December 2026'
_w_title,_w_desc,_w_body=copymd.render_why(
    up='../../', byline=_ed_byline, date_iso=_ed_date_iso,
    date_display=_ed_date_display, author_href='../../about/')
_w_ld=json.dumps({
    '@context':'https://schema.org',
    '@type':'BlogPosting',
    'headline':'Why Remote Commons',
    'author':{'@type':'Person','name':'Lily Szabo','url':'https://remotecommons.org/about/'},
    'datePublished':'2026-12-04',
    'publisher':{'@type':'Organization','name':'Remote Commons'},
}, ensure_ascii=False, separators=(',',':'))
page('editorials/why-remote-commons/', _w_title, _w_desc, _w_body, 'editorials/why-remote-commons/',
     head=f'<script type="application/ld+json">{_w_ld}</script>')

_ed_meta,_ed_raw=copymd.load('why-remote-commons.md')
_ed_doc=copymd.parse(_ed_raw)
_ed_h1=_ed_doc.get('h1') or 'Why Remote Commons'
_ed_one=_ed_meta.get('description') or ''
_ed_index=(
    copymd.hero(
        '<h1>Editorials</h1>'
        '<p class="lede">Essays on remote work and what it changes for people and places.</p>'
    )
    +'<article>'
    f'<h2><a href="why-remote-commons/">{html.escape(_ed_h1)}</a></h2>'
    f'<p class="meta"><a href="../about/">{html.escape(_ed_byline)}</a>'
    f' · <time datetime="{html.escape(_ed_date_iso, quote=True)}">{html.escape(_ed_date_display)}</time></p>'
    f'<p class="measure">{html.escape(_ed_one)}</p>'
    +'</article>'
)
page('editorials/', 'Editorials · Remote Commons',
     'Essays on remote work and what it changes for people and places.',
     _ed_index, 'editorials/')

# Drop the retired root path so a stale preview folder cannot linger.
shutil.rmtree(os.path.join(OUT,'why-remote-commons'), ignore_errors=True)


# COMING-SOON PAGES (Index content otherwise frozen until Sat 12 Dec 2026; no ranking, no figures)
def coming_soon_body(md_name, sketch_name, related=None):
    """First lead paragraph is the complete hero lede; later lead paragraphs start the body. Never split a paragraph across hero and body."""
    here=os.path.dirname(os.path.abspath(__file__))
    meta, raw=copymd.load(md_name)
    doc=copymd.parse(raw)
    leads=list(doc['lead'])
    hero_lead=leads[0] if leads else ''
    below=leads[1:]
    paras=''.join(f'<p class="measure"{copymd.copy_attr(md_name, f"lead.{n}")}>{copymd.inline(p)}</p>' for n,p in enumerate(below, start=1))
    svg=open(os.path.join(here,'sketches',sketch_name),encoding='utf-8').read().strip()
    related_html=f'<p class="small">{related}</p>' if related else ''
    body=(copymd.hero(
          f'<h1{copymd.copy_attr(md_name, "h1")}>{html.escape(doc["h1"])}</h1>'
          f'<p class="lede"{copymd.copy_attr(md_name, "lead.0")}>{copymd.inline(hero_lead)}</p>')
          +'<article>'
          f'{paras}'
          f'<figure class="sketch">{svg}</figure>'
          f'{related_html}'
          '</article>')
    return meta.get('title', doc['h1']+' · Remote Commons'), meta.get('description',''), body

# rev72: Nomad Countries Index ported from the 12 Dec 2026 hackathon build (front end only; no backend).
import sys as _sys; _sys.path.insert(0,os.path.join(_H,'..','index')); import nci_port
NCI_PAGES=nci_port.build(page, e, OUT)
import brief_data; _cwd=os.getcwd(); brief_data.build(OUT); os.chdir(_cwd)  # index/brief-data.json from the same numbers as data.json
# static, hand-written files the pages load (site CSS and JS, favicons, brief panel, expert photos): copied as they are
for _r,_d,_fs in os.walk(os.path.join(_H,'static')):
    for _f in _fs:
        _s=os.path.join(_r,_f); _t=os.path.join(OUT,os.path.relpath(_s,os.path.join(_H,'static'))); os.makedirs(os.path.dirname(_t),exist_ok=True); shutil.copy2(_s,_t)
_t,_d,_b=coming_soon_body('visas.md','visas.svg')
page('nomad-visas/',_t,_d,_b,'nomad-visas/')
_t,_d,_b=coming_soon_body('relocation-programs.md','relocation-programs.svg')
page('relocation-programs/',_t,_d,_b,'relocation-programs/')
# EXPERT DIRECTORY (draft listings from experts.csv; permission still pending)
HERE=os.path.dirname(os.path.abspath(__file__))
ex_rows=list(csv.DictReader(open(os.path.join(HERE,'experts.csv'),encoding='utf-8')))
def initials_of(r):
    if (r.get('initials') or '').strip(): return r['initials'].strip()
    return ''.join(p[0] for p in (r.get('name','') or '').split() if p)[:2].upper()
def first_sentences(text,n=2):
    text=(text or '').strip()
    if not text: return ''
    parts=__import__('re').split(r'(?<=[.!?])\s+', text)
    return ' '.join(parts[:n]).strip()
# Shared expert-directory tag vocabulary. Expertise tags must come from this set only.
EXPERTISE_VOCAB=('Nomad Visas','Remote Work','Policy','Community','Hiring','Destinations')
def split_tags(val):
    return [t.strip() for t in (val or '').split(';') if t.strip()]
experts=[]
for r in ex_rows:
    expertise=split_tags(r.get('expertise'))
    geography=split_tags(r.get('geography'))
    bad=[t for t in expertise if t not in EXPERTISE_VOCAB]
    if bad:
        raise SystemExit('unknown expertise tag %s on %s; allowed: %s'%(bad,r['id'],', '.join(EXPERTISE_VOCAB)))
    if not 1<=len(expertise)<=3:
        raise SystemExit('%s must have 1–3 expertise tags from the shared vocabulary, got %s'%(r['id'],expertise))
    if any(len(t.split())>2 or not t for t in geography):
        raise SystemExit('%s geography tags must be 1–2 words each, got %s'%(r['id'],geography))
    def person_key(n):
        return __import__('re').sub(r',?\s*PhD\.?$','',n or '',flags=__import__('re').I).strip().lower()
    key=person_key(r['name'])
    works=[d for d in D if key in {person_key(a) for a in (d.get('authors') or '').split(';') if a.strip()}]
    come=[t.strip() for t in (r.get('topics') or '').split(';') if t.strip()]
    # Lily's card links to About rather than repeating a bio or come-to list.
    about_profile=(r['id']=='lily-szabo')
    if about_profile:
        if come or (r.get('intro') or '').strip():
            raise SystemExit('lily-szabo must not duplicate About copy in intro or come-to items')
    elif not 2<=len(come)<=3:
        raise SystemExit('%s must have 2–3 come-to items, got %s'%(r['id'],come))
    experts.append(dict(id=r['id'],name=r['name'],role=(r.get('role') or ''),location=(r.get('location') or '').strip(),
      intro=(r.get('intro') or '').strip(),expertise=expertise,geography=geography,come=come,
      url=(r.get('url') or '').strip(),url_label=(r.get('url_label') or '').strip() or 'Profile',
      url2=(r.get('url2') or '').strip(),url2_label=(r.get('url2_label') or '').strip() or 'Site',
      photo=(r.get('photo') or '').strip(),initials=initials_of(r),
      listed=(r.get('listed') or '').strip().lower() in ('yes','true','1','y'),works=works,
      profile_href='../about/#work-with-me' if about_profile else ''))
def expert_card(x):
    alt=e(x['name'])
    if x['photo']:
        face='<div class="frame"><img class="portrait" src="../assets/'+e(x['photo'])+'" alt="'+alt+'"></div>'
    else:
        face='<div class="frame"><span class="initials" aria-hidden="true">'+e(x['initials'])+'</span></div>'
    tags=(''.join('<span class="tag">'+e(t)+'</span>' for t in x['expertise'])
         +''.join('<span class="tag geo">'+e(t)+'</span>' for t in x['geography']))
    links=[]
    if x.get('profile_href'):
        links.append('<a href="'+e(x['profile_href'])+'">'+e(x.get('url_label') or 'Work with Me')+'</a>')
    else:
        if x['url']:
            links.append('<a href="'+e(x['url'])+'" rel="noopener">'+e(x['url_label'])+' ↗</a>')
        if x.get('url2'):
            links.append('<a href="'+e(x['url2'])+'" rel="noopener">'+e(x['url2_label'])+' ↗</a>')
    if x.get('works'):
        if len(x['works'])==1:
            links.append('<a href="../library/'+e(x['works'][0]['id'])+'/">'+('My Work' if x.get('profile_href') else 'Their Work')+' in the Library</a>')
        else:
            links.append('<a href="../library/">'+('My Work' if x.get('profile_href') else 'Their Work')+' in the Library</a>')
    link=''.join(links) if links else '<span class="meta">Profile link to come</span>'
    note=''  # do not show internal permission process on the public page
    # Home city/country is kept in experts.csv notes only. Geography tags are regions of expertise, not residence.
    loc=''
    role='<p class="role">'+e(x['role'])+'</p>\n' if x['role'] else ''
    # Lily's longer profile lives on About; do not repeat it on the card.
    bio='<p class="bio">'+e(x['intro'])+'</p>\n' if x['intro'] and not x.get('profile_href') else ''
    come=('<p class="label come">Come to Them For</p>\n<ul class="come-for">'+''.join('<li>'+e(t)+'</li>' for t in x['come'])+'</ul>\n') if x.get('come') and not x.get('profile_href') else ''
    tagrow=('<p class="topics">'+tags+'</p>\n') if tags else ''
    if x.get('profile_href'):
        details=('<p class="details-wrap"><a class="btn details-btn" href="'+e(x['profile_href'])+'">See Details</a></p>\n')
    else:
        details=('<p class="details-wrap"><button type="button" class="btn details-btn" data-expert-open aria-haspopup="dialog">See Details</button></p>\n')
    return ('<article class="card person">\n'
      +face+
      '<div class="copy">\n'
      '<h2 class="ttl">'+e(x['name'])+'</h2>\n'
      +tagrow+role+details+loc+bio+come+
      '<div class="foot">'+link+'</div>\n'
      +note+'</div></article>')
_ex_cards=''.join(expert_card(x) for x in experts)
_ex_meta,_ex_raw=copymd.load('experts.md')
_ex_doc=copymd.parse(_ex_raw)
_ex_leads=list(_ex_doc['lead'])
_ex_hero=copymd.hero(
 f'<h1{copymd.copy_attr("experts.md", "h1")}>{html.escape(_ex_doc["h1"])}</h1>\n'
 +(f'<p class="lede"{copymd.copy_attr("experts.md", "lead.0")}>{copymd.inline(_ex_leads[0])}</p>\n' if _ex_leads else '')
)
_ex_below=''
for _ex_i,_ex_rest in enumerate(_ex_leads[1:], start=1):
    _ex_below+=f'<p class="small"{copymd.copy_attr("experts.md", f"lead.{_ex_i}")}>{copymd.inline(_ex_rest)}</p>\n'
page('experts/',_ex_meta.get('title','Experts · Remote Commons'),
 _ex_meta.get('description','A directory of researchers, policy practitioners and consultants in remote work, listed so you can find and hire them.'),
 _ex_hero+_ex_below+'<div class="grid experts">'+_ex_cards+'</div>\n'
 ,'experts/',
     extra='<script src="../assets/experts.js" defer></script>',
     head='<script>document.documentElement.classList.add("js");</script>')

# LIBRARY index (static list for no-JS + crawlers, enhanced by JS)
org=lambda o:__import__('re').sub(r'\s*\(.*?\)\s*',' ',o).strip()
def access_note(d):
    if d['access'] not in AM or d['access']=='free': return ''
    return ' · '+AM[d['access']]
def byline(d):
    return e(byl(d))+((' · '+e(d['year'])) if d.get('year') else '')
# Cover pixel sizes from the generated thumbs (whitepaper is the existing asset).
WP_COV=('../assets/whitepaper-cover.jpg', (735,951))
MUST=[
    shelf_card('../whitepaper/', WP_COV[0], WP_COV[1],
               'The Digital Nomad Visa Whitepaper', 'Bruns &amp; Lee · 2023',
               'Cover of The Digital Nomad Visa Whitepaper'),
]
_shelf_meta={
    'plumia-global-standard-nomad-visas-2024':
        ('../assets/covers/plumia-global-standard-2025.jpg', (800,1131),
         'Cover of Shaping a Global Standard for Digital Nomad Visas'),
    'koskela-szabo-digital-nomad-visas-runomi-2024':
        ('../assets/covers/koskela-szabo-runomi-2024.jpg', (800,1035),
         'Cover of the RUNOMI policy brief on digital nomad visas, by Kaisu Koskela and Lily Szabo'),
    'grider-digital-nomad-nation-2025':
        ('../assets/covers/grider-digital-nomad-nation-2025.jpg', (749,1200),
         'Cover of Digital Nomad Nation: The Rise of a Borderless Generation'),
    'razavi-global-natives-2023':
        ('../assets/covers/razavi-global-natives-2023.jpg', (749,1200),
         'Cover of Global Natives: How Digital Nomads Will Shape the Future of Work, Travel, Innovation & Migration'),
}
for _id in START:
    _d=next(x for x in D if x['id']==_id)
    _cov,_size,_alt=_shelf_meta[_id]
    MUST.append(shelf_card(f'{_d["id"]}/', _cov, _size, _d['title'], byline(_d), _alt))
lib_must=''.join(MUST)
# Home uses the same must-read covers, with paths from the site root.
_home_must=shelf_card(
    'whitepaper/', 'assets/whitepaper-cover.jpg', WP_COV[1],
    'The Digital Nomad Visa Whitepaper', 'Bruns &amp; Lee · 2023',
    'Cover of The Digital Nomad Visa Whitepaper')
# Three covers fill the Home span-6 cell on desktop without clipping or scroll.
for _id in START[:2]:
    _d=next(x for x in D if x['id']==_id)
    _cov,_size,_alt=_shelf_meta[_id]
    _home_must+=shelf_card(f'library/{_d["id"]}/', _cov[3:] if _cov.startswith('../') else _cov, _size, _d['title'], byline(_d), _alt)
_home_title,_home_desc,_home_body=copymd.render_home(shelf_html='<ul class="shelf">'+_home_must+'</ul>')
page('', _home_title, _home_desc, _home_body, '')
other=[d for d in sorted(D,key=lambda d:(-int(d['year'] or 0), d['title'])) if d['id'] not in START]
static='<ul class="static-list">'+''.join(f'<li><a href="{d["id"]}/">{e(d["title"])}</a> <span class="small">{e(org(d["org"]))}, {e(d["year"])}{access_note(d)}</span></li>' for d in other)+'</ul>'
open(OUT+'/assets/library-data.js','w',encoding='utf-8').write('window.RC_DATA='+json.dumps(D,ensure_ascii=False)+';\nwindow.RC_START='+json.dumps(START)+';\n')
page('library/','Digital Nomad and Remote Work Research Library · Remote Commons',
 'Find the evidence behind the debate on digital nomads, remote work and visa policy, and get up to speed fast with the must reads.',
 copymd.hero(
 f'''<h1>Research Library</h1>
<p class="lede">Find the evidence behind the debate on digital nomads, remote work and the policy around them. Start with the must reads to get up to speed fast.</p>''')+
 f'''<section class="must-reads" id="start" aria-labelledby="mr"><h2 id="mr">Must Reads</h2><ul class="shelf">{lib_must}</ul></section>
<div class="bar" id="bar"></div>
<div id="out"><h2 class="allh">All Other Works <span>{len(other)} more · {len(D)+1} works</span></h2>{static}</div>
<section class="lib-invite" aria-labelledby="join-conversation">
<h2 id="join-conversation">Join the Conversation</h2>
<p class="measure">For new papers, calls for papers and discussion as they happen, I recommend Researchers and Scholars of Digital Nomadism, a LinkedIn group run by Kaisu Koskela.</p>
<p><a class="btn" href="https://www.linkedin.com/groups/9273034" rel="noopener" target="_blank">Ask to Join</a></p>
</section>''','library/',
 '<div class="scrim"></div><aside class="panel" id="panel" aria-label="Series"></aside><script src="../assets/library-data.js"></script><script src="../assets/library.js"></script>')
# per-work pages
# KPMG tracker: Oct 2023, Nov 2024 and 17 Jul 2026 editions folded into the newest edition's entry (Lily, 12 Dec 2026).
KPMG_ID='kpmg-digital-nomad-remote-work-visa-options-2026'
KPMG_EDITIONS=[
 ('17 July 2026',58,'https://assets.kpmg.com/content/dam/kpmgsites/xx/pdf/2022/09/GMS-DigitalNomad-RemoteWork-TrackerMap.pdf',''),
 ('November 2024',53,'https://assets.kpmg.com/content/dam/kpmg/xx/pdf/2022/09/GMS-DigitalNomad-RemoteWork-TrackerMap.pdf','kpmg-digital-nomad-remote-work-visa-options-2024'),
 ('October 2023',49,'https://assets.kpmg.com/content/dam/kpmgsites/lv/pdf/2023/GMS-DigitalNomad-RemoteWork-TrackerMap.pdf.coredownload.pdf','kpmg-digital-nomad-remote-work-visa-options-2023'),
]
for d in D:
    au=', '.join(a.strip() for a in d['authors'].split(';') if a.strip())
    a=[x.strip() for x in d['authors'].split(';') if x.strip()]
    an=[n.split(' ')[-1]+', '+' '.join(p[0]+'.' for p in n.split(' ')[:-1]) for n in a]
    ed=' (2nd ed.)' if d['id']=='razavi-global-natives-2023' else ''
    cite=(', '.join(an[:-1])+', &amp; '+an[-1] if len(an)>1 else (an[0] if an else e(org(d['org']))))+f" ({e(d['year'] or 'n.d.')}). {e(d['title'])}{ed}. {e(org(d['org']))}. {e(d['official'] or d['go'])}"
    typeline=' · '.join(x for x in (TYPEL.get(d.get('type'),d.get('type')), d.get('year')) if x)
    line=' · '.join(x for x in (au, org(d['org']), typeline) if x)
    lab=cta_label(d)
    cta=(f'<p><a class="btn" href="{e(d["go"])}" rel="noopener">{lab}</a></p>' if d['go']
         else '<p class="small">No public copy found yet.</p>')
    pub_btn=(f'<p><a class="btn2" href="{e(d["official"])}" rel="noopener">Publisher Record ↗</a></p>'
             if d['free'] and d['official'] else '')
    body=copymd.hero(
        f'''<h1>{e(d['title'])}</h1>
<p class="lede">{e(line)}</p>
{cta}''')+f'''{pub_btn}
<dl class="kv"><dt>Organisation</dt><dd>{e(d['org'])}</dd><dt>Published</dt><dd>{e(d['pub'] or d['year'] or '–')}</dd>{'<dt>Edition</dt><dd>2nd ed.</dd>' if d['id']=='razavi-global-natives-2023' else ''}{('<dt>Editions</dt><dd>'+'<br>'.join(f'<a href="{e(u)}" rel="noopener" target="_blank">{e(lab)} ↗</a> · {n} countries' for lab,n,u,_old in KPMG_EDITIONS)+'</dd>') if d['id']==KPMG_ID else ''}<dt>Type</dt><dd>{e(TYPEL.get(d['type'],d['type']))}</dd>
<dt>Access</dt><dd>{access_line(d)}</dd>{f"<dt>Series</dt><dd>{e(d['series'])}</dd>" if d['series'] else ''}<dt>Last Checked</dt><dd>{e(d['checked'])}</dd></dl>
<h2>Topics</h2><p>{''.join(f'<span class="tag">{e(TAGL.get(t,t))}</span>' for t in d['topics'])}</p>
<h2>Cite</h2>{cite_block(cite)}'''
    accdesc=access_line(d) if d['access']=='link' else AM[d['access']]
    desc=f"{d['title']} ({d['year']}), {au or org(d['org'])}. {accdesc}. In the Remote Commons research library."
    page(f"library/{d['id']}/",f"{d['title']} ({d['year']}) · Remote Commons library",desc[:300],body,None)
for _old in ('kpmg-digital-nomad-remote-work-visa-options-2023','kpmg-digital-nomad-remote-work-visa-options-2024'):
    _to='https://remotecommons.org/library/'+KPMG_ID+'/'
    _dir=os.path.join(OUT,'library',_old); os.makedirs(_dir,exist_ok=True)
    open(os.path.join(_dir,'index.html'),'w',encoding='utf-8').write(
      '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
      '<meta name="robots" content="noindex, nofollow">\n'
      f'<meta http-equiv="refresh" content="0; url=../{KPMG_ID}/">\n'
      f'<link rel="canonical" href="{_to}">\n'
      '<title>Digital Nomad and Remote Work visa options · KPMG · Remote Commons library</title>\n'
      f'<script>location.replace("../{KPMG_ID}/"+location.search+location.hash);</script>\n'
      +FAVICONS.format(up='../../')+f'</head><body><p>This edition is now part of <a href="../{KPMG_ID}/">Digital Nomad and Remote Work visa options (KPMG)</a>.</p></body></html>\n')
open(OUT+'/robots.txt','w').write('# DRAFT preview: do not index\nUser-agent: *\nDisallow: /\n')
open(OUT+'/.nojekyll','w').write('')
sk_out=os.path.join(OUT,'assets','sketches')
os.makedirs(sk_out, exist_ok=True)
# Bake token colours into <img> copies: CSS variables (esp. --white) do not
# resolve in SVG-as-image, and an invalid fill falls back to black.
_bake = (
    ('var(--white, #ffffff)', '#ffffff'),
    ('var(--white)', '#ffffff'),
    ('var(--ink, #00272b)', '#00272b'),
    ('var(--ink)', '#00272b'),
    ('var(--parchment, #f8f5f0)', '#f8f5f0'),
    ('var(--parchment)', '#f8f5f0'),
    ('var(--coral, #fe5f54)', '#fe5f54'),
    ('var(--coral)', '#fe5f54'),
)
for fn in ('index.svg','visas.svg','relocation-programs.svg'):
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sketches',fn),encoding='utf-8').read()
    for a,b in _bake:
        src=src.replace(a,b)
    src=src.replace('background:#ffffff', 'background:#ffffff').replace(
        'style="--ink:#00272b;--parchment:#f8f5f0;--coral:#fe5f54;--white:#ffffff;background:var(--white, #ffffff)"',
        'style="background:#ffffff"')
    open(os.path.join(sk_out,fn),'w',encoding='utf-8').write(src)
cov_out=os.path.join(OUT,'assets','covers')
os.makedirs(cov_out, exist_ok=True)
_cov_src=os.path.join(os.path.dirname(os.path.abspath(__file__)),'covers')
for fn in ('plumia-global-standard-2025.jpg','koskela-szabo-runomi-2024.jpg',
           'grider-digital-nomad-nation-2025.jpg','razavi-global-natives-2023.jpg'):
    src=os.path.join(_cov_src,fn)
    if not os.path.isfile(src):
        raise SystemExit('missing must-read cover: '+src)
    shutil.copy2(src, os.path.join(cov_out,fn))
for fn in ('nomad-summit-2025.jpg','what-nomad-visas-get-wrong-fukuoka-2025.jpg','amagi-village-podcast.jpg'):
    src=os.path.join(_cov_src,fn)
    if not os.path.isfile(src):
        raise SystemExit('missing work cover: '+src)
    shutil.copy2(src, os.path.join(cov_out,fn))
TALKS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'talks')
os.makedirs(os.path.join(OUT,'assets','talks'),exist_ok=True)
for fn in ('nomad-summit-deck.pdf','what-nomad-visas-get-wrong-fukuoka.pdf'):
    src=os.path.join(TALKS,fn)
    if not os.path.isfile(src):
        print('note: talk deck not in build-src (kept out of git); the published copy in assets/talks is left as is: '+fn)
        continue
    shutil.copy2(src, os.path.join(OUT,'assets','talks',fn))

# Machine layer (preview remains noindex; robots.txt unchanged)
def lib_row(r):
    return dict(id=r['id'],title=r['title'],authors=r['authors'],organization=r['organization'],
      year=r['year'],pub_date=r['pub_date'],official_url=r['official_url'],free_url=r['free_url'],
      access=r['access'],topics=r['topics'],type=r['type'],places=r['places'],last_checked=r['last_checked'])
open(os.path.join(OUT,'library.json'),'w',encoding='utf-8').write(json.dumps([lib_row(r) for r in rows],ensure_ascii=False,indent=2)+'\n')
with open(os.path.join(OUT,'library.csv'),'w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f, fieldnames=['id','title','authors','organization','year','pub_date','official_url','free_url','access','topics','type','places','last_checked'])
    w.writeheader()
    for r in rows: w.writerow(lib_row(r))
pages=['/','/whitepaper/','/library/','/about/','/editorials/','/editorials/why-remote-commons/','/contribute/','/nomad-visas/','/relocation-programs/','/experts/']+NCI_PAGES+['/library/%s/'%d['id'] for d in D]
pages=[u for u in pages if u!='/index/methodology/']  # a redirect to /index/#methodology since rev99r, so not listed
open(os.path.join(OUT,'sitemap.xml'),'w',encoding='utf-8').write(
  '<?xml version="1.0" encoding="UTF-8"?>\n'
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  +''.join('  <url><loc>https://remotecommons.org%s</loc></url>\n'%u for u in pages)
  +'</urlset>\n')
open(os.path.join(OUT,'llms.txt'),'w',encoding='utf-8').write(
"""# Remote Commons

Remote Commons is a free, open research library on digital nomads, remote work and mobility policy. It links to the most open copy of every work. Every figure carries a source and a last-checked date. This is research, not legal, tax or immigration advice.

This preview is marked noindex, nofollow, and robots.txt disallows crawling. The files below are published so people and AI agents can read the collection.

## Pages

- / — Home
- /library/ — Research library (filterable in the browser; also works as a static list)
- /whitepaper/ — The Digital Nomad Visa Whitepaper (2023) by Lily Szabo and Leanna Lee. The PDF is not hosted here; download remains on the current Remote Commons site.
- /about/ — Lily Szabo: background, my work, and about the project
- /editorials/ — Editorials
- /editorials/why-remote-commons/ — Why Remote Commons
- /contribute/ — Ways to contribute (data, research, hosting a paper, the expert directory, sponsorship, consulting or speaking) and a contact form
- /index/ — Nomad Countries Index: country ranking with adjustable weights (first version, 12 countries)
- /index/{country}/ — One page per country: at a glance, what makes it attractive to nomads, top policy changes, every figure with its source
- /nomad-visas/ — Nomad Visa Database (coming soon)
- /relocation-programs/ — Relocation Programs (coming soon)
- /experts/ — Expert directory (listed under Resources)
- /library/{id}/ — One page per work, with access, source links and last-checked date

## Data

- /library.json — The library catalogue (id, title, authors, organization, year, pub_date, official_url, free_url, access, topics, type, places, last_checked)
- /library.csv — The same catalogue as CSV
- /index/data.json — Nomad Countries Index data: every value with its source, verification and last-checked date, plus weights and method
- /sitemap.xml — Page list
- /llms.txt — This file

Access values: free, registration, paid, not_found, link. link means a page to visit, not classified as free or paid. Works are free to read unless marked otherwise.
""")

print('built',len(D),'works,',len(experts),'experts')

# Page-specific copy kept in site/copy/page-extras.json (hand-added live copy, now part of the build)
_PX=json.load(open(os.path.join(_H,'copy','page-extras.json'),encoding='utf-8'))
for _x in _PX['edits']:
    _p=os.path.join(OUT,_x['page']); _s=open(_p,encoding='utf-8').read()
    if _s.count(_x['find'])!=1: raise SystemExit('page-extras.json: find text matches %d times in %s'%(_s.count(_x['find']),_x['page']))
    _marked='<!--copy:site/copy/page-extras.json#edits.%d.replace-->'%_PX['edits'].index(_x)+_x['replace']+'<!--/copy-->'
    open(_p,'w',encoding='utf-8').write(_s.replace(_x['find'],_marked,1))
