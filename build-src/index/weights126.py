# ---- Weights from four published sources and the median fill for missing columns (13 Dec 2026) ----
# Exec'd last by rev81.py. Weights live in VIEWS (rev81.py for Stay and Settle, rev104_111.py for Visit); the scoring rule, the
# medians, the methodology text and the data.json notes are here. Scoring rule: score = round(100 x sum(w x value) / sum(w)), where a
# weighted column with no value takes the codebook median, the median of the countries that have the column (OECD/JRC Handbook 2008).
# ---- Four-source weights and the median fill for missing columns (13 Dec 2026) ----
# Exec'd last by rev81.py, before codebook_bridge.py. The weights, the median fill and the scorer live in build-src/codebook/ (views.json,
# codebook.py); this file holds the markup-side pieces: the bar that must include the filled columns, the methodology text for the weights and
# the median fill, and the data.json notes. Medians are CBK['medians'], computed by codebook.compute_medians when the bridge loads the values.
def _med126(): return CBK.get('medians',{})
def _editorial126(): return CBK['views']['weights_source'].get('editorial',{})
def _parts126(rc,gw,only=None):
    got=av=al=0.0; med=_med126()
    for g in GROUPS:
        k=g['k']
        if only and k not in only: continue
        if k in BONUS_ONLY: continue
        w=gw.get(k,0)
        if not w: continue
        ks=avail(rc,g)
        if not ks and k in COVERAGE_OPTIONAL: continue
        al+=w
        if ks: av+=w; v=sum(_q(_snorm(rc[x])) for x in ks)/len(ks)
        else:
            v=med.get(k)
            if v is None: al-=w; continue
        got+=w*v
    return got,av,al
def _score_nobonus(rc,gw):
    got,av,al=_parts126(rc,gw)
    return _half_up(100*got/al) if av else None
def _bar(rc,v='visit'):
    got={t:0.0 for t,_ in TAGS4}; al=0.0; anyd=False
    for g in GROUPS:
        k=g['k']
        if k in BONUS_ONLY: continue
        w=VIEWS[v].get(k,0)
        if not w: continue
        ks=avail(rc,g)
        if not ks and k in COVERAGE_OPTIONAL: continue
        if ks: x=sum(_snorm(rc[q]) for q in ks)/len(ks); anyd=True
        else:
            x=_med126().get(k)
            if x is None: continue
        al+=w; got[g['tag']]+=w*x
    if not anyd: return {t:0.0 for t,_ in TAGS4}
    if v=='visit' and al: got['Given']+=_visit_bonus_pts(rc)/100.0*al
    return {t:(100*got[t]/al if al else 0.0) for t,_ in TAGS4}
_nci_order126=_nci_order
def _nci_order(js):
    js['md']=dict(_med126())
    return _nci_order126(js)

# ---- text ----
EDIT_MARK126=lambda v,k: k in _editorial126().get(v,())
def wlist(v):
    W=VIEWS[v]
    return ', '.join('%s %g%s'%(g['n'],W[g['k']],' (editorial)' if EDIT_MARK126(v,g['k']) else '') for g in sorted(GROUPS,key=lambda g:-W.get(g['k'],0)) if W.get(g['k']))
def _wtable126():
    rows=[('cost','Resident Cost of Living'),('safety','Safety'),('nature','Climate'),('internet','Internet'),('community','Community'),('health','Health Care'),('english','English Proficiency'),
          ('visafree','Visitor Access'),('visa','Nomad Visa Score'),('ladder','Path to Indefinite Residence'),('tax','Tax on Foreign Income'),('bank','Bank Account')]
    for k,_n in rows: assert any(g['k']==k for g in GROUPS),k
    def cell(v,k):
        x=VIEWS[v].get(k,0)
        if not x: return '\u2013'
        return '%g%s'%(x,' (editorial)' if EDIT_MARK126(v,k) else '')
    body=''.join('<tr><th scope="row">%s</th>%s</tr>'%(n,''.join('<td>%s</td>'%cell(v,k) for v in VORDER)) for k,n in rows)
    tot=''.join('<td>%g</td>'%sum(VIEWS[v].values()) for v in VORDER)
    return ('<table class="nci-wtab"><caption>Weights in points out of 100. A dash means no weight in that view.</caption><thead><tr><th scope="col">Column</th>'+''.join('<th scope="col">%s</th>'%VNAME[v] for v in VORDER)+'</tr></thead><tbody>'+body+'</tbody><tfoot><tr><th scope="row">Total</th>'+tot+'</tr></tfoot></table>')
_country126=country_body
def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    h=_country126(c,codes,res,names,slugs,C,MOD,M,raw)
    for a,b in [('It is left out of the score, not counted as zero.','If this column is scored, the score uses the median of the countries that have it.'),
                ('Missing data is left out, not counted as zero.','A column with no value counts at the median of the countries that have it, not as zero.'),
                ('divided by the weight that has data, times 100, so the points add up to the score.','divided by the view\u2019s total weight, times 100, so the points add up to the score.'),
                ('missing data is missing, not zero.','a column with no value counts at the median of the countries that have it, not as zero.')]:
        h=h.replace(a,b)
    return h
_build126=build
def build(page,e_unused,OUT):
    r_=_build126(page,e_unused,OUT)
    p=os.path.join(OUT,'index','data.json'); d=json.load(open(p,encoding='utf-8'))
    w=d['weights']; mf=CBK['views']['missing_fill']
    w['method']='Points out of 100 per view. The weights come from four published sources by a Borda count and rank-order centroid weighting, described in the methodology. Tax, Bank and the Settle path are editorial weights. A column with no value counts at the median of the countries that have it.'
    w['missingValues']=dict(rule='A weighted column with no value takes the median of the countries that have that column, on the 0 to 100 column score. Coverage and Provisional still count only real data. Flights and Access has no weight and is never filled.',source=mf['citation'],lastChecked=mf['last_checked'],mediansOutOf100={k:round(100*v,2) for k,v in _med126().items()})
    w['walkBonus']=dict(view='visit',rule='Walkability has no weight in any view and adds no bonus. It is shown for reference.')
    for v in VORDER: w['views'][v]['editorial']=_editorial126().get(v,[])
    s=d.get('scoring','')
    for a,b in [('sum(weight of groups with data))','sum(weight)), where a group with no value takes the median of the countries that have it (OECD/JRC Handbook 2008, pp.24 and 55-56)'),
                (' Visit adds the Walkability bonus.',' Walkability has no weight and adds no bonus.')]:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    d['scoring']=s
    open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    return r_
