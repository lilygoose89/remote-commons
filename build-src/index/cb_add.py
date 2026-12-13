
# ---- rev85d: country page data breakdown (below the top, above Top Changes). Self-contained: cb_ names, assets/breakdown.css ----
_CB_CL=[
 ('Given','g','Given','What nature and the economy hand a country. It cannot change these quickly, if at all.','Fixed'),
 ('Infrastructure','i','Infrastructure','What a country builds: networks, services and safety. Governments can improve these, but it takes years.','Takes Years'),
 ('Community','c','Community','Who is already there: nomads, spaces and events. It grows when a country welcomes people, and it takes time.','Grows Slowly'),
 ('Entrepreneurship','e','Entrepreneurship','How welcome people are who start companies: visas and business rules a government can change, and a startup scene it can grow.','Partly Changeable'),
 ('Policy Lever','p','Policy','The rules a government writes itself, from entry rules to tax. This is the part it can change fastest.','Changeable Now')]
# key: (one-word label, plain full name, what it measures, kind) ; kind: s = scored, n = shown only
_CB_F={
 'cost':('Cost of Living','Cost of Living Index','Numbeo’s Cost of Living Index, where New York City is 100. Lower is cheaper, so a cheaper country sits further right.'),
 'climate':('Climate Comfort Score','Climate Comfort Score','The plain average of the yearly comfort scores The Nomad HQ Comfort Index gives the country’s cities, 0 to 100. Higher is more comfortable.'),
 'internet':('Median Broadband Speed','Median Fixed Broadband Speed','Median download speed on home and office broadband (Speedtest Global Index). Slow internet lowers the Internet score; it never moves a country below the rest.'),
 'safety':('Safety Score','Safety Score','The plain average of up to three public safety rankings, each converted to 0 to 100. Higher is safer.'),
 'healthcare':('Health Care Index','Health Care Index','Numbeo’s rating of a country’s health care system. Higher is better.'),
 'nonstop_destinations':('Nonstop Destinations','Nonstop Flight Destinations','Places you can fly to nonstop from the main airport.'),
 'comm_score':('Community Score','Community Score','My 0 to 100 blend of the five inputs below it.'),
 'crowd_size':('Nomad Crowd','Nomad Crowd','Remote workers there now, or logged member visits where there is no here-now estimate (Nomads.com).'),
 'coworking':('Coworking Spaces','Coworking Spaces','Spaces listed on Coworker.com, or on CoworkAtlas where Coworker lists none.'),
 'coliving':('Coliving Spaces','Coliving Spaces','Space pages listed on Coliving.com.'),
 'nomad_association':('Nomad Association','Nomad Association','Whether there is a national digital nomad association: Strong, Partial or Absent.'),
 'nomad_event':('Nomad Festival','Nomad Festival','Counts recurring nomad festivals, plus summits, conferences and similar gatherings. Partial means it is not shown to recur.'),
 'entre':('Entrepreneurship Score','Entrepreneurship Score','The plain average of the 0 to 100 scores for the five inputs below that the country has.'),
 'sb_quantity':('Startup Activity','Startup Activity','StartupBlink’s Quantity Score for the size of a country’s startup scene, with its worldwide rank.'),
 'founder_visa':('Founder Visa','Startup or Founder Visa','Whether the country offers a visa for people starting a company.'),
 'founder_route':('Entrepreneur Route','Other Entrepreneur Route','Another route for entrepreneurs where there is no dedicated founder visa.'),
 'talent_visa':('Talent Visa','Talent Visa','Whether the country offers a talent route that does not need a local job offer.'),
 'biz_entry':('Business Entry','World Bank Business Entry','The World Bank’s B-READY 2025 score, 0 to 100, for how easy it is to start a company.'),
 'foreign_ownership':('Foreign Ownership','Foreign Ownership Open','Whether foreigners may own businesses outside a few sensitive sectors.'),
 'visitor_access':('Visitor Access','Visitor Access','How open the country’s own entry rules are: the share of passports that can enter visa-free, on arrival or with an e-visa, and the median stay (Passport Index dataset).'),
 'rw_tourist':('Tourist Remote Work','Remote Work on a Tourist Stay','Whether a visitor on a tourist entry may work remotely.'),
 'short_tax':('Tax Residency Threshold','Short-Stay Tax Clarity','Whether an official source says when a visitor becomes tax resident.'),
 'stay_visa':('Remote Work Visa','Remote Work Visa','Whether the country has a visa for remote workers, and the longest total stay on it.'),
 'visa_wp':('Nomad Visa Score','Nomad Visa Score','My 2023 Digital Nomad Visa Scoring System, out of 100, for the country’s best programme. No programme scores 0.'),
 'stay_months':('Longest Visa Stay','Longest Stay on the Visa','Longest total stay on the remote work visa, including renewals.'),
 'visa_income':('Visa Income Minimum','Income the Visa Asks For','The minimum income the remote work visa asks for.'),
 'visa_fee':('Visa Fee','Visa Fee','The government fee for the remote work visa.'),
 'tax_cat':('Tax on Foreign Income','Tax on Foreign Income','How the country taxes income earned abroad by someone living there.'),
 'double_tax_treaties':('Double Tax Treaties','Double Tax Treaties','Agreements that stop the same income being taxed twice.'),
 'bank_account':('Non-Resident Bank Account','Bank Account for Non-Residents','Whether a non-resident can open a bank account.'),
 'settle_step':('Path to Residence','Path to Indefinite Residence','The deepest step a remote worker can reach without starting over: unlimited renewals, permanent residence or citizenship.'),
 'set_renew':('Renew Without Leaving','Renew Without Leaving','Whether the visa can be renewed without leaving the country.'),
 'set_family':('Family Can Join','Family Can Join','Whether the visa holder’s family can join.'),
 'set_pr':('Counts Toward Residence','Counts Toward Permanent Residence','Whether time on the visa counts toward permanent residence.'),
 'set_tax':('Tax Position Stated','Tax Position Stated','Whether the official visa page states the holder’s tax position.'),
 'mipex_pr':('MIPEX Residence','Migrant Integration Policy Index: Permanent Residence','Access to permanent residence in the Migrant Integration Policy Index (MIPEX), 2024, out of 100.'),
 'mipex_nat':('MIPEX Citizenship','Migrant Integration Policy Index: Nationality','Access to nationality in the Migrant Integration Policy Index (MIPEX), 2024, out of 100.')}
_CB_ROWS={
 'Given':[('',['cost','climate'])],
 'Infrastructure':[('',['internet','safety','healthcare','nonstop_destinations'])],
 'Community':[('',['comm_score','crowd_size','coworking','coliving','nomad_association','nomad_event'])],
 'Entrepreneurship':[('',['entre','sb_quantity','founder_visa','founder_route','talent_visa','biz_entry','foreign_ownership'])],
 'Policy Lever':[('Visit',['visitor_access','rw_tourist','short_tax']),
   ('Stay',['stay_visa','visa_wp','stay_months','visa_income','visa_fee','tax_cat','double_tax_treaties','bank_account']),
   ('Settle',['settle_step','set_renew','set_family','set_pr','set_tax','mipex_pr','mipex_nat'])]}
_CB_ALWAYS={'cost','climate','internet','safety','healthcare','nonstop_destinations','comm_score','crowd_size','coworking','coliving','nomad_association','nomad_event','entre','sb_quantity','founder_visa','talent_visa','biz_entry','foreign_ownership',
 'visitor_access','rw_tourist','short_tax','stay_visa','visa_wp','tax_cat','bank_account','settle_step','set_renew','set_family','set_pr','set_tax'}
_CB_ST={}
def _cb_stats(raw):
    if _CB_ST: return
    ks=set()
    for X in raw.values(): ks.update(k for k,x in X.items() if isinstance(x,dict))
    ks.add('entre')
    for k in ks:
        vs=[]
        for X in raw.values():
            x=_fact(X,k)
            if x and x.get('norm') is not None and not (k=='coliving' and x.get('show')=='Not Yet Counted'): vs.append(float(x['norm']))
        _CB_ST[k]=sorted(vs)
def _cb_pos(k,x):
    import bisect
    m=re.match(r'(\d+)(?:st|nd|rd|th) .* of (\d+)$',x.get('rank') or '')
    if m and int(m.group(2))>1:
        r=int(m.group(1)); n=int(m.group(2))
        return (n-r)/(n-1.0),'%s of %d'%(ordinal(r),n),n,r,1
    vs=_CB_ST.get(k) or []
    if not vs or x.get('norm') is None: return None
    n=len(vs); v=float(x['norm'])
    lo=bisect.bisect_left(vs,v-1e-9); hi=bisect.bisect_right(vs,v+1e-9)
    ties=hi-lo; greater=n-hi; rank=greater+1
    distinct=len({round(a,6) for a in vs})
    if distinct<=6:
        return max(0.0,min(1.0,v)),'Shared by %d of %d'%(ties,n),n,rank,ties
    pos=lo/(n-1.0) if n>1 else 1.0
    cap=('Shared by %d of %d'%(ties,n)) if ties>=5 else '%s of %d'%(ordinal(rank),n)
    return pos,cap,n,rank,ties
def _cb_w(k):
    if k=='entre': g=_G_ENTRE; parts=0
    elif k=='comm_score': g=[q for q in GROUPS if q['k']=='community'][0]; parts=0
    elif k in _CLU['community'][1]: g=[q for q in GROUPS if q['k']=='community'][0]; parts=len(_CLU['community'][1])
    else:
        g=next((q for q in GROUPS if k in q['f']),None); parts=len(g['f']) if g and len(g['f'])>1 else 0
        if g and g['k']=='entre': parts=len(g['f'])
    if not g: return 'Shown here and not scored.'
    ws=[(VNAME[v],VIEWS[v].get(g['k'],0)) for v in VORDER if VIEWS[v].get(g['k'],0)>0]
    nm={'community':'Community Score','entre':'Entrepreneurship Score'}.get(g['k'],g['n'])
    if not ws: return 'Shown here and not scored.'
    t='Worth %g of 100 points in %s'%(ws[0][1],ws[0][0])
    rest=['%g in %s'%(w,n) for n,w in ws[1:]]
    if len(rest)==1: t+=' and '+rest[0]
    elif rest: t+=', '+', '.join(rest[:-1])+' and '+rest[-1]
    if parts: return 'One of %d inputs to the %s, which is worth %s.'%(parts,nm,t.replace('Worth ','',1)) if g['k'] in ('community','entre') else 'One of %d facts that share the weight of %s. %s.'%(parts,nm,t)
    return t+'.'
def _cb_cut(s,n=330):
    s=(s or '').strip()
    if len(s)<=n: return s
    c=s[:n]; i=max(c.rfind('. '),c.rfind('; '))
    return (c[:i+1] if i>80 else c.rstrip(' ,;')+'…')
def _cb_val(k,x):
    s=x.get('show') or ''
    try:
        if k=='cost': return '%.1f'%x['num'],'Index'
        if k=='climate': return '%.1f'%x['val'],'of 100'
        if k=='internet': return '%d'%rnd(x['num']),'Mbps'
        if k=='safety': return '%.1f'%x['val'],'of 100'
        if k=='healthcare': return '%.1f'%x['num'],'Index'
        if k=='nonstop_destinations': return '%d'%x['num'],'Destinations'
        if k in ('comm_score','entre'): return '%d'%round(x['val']),'of 100'
        if k=='crowd_size':
            m=re.match(r'([\d,]+) Here Now',s)
            if m: return _compact(int(m.group(1).replace(',',''))),'Here Now'
            m=re.match(r'([\d,]+) Member Visits',s)
            if m: return _compact(int(m.group(1).replace(',',''))),'Member Visits'
            return s,''
        if k in ('coworking','coliving'): return '%d'%x['val'],'Spaces'
        if k=='sb_quantity':
            m=re.search(r'\(#(\d+)\)',s)
            return ('#'+m.group(1),'Worldwide') if m else ('%.2f'%x['val'],'Score')
        if k=='biz_entry': return '%d'%round(x['val']),'of 100'
        if k in ('mipex_pr','mipex_nat'): return '%d'%round(x['num']),'of 100'
        if k=='visitor_access':
            sh=x.get('share'); md=x.get('med')
            return '%d%%'%round(sh),('of Passports'+((', %d Days'%round(md)) if md else ''))
        if k=='visa_wp':
            if s.startswith('No Programme'): return 'None',''
            if s=='Programme Closed': return 'Closed',''
            return '%d'%x['val'],'of 100'
        if k=='short_tax': return s.replace('Tax Resident After','After'),'' 
        if k=='double_tax_treaties': return '%d'%x['val'],'Treaties'
        if k=='stay_months':
            m=re.match(r'(\d+) Months',s)
            return (m.group(1),'Months') if m else (s,'')
        if k=='visa_fee' and ' for ' in s:
            a,b=s.split(' for ',1); return a,'for '+b
        if k=='stay_visa':
            m=re.match(r'Yes, up to (\d+) Months',s)
            if m: return 'Yes','Up to %s Months'%m.group(1)
    except Exception: pass
    if k=='tax_cat': return _TAX.get(s,s),''
    if k=='settle_step': return _STEP.get(s,s),''
    if ', ' in s and s.split(', ',1)[0] in ('Yes','No','Partial'):
        a,b=s.split(', ',1); return a,b
    return s,''
def _cb_row(k,c,X,SL):
    lab,full,meas=_CB_F[k]
    x=_fact(X,k)
    if x is not None and k=='coliving' and x.get('show')=='Not Yet Counted': x=None
    g=''
    wtxt=_cb_w(k)
    if x is None or (x.get('norm') is None and k in _CB_ALWAYS):
        return ('<div class="cb-r nd" tabindex="0" data-th="%s" data-tl="%s" data-tw="%s"><span class="cb-l">%s</span><span class="cb-v"><i>No Data</i></span>'
                '<span class="cb-t" aria-hidden="true"></span><span class="cb-c"></span></div>')%(e(full),e(meas+' No Data: I have no sourced value for this country yet. It is left out of the score, not counted as zero.'),e(wtxt),lab)
    v,u=_cb_val(k,x)
    ps=_cb_pos(k,x)
    note=x.get('note') or ''
    if k=='entre': note='Average of the inputs this country has data for.'
    tl=meas+' '+_cb_cut(note)
    if x.get('ok') is False: tl+=' Not yet verified against a second source.'
    src=x.get('src') or ''
    a=' data-ts="%s" data-tu="%s" data-tc="%s"'%(e(srcname(src)),e(src),dshort((x.get('checked') or UNCHECKED))) if src and k!='entre' else ''
    if ps:
        pos,cap,n,rank,ties=ps
        trk='<span class="cb-t" aria-hidden="true"><i class="cb-f"></i></span>'
        capx='<span class="cb-c">%s</span>'%e(cap)
        st=' style="--pos:%.4f"'%pos
        tl+=(' %d of %d countries with data share this result.'%(ties,n)) if cap.startswith('Shared') else (' Rank %d of %d countries with data, where 1st is the best for a nomad.'%(rank,n))
    else:
        trk='<span class="cb-t cb-t0" aria-hidden="true"></span>'; capx='<span class="cb-c"></span>'; st=''
        wtxt=wtxt if wtxt.startswith('Shown') else wtxt
    sc='' if x.get('norm') is not None else ' ns'
    return ('<div class="cb-r%s" tabindex="0"%s data-th="%s" data-tl="%s" data-tw="%s"%s><span class="cb-l">%s</span><span class="cb-v"><b>%s</b>%s</span>%s%s</div>')%(
        sc,st,e(full),e(tl),e(wtxt),a,lab,e(v),('<em>%s</em>'%e(u)) if u else '',trk,capx)
def cb_section(c,names,raw):
    _cb_stats(raw); X=raw[c]; nm=names[c]
    out=''
    for tag,tg,title,note,chg in _CB_CL:
        blocks=''
        for sub,ks in _CB_ROWS[tag]:
            rows=''.join(_cb_row(k,c,X,None) for k in ks if (k in _CB_ALWAYS or _fact(X,k) is not None))
            if not rows: continue
            blocks+=('<div class="cb-sub"><h4>%s</h4></div>'%sub if sub else '')+rows
        out+=('<div class="cb-cl t-%s"><div class="cb-hd"><h3><i class="nci-sw s-%s"></i>%s</h3><p>%s</p><span class="cb-chg">%s</span></div><div class="cb-rows">%s</div></div>')%(tg,tg,title,e(note),chg,blocks)
    return ('<section class="nci-sec cb" id="breakdown"><h2>%s, Fact by Fact</h2>'
      '<p class="cb-lede">Each bar shows where %s stands among all 194 countries on one fact, and further right is better for a nomad. Hover a row for its full name, what it adds to the score and where the number came from.</p>'
      '%s'
      '<p class="cb-more"><a href="../methodology/">Methodology</a></p></section>')%(e(nm),e(nm),out)
_country85d=country_body
def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    h=_country85d(c,codes,res,names,slugs,C,MOD,M,raw)
    a=h.find('<section class="nci-sec nci-scores"'); b=h.find('<section class="nci-sec"><h2>Top Changes')
    if a<0 or b<0 or b<a: return h
    try: new=cb_section(c,names,raw)
    except Exception as ex:
        import sys; print('cb_section failed',c,repr(ex),file=sys.stderr); return h
    return h[:a]+new+h[b:]
_build85d=build
def build(page,e_unused,OUT):
    r=_build85d(page,e_unused,OUT)
    shutil.copy2(os.path.join(HERE,'assets','breakdown.css'),os.path.join(OUT,'assets','breakdown.css'))
    return r

# rev99a: breakdown.css loads from the head, not from inside the section
_build99a=build
def build(page,e_unused,OUT):
    r=_build99a(page,e_unused,OUT)
    import glob as _g
    L='<link rel="stylesheet" href="../../assets/breakdown.css">'
    for f in _g.glob(os.path.join(OUT,'index','*','index.html')):
        if os.path.basename(os.path.dirname(f))=='methodology': continue
        s=open(f,encoding='utf-8').read()
        if L in s or 'id="breakdown"' not in s: continue
        s=s.replace('<link rel="icon"',L+'<link rel="icon"',1) if '<link rel="icon"' in s else s.replace('</head>',L+'</head>',1)
        open(f,'w',encoding='utf-8').write(s)
    return r
