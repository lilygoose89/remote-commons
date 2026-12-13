"""Remote Commons Index codebook: the one place every Index number lives.

load()       reads views.json, columns/*.json, values/*.csv, countries.csv and overrides.csv
validate()   stops the build on a missing source, an unmapped category, or weights that do not total 100
build_raw()  turns each raw value into its points (0 to 1) with the column's named transform
score()      the only scoring code in Python; assets/nci.js re-weights the same points live
"""
import csv, json, math, os
HERE=os.path.dirname(os.path.abspath(__file__))
def _j(p): return json.load(open(p,encoding='utf-8'))
def _num(s):
    if s=='' or s is None: return None
    try: return int(s)
    except ValueError: return float(s)
def load(path=HERE):
    V=_j(os.path.join(path,'views.json'))
    cols={}
    for fn in sorted(os.listdir(os.path.join(path,'columns'))):
        if fn.endswith('.json'): d=_j(os.path.join(path,'columns',fn)); cols[d['key']]=d
    countries=list(csv.DictReader(open(os.path.join(path,'countries.csv'),encoding='utf-8')))
    vals={}
    for k in cols:
        p=os.path.join(path,'values',k+'.csv')
        if os.path.exists(p): vals[k]=list(csv.DictReader(open(p,encoding='utf-8')))
    ov=[]
    p=os.path.join(path,'overrides.csv')
    if os.path.exists(p): ov=sorted(csv.DictReader(open(p,encoding='utf-8')),key=lambda r:r['date'])
    for o in ov:   # dated, sourced corrections, applied in date order
        for r in vals[o['column']]:
            if r['code']==o['code']: r[o['field']]=o['value']
    return dict(views=V,columns=cols,countries=countries,values=vals,overrides=ov)

class CodebookError(Exception): pass
def validate(cb):
    errs=[]; V=cb['views']; codes={c['code'] for c in cb['countries']}
    for v,w in V['weights'].items():
        t=sum(x for g,x in w.items() if g not in V.get('bonus',{}).get('groups',[]))
        if abs(t-100)>1e-9: errs.append('weights in %s total %s, not 100'%(v,t))
    for k,rows in cb['values'].items():
        col=cb['columns'][k]
        if {r['code'] for r in rows}!=codes: errs.append('%s: not every country has a row'%k)
        for r in rows:
            if r['show']=='' : continue
            if not r['source_url']: errs.append('%s %s: no source'%(k,r['code']))
            if not r['last_checked']: errs.append('%s %s: no check date (write unchecked if none is stored)'%(k,r['code']))
            if col['transform']['fn']=='steps' and r['raw'] not in (col['codes'] or {}): errs.append('%s %s: category %r is not in the code map'%(k,r['code'],r['raw']))
    if errs: raise CodebookError('\n'.join(errs[:40]))
    return dict(unchecked={k:sum(1 for r in rows if r['last_checked']=='unchecked') for k,rows in cb['values'].items()},
                unverified={k:sum(1 for r in rows if r['show'] and r['verified']!='true') for k,rows in cb['values'].items()})

def _lg(x,m): return math.log(1+x)/math.log(1+m)
def _days_points(d,pts):
    if d>=pts[-1][0]: return float(pts[-1][1])
    for (a,sa),(b,sb) in zip(pts,pts[1:]):
        if d<=b: return sa+(sb-sa)*(d-a)/(b-a)
    return float(pts[-1][1])
def _ordinal(n): return '%d%s'%(n,'th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th'))
def param(cb,ref):
    if isinstance(ref,str) and ref.startswith('views.'):
        o=cb['views']
        for p in ref.split('.')[1:]: o=o[p]
        return o
    return ref

def build_raw(cb):
    """Per country, per column: num, norm (points 0 to 1), val, show, note, source, check date. Same shape the page code reads."""
    codes=[c['code'] for c in cb['countries']]
    raw={c:{} for c in codes}
    for k,rows in cb['values'].items():
        col=cb['columns'][k]; tr=col['transform']; fn=tr['fn']
        have=[r for r in rows if r['show']!='']
        for r in rows:   # a blank row that carries a note: the note is shown in the cell hover, the cell stays a dash
            if r['show']=='' and r.get('note'): cb.setdefault('missing_notes',{})[(k,r['code'])]=r['note']
        for r in have:
            x=dict(show=r['show'],note=r['note'],src=r['source_url'],ok=r['verified']=='true',checked=(None if r['last_checked']=='unchecked' else r['last_checked']))
            if r['ctx']: x['ctx']=r['ctx']
            if r['extra']: x.update(json.loads(r['extra']))
            v=r['val']
            if v!='':
                try: x['val']=json.loads(v)
                except ValueError: x['val']=v
            if fn=='steps':
                m=col['codes'][r['raw']]; x['num']=m.get('num',m['points']); x['norm']=m['points']; x['_raw']=r['raw']
            else:
                x['num']=_num(r['raw'])
            raw[r['code']][k]=x
        xs=[raw[r['code']][k] for r in have]
        if fn in ('minmax','minmax_flip'):
            vs=[x['num'] for x in xs]; lo,hi=min(vs),max(vs)
            for x in xs: x['norm']=1.0 if hi==lo else ((x['num']-lo)/(hi-lo) if fn=='minmax' else (hi-x['num'])/(hi-lo))
        elif fn=='linear':
            z=param(cb,tr['zero']); f=param(cb,tr['full'])
            for x in xs:
                x['norm']=max(0.0,min(1.0,(x['num']-z)/(f-z)))
                if col['text'].get('note_suffix'): x['note']+=col['text']['note_suffix'].format(zero=z,full=f)
        elif fn=='divide':
            for x in xs: x['norm']=x['num']/tr['k']
        elif fn=='clip_divide':
            for x in xs: x['norm']=max(tr['lo'],min(tr['hi'],x['num']))/tr['k']
        elif fn=='identity':
            for x in xs: x['norm']=x['num']
        elif fn=='none':   # shown, not scored
            for x in xs: x['norm']=None
        elif fn=='log_vs_max':
            m=max(x['num'] for x in xs if x['num'] is not None)
            for x in xs:
                if x['num'] is None: x.update(num=0.0,norm=0.0,nc=True,score=None,val=None)   # listed, not yet counted: no points
                else:
                    s=_lg(x['num'],m); x['num']=x['norm']=s
                    if tr.get('keep_score'): x['score']=100*s
        elif fn=='coworking':
            m=max(x['num'] for x in xs); cap=tr['density_cap']
            for x in xs:
                s=100*(0.5*min(1.0,_lg(x['spm'],cap))+0.5*_lg(x['num'],m)); x['num']=x['norm']=s/100; x['score']=s
        elif fn=='crowd':
            nm=max(x['now'] for x in xs if x.get('now')); vm=max(x['visits'] for x in xs if x.get('visits'))
            for x in xs:
                sn=100*_lg(x['now'],nm) if x.get('now') else None; sv=100*_lg(x['visits'],vm) if x.get('visits') else None
                s=tr['now_share']*sn+tr['visits_share']*sv if (sn is not None and sv is not None) else (sn if sn is not None else sv)
                x.update(num=s/100,norm=s/100,val=round(s,1),score=s)
        elif fn=='visitor_access':
            for x in xs:
                so=x['num']; med=x.get('med')
                n=(so+_days_points(med,tr['days_points']))/200.0 if med else so/100.0
                x.update(share=so,num=n,norm=n,val=round(n*100,1))
        rk=col.get('rank')
        if rk:
            if rk['style']=='index':
                order=sorted([r['code'] for r in have],key=lambda c:-rk['dir']*raw[c][k]['num'])
                for i,c in enumerate(order): raw[c][k]['rank']='%s %s of %d'%(_ordinal(i+1),rk['adj'],len(order))
            else:
                for r in have:
                    v=raw[r['code']][k]['val']; n=1+sum(1 for q in have if raw[q['code']][k]['val']>v)
                    raw[r['code']][k]['rank']='%s %s of %d'%(_ordinal(n),rk['adj'],len(have))
    for k,col in cb['columns'].items():   # composite scores, e.g. Community
        tr=col['transform']
        if tr['fn']!='composite': continue
        for c in codes:
            X=raw[c]; req=X.get(tr['requires'])
            if not req and not tr.get('fallback_without_required'): continue
            parts=[]
            for p,w in tr['parts'].items():
                y=X.get(p)
                if not y or y.get('nc') or y.get('norm') is None: continue
                parts.append((cb['columns'][p].get('part_name',p),w,100*y['norm'] if 'score' not in y or y['score'] is None else y['score']))
            if not req:
                # no required part (e.g. no Nomads.com crowd figure): build the score from the other parts present,
                # unless every part present is zero or none found, which is not evidence of zero (D8): then it stays blank
                if not parts or all(v==0 for _,_,v in parts): continue
            ws=sum(w for _,w,_ in parts); s=sum(w*v for _,w,v in parts)/ws
            X[k]=dict(num=s/100,norm=s/100,val=round(s,1),show='%.1f of 100'%s,score=s,complete=len(parts)==len(tr['parts']),
              note='Community Score %.1f of 100, from '%s+', '.join('%s %.0f (%s%%)'%(n,v,format(100*w/ws,'.3g')) for n,w,v in parts)+'. Missing parts are left out and the rest count for more.'+('' if (not req or req.get('now')) else ' Who\u2019s There rests on logged visits alone.'),
              src=(req['src'] if req else None),ok=(req['ok'] if req else None),checked=(req['checked'] if req else None))
            if not req:
                used=[X[p] for p in tr['parts'] if p!=tr['requires'] and X.get(p) and not X[p].get('nc') and X[p].get('norm') is not None]
                lead=max(used,key=lambda y:(y.get('norm') or 0))
                cks=[y['checked'] for y in used if y.get('checked')]
                X[k].update(built=True,src=lead['src'],ok=all(y.get('ok') for y in used if (y.get('norm') or 0)>0),checked=(min(cks) if cks else None),
                  note='Community Score %.1f of 100, built from '%s+', '.join('%s %.0f (%s%%)'%(n,v,format(100*w/ws,'.3g')) for n,w,v in parts)+', because Nomads.com has no crowd figure for this country. Missing parts are left out and the rest count for more.')
    return codes,raw

def _q(x): return round(x,4)
def half_up(x):
    f=math.floor(x); return int(f)+(1 if x-f>=0.5 else 0)
def avail(cb,rc,g):
    ks=[k for k in g['f'] if k in rc and rc[k].get('norm') is not None]
    return ks if len(ks)>=cb['views']['min_parts'].get(g['k'],1) else []
def compute_medians(cb,raw):
    """Median of each group's 0 to 1 value over the countries that have the group (missing_fill, OECD/JRC Handbook 2008). Stored in cb['medians']."""
    import statistics
    V=cb['views']; cb['medians']={}
    if (V.get('missing_fill') or {}).get('method')!='median': return cb['medians']
    for g in V['groups']:
        if g['k'] in V.get('bonus',{}).get('groups',[]): continue
        vals=[]
        for rc in raw.values():
            ks=avail(cb,rc,g)
            if ks: vals.append(sum(_q(rc[k]['norm']) for k in ks)/len(ks))
        if vals: cb['medians'][g['k']]=round(statistics.median(vals),6)
    return cb['medians']
def score(cb,rc,gw,only=None,view=None):
    """Weighted mean of the points a country has, times 100 (half-up). A group with no value takes cb['medians'] when missing_fill is median,
    so the weight stays in the score; coverage still counts only real data. Returns (score, coverage %)."""
    V=cb['views']; bonus=V.get('bonus',{}); got=av=al=0.0; med=cb.get('medians') or {}
    for g in V['groups']:
        if only and g['k'] not in only: continue
        if g['k'] in bonus.get('groups',[]): continue
        w=gw.get(g['k'],0)
        if not w: continue
        ks=avail(cb,rc,g)
        if not ks and g['k'] in V['coverage_optional']: continue
        al+=w
        if not ks:
            if med:
                m=med.get(g['k'])
                if m is None: al-=w
                else: got+=w*m
            continue
        av+=w; got+=w*sum(_q(rc[k]['norm']) for k in ks)/len(ks)
    s=half_up(100*got/(al if med else av)) if av else None
    if s is not None and only is None and view==bonus.get('view'):
        s=min(100,half_up(s+bonus_points(cb,rc)))
    return s,(half_up(100*av/al) if al else 0)
def bonus_points(cb,rc):
    b=cb['views'].get('bonus') or {}
    if not b: return 0.0
    x=rc.get(b['fact'])
    if x is None or x.get('norm') is None: return 0.0
    return b['max_points']*max(0.0,_q(x['norm'])-b['from'])/(1-b['from'])
