# ---- Codebook presentation (13 Dec 2026): the Index grid, its headers, hovers and sort values come from codebook/columns/*.json ----
# Exec'd by codebook_bridge.py. Nothing here holds column text: labels, hovers, display rules, code meanings and sources are all in the codebook.
import re as _rep
_COLS=CBK['columns']
_GC=sorted([c for c in _COLS.values() if c.get('grid')],key=lambda c:c['grid']['order'])
def _tags(s): return _rep.sub(r'<[^>]+>','',s)
def _fmtnum(n): return ('%g'%n)
def _steps_text(col):
    by={}
    for m in sorted((col.get('codes') or {}).values(),key=lambda m:(m['points'],m['show'])):
        by.setdefault(m['show'],[]).append(m['meaning'])
    return ', '.join('%s %s'%(s,' or '.join(ms)) for s,ms in by.items())
def _points_text(col):
    seen=[]; 
    for m in sorted((col.get('codes') or {}).values(),key=lambda m:(m['points'],m['show'])):
        t='%s %d'%(m['show'],round(m['points']*100))
        if m['points']>0 and t not in seen: seen.append(t)
    return ', '.join(seen)
def _comm_weights():
    tr=_COLS['comm_score']['transform']; ps=sorted(tr['parts'].items(),key=lambda kv:-kv[1])
    return ', '.join('%s %s%%'%(_COLS[p].get('part_name') or _COLS[p]['full'],format(100*w,'.3g')) for p,w in ps)
def _rt(s,col=None):
    """Fill the {tokens} in codebook text."""
    if not s: return ''
    bf=WALK_BONUS_FROM
    tk={'zero_mbps':_fmtnum(INTERNET_ZERO),'full_mbps':_fmtnum(INTERNET_FULL),'bonus_max':_fmtnum(WALK_BONUS),'bonus_from_pct':_fmtnum(bf*100 if bf<=1 else bf),
        'community_weights':_comm_weights() if '{community_weights}' in s else '','steps':_steps_text(col) if col and '{steps}' in s else '','points':_points_text(col) if col and '{points}' in s else ''}
    return _rep.sub(r'\{(\w+)\}',lambda m:tk.get(m.group(1),m.group(0)),s)
def _rnd(d,v):
    if d.get('round')=='half_up': return rnd(v)
    return round(v) if d.get('round') else v
def _mkfmt(col):
    d=col['display']; kind=d['kind']; codes=col.get('codes') or {}
    unit=(' <em>%s</em>'%d['unit']) if d.get('unit') else ''
    def f(x):
        if kind=='fmt':
            v=x.get(d['of'])
            if v is None or x.get('nc') or x.get('show')=='Not Yet Counted': return None
            return (d['fmt']%_rnd(d,v))+unit
        if kind=='crowd':
            if x.get('now'): return '%s <em>now</em>'%_compact(int(x['now']))
            return ('%s <em>visits</em>'%_compact(int(x['visits']))) if x.get('visits') else None
        if kind=='days':
            return ('%d<em>d</em>'%round(x['med'])) if x.get('med') else None
        if kind=='number_or_words':
            for w,m in d['words'].items():
                if x['show'].startswith(w): return e(m['show'])
            return d['fmt']%x['val']
        if kind=='steps':
            return e(codes[x['_raw']]['show'])
        raise ValueError(kind)
    return f
def _detail(col,x):
    k=col['key']; d=col['display']; kind=d['kind']
    if kind=='steps': return ', '+_COLS_meaning(col,x)
    if k=='visa_wp':
        for w,m in d['words'].items():
            if x['show'].startswith(w): return ', '+m['meaning']
        p=short_prog(x.get('prog')); s=(', '+p) if p else ''
        m=_rep.search(r'out of 100\. (.*?)\. Total (-?\d+)( \(shown as 0\))?', x.get('note') or '')
        if m:
            fl=m.group(1).replace(' -',' −'); tot=m.group(2).replace('-','−')
            s+=': '+fl+'. Total '+tot+(', shown as 0' if m.group(3) else '')
        return s
    if k=='crowd_size':
        a=[]
        if x.get('now'): a.append('{:,} here now'.format(int(x['now'])))
        if x.get('visits'): a.append('{:,} member visits'.format(int(x['visits'])))
        if not x.get('now') and x.get('visits'): return ', logged member visits only, no here-now figure'+((', scored %d of 100' % round(float(x['val']))) if x.get('val') is not None else '')
        sc=(', scored %d of 100 from these' % round(float(x['val']))) if x.get('val') is not None else ''
        return (', '+(' and '.join(a) if len(a)<2 else a[0]+' and '+a[1])+sc) if a else ''
    if k=='visitor_access':
        if x.get('share') is None: return ''
        return ', open to %d%% of passports, %s'%(round(x['share']),('median stay %d days'%round(x['med'])) if x.get('med') else 'no median stay stated')
    if k=='english': return ', a place where English is the most common first language, full marks' if x.get('native') else ''
    return ''
def _COLS_meaning(col,x):
    m=(col.get('codes') or {}).get(x.get('_raw'))
    return (m['meaning']+('. '+m['gloss'].rstrip('.') if m.get('gloss') else '')).rstrip('.') if m else ''
class _SafeD(dict):
    def __missing__(self,k): return ''
def _celltip(col,name,x,v,code=None):
    if v is None:
        note=(CBK.get('missing_notes') or {}).get((col['key'],code))
        if note: return '%s \u00b7 %s: \u2014. %s'%(name,col['full'],note)
        return '%s \u00b7 %s: \u2014, %s.'%(name,col['full'],col['text'].get('missing_reason') or 'no data')
    tpl=col['text'].get('cell_hover') or '{country} \u00b7 {full}: {show}.'
    m=_SafeD(x); m.update(country=name,full=col['full'],show=_tags(v),detail=_detail(col,x),meaning=(_COLS_meaning(col,x) if col['display']['kind']=='steps' else ''))
    return _rep.sub(r'\{(\w+)\}',lambda q:str(m[q.group(1)]),tpl)
GRID=[(c['key'],c['label'],c['group'],_mkfmt(c),c['sort']['dir'],c['grid']['role'],c['grid']['cluster']) for c in _GC]
GRIDK={g[0] for g in GRID}
_GCOL={c['key']:c for c in _GC}
SORTX=[(c['key'],c['full'],c['sort']['dir']) for c in _GC]
HSRC85={c['key']:(c['source']['name'],c['source']['url']) for c in _GC}
HSRC85['nature']=HSRC85['climate']
for _c in _COLS.values(): COLDEF[_c['key']]=(_c['full'],_rt(_c['text'].get('header_hover') or _c.get('measures',''),_c))
_COLDEF_HEAD.clear()
def sortval(k,x):
    if x is None: return None
    c=_GCOL.get(k)
    if c is None: return None
    if x.get('nc') or x.get('show')=='Not Yet Counted': return None
    by=c['sort'].get('by','num')
    try:
        if by=='val': return float(x['val']) if x.get('val') is not None else None
        if by=='pct': return round(x['norm']*100,1)
        if by=='points': return float(x['norm']) if x.get('norm') is not None else None
        if by=='days': return float(x['med']) if x.get('med') else None
        return float(x['num']) if x.get('num') is not None else (float(x['norm']) if x.get('norm') is not None else None)
    except (TypeError,ValueError): return None
def grid_head():
    ths=''
    for k,l,g,_f,_d,role,cl in GRID:
        col=_GCOL[k]; t=GKEY[_gtag(g)]
        off='' if (_on(g,'visit') and role!='part') else ' off'
        full,df=COLDEF[k]
        after=_rt(col['text'].get('header_after'),col)
        nowt=' data-nowt="1"' if not col['text'].get('weight_line',True) else ''
        sr=SRC85.get(k,('',''))
        ths+=('<th scope="col" class="f ng-s t-%s%s%s" data-g="%s" data-k="%s" data-full="%s" data-def="%s" data-after="%s"%s data-src="%s" data-surl="%s" data-ck="%s"%s><span class="ng-h"><button type="button" class="ng-hk" data-k="%s" aria-label="%s, sort">%s</button></span></th>'
              %(t,off,' part' if role=='part' else '',g,k,e(full),e(df),e(after),nowt,e(sr[0]),e(sr[1]),e(CK85.get(k,'')),(' data-cl="%s"'%cl) if cl else '',k,e(full),e(col['grid'].get('head_label') or l)))
    return ('<thead><tr><th scope="col" class="g-cn ng-s" data-k="country"><span class="ng-h"><button type="button" class="ng-hk" data-k="country" aria-label="Country, sort">Country</button></span></th>'
            '<th scope="col" class="g-sc ng-s" data-k="" title="Score out of 100 for the view"><span class="ng-h"><button type="button" class="ng-hk is-on" data-k="" aria-label="Score, sort">Score</button></span></th><th scope="col" class="g-bar" title="The bar splits the score by the colours in the key">Mix</th>'+ths+'<th class="g-sp" aria-hidden="true"></th></tr></thead>')
def dense_row(c,r,names,slugs,C,raw,prov):
    X=raw[c]; tds=''
    for k,l,g,fmt,_d,role,cl in GRID:
        col=_GCOL[k]; x=_fact(X,k); v=None
        if x is not None:
            try: v=fmt(x)
            except Exception: v=None
        t=GKEY[_gtag(g)]
        off='' if (_on(g,'visit') and role!='part') else ' off'
        sx=_cellsrc99(X,k)
        p=x.get('norm') if (x is not None and v is not None) else None
        a='class="f t-%s%s%s%s%s" data-g="%s" data-k="%s"%s%s data-tip="%s"'%(t,' nd' if v is None else '',off,' part' if role=='part' else '',_pcls(p) if p is not None else '',g,k,(' data-cl="%s"'%cl) if cl else '',(' data-src="%s" data-surl="%s" data-ck="%s"'%(e(sx[0]),e(sx[1]),e(sx[2]))) if sx else '',e(_celltip(col,names[c],x,v,c) if (x is not None or v is None) else ''))
        tds+=('<td %s><i>\u2014</i></td>'%a if k=='visitor_access' else '<td %s><i role="img" aria-label="No Data">\u2014</i></td>'%a) if v is None else ('<td %s><b>%s</b></td>'%(a,v))
    bp=_bar(X)
    bar='<td class="g-bar"><span class="nci-stack" aria-hidden="true">'+''.join('<span class="nci-seg s-%s w%d"></span>'%(GKEY[t],min(100,round(bp[t]))) for t,_ in TAGS4)+'</span></td>'
    fl='Provisional' if prov else ''
    return ('<tr class="gr%s" data-c="%s" data-r="%s"%s data-href="%s/"><th scope="row" class="g-cn"><a class="g-n" href="%s/">%s</a><small><span class="rg">%s</span><span class="fl">%s</span></small>%s</th>'
            '<td class="g-sc">%s</td>%s%s</tr>')%(
            ' is-prov' if prov else '',c,e(C[c]['region']),' hidden' if r['rank']>20 else '',slugs[c],slugs[c],COUNTRY_BREAK.get(c,e(names[c])),e(C[c]['region']),e(fl),('<wbr><span class="fm" tabindex="0" role="img" aria-label="'+e(fl)+'" data-note="'+e(fl)+'">P</span>' if fl else ''),
            r['score'] if r['score'] is not None else '\u2014',bar,tds+'<td class="g-sp" aria-hidden="true"></td>')
# ---- Methodology below the Index table, generated from the codebook (stage 2, push B) ----
# Sections and their order are in codebook/copy/methodology.json. A column section reads columns/<key>.json text.methodology and
# text.methodology_title; the views, weights table and every {token} come from views.json and the values, so the text and the numbers cannot drift.
_MCOPY=json.load(open(os.path.join(ROOT,'codebook','copy','methodology.json'),encoding='utf-8'))
def _mtokens():
    return {'zero':'%g'%INTERNET_ZERO,'full':'%g'%INTERNET_FULL,'zero_mbps':'%g'%INTERNET_ZERO,'full_mbps':'%g'%INTERNET_FULL,'threshold':'%g'%THRESH_,'n_countries':str(len(CBK['countries'])),
            'english_ef_n':str(sum(1 for r in CBK['values']['english'] if r['show'] and not json.loads(r['extra'] or '{}').get('native'))),
            'english_missing_n':str(len(CBK['countries'])-sum(1 for r in CBK['values']['english'] if r['show'])),
            'walk_n':str(sum(1 for r in CBK['values']['walk'] if r['show'])),'mipex_n':str(sum(1 for r in CBK['values']['mipex_pr'] if r['show']))}
def _mfill(s):
    tk=_mtokens(); return _rep.sub(r'\{(\w+)\}',lambda q:tk.get(q.group(1),q.group(0)),s)
def _copy_mark(key, html):
    return '<!--copy:%s-->%s<!--/copy-->'%(key, html)
def how_html(groups_li,order):
    h=''
    for i,sec in enumerate(_MCOPY['sections']):
        if 'column' in sec:
            t=_COLS[sec['column']]['text']; b=t['methodology']
            title=t.get('methodology_title') or ''
            block=(('<h3>%s</h3>'%title) if title else '')+(b if b.lstrip().startswith('<') else '<p class="measure">%s</p>'%b)
            h+=_copy_mark('codebook/columns/%s.json#text.methodology'%sec['column'], block)
        elif 'source_groups' in sec:
            sid=sec.get('id') or 'sources'
            block='<h3 id="%s">%s</h3>'%(sid,sec['title'])+sec.get('intro','')
            block+='<div class="nci-src-wrap">'
            for grp in sec['source_groups']:
                block+='<section class="nci-src-grp"><h4>%s</h4><div class="nci-src-list">'%grp['title']
                for it in grp['items']:
                    nm=('<a href="%s" rel="noopener">%s</a>'%(it['url'],it['name'])) if it.get('url') else it['name']
                    meta=[]
                    if it.get('feeds'): meta.append('<span><b>Feeds:</b> %s</span>'%it['feeds'])
                    if it.get('cadence'): meta.append('<span><b>Updates:</b> %s</span>'%it['cadence'])
                    if it.get('checked'): meta.append('<span><b>Checked:</b> %s</span>'%it['checked'])
                    block+='<article class="nci-src-item"><div class="nci-src-head"><div class="nci-src-name">%s</div><div class="nci-src-meta">%s</div></div><p class="nci-src-desc">%s</p></article>'%(nm,''.join(meta),it['desc'])
                block+='</div></section>'
            if sec.get('credits'):
                cr=sec['credits']
                block+='<aside class="nci-credits"><h4>%s</h4>%s</aside>'%(cr['title'],cr['html'])
            block+='</div>'+sec.get('after','')
            h+=_copy_mark('codebook/copy/methodology.json#sections.%d'%i, block)
        elif 'sources' in sec:
            block='<h3>%s</h3><ul class="measure nci-src">'%sec['title']+''.join('<li>%s</li>'%s['html'] for s in sec['sources'])+'</ul>'+sec.get('after','')
            h+=_copy_mark('codebook/copy/methodology.json#sections.%d'%i, block)
        elif sec.get('generated')=='views':
            h+='<h2>%s</h2>'%sec['title']+_copy_mark('codebook/copy/methodology.json#sections.%d.html'%i, sec['html'])
            for v in VORDER:
                h+='<h3>%s</h3><p class="measure">%s</p><p class="measure small"><strong>Weights:</strong> %s.</p>'%(VNAME[v],e(VNOTE[v]),e(wlist(v)))+_MCOPY.get('views_after',{}).get(v,'')
        else:
            h+='<h3>%s</h3>'%sec['title']+_copy_mark('codebook/copy/methodology.json#sections.%d.html'%i, sec['html'].replace('{weights_table}',_wtable126()))
    return _ids('<section class="nci-how" id="how">'+_mfill(h)+'</section>')

