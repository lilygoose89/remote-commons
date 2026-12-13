

# ---- rev85c: country page top (facts tiles + three stage cards) ----
CT_TILES=[('cost','Cost','cost','g'),('climate','Climate','nature','g'),('internet','Internet','internet','i'),
          ('safety','Safety','safety','i'),('healthcare','Health','health','i'),('crowd_size','Nomads','community','c'),
          ('sb_quantity','Startups','entre','e'),('visitor_access','Visa','visafree','p')]
def _ct_w(g,feeds=''):
    ws=[(VNAME[v],VIEWS[v].get(g,0)) for v in VORDER if VIEWS[v].get(g,0)>0]
    if not ws: return feeds+'Shown here and not scored.'
    t='Worth %g of 100 points in %s'%(ws[0][1],ws[0][0])
    rest=['%g in %s'%(w,n) for n,w in ws[1:]]
    if len(rest)==1: t+=' and '+rest[0]
    elif rest: t+=', '+', '.join(rest[:-1])+' and '+rest[-1]
    return feeds+t+'.'
def _ct_rk(x,word):
    m=re.match(r'(\S+) .* of (\d+)$',x.get('rank') or '')
    return '%s %s of %s'%(m.group(1),word,m.group(2)) if m else ''
def _ct_val(k,x):
    s=x.get('show') or ''
    if k=='cost': return '%.1f'%x['num'],'cost of living index, excluding rent, New York = 100',_ct_rk(x,'cheapest')
    if k=='climate':
        n_=x.get('nhq_n'); return '%.1f'%x['val'],'out of 100, average Nomad HQ comfort score'+((' across %d %s'%(n_,'city' if n_==1 else 'cities')) if n_ else ''),''
    if k=='internet': return '%d'%round(x['num']),'Mbps median fixed broadband download',_ct_rk(x,'fastest')
    if k=='safety': return '%.1f'%x['val'],'out of 100, higher is safer',_ct_rk(x,'safest')
    if k=='healthcare': return '%.1f'%x['num'],'health care index, higher is better',_ct_rk(x,'best')
    if k=='crowd_size':
        m=re.match(r'([\d,]+) Here Now',s)
        if m: return _compact(int(m.group(1).replace(',',''))),'remote workers there now (Nomads.com)',''
        m=re.match(r'([\d,]+) Member Visits',s)
        return (_compact(int(m.group(1).replace(',',''))),'member visits logged, no here-now estimate (Nomads.com)','') if m else None
    if k=='sb_quantity':
        m=re.search(r'\(#(\d+)\)',s)
        return ('#'+m.group(1),'worldwide for startup activity (StartupBlink)','') if m else ('%.2f'%x['val'],'startup activity score (StartupBlink)','')
    if k=='visitor_access':
        sh=x.get('share'); md=x.get('med')
        if sh is None: return None
        return '%d%%'%round(sh),'of passports enter visa-free, on arrival or with an ETA',('median stay %d days'%round(md) if md else '')
    return None
def ct_tile(k,lab,g,tg,X):
    x=X.get(k)
    nm=COLDEF.get(k,(lab,''))[0] if 'COLDEF' in globals() else lab
    try: vv=_ct_val(k,x) if x and x.get('ok',True) is not False else None
    except Exception: vv=None
    feeds='Feeds the Community Score. ' if k=='crowd_size' else ('Feeds the Entrepreneurship Score. ' if k=='sb_quantity' else '')
    if not vv:
        return ('<div class="ct-tile t-%s nd" tabindex="0" data-th="%s" data-tl="No data yet." data-tw="%s"><span class="ct-l">%s</span>'
                '<span class="ct-v"><b>No Data</b></span></div>')%(tg,e(nm),e(_ct_w(g,feeds)),lab)
    v,u,cap=vv
    src=x.get('src') or ''
    line=(x.get('show') or '')+(' · '+x['rank'] if x.get('rank') else '')
    return ('<div class="ct-tile t-%s" style="--p:%.2f" tabindex="0" data-th="%s" data-tl="%s" data-tw="%s" data-ts="%s" data-tu="%s" data-tc="%s">'
            '<span class="ct-l">%s</span><span class="ct-v"><b>%s</b></span><span class="ct-c">%s</span>%s</div>')%(
            tg,max(0,min(1,x.get('norm') or 0)),e(nm),e(line),e(_ct_w(g,feeds)),e(srcname(src)) if src else '',e(src),
            dshort((x.get('checked') or UNCHECKED)),lab,e(v),e(u),('<span class="ct-r">%s</span>'%e(cap)) if cap else '')
def ct_top(c,codes,res,names,slugs,C,MOD,M,raw):
    X=raw[c]; sl=slugs[c]
    tiles=''.join(ct_tile(k,l,g,tg,X) for k,l,g,tg in CT_TILES)
    cards=''
    for v in VORDER:
        r=RESV[v][c]; bp=_bar(X,v)
        segs=''.join('<span class="nci-seg s-%s" style="width:%.2f%%"></span>'%(k,bp[t]) for t,k in TAGS4)
        fl=''
        if r.get('gated'): fl='<span class="ct-flag" tabindex="0" data-th="Below Internet Floor" data-tl="Internet speed is under the floor I set for %s, so this country is placed below the ranked list there.">Below Floor</span>'%e(VNAME[v])
        elif r.get('cov',100)<THRESH_: fl='<span class="ct-flag" tabindex="0" data-th="Provisional" data-tl="Not enough of the inputs for %s are sourced yet, so the rank is provisional.">Provisional</span>'%e(VNAME[v])
        cards+=('<a class="ct-stage" href="../#v=%s" data-th="%s" data-tl="%s"><span class="ct-sn">%s%s</span>'
                '<span class="ct-rk"><b>%s</b><i>of 194</i></span><span class="nci-stack ct-bar">%s</span></a>')%(
                v,e(VNAME[v]),e(VSHORT[v]),e(VNAME[v]),fl,ordinal(r['rank']),segs)
    reg=e(C[c].get('region','')) if isinstance(C[c],dict) else ''
    hero=('<section class="hero nci-hero ct-hero"><div class="in"><div><h1>%s</h1><p class="ct-region">%s</p></div>'
          '<p class="nci-back"><a href="../">Back to the Index</a></p></div><span class="hero-sentinel" aria-hidden="true"></span></section>')%(e(names[c]),reg)
    top=('<section class="nci-sec ct-top"><div class="ct-tiles">%s</div><div class="ct-stages">%s</div>%s</section>')%(tiles,cards,grid_legend())
    return hero+top
_country85c=country_body
def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    h=_country85c(c,codes,res,names,slugs,C,MOD,M,raw)
    m=re.search(r'<section class="hero nci-hero nci-chero">.*?</section>',h,re.S)
    return h[:m.start()]+ct_top(c,codes,res,names,slugs,C,MOD,M,raw)+h[m.end():]

# ---- v3: rank line on every tile, matching the breakdown's ranks ----
_CT_RAW=[None]
def _ct_rank3(k,x,raw):
    if k=='climate':
        vals=[float(X['climate']['val']) for X in raw.values() if isinstance(X.get('climate'),dict) and X['climate'].get('val') is not None]
        v=float(x['val']); n=len(vals)
        rank=1+sum(1 for a in vals if a>v); ties=sum(1 for a in vals if a==v)
        return (('%s, shared by %d'%(ordinal(rank),ties)) if ties>1 else '%s of %d'%(ordinal(rank),n), ('%d of %d countries share this result.'%(ties,n)) if ties>1 else '')
    if k=='sb_quantity':
        n=sum(1 for X in raw.values() if isinstance(X.get('sb_quantity'),dict) and re.search(r'\(#\d+\)',X['sb_quantity'].get('show') or ''))
        return (('of %d ranked'%n) if n else 'StartupBlink rank'),''
    if '_cb_pos' not in globals(): return '',''
    _cb_stats(raw)
    ps=_cb_pos(k,x)
    if not ps: return '',''
    cap=ps[1]; n=ps[2]
    if cap.startswith('Shared by '): cap='%s, shared by %d'%(ordinal(ps[3]),ps[4])
    if k=='crowd_size' and 'Visits Only' in (x.get('show') or ''):
        return cap,'Ranked with all %d countries that have Nomads.com crowd data, here-now or visits only, as in the breakdown below.'%n
    if k=='visitor_access':
        return cap,'Ranked on Visitor Access, which combines the passport share and the median stay, as in the breakdown below.'
    return cap,''
_ct_tile3=ct_tile
def ct_tile(k,lab,g,tg,X):
    h=_ct_tile3(k,lab,g,tg,X)
    raw=_CT_RAW[0]
    if raw is None or '<b>No Data</b>' in h: return h
    x=X.get(k)
    if k=='visitor_access':
        m=re.search(r'<span class="ct-r">(median stay \d+ days)</span>',h)
        if m:
            h=h.replace(m.group(0),'',1)
            h=re.sub(r'(<span class="ct-c">)(.*?)(</span>)',lambda mm: mm.group(1)+mm.group(2)+', '+m.group(1)+mm.group(3),h,count=1)
    try: rk,hov=_ct_rank3(k,x,raw)
    except Exception: rk,hov='',''
    if not rk or '<span class="ct-r">' in h: return h
    line='<span class="ct-r">%s</span>'%e(rk)
    if '<span class="ct-r">' in h: h=re.sub(r'<span class="ct-r">.*?</span>',lambda _: line,h,count=1)
    else: h=h[:-6]+line+'</div>'
    if hov: h=re.sub(r'(data-tl="[^"]*)"',lambda mm: mm.group(1)+' '+e(hov)+'"',h,count=1)
    return h
_ct_top3=ct_top
def ct_top(c,codes,res,names,slugs,C,MOD,M,raw):
    _CT_RAW[0]=raw
    try: return _ct_top3(c,codes,res,names,slugs,C,MOD,M,raw)
    finally: _CT_RAW[0]=None
