# One-off migration: writes codebook/values/*.csv, countries.csv and columns/*.json from the legacy
# inputs (data/ plus the rev81/rev104/live99 layers), exactly as the legacy load() produced them.
# Run from build-src:  python3 codebook/tools/migrate_legacy.py
# After this, the build reads only the codebook. Kept for provenance; re-running overwrites the codebook.
import sys, os, json, csv, re, collections
HERE=os.path.dirname(os.path.abspath(__file__)); CB=os.path.dirname(HERE); ROOT=os.path.dirname(CB)
sys.path.insert(0,os.path.join(ROOT,'index'))
os.environ['NCI_LEGACY']='1'   # the bridge stays off, so the legacy loaders run
import nci_port as N
C,MOD,M,codes,raw=N.load()
codes=sorted(codes)
os.makedirs(os.path.join(CB,'values'),exist_ok=True); os.makedirs(os.path.join(CB,'columns'),exist_ok=True)
with open(os.path.join(CB,'countries.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['code','name','region'])
    for c in codes: w.writerow([c,C[c]['name'],C[c]['region']])
KEYS=sorted({k for c in codes for k,x in raw[c].items() if isinstance(x,dict)})
CAT={'bank_account','foreign_ownership','nomad_association','nomad_event','rw_tourist','set_family','set_pr','set_renew','set_tax','settle_step','short_tax','stay_visa','stay_months','tax_cat','founder_visa','talent_visa'}
PROG_YES={'founder_visa','talent_visa'}   # shown as "Yes, <programme>": raw is Yes, the programme is kept in extra
STD=('num','norm','val','show','note','ctx','src','ok','checked','rank')
INTERNET_SUFFIX=re.compile(r' Scored on a straight line from 0 to 100: \d+ Mbps or more scores 100\. Floor \d+ Mbps, Full Marks at \d+ Mbps\.$')
def crowd_parts(show):
    now=re.match(r'([\d,]+) Here Now',show); vis=re.search(r'([\d,]+) Member Visits',show)
    return (int(now.group(1).replace(',','')) if now else None),(int(vis.group(1).replace(',','')) if vis else None)
TRANSFORM={
 'cost':dict(fn='minmax_flip'),'healthcare':dict(fn='minmax'),'nonstop_destinations':dict(fn='minmax'),'double_tax_treaties':dict(fn='minmax'),
 'internet':dict(fn='linear',zero='views.internet.zero_mbps',full='views.internet.full_mbps'),
 'safety':dict(fn='divide',k=100),'mipex_pr':dict(fn='divide',k=100),'mipex_nat':dict(fn='divide',k=100),
 'visa_wp':dict(fn='clip_divide',lo=0,hi=100,k=100),
 'climate':dict(fn='identity'),'english':dict(fn='identity'),'walk':dict(fn='identity'),'biz_entry':dict(fn='identity'),
 'sb_quantity':dict(fn='log_vs_max'),'coworking':dict(fn='coworking',density_cap=50),'coliving':dict(fn='log_vs_max',keep_score=True),
 'crowd_size':dict(fn='crowd',now_share=0.7,visits_share=0.3),'visitor_access':dict(fn='visitor_access',days_points=[[0,0],[30,50],[90,80],[180,100]],min_stays=3),
 'founder_route':dict(fn='none'),'visa_fee':dict(fn='none'),'visa_income':dict(fn='none'),
}
RANKADJ={'cost':('Lowest Cost',-1,'index'),'internet':('Fastest',1,'index'),'healthcare':('Highest',1,'index'),'nonstop_destinations':('Most Routes',1,'index'),
 'double_tax_treaties':('Most Treaties',1,'index'),'safety':('Safest',1,'competition')}
GRIDM={g[0]:g for g in N.GRID}
SORTD={k:d for k,_l,d in N.SORTX}
cols={}
for k in KEYS:
    rows=[]; codesmap={}
    for c in codes:
        x=raw[c].get(k)
        if not isinstance(x,dict): rows.append([c]+['']*9); continue
        ex={a:b for a,b in x.items() if a not in STD and a!='score_norm'}
        note=x.get('note') or ''
        if k=='internet': note=INTERNET_SUFFIX.sub('',note)
        val=x.get('val')
        if k in CAT:
            r_=x['show']
            if k in PROG_YES:
                assert x['show'].startswith('Yes'); r_='Yes'; ex['show']=x['show']
            codesmap.setdefault(r_,dict(num=x['num'],points=x['norm']))
            assert codesmap[r_]['num']==x['num'] and codesmap[r_]['points']==x['norm'],(k,r_)
        elif k=='coworking': r_=x['val']
        elif k=='coliving': r_='' if x.get('nc') else x['val']
        elif k=='crowd_size':
            now,vis=crowd_parts(x['show']); ex.update(now=now,visits=vis); r_=''
        elif k=='sb_quantity': r_=x['val']
        elif k=='visitor_access': r_=repr(x['share']); ex.pop('share',None)
        elif k=='comm_score': continue
        else: r_=x['num'] if x.get('num') is not None else ''
        ck=x.get('checked') or 'unchecked'
        rows.append([c,r_,'' if val is None else (json.dumps(val) if not isinstance(val,str) else val),x['show'],note,x.get('ctx') or '',x.get('src') or '',ck,'true' if x.get('ok') else 'false',json.dumps(ex,ensure_ascii=False,sort_keys=True) if ex else ''])
    if k=='comm_score': pass
    else:
        with open(os.path.join(CB,'values',k+'.csv'),'w',newline='',encoding='utf-8') as f:
            w=csv.writer(f); w.writerow(['code','raw','val','show','note','ctx','source_url','last_checked','verified','extra']); w.writerows(rows)
    g=N.BDG.get(k); gm=GRIDM.get(k)
    full,df=(N._COLDEF_HEAD.get(k) or N.COLDEF.get(k) or (N.ROWNAME.get(k,k),''))
    tr=TRANSFORM.get(k) or (dict(fn='steps') if k in CAT else dict(fn='composite') if k=='comm_score' else dict(fn='identity'))
    if k in CAT: tr=dict(fn='steps')
    col=dict(key=k,label=(gm[1] if gm else None),full=full,tag=N.FTAG.get(k),group=g,
      measures=df,raw=dict(type='category' if k in CAT else 'number'),
      codes=({r_:dict(show=r_,meaning=r_,num=v['num'],points=v['points']) for r_,v in codesmap.items()} if k in CAT else None),
      missing=dict(show='\u2014',meaning='Left out of the score, not counted as zero.',in_coverage=(g not in N.COVERAGE_OPTIONAL)),
      transform=tr,sort=dict(dir=SORTD.get(k,1),missing='last'),
      rank=(dict(adj=RANKADJ[k][0],dir=RANKADJ[k][1],style=RANKADJ[k][2]) if k in RANKADJ else None),
      source=dict(name=(N.HSRC85.get(k) or ('',''))[0],url=(N.HSRC85.get(k) or ('',''))[1]),
      text=dict(header_hover=df,cell_hover='{country} \u00b7 {full}: {show}.',methodology=''),calls=[])
    if k=='comm_score':
        col['transform']=dict(fn='composite',parts=dict(crowd_size=0.50,coworking=0.20,coliving=0.20,nomad_association=0.05,nomad_event=0.05),requires='crowd_size')
    if k=='internet': col['text']['note_suffix']=' Scored on a straight line: {zero} Mbps or less scores 0 and {full} Mbps or more scores 100.'
    PN={'crowd_size':'Who’s There','coworking':'Coworking','coliving':'Coliving','nomad_association':'Nomad Association','nomad_event':'Nomad Festival'}
    if k in PN: col['part_name']=PN[k]
    json.dump(col,open(os.path.join(CB,'columns',k+'.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('migrated',len(KEYS),'columns for',len(codes),'countries')
