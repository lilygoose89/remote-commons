# ---- Index page and grid presentation from rev99q to rev111 (13 Dec 2026), ported into the build ----
# rev99r methodology below the table, rev101 no row-number column and a one-row toolbar (no region filter),
# rev99r one-word Nomads/Startups headers, rev108 tint and bar-width classes (pNN, wNN) instead of inline styles,
# rev111 the Walk bonus shown in the Given part of the bar. Exec'd after rev104_111.py.
def _hu99(x):
    import math
    return int(math.floor(x+0.5))
# rev112: headers back to Community/Entrepreneurship; the Startups sub-column reads Activity
_CLUSTER_LABEL={'comm_score':'Comm.','entre':'Entrep.','sb_quantity':'Activity'}  # rev115 short labels; the accordion chevron is drawn by nci.js
# rev2e462f9e: the Visa cell shows the median stay in days; the header def says so
_COLDEF_HEAD={}
_COLDEF_HEAD['visitor_access']=('Visitor Access','The cell shows the median stay in days allowed for the passports that get a stated number of days. A dash means fewer than three passports have a stated number of days, or there is no data. The score also counts the share of passports that can enter visa-free, on arrival, or with an e-visa or ETA.')
def _on(g,v): return VIEWS[v].get(g,0)>0 or (v=='visit' and g in BONUS_ONLY)
def _visit_bonus_pts(rc):
    s,_cov=score(rc,VIEWS['visit']); base=_score_nobonus(rc,VIEWS['visit'])
    return (s-base) if (s is not None and base is not None) else 0
def _score_nobonus(rc,gw):
    got=av=0.0
    for g in GROUPS:
        if g['k'] in BONUS_ONLY: continue
        w=gw.get(g['k'],0)
        if not w: continue
        ks=avail(rc,g)
        if not ks: continue
        av+=w; got+=w*sum(_q(_snorm(rc[k])) for k in ks)/len(ks)
    return _half_up(100*got/av) if av else None
def _bar(rc,v='visit'):
    got={t:0.0 for t,_ in TAGS4}; av=0.0
    for g in GROUPS:
        if g['k'] in BONUS_ONLY: continue
        w=VIEWS[v].get(g['k'],0)
        if not w: continue
        ks=avail(rc,g)
        if not ks: continue
        av+=w; got[g['tag']]+=w*sum(_snorm(rc[k]) for k in ks)/len(ks)
    if v=='visit' and av: got['Given']+=_visit_bonus_pts(rc)/100.0*av
    return {t:(100*got[t]/av if av else 0.0) for t,_ in TAGS4}
def _cellsrc99(X,k):
    if k=='english' and k in X:
        x=X[k]; return ('Native English-speaking place, full marks' if x.get('native') else 'EF English Proficiency Index 2026',x['src'],_ck85(x))
    if k=='walk' and k in X:
        x=X[k]; return ('UN SDSN Pedestrian Accessibility Indicators',x['src'],_ck85(x))
    if k=='visitor_access' and k in X and X[k].get('th109'):
        x=X[k]; return ('Thai Ministry of Foreign Affairs',x['th109']['src'],_ck85(x))
    return _src85(X,k)
def grid_head():
    ths=''
    for k,l,g,_f,_d,role,cl in GRID:
        t=GKEY[_gtag(g)]
        off='' if (_on(g,'visit') and role!='part') else ' off'
        full,df=_COLDEF_HEAD.get(k,COLDEF[k])  # the table header only; window.NCI keeps COLDEF
        tg=''
        if False:  # rev112: expand controls live in the group band nci.js draws above the headers
            nm=_CLU[cl][0]
            tg='<button type="button" class="ng-tg" data-cl="%s" aria-expanded="false" aria-label="Show %s Inputs" title="Show %s Inputs">\u203a</button>'%(cl,nm,nm)
        ths+=('<th scope="col" class="f ng-s t-%s%s%s" data-g="%s" data-k="%s" data-full="%s" data-def="%s" data-src="%s" data-surl="%s" data-ck="%s"%s><span class="ng-h"><button type="button" class="ng-hk" data-k="%s" aria-label="%s, sort">%s</button>%s</span></th>'
              %(t,off,' part' if role=='part' else '',g,k,e(full),e(df),e(SRC85.get(k,('',''))[0]),e(SRC85.get(k,('',''))[1]),e(CK85.get(k,'')),(' data-cl="%s"'%cl) if cl else '',k,e(full),e(_CLUSTER_LABEL.get(k,l)),tg))
    return ('<thead><tr><th scope="col" class="g-cn ng-s" data-k="country"><span class="ng-h"><button type="button" class="ng-hk" data-k="country" aria-label="Country, sort">Country</button></span></th>'
            '<th scope="col" class="g-sc ng-s" data-k="" title="Score out of 100 for the view"><span class="ng-h"><button type="button" class="ng-hk is-on" data-k="" aria-label="Score, sort">Score</button></span></th><th scope="col" class="g-bar" title="The bar splits the score by the colours in the key">Mix</th>'+ths+'<th class="g-sp" aria-hidden="true"></th></tr></thead>')
def _pcls(p): return ' p%d'%round(float('%.2f'%max(0.0,min(1.0,p)))*100)
def dense_row(c,r,names,slugs,C,raw,prov):
    X=raw[c]; tds=''
    for k,l,g,fmt,_d,role,cl in GRID:
        x=_fact(X,k); v=None
        if x is not None:
            try: v=fmt(x)
            except Exception: v=None
        if k=='visitor_access': v=('%d<em>d</em>'%round(x['med'])) if (x is not None and x.get('med')) else None
        t=GKEY[_gtag(g)]
        off='' if (_on(g,'visit') and role!='part') else ' off'
        sx=_cellsrc99(X,k)
        p=x.get('norm') if (x is not None and v is not None) else None
        a='class="f t-%s%s%s%s%s" data-g="%s" data-k="%s"%s%s'%(t,' nd' if v is None else '',off,' part' if role=='part' else '',_pcls(p) if p is not None else '',g,k,(' data-cl="%s"'%cl) if cl else '',(' data-src="%s" data-surl="%s" data-ck="%s"'%(e(sx[0]),e(sx[1]),e(sx[2]))) if sx else '')
        if k=='climate' and v is not None and x.get('nhq_n'): a+=' data-mean="average of %d %s"'%(x['nhq_n'],'city' if x['nhq_n']==1 else 'cities')  # 13 Dec 2026 Nomad HQ climate
        if k=='tax_cat' and v is not None: a+=' data-mean="%s"'%e(_TAXSTEP[_TAX.get(x['show'],x['show'])][1])  # ROR-143
        tds+=('<td %s><i>\u2014</i></td>'%a if k=='visitor_access' else '<td %s><i role="img" aria-label="No Data">\u2014</i></td>'%a) if v is None else ('<td %s><b>%s</b></td>'%(a,v))
    bp=_bar(X)  # row bars use Python round (half to even), as regenerated in 54f42f0f
    bar='<td class="g-bar"><span class="nci-stack" aria-hidden="true">'+''.join('<span class="nci-seg s-%s w%d"></span>'%(GKEY[t],min(100,round(bp[t]))) for t,_ in TAGS4)+'</span></td>'
    fl=' \u00b7 '.join(x for x in (('Provisional' if prov else ''),('Below Internet Floor' if r.get('gated') else '')) if x)
    return ('<tr class="gr%s" data-c="%s" data-r="%s"%s data-href="%s/"><th scope="row" class="g-cn"><a class="g-n" href="%s/">%s</a><small><span class="rg">%s</span><span class="fl">%s</span></small>%s</th>'
            '<td class="g-sc">%s</td>%s%s</tr>')%(
            (' is-prov' if prov else '')+(' is-gated' if r.get('gated') else ''),c,e(C[c]['region']),' hidden' if r['rank']>20 else '',slugs[c],slugs[c],COUNTRY_BREAK.get(c,e(names[c])),e(C[c]['region']),e(fl),('<wbr><span class="fm" tabindex="0" role="img" aria-label="'+e(fl)+'" data-note="'+e(fl)+'">'+('P' if prov else '')+('!' if r.get('gated') else '')+'</span>' if fl else ''),
            r['score'] if r['score'] is not None else '\u2014',bar,tds+'<td class="g-sp" aria-hidden="true"></td>')
# rev106: chosen line breaks for long names in the Index Country column
COUNTRY_BREAK={}
_COUNTRY_BREAK_NAMES=['Central African|Republic','Bosnia and|Herzegovina','Republic of the|Congo','United Arab|Emirates','Antigua and|Barbuda','Saint Kitts and|Nevis','Trinidad and|Tobago','Dominican|Republic','Papua New|Guinea','Equatorial|Guinea','North|Macedonia']
_wpb99=_wpanel_body
def _wpanel_body():
    return re.sub(r'<span class="nci-seg s-(\w) style="width:([\d.]+)%"></span>'.replace(' style','" style'),lambda m_:'<span class="nci-seg s-%s w%d"></span>'%(m_.group(1),min(100,_hu99(float(m_.group(2))))),_wpb99())
def methodology_html(order):
    h=how_html('',order)
    h=h.replace('<section class="nci-how" id="how"><h2>How This Works</h2>','<section class="nci-how" id="methodology"><h2>Methodology</h2><h2>How This Works</h2>',1)
    return h.replace('href="../data.json"','href="data.json"').replace('href="../../nomad-visas/"','href="../nomad-visas/"')
def index_body(order,res,names,slugs,C,raw):
    global COUNTRY_BREAK
    byname={names[c]:c for c in order}
    COUNTRY_BREAK={byname[n.replace('|',' ')]:e(n.split('|')[0])+'<br>'+e(n.split('|')[1]) for n in _COUNTRY_BREAK_NAMES if n.replace('|',' ') in byname}
    sl=_wpanel_body()
    rows=''.join(dense_row(c,res[c],names,slugs,C,raw,res[c]['cov']<THRESH_) for c in order); N=len(order)
    tabs=''.join('<button type="button" class="nci-mode nci-view%s" data-v="%s" aria-pressed="%s">%s</button>'%(' is-on' if v=='visit' else '',v,'true' if v=='visit' else 'false',VNAME[v]) for v in VORDER)
    return ('<section class="hero nci-hero"><div class="in"><h1>Nomad Countries Index</h1></div><span class="hero-sentinel" aria-hidden="true"></span></section>'
      '<section class="nci-app nci-lead" aria-label="Ranking">'
      '<div class="nci-rank"><div class="nci-primary"><div class="nci-views" role="group" aria-label="Weighting">'+tabs+'<button type="button" class="nci-mode nci-custom" id="nci-adj" aria-expanded="false" aria-pressed="false" aria-controls="nci-wpanel">Set Your Own Weights</button></div>'
      '<label class="nci-fld"><span class="vh">Search</span><input type="search" id="nci-q" placeholder="Search Countries" autocomplete="off" aria-label="Search Countries"></label></div>'
      '<div class="nci-panel nci-rail" id="nci-wpanel" aria-labelledby="sp-h" hidden><div class="nci-wh"><div class="nci-wt"><h2 id="sp-h">Set Your Own Weights</h2><p class="nci-from small" id="nci-from">Starts From Visit</p></div><button type="button" class="nci-x" id="nci-wclose" aria-label="Close Weights">\u00d7</button></div>'
      +sl+
      '<button type="button" class="btn nci-copyb" id="nci-copy">Copy My Ranking Link</button><p class="small" id="nci-msg" aria-live="polite"></p><p class="nci-resetrow"><button type="button" class="nci-reset" id="nci-reset" disabled>Reset to Visit</button></p></div>'
      '<p class="small nci-count" id="nci-count" aria-live="polite">Top 20 of %d countries and territories.</p>'%N+grid_legend()+'<p class="small nci-desknote">The full table is best viewed on desktop.</p>'+
      '<div class="ng-wrap"><table class="nci-tbl" id="nci-tbl"><caption class="vh">Nomad Countries Index, one row per country</caption>'+grid_head()+'<tbody id="nci-list">'+rows+'</tbody></table></div>'
      '<p class="nci-more"><button type="button" class="btn2" id="nci-all">Show All %d</button></p>'%N+
      saveview_invite()+'<p class="small"><strong>Research, not legal, tax or immigration advice.</strong></p></div>'
      '</section>'+methodology_html(order))

# Key order in window.NCI as on the live page since rev104/rev107: English and Walk were appended after the
# existing keys in each country's v and x and in pm, and placed after Climate (nature) in the Stay and Settle weights.
def _nci_order(js):
    NEW=('english','walk')
    def tail(d): return {**{k:v for k,v in d.items() if k not in NEW},**{k:d[k] for k in NEW if k in d}}
    def after_nature(d):
        o={}
        for k,v in d.items():
            if k in NEW: continue
            o[k]=v
            if k=='nature':
                for n in NEW:
                    if n in d: o[n]=d[n]
        return o
    if isinstance(js.get('pm'),dict): js['pm']=tail(js['pm'])
    # The weights panel and hovers in window.NCI keep their published text: the slider for the Stay visa score is
    # labelled Nomad, and Visitor Access keeps its short definition (the table header changes in rev114, rev117 and
    # 2e462f9e were made to the header cells only).
    PANEL={'visa':{'l':'Visa'},'visafree':{'l':'Entry','d':'Share of passports that can enter visa-free, on arrival or with an e-visa, and the median stay in days.'}}
    for k,o in PANEL.items():
        if k in js.get('pm',{}): js['pm'][k].update(o)
    for gm in js.get('gm',{}).values():
        for m in gm.get('m',[]):
            if m.get('k') in PANEL and 'l' in PANEL[m['k']]: m['l']=PANEL[m['k']]['l']
    for sb in (js.get('sb') or {}).values():
        for q in sb.get('p',[]):
            if isinstance(q,dict) and q.get('k')=='visafree' and 'd' in q: q['d']=PANEL['visafree']['d']
    for v in ('stay','settle'):
        if v in js.get('vw',{}): js['vw'][v]=after_nature(js['vw'][v])
    # Singapore's five values added on 13 Dec 2026 (54f42f0f) were appended after the existing keys
    SGNEW=('comm_score','crowd_size','nonstop_destinations','foreign_ownership','bank_account')
    for c in js.get('c',[]):
        for f in ('v','x'):
            if isinstance(c.get(f),dict):
                c[f]=tail(c[f])
                if c.get('c')=='SG': c[f]={**{k:v for k,v in c[f].items() if k not in SGNEW},**{k:c[f][k] for k in SGNEW if k in c[f]}}
    return js
