# ---- rev81 (12 Dec 2026): views (Visit default, Stay, Settle), yes/no facts, Entrepreneurship cluster, sort by any fact ----
# Exec'd at the end of nci_port.py, so it overrides names in that module.
# DRAFT CONFIG: which facts each view uses and how much they weigh is still being decided (Lily, 12 Dec 2026). Edit GROUPS (facts per group)
# and VIEWS (points per group, per view) below; nothing else needs to change.
INTERNET_FLOOR=50     # Lily, 12 Dec 2026, 10:01 PM: gate lowered from 100 to 50 Mbps
INTERNET_FULL=400     # unchanged, pending Lily
F81=J(GL+'rev81/facts81.json')
F81E=J(GL+'rev81/facts81e.json')
F81F=J(GL+'rev81/facts81f.json')
GROUPS=[
 dict(k='community',n='Community',tag='Community',f=['comm_score']),
 dict(k='cost',n='Resident Cost of Living',tag='Given',f=['cost']),
 dict(k='internet',n='Internet',tag='Infrastructure',f=['internet']),
 dict(k='safety',n='Safety',tag='Infrastructure',f=['safety']),
 dict(k='nature',n='Climate',tag='Given',f=['climate']),
 dict(k='flights',n='Flights and Access',tag='Infrastructure',f=['nonstop_destinations']),
 dict(k='visafree',n='Visitor Access',tag='Policy Lever',f=['visitor_access']),
 dict(k='clarity',n='Visit Clarity',tag='Policy Lever',f=['rw_tourist','short_tax']),
 dict(k='health',n='Health Care',tag='Infrastructure',f=['healthcare']),
 dict(k='stay',n='Remote Work Visa',tag='Policy Lever',f=['stay_visa']),
 dict(k='visa',n='Nomad Visa Score',tag='Policy Lever',f=['visa_wp']),
 dict(k='ladder',n='Path to Indefinite Residence',tag='Policy Lever',f=['settle_step']),
 dict(k='mipex',n='MIPEX Residence and Nationality',tag='Policy Lever',f=['mipex_pr','mipex_nat']),
 dict(k='settle',n='Path to Settling',tag='Policy Lever',f=['set_renew','set_family','set_pr','set_tax']),
 dict(k='tax',n='Tax on Foreign Income',tag='Policy Lever',f=['tax_cat']),
 dict(k='bank',n='Bank Account',tag='Policy Lever',f=['bank_account']),
 dict(k='entre',n='Entrepreneurship',tag='Entrepreneurship',f=['sb_quantity','founder_visa','talent_visa','biz_entry','foreign_ownership']),
]
VIEWS={  # points out of 100. DECIDED marks weights Lily set (Visit core, 12 Dec 2026, 7:05 PM); everything else is my proposed starting weight
 'visit':dict(community=25,cost=20,internet=15,safety=10,nature=10,flights=5,visafree=5,entre=5,health=5),
 'stay':dict(community=18,cost=18,internet=12,safety=8,nature=8,flights=3,health=3,visa=20,tax=6,bank=2,entre=2),
 'settle':dict(ladder=20,health=18,safety=18,cost=14,community=8,internet=8,tax=6,nature=3,bank=2,entre=3),
}
DECIDED={'visit':{'community','cost','internet','safety','nature','flights','visafree'}}
# Cache-busting versions for the Index page's own assets; bump the number when that file changes.
INDEX_ASSET_V={'index.css':'135','nci.js':'135'}
VORDER=['visit','stay','settle']
VNAME={'visit':'Visit','stay':'Stay','settle':'Settle'}
VNOTE={
 'visit':'Visit ranks where you can land on a tourist entry and work for up to about three months. It values community, cost, internet, safety, climate, flights and how open its visitor rules are. Its bias: popular hubs and easy entry do well, and visas and residency do not count.',
 'stay':'Stay ranks where you can live and work on a remote work visa. I score each country’s best programme with my 2023 Digital Nomad Visa Scoring System, which rewards visas that are easy to get, open to everyone and multiple entry, alongside daily life, tax and banking. A country with no programme scores 0 for the visa. Its bias: countries without a programme fall, however good daily life is. Provisional. My Nomad Visa Database is still being filled in, so these scores will change.',
 'settle':'Settle ranks where a remote worker can stay indefinitely. Its visa factor is the deepest step you can reach without starting over: unlimited renewals, permanent residence or a path to citizenship. Health care and safety weigh more here. Its bias: it rewards formal paths and stability over a lively scene.'}
VSHORT={'visit':'Where you can land on a tourist entry and work for up to three months.','stay':'Where you can live and work on a remote work visa, with daily life, tax and banking.','settle':'Where a remote worker can stay indefinitely, on a path to residence or citizenship.'}
VBIAS={'visit':'Its bias: popular hubs and easy entry do well, and visas and residency do not count.','stay':'Its bias: countries without a programme fall, however good daily life is.','settle':'Its bias: it rewards formal paths and stability over a lively scene.'}
for g in GROUPS: g['w']=VIEWS['visit'].get(g['k'],0)
for _v in VIEWS:
    for g in GROUPS: VIEWS[_v].setdefault(g['k'],0)
POLICY=[g['k'] for g in GROUPS if g['tag']=='Policy Lever']
POLICY_KEYS=[k for g in GROUPS if g['tag']=='Policy Lever' for k in g['f']]
LEVNAME.update(visitor_access='Visitor Access',rw_tourist='Remote Work on a Tourist Stay',short_tax='Short-Stay Tax Clarity',stay_visa='Remote Work Visa',
 set_renew='Renew Without Leaving',set_family='Family Can Join',set_pr='Counts Toward Permanent Residence',set_tax='Tax Position Stated',tax_cat='Tax on Foreign Income',bank_account='Bank Account for Non-Residents',visa_wp='Nomad Visa Score',settle_step='Path to Indefinite Residence',mipex_pr='Access to Permanent Residence (MIPEX)',mipex_nat='Access to Nationality (MIPEX)')
DROP80=('nomad_visa','long_stay','tax_clarity','startup_visa','business_registration','startup_eco','bank_account')
_load80=load
VSEC='<h3>Visitor Access</h3><p class="measure">Visitor Access measures how open a country’s own visitor rules are, not any one passport. It is my chosen method, and you are welcome to challenge it. It has two halves, and they count equally.</p><p class="measure"><strong>Openness</strong> is the share of all passports that can enter visa-free, on arrival, or with an e-visa or ETA.</p><p class="measure"><strong>Default Stay</strong> is the median stay allowed for the passports that get a stated number of days. I score it 30 days = 50, 90 days = 80, 180 days or more = 100, with straight lines between. If fewer than three passports have a stated number of days, this half shows No Data and Openness counts alone.</p><p class="measure">Both come from the open <a href="https://github.com/ilyankou/passport-index-dataset" rel="noopener">Passport Index dataset</a>, all 199 passports, read for each destination. I last checked it on 12 Dec 2026. The repository’s latest commit was 18 Feb 2026, so rules may have changed since.</p>'
SAFESEC84=('<h3>Safety</h3><p class="measure">Safety shows how safe a country is to live in and visit day to day. I average up to three public safety rankings, each on a 0 to 100 scale where higher means safer. I don\u2019t use the Global Peace Index or homicide rates.</p>'
 '<ul><li><strong>Safest Countries Index:</strong> TravelSafe Abroad\u2019s index, as published by <a href="https://worldpopulationreview.com/country-rankings/safest-countries-in-the-world" rel="noopener">World Population Review</a>. It is 0 to 100 and is my base layer, with a value for 181 of the 194 countries and territories.</li>'
 '<li><strong>Numbeo Safety Index by Country, 2026 Mid-Year:</strong> <a href="https://www.numbeo.com/crime/rankings_by_country.jsp?displayColumn=1" rel="noopener">Numbeo</a>, already 0 to 100, for 146 countries and territories.</li>'
 '<li><strong>U.S. News Best Countries, Public Safety:</strong> <a href="https://www.usnews.com/news/best-countries/rankings/public-safety" rel="noopener">U.S. News</a> publishes ranks, not scores. I use the 2024 ranks for 89 countries, as listed by World Population Review, because the current U.S. News page wouldn\u2019t load for me. I convert each rank in a straight line: rank 1 becomes 100 and the last rank, 89, becomes 0, so the score is 100 \u00d7 (89 \u2212 rank) \u00f7 88.</li></ul>'
 '<p class="measure">A country\u2019s Safety score is the plain average of whichever of these sources it has, and each source counts equally. A country with one source gets that source\u2019s value, so a country is not penalised for appearing on one list and not another. A country with none shows No Data, and like any missing factor it is left out, not counted as zero. Six have none: Antigua and Barbuda, Cabo Verde, Guernsey, Jersey, Malawi and Solomon Islands. Because some countries rest on one source, a single high score can put a small territory near the top. All three sources were checked on 13 Dec 2026.</p>')
SRCSAFE84='<li>Safety: <a href="https://worldpopulationreview.com/country-rankings/safest-countries-in-the-world" rel="noopener">World Population Review</a> (Safest Countries Index from TravelSafe Abroad, and the U.S. News public safety rank, 2024), <a href="https://www.numbeo.com/crime/rankings_by_country.jsp?displayColumn=1" rel="noopener">Numbeo Safety Index</a> and <a href="https://www.usnews.com/news/best-countries/rankings/public-safety" rel="noopener">U.S. News Best Countries, Public Safety</a>, all checked 13 Dec 2026.</li>'
SRCVA='<li>Visitor Access: <a href="https://github.com/ilyankou/passport-index-dataset" rel="noopener">Passport Index dataset</a> (tidy CSV, all passports), checked 12 Dec 2026.</li>'

import csv as _csv, statistics as _st
VA_URL='https://github.com/ilyankou/passport-index-dataset'
VA_MIN_STAYS=3   # a Default Stay needs at least this many passports with a stated number of days
def _visitor_access():
    by={}
    for row in _csv.DictReader(open(GL+'passport/passport-index-tidy-iso2.csv',encoding='utf-8')):
        if row['Requirement']=='-1' or row['Passport']==row['Destination']: continue
        by.setdefault(row['Destination'],[]).append(row['Requirement'])
    out={}
    for d,reqs in by.items():
        n=len(reqs)
        if n<100: continue
        openr=[r for r in reqs if r.isdigit() or r in ('visa free','visa on arrival','e-visa','eta')]
        share=len(openr)/n
        days=[int(r) for r in reqs if r.isdigit() and int(r)>0]
        so=100*share
        if len(days)>=VA_MIN_STAYS:
            med=_st.median(days); ss=visa_days_score(med); norm=(so+ss)/200.0
            show='Open to %d%% of Passports, Median Stay %d Days'%(round(so),round(med))
            note=('I score Visitor Access in two equal halves. Openness: %d of %d passports (%d%%) can enter visa-free, on arrival or with an e-visa or ETA, scoring %.0f of 100. '
                  'Default Stay: the median stay is %d days across the %d passports with a stated number of days, scoring %.0f of 100 (30 days = 50, 90 days = 80, 180 days or more = 100). Together %.0f of 100. Method on the Methodology page.')%(len(openr),n,round(so),so,round(med),len(days),ss,norm*100)
        else:
            med=None; ss=None; norm=share
            show='Open to %d%% of Passports, Stay No Data'%round(so)
            note=('I score Visitor Access in two equal halves. Openness: %d of %d passports (%d%%) can enter visa-free, on arrival or with an e-visa or ETA, scoring %.0f of 100. '
                  'Default Stay: only %d passports have a stated number of days, fewer than the %d I need, so that half is No Data and Openness counts alone. Method on the Methodology page.')%(len(openr),n,round(so),so,len(days),VA_MIN_STAYS)
        out[d]=dict(num=norm,norm=norm,val=round(norm*100,1),show=show,note=note,src=VA_URL,ok=True,checked='2026-12-12',share=so,med=med)
    return out
VA=_visitor_access()
import csv as _csv84
WPR84='https://worldpopulationreview.com/country-rankings/safest-countries-in-the-world'
NB84='https://www.numbeo.com/crime/rankings_by_country.jsp?displayColumn=1'
USN84='https://www.usnews.com/news/best-countries/rankings/public-safety'
S84={}
for _r in _csv84.DictReader(open(GL+'safety-v2/combined.csv',encoding='utf-8')):
    if _r['n_sources']!='0' and _r['safety_avg']: S84[_r['iso2']]=dict(_r)
_S84V=sorted({float(v['safety_avg']) for v in S84.values()},reverse=True)
def _safety84(r):
    v=float(r['safety_avg']); n=int(r['n_sources']); parts=[]
    if r['safest_countries_index']: parts.append('Safest Countries Index %s'%r['safest_countries_index'])
    if r['numbeo_safety_index']: parts.append('Numbeo Safety Index %s'%r['numbeo_safety_index'])
    if r['us_news_0_100']: parts.append('U.S. News public safety rank %s of 89, %s of 100'%(r['us_news_rank_2024'],r['us_news_0_100']))
    note=('Safety %.1f of 100, the plain average of the %d source%s I have for this country, each 0 to 100 with higher safer: %s. '
          'A country with fewer sources is not penalised. The method is on the Methodology page.')%(v,n,'' if n==1 else 's','; '.join(parts))
    return dict(num=v,norm=v/100.0,val=v,show='%.1f of 100'%v,ok=True,checked='2026-12-13',src=WPR84 if (r['safest_countries_index'] or r['us_news_rank_2024']) else NB84,note=note,nsrc=n)
STAYNOTE_OLD=' Fact scored: a remote work visa that allows 12 months or more in total, including renewals.'
def load():
    C,MOD,M,codes,raw=_load80()
    for c in codes:
        for k in DROP80: raw[c].pop(k,None)
        fo=raw[c].get('foreign_ownership')
        if fo:  # yes/no fact: open to foreign ownership outside a few sensitive sectors
            y=fo['num']==1.0; fo['num']=fo['norm']=1.0 if y else 0.0
            fo['show']='Yes' if y else 'No, Restricted in Several Sectors'
            fo['note']+=' Fact scored: foreigners may own businesses outside a few sensitive sectors. Yes 100, No 0.'
        for k,x in F81.get(c,{}).items(): raw[c][k]=dict(x)
        for k,x in F81E.get(c,{}).items(): raw[c][k]=dict(x)
        for k,x in F81F['facts'].get(c,{}).items(): raw[c][k]=dict(x)
        raw[c].pop('visa_free',None)
        raw[c].pop('safety',None)
        if c in S84: raw[c]['safety']=_safety84(S84[c])
        if c in VA: raw[c]['visitor_access']=dict(VA[c])
        sv=raw[c].get('stay_visa')
        if sv: sv['note']=sv['note'].replace(STAYNOTE_OLD,' Shown, not scored: whether a remote work visa exists and how long it allows in total, including renewals.')
        x=raw[c].get('cost')
        if x: x['note']=x['note'].replace(' Lower means stronger geoarbitrage.',' Lower means stronger geoarbitrage, the gain from earning in a strong currency and living where costs are lower.')
    have=[c for c in codes if 'safety' in raw[c]]
    for c in have:
        v=raw[c]['safety']['val']; rk=1+sum(1 for d in have if raw[d]['safety']['val']>v)
        raw[c]['safety']['rank']='%s Safest of %d'%(ordinal(rk),len(have))
    return C,MOD,M,codes,raw
THR=dict(internet=float(INTERNET_FLOOR),cost=70.0,safety=2.5)
LEVER_KEYS=()
YN_KEYS=(set(POLICY_KEYS)-{'mipex_pr','mipex_nat'})|{'founder_visa','talent_visa','foreign_ownership'}
def is_weak(k,x):
    if not x: return False
    if k=='internet': return x['num']<THR['internet']
    if k=='cost': return x['num']>=THR['cost']
    if k in YN_KEYS: return x.get('norm')==0
    return False
TAGS4=[('Given','g'),('Infrastructure','i'),('Community','c'),('Entrepreneurship','e'),('Policy Lever','p')]  # rev85b: Lily's order 13 Dec 2026
GKEY=dict(TAGS4)
HEADNAME={'Policy Lever':'Policy','Infrastructure':'Infrastructure','Given':'Given','Community':'Community','Entrepreneurship':'Entrepreneurship'}
FTAG={k:g['tag'] for g in GROUPS for k in g['f']}
FTAG.update(double_tax_treaties='Policy Lever',stay_months='Policy Lever',visa_income='Policy Lever',visa_fee='Policy Lever',founder_route='Entrepreneurship',
 crowd_size='Community',nomad_association='Community',nomad_event='Community',coworking='Community',coliving='Community')
ROWSPEC=[('Given',['cost','climate']),
 ('Infrastructure',['internet','safety','healthcare','nonstop_destinations']),
 ('Community',['comm_score','crowd_size','coliving','coworking','nomad_association','nomad_event']),
 ('Entrepreneurship',['sb_quantity','founder_visa','founder_route','talent_visa','biz_entry','foreign_ownership']),
 ('Policy Lever',['visitor_access','visa_wp','settle_step','mipex_pr','mipex_nat','rw_tourist','short_tax','stay_visa','stay_months','visa_income','visa_fee','set_renew','set_family','set_pr','set_tax','tax_cat','double_tax_treaties','bank_account'])]
ROWNAME['safety']='Safety'
TILEFMT['safety']=(lambda x:'%.1f'%x['val'],'of 100')
SRCNAME['worldpopulationreview.com']='World Population Review (TravelSafe Abroad)'
SRCNAME['thenomadhq.com']='The Nomad HQ Comfort Index'
ROWNAME.update(visa_wp='Nomad Visa Score (My 2023 System)',settle_step='Path to Indefinite Residence',mipex_pr='Access to Permanent Residence (MIPEX)',mipex_nat='Access to Nationality (MIPEX)',rw_tourist='Remote Work on a Tourist Stay',short_tax='Short-Stay Tax Clarity',stay_visa='Remote Work Visa',stay_months='Longest Stay With Renewals',
 visa_income='Visa Income Floor',visa_fee='Visa Fees',set_renew='Renew Without Leaving',set_family='Family Can Join',set_pr='Counts Toward Permanent Residence',set_tax='Tax Position Stated',
 tax_cat='Tax on Foreign Income',bank_account='Bank Account for Non-Residents',sb_quantity='StartupBlink Startup Activity',founder_visa='Startup or Founder Visa',
 founder_route='Other Entrepreneur Route',talent_visa='Talent Visa',biz_entry='Business Entry (B-READY)',foreign_ownership='Foreign Ownership Open',visitor_access='Visitor Access')
BDF=[(k,ROWNAME[k]) for _t,ks in ROWSPEC for k in ks]
BDG={k:g['k'] for g in GROUPS for k in g['f']}
SRCNAME.update({'data.worldbank.org':'World Bank B-READY 2025','lilygoose89.github.io':'My Nomad Visa Database','www.mipex.eu':'MIPEX'})
LEGEND=('<p class="nci-legend small" aria-label="Legend">'+''.join('<span class="nci-lg"><i class="nci-sw s-%s"></i>%s</span>'%(GKEY[t],t) for t,_ in TAGS4)+'<span class="nci-lg nci-lgw"><i class="nci-sw nci-swc"></i>Weak Value</span></p>')
# rev83: the Index list is a data grid. One row per country; one column per fact; raw values; cell tint = points.
def _compact(n):
    return ('%dk'%round(n/1000.0)) if n>=10000 else (('%.1fk'%(n/1000.0)).replace('.0k','k') if n>=1000 else '%d'%n)
def _crowd(x):
    m=re.match(r'([\d,]+) Here Now',x['show'])
    if m: return '%s <em>now</em>'%_compact(int(m.group(1).replace(',','')))
    m=re.match(r'([\d,]+) Member Visits',x['show'])
    return ('%s <em>visits</em>'%_compact(int(m.group(1).replace(',','')))) if m else None
_STEP={'Permanent Residence':'Permanent','Unlimited Renewals':'Unlimited','No Path':'No Path','No Renewal or Residence Path':'No Path','No Programme':'None'}
_TAX={'No Personal Income Tax':'No Income Tax','Exempt Under a Remote Work Visa':'Visa Exempt','Remittance Basis':'Remittance','Territorial, Foreign Income Not Taxed':'Territorial','Special Regime for Newcomers':'Special Regime','Taxed on Worldwide Income If Resident':'Worldwide'}
_TAXSTEP={'Worldwide':('1/5','Taxed on Worldwide Income if Resident'),'Special Regime':('2/5','Special Regime for Newcomers'),'Remittance':('3/5','Remittance Basis'),'Territorial':('3/5','Territorial, Foreign Income Not Taxed'),'Visa Exempt':('4/5','Exempt Under a Remote Work Visa'),'No Income Tax':('5/5','No Personal Income Tax')}
def _yn(x): return 'Yes' if x['show'].startswith('Yes') else 'No'
# key, header label, weight group (None for parts of Community), cell formatter (returns html or None for No Data), sort direction
# rev85: cluster columns. Community and Entrepreneurship show one 0-100 score; their inputs open sideways. Labels are one word; full names and definitions are in the tooltips.
_G_ENTRE=[g for g in GROUPS if g['k']=='entre'][0]
def entre_score(rc):
    ks=avail(rc,_G_ENTRE)
    return (100.0*sum(rc[k]['norm'] for k in ks)/len(ks)) if ks else None
_CLU={'community':('Community',['crowd_size','coworking','coliving','nomad_association','nomad_event']),'entre':('Entrepreneurship',['sb_quantity','founder_visa','talent_visa','biz_entry','foreign_ownership'])}
# key, header label, weight group, formatter (None means No Data), sort direction, role (cluster, part, single), cluster key
GRID=[
 ('cost','Cost','cost',lambda x:'%.1f'%x['num'],-1,'single',None),
 ('climate','Climate','nature',lambda x:'%.1f'%x['val'],1,'single',None),
 ('internet','Internet','internet',lambda x:'%d <em>Mbps</em>'%rnd(x['num']),1,'single',None),
 ('safety','Safety','safety',lambda x:'%.1f'%x['val'],1,'single',None),
 ('healthcare','Health','health',lambda x:'%.1f'%x['num'],1,'single',None),
 ('nonstop_destinations','Flights','flights',lambda x:'%d <em>dest</em>'%x['num'],1,'single',None),
 ('comm_score','Community','community',lambda x:'%d'%round(x['val']),1,'cluster','community'),
 ('crowd_size','Crowd','community',_crowd,1,'part','community'),
 ('coworking','Coworking','community',lambda x:'%d'%x['val'],1,'part','community'),
 ('coliving','Coliving','community',lambda x:None if x['show']=='Not Yet Counted' else '%d'%x['val'],1,'part','community'),
 ('nomad_association','Association','community',lambda x:e(x['show']),1,'part','community'),
 ('nomad_event','Festival','community',lambda x:e(x['show']),1,'part','community'),
 ('entre','Entrepreneurship','entre',lambda x:'%d'%round(x['val']),1,'cluster','entre'),
 ('sb_quantity','Startups','entre',lambda x:'%.2f'%x['val'],1,'part','entre'),
 ('founder_visa','Founder','entre',_yn,1,'part','entre'),
 ('talent_visa','Talent','entre',_yn,1,'part','entre'),
 ('biz_entry','Business','entre',lambda x:'%d'%round(x['val']),1,'part','entre'),
 ('foreign_ownership','Foreign','entre',_yn,1,'part','entre'),
 ('visitor_access','Visa','visafree',lambda x:('%d<em>d</em>'%round(x['med'])) if x.get('med') else '\u2014',1,'single',None),  # Visit Visa cell shows the median stay in days; a dash when there is none
 ('visa_wp','Visa*','visa',lambda x:e('None' if x['show'].startswith('No Programme') else ('Closed' if x['show']=='Programme Closed' else '%d'%x['val'])),1,'single',None),
 ('settle_step','Path','ladder',lambda x:e(_STEP.get(x['show'],x['show'])),1,'single',None),
 # ROR-143 (13 Dec 2026): Tax shows its existing tier as a step of 5, lowest to highest score; the tier meaning goes in data-mean for the cell hover.
 ('tax_cat','Tax','tax',lambda x:_TAXSTEP[_TAX.get(x['show'],x['show'])][0],1,'single',None),
 ('bank_account','Bank','bank',_yn,1,'single',None)
]
COLDEF={
 'comm_score':('Community Score','My 0 to 100 score from Who\u2019s There, Coliving, Coworking, Nomad Association and Nomad Festival.'),
 'crowd_size':('Nomad Crowd','Remote workers here now, or logged visits where there is no here-now figure (Nomads.com).'),
 'coworking':('Coworking Spaces','Spaces listed on Coworker.com.'),
 'coliving':('Coliving Spaces','Coliving space pages listed on Coliving.com.'),
 'nomad_association':('Nomad Association','A national digital nomad association: Strong, Partial or Absent.'),
 'nomad_event':('Nomad Festival','Counts recurring nomad festivals, plus summits, conferences and similar gatherings. Partial means it is not shown to recur.'),
 'cost':('Resident Cost of Living','Numbeo Cost of Living Index, excluding rent, New York = 100. Lower is cheaper.'),
 'internet':('Internet Speed','Median fixed broadband download speed in Mbps (Speedtest Global Index).'),
 'safety':('Safety','Plain average of the 0 to 100 safety scores I have for the country. Higher is safer.'),
 'climate':('Climate Comfort Score','The plain average of the yearly comfort scores The Nomad HQ Comfort Index gives the country’s cities, 0 to 100. Higher is more comfortable. The Nomad HQ scores each month 55% on temperature (full marks for a day-night average of 18 to 25°C) and 45% on rain, and averages the twelve months. Countries with no Nomad HQ city show —.'),
 'healthcare':('Health Care','Numbeo Health Care Index. Higher is better.'),
 'nonstop_destinations':('Flight Access','Nonstop destinations from the main airport.'),
 'visitor_access':('Visitor Access','The cell shows the median stay in days allowed for the passports that get a stated number of days. A dash means fewer than three passports have a stated number of days, or there is no data. The score also counts the share of passports that can enter visa-free, on arrival, or with an e-visa or ETA.'),
 'visa_wp':('Nomad Visa Score','My 2023 Digital Nomad Visa Scoring System, out of 100.'),
 'settle_step':('Path to Indefinite Residence','The deepest step reachable without starting over.'),
 'tax_cat':('Tax on Foreign Income','How the country taxes foreign income.'),
 'bank_account':('Bank Account for Non-Residents','Whether a non-resident can open one.'),
 'entre':('Entrepreneurship Score','Plain average of the 0 to 100 scores of the startup inputs a country has.'),
 'sb_quantity':('StartupBlink Startup Activity','StartupBlink Quantity Score.'),
 'founder_visa':('Startup or Founder Visa','Whether the country offers one.'),
 'talent_visa':('Talent Visa','Whether the country offers one.'),
 'biz_entry':('Business Entry (B-READY)','World Bank B-READY Business Entry score, 0 to 100.'),
 'foreign_ownership':('Foreign Ownership Open','Whether foreigners may own businesses outside a few sensitive sectors.')}
GRIDK={r_[0] for r_ in GRID}
SORTX=[('visa_wp','Nomad Visa Score',1),('settle_step','Path to Indefinite Residence',1),('mipex_pr','MIPEX Permanent Residence',1),('mipex_nat','MIPEX Nationality',1),('internet','Internet Speed',1),('cost','Resident Cost of Living',-1),('safety','Safety',1),('climate','Climate Comfort Score',1),('visitor_access','Visitor Access',1),
 ('stay_months','Longest Remote Work Visa Stay',1),('tax_cat','Tax on Foreign Income',1),('sb_quantity','StartupBlink Startup Activity',1),('comm_score','Community Score',1),
 ('healthcare','Health Care',1),('biz_entry','Business Entry (B-READY)',1),('visa_income','Lowest Visa Income Floor',-1),('nonstop_destinations','Flight Access',1),('coworking','Coworking Spaces',1),
 ('crowd_size','Nomad Crowd',1),('coliving','Coliving Spaces',1),('nomad_association','Nomad Association',1),('nomad_event','Festival',1),('bank_account','Bank Account',1),('founder_visa','Founder Visa',1),('talent_visa','Talent Visa',1),('foreign_ownership','Foreign Ownership Open',1),('entre','Entrepreneurship Score',1)]
_VALSORT={'stay_months','visa_income','climate','sb_quantity','visa_wp','coworking','comm_score','coliving','crowd_size','biz_entry'}
_NORMSORT={'nomad_association','nomad_event','bank_account','founder_visa','talent_visa','foreign_ownership','tax_cat'}
def sortval(k,x):
    if x is None: return None
    if k=='coliving' and x['show']=='Not Yet Counted': return None
    if k in _VALSORT: return float(x['val']) if x.get('val') is not None else None
    if k=='visitor_access': return float(x['num'])
    if k in _NORMSORT: return float(x['norm']) if x.get('norm') is not None else None
    return float(x['num']) if x.get('num') is not None else (float(x['norm']) if x.get('norm') is not None else None)
def _gtag(g): return [q for q in GROUPS if q['k']==g][0]['tag']
def _on(g,v): return VIEWS[v].get(g,0)>0
def _fact(rc,k):
    if k=='entre':
        v=entre_score(rc)
        return None if v is None else dict(val=v,num=v/100.0,norm=v/100.0,show='%d'%round(v))
    return rc.get(k)
def _bar(rc,v='visit'):
    got={t:0.0 for t,_ in TAGS4}; av=0.0
    for g in GROUPS:
        w=VIEWS[v].get(g['k'],0)
        if not w: continue
        ks=avail(rc,g)
        if not ks: continue
        av+=w; got[g['tag']]+=w*sum(rc[k]['norm'] for k in ks)/len(ks)
    return {t:(100*got[t]/av if av else 0.0) for t,_ in TAGS4}

# rev85 polish: source and check date for the hover info boxes (same fallback date as the country pages)
SRC85={}; CK85={}; RAWK={}
def _host85(u):
    try: return srcname(u)
    except Exception: return ''
def _ck85(x):
    try: return dshort(x.get('checked') or UNCHECKED)
    except Exception: return ''
def _grp_ck(g):  # most common check date among the group's records; Unchecked when none carries one
    import collections
    xs=[x for f in g['f'] for x in RAWK.get(f,[])]
    return collections.Counter(_ck85(x) for x in xs).most_common(1)[0][0] if xs else 'Unchecked'
def _src85(X,k):
    if k=='entre':
        ks=[f for f in _G_ENTRE if f in X and X[f].get('norm') is not None and X[f].get('src')]
        if not ks: return None
        names=[]
        for f in ks:
            n=_host85(X[f]['src'])
            if n not in names: names.append(n)
        return (', '.join(names),'',_ck85(X[ks[0]]))
    x=X.get(k)
    if not x or not x.get('src'): return None
    return (_host85(x['src']),x['src'],_ck85(x))
HSRC85={
 'comm_score':('Nomads.com, association sites, event pages','methodology/#sources'),
 'crowd_size':('Nomads.com','https://nomads.com/'),
 'coworking':('Coworker.com, CoworkAtlas where Coworker lists none','https://www.coworker.com/'),
 'coliving':('Coliving.com','https://coliving.com/'),
 'nomad_association':('Each association\u2019s own site or LinkedIn page','methodology/#sources'),
 'nomad_event':('Event pages found by web search','methodology/#sources'),
 'internet':('Speedtest Global Index','https://www.speedtest.net/global-index'),
 'cost':('Numbeo','https://www.numbeo.com/cost-of-living/rankings_by_country.jsp'),
  'nature':('The Nomad HQ Comfort Index','https://thenomadhq.com/comfort-index'),
  'climate':('The Nomad HQ Comfort Index','https://thenomadhq.com/comfort-index'),
 'sb_quantity':('StartupBlink','https://www.startupblink.com/'),
 'biz_entry':('World Bank B-READY 2025','https://data.worldbank.org/indicator/IC.BRE.BE.OS'),
 'foreign_ownership':('US State Dept, Investment Climate 2025','https://www.state.gov/reports/2025-investment-climate-statements/'),
 'safety':('World Population Review (TravelSafe Abroad, U.S. News), Numbeo','methodology/#safety'),
 'nonstop_destinations':('Wikipedia airport tables','methodology/#sources'),
 'visitor_access':('Passport Index dataset','https://github.com/ilyankou/passport-index-dataset'),
 'visa_wp':('My Nomad Visa Database and official programme pages','../nomad-visas/'),
 'settle_step':('My Nomad Visa Database and official programme pages','../nomad-visas/'),
 'tax_cat':('Official government and tax authority pages','methodology/#sources'),
 'bank_account':('Official bank and government pages','methodology/#sources'),
 'entre':('StartupBlink, official visa pages, World Bank B-READY, US State Dept','methodology/#sources'),
 'founder_visa':('Official government pages','methodology/#sources'),
 'talent_visa':('Official government pages','methodology/#sources'),
}
def _init85(raw):
    import collections
    for c,X in raw.items():
        for k,x in X.items():
            if isinstance(x,dict): RAWK.setdefault(k,[]).append(x)
    for k,l,g,_f,_d,role,cl in GRID:
        if k in HSRC85:
            SRC85[k]=HSRC85[k]
            xs=[x for x in RAWK.get(k,[])]
            if k=='entre': xs=[x for f in ['sb_quantity','founder_visa','talent_visa','biz_entry','foreign_ownership'] for x in RAWK.get(f,[])]
            if xs: CK85[k]=collections.Counter(_ck85(x) for x in xs).most_common(1)[0][0]
            continue
        if k=='entre':
            ks=['sb_quantity','founder_visa','talent_visa','biz_entry','foreign_ownership']
            names=[]
            for f in ks:
                for x in RAWK.get(f,[]):
                    n=_host85(x.get('src') or '')
                    if n and n not in names: names.append(n)
            SRC85[k]=(', '.join(names),'')
            CK85[k]=_ck85(next((x for f in ks for x in RAWK.get(f,[]) if x.get('checked')),{}))
            continue
        xs=[x for x in RAWK.get(k,[]) if x.get('src')]
        if not xs: continue
        cnt=collections.Counter(_host85(x['src']) for x in xs)
        top=cnt.most_common()
        if k=='safety' or len(top)>3:
            names=[n for n,_ in top][:4]
            SRC85[k]=(', '.join(names),'')
        else:
            n=top[0][0]; u=next(x['src'] for x in xs if _host85(x['src'])==n)
            SRC85[k]=(n if len(top)==1 else n+' and others', u if len(top)==1 else '')
        cks=collections.Counter(_ck85(x) for x in xs)
        CK85[k]=cks.most_common(1)[0][0]

def grid_legend():
    return ('<p class="nci-legend small" aria-label="Bar and Column Colours">'+''.join('<span class="nci-lg"><i class="nci-sw s-%s"></i>%s</span>'%(GKEY[t],'Policy' if t=='Policy Lever' else t) for t,_ in TAGS4)+
            '</p>')
def grid_head():
    ths=''
    for k,l,g,_f,_d,role,cl in GRID:
        t=GKEY[_gtag(g)]
        off='' if (_on(g,'visit') and role!='part') else ' off'
        full,df=COLDEF[k]
        tg=''
        if role=='cluster':
            nm=_CLU[cl][0]
            tg='<button type="button" class="ng-tg" data-cl="%s" aria-expanded="false" aria-label="Show %s Inputs" title="Show %s Inputs">\u203a</button>'%(cl,nm,nm)
        ths+=('<th scope="col" class="f ng-s t-%s%s%s" data-g="%s" data-k="%s" data-full="%s" data-def="%s" data-src="%s" data-surl="%s" data-ck="%s"%s><span class="ng-h"><button type="button" class="ng-hk" data-k="%s" aria-label="%s, sort">%s</button>%s</span></th>'
              %(t,off,' part' if role=='part' else '',g,k,e(full),e(df),e(SRC85.get(k,('',''))[0]),e(SRC85.get(k,('',''))[1]),e(CK85.get(k,'')),(' data-cl="%s"'%cl) if cl else '',k,e(full),e(l),tg))
    return ('<thead><tr><th scope="col" class="g-rk" title="Rank"><span class="vh">Rank</span><span aria-hidden="true">#</span></th><th scope="col" class="g-cn ng-s" data-k="country"><span class="ng-h"><button type="button" class="ng-hk" data-k="country" aria-label="Country, sort">Country</button></span></th>'
            '<th scope="col" class="g-sc ng-s" data-k="" title="Score out of 100 for the view"><span class="ng-h"><button type="button" class="ng-hk is-on" data-k="" aria-label="Score, sort">Score</button></span></th><th scope="col" class="g-bar" title="The bar splits the score by the colours in the key">Mix</th>'+ths+'<th class="g-sp" aria-hidden="true"></th></tr></thead>')
def dense_row(c,r,names,slugs,C,raw,prov):
    X=raw[c]; tds=''
    for k,l,g,fmt,_d,role,cl in GRID:
        x=_fact(X,k); v=None
        if x is not None:
            try: v=fmt(x)
            except Exception: v=None
        t=GKEY[_gtag(g)]
        off='' if (_on(g,'visit') and role!='part') else ' off'
        sx=_src85(X,k)
        a='class="f t-%s%s%s%s" data-g="%s" data-k="%s"%s%s'%(t,' nd' if v is None else '',off,' part' if role=='part' else '',g,k,(' data-cl="%s"'%cl) if cl else '',(' data-src="%s" data-surl="%s" data-ck="%s"'%(e(sx[0]),e(sx[1]),e(sx[2]))) if sx else '')
        if k=='tax_cat' and v is not None: a+=' data-mean="%s"'%e(_TAXSTEP[_TAX.get(x['show'],x['show'])][1])  # ROR-143
        if v is None: tds+=('<td %s><i>\u2014</i></td>' if k=='visitor_access' else '<td %s><i role="img" aria-label="No Data">\u2014</i></td>')%a
        elif k=='visitor_access' and v=='\u2014':
            tds+='<td %s><i>\u2014</i></td>'%(a.replace('class="f ','class="f nd ',1))
        else:
            p=x.get('norm'); st=(' style="--p:%.2f"'%max(0.0,min(1.0,p))) if p is not None else ''
            tds+='<td %s%s><b>%s</b></td>'%(a,st,v)
    bp=_bar(X)
    bar='<td class="g-bar"><span class="nci-stack" aria-hidden="true">'+''.join('<span class="nci-seg s-%s" style="width:%.2f%%"></span>'%(GKEY[t],bp[t]) for t,_ in TAGS4)+'</span></td>'
    fl=' \u00b7 '.join(x for x in (('Provisional' if prov else ''),('Below Internet Floor' if r.get('gated') else '')) if x)
    return ('<tr class="gr%s" data-c="%s" data-r="%s"%s data-href="%s/"><td class="g-rk">%d</td><th scope="row" class="g-cn"><a class="g-n" href="%s/">%s</a><small><span class="rg">%s</span><span class="fl">%s</span></small>%s</th>'
            '<td class="g-sc">%s</td>%s%s</tr>')%(
            (' is-prov' if prov else '')+(' is-gated' if r.get('gated') else ''),c,e(C[c]['region']),' hidden' if r['rank']>20 else '',slugs[c],r['rank'],slugs[c],e(names[c]),e(C[c]['region']),e(fl),('&nbsp;<span class="fm" tabindex="0" role="img" aria-label="'+e(fl)+'" data-note="'+e(fl)+'">'+('P' if prov else '')+('!' if r.get('gated') else '')+'</span>' if fl else ''),
            r['score'] if r['score'] is not None else '—',bar,tds+'<td class="g-sp" aria-hidden="true"></td>')
def _xs(rc):
    d={k:sortval(k,rc.get(k)) for k,_l,_d in SORTX if rc.get(k) is not None and sortval(k,rc.get(k)) is not None}
    es=entre_score(rc)
    if es is not None: d['entre']=es
    return d
_frow80=frow
def frow(k,X,pts,fw,av):
    x=X.get(k)
    if x is not None and x.get('norm') is None:
        X=dict(X); X[k]=dict(x,norm=0.0)
    return _frow80(k,X,pts,fw,av)
_how80=how_html
def wlist(v):
    W=VIEWS[v]; dec=DECIDED.get(v,set())
    return ', '.join('%s %g%s'%(g['n'],W[g['k']],' (decided)' if g['k'] in dec else '') for g in sorted(GROUPS,key=lambda g:-W.get(g['k'],0)) if W.get(g['k']))
CLUSTSEC85=('<h3>Clusters in the Grid</h3><p class="measure">The Index grid shows one score for each cluster of related facts. The arrow beside a cluster opens its inputs sideways, and each country page lists every input with its source and check date.</p>'
 '<p class="measure"><strong>Community</strong> is my Community Score, 0 to 100, which already combines Who\u2019s There, Coliving, Coworking, Nomad Association and Nomad Festival with the weights described in Community and Coworking above. Its inputs open as Crowd, Coworking, Coliving, Association and Festival.</p>'
 '<p class="measure"><strong>Entrepreneurship</strong> is the plain average of the 0 to 100 scores of the inputs a country has, out of StartupBlink startup activity, startup or founder visa, talent visa, B-READY Business Entry and foreign ownership. It shows only when at least two inputs have data. It is the same number the score already uses, so ranks do not change.</p>'
 '<p class="measure">The bar and the columns share five colours: Policy, Infrastructure, Given, Community and Entrepreneurship. A column takes the colour of the part of the bar it feeds, and a stronger tint means a higher score on that fact.</p>')
def _ids(h):
    return re.sub(r'<h3>([^<]+)</h3>',lambda m_:'<h3 id="%s">%s</h3>'%(re.sub(r'[^a-z0-9]+','-',m_.group(1).lower()).strip('-'),m_.group(1)),h)
def how_html(groups_li,order):
    fl,fu=INTERNET_FLOOR,INTERNET_FULL
    INTERNET_ZERO=globals().get('INTERNET_ZERO',0)
    old=_how80(groups_li,order)
    i=old.index('<h3>Visa-Free Stay</h3>'); j=old.rfind('</section>'); j=len(old) if j<i else j
    keep=old[i:j].replace('Community is worth 24 points, and its Community Score runs','The Community Score runs')
    keep=keep.replace('It measures what a resident pays, which suits a 12-month stay.','It measures what a resident pays, which suits the longer stays in Stay and Settle.')
    keep=keep.replace(' and StartupBlink (shown, not scored)','')
    keep=re.sub(r'<h3>Visa-Free Stay</h3>.*?(?=<h3>)',lambda m_:VSEC,keep,flags=re.S)
    keep=re.sub(r'<li>Visa-Free Stay: .*?</li>',lambda m_:SRCVA,keep,flags=re.S)
    keep=re.sub(r'<li>Safety: .*?</li>',lambda m_:SRCSAFE84,keep,flags=re.S)
    keep=keep.replace('<h3>Visitor Access</h3>',SAFESEC84+'<h3>Visitor Access</h3>',1)
    newsrc=('<li>Startup activity: <a href="https://www.startupblink.com/" rel="noopener">StartupBlink</a> Global Startup Ecosystem Index 2026, the Quantity Score on each country page, used with StartupBlink\u2019s permission. Its Quality Score is in its paid PRO tier, and its Business Score is left out because it already counts cost and internet.</li>'
      '<li>Business entry: <a href="https://data.worldbank.org/indicator/IC.BRE.BE.OS" rel="noopener">World Bank B-READY 2025</a>, Business Entry overall score, about 100 economies.</li>'
      '<li>Tax, remote work on a tourist stay, startup, founder and talent visas: official government and tax authority pages, found with Exa search and read 12 Dec 2026. Rows read only on a secondary source are marked Unverified.</li>'
      '<li>Migrant integration: <a href="https://www.mipex.eu/download-pdf" rel="noopener">MIPEX</a> official data files, the 2025 edition for the EU and Canada (latest year 2023 or 2024) and the 2020 edition (2019) for the other countries it covers. Shown, not scored.</li><li>Remote work visas, stay lengths, income floors, fees and Settle facts: my <a href="../../nomad-visas/">Nomad Visa Database</a> and each programme\u2019s official page, criteria checked 12 Dec 2026. Income floors are converted to US dollars at the European Central Bank reference rates of 11 Dec 2026.</li>')
    k=keep.rfind('</ul>'); keep=keep[:k]+newsrc+keep[k:]
    views=''.join('<h3>%s</h3><p class="measure">%s</p><p class="measure small"><strong>Weights:</strong> %s.</p>'%(VNAME[v],e(VNOTE[v]),e(wlist(v))) for v in VORDER)
    return _ids('<section class="nci-how" id="how"><h2>How This Works</h2>'
      '<p class="measure">I rank every country and territory with data on the same facts, seen three ways. Visit, the default, is a tourist stay of up to about three months. Stay is living somewhere on a remote work visa. Settle is staying indefinitely. Every view uses the same facts; only the weights change, and each view says what it values and where it leans. Policymakers can see where their country stands in each, and remote workers can compare countries for the trip they have in mind.</p>'
      '<p class="measure">The Index is a grid: one row per country, one column per fact in the view, each showing the raw figure. A darker cell adds more points to the score. Click any column header to rank the whole list by that one fact alone. Set Your Own Weights starts from the view you picked.</p>'
      +views+
      '<p class="measure">Weights marked decided are mine and settled. The rest are starting weights I am still testing, and all three views are drafts.</p>'
      '<h3>How Visas Count</h3>'
      '<p class="measure">Visit uses Visitor Access alone, described above. Whether a country says plainly that remote work is allowed on a tourist stay is shown as a policy lever and is not scored.</p>'
      '<p class="measure">Stay scores each country\u2019s best remote work visa in my <a href="../../nomad-visas/">Nomad Visa Database</a> with my 2023 Digital Nomad Visa Scoring System. Green flags add points: application fully online 20, open to all nationalities 20, multiple entry 20, application in English 10, processing under two weeks 10, a fee of US$200 or less 5, and a minimum income under US$45,000 a year 5. Red flags take points away: a minimum stay, single entry or applying only at an embassy 20 each, a fee of US$1,000 or more 10, processing over six weeks 10, a minimum income over US$60,000 5, and 5 each for proof of accommodation, a booked flight, a local bank account, a birth certificate, a business plan or country-specific licences. Tax is not part of this score, because it counts once, through the tax scale. The total is capped between 0 and 100. A criterion the official pages do not state earns nothing either way. A country with no programme scores 0. Provisional. My Nomad Visa Database is still being filled in, so these scores will change.</p>'
      '<p class="measure">Settle scores the deepest step a remote worker can reach without starting over: unlimited renewals 60, permanent residence 85, a path to citizenship 100. Only the deepest step counts. These step values are my proposal and still open to tuning. A step counts only when an official government or legislation source states it. A status that official sources say does not lead on, or that cannot be converted, scores 0 (No Path). A visa that is renewable with no stated limit, or whose path official sources do not settle, shows No Data. A country with no programme scores 0.</p>'
      '<p class="measure">Other visa facts, such as renewing without leaving, family joining, the longest stay, income floors and fees, are shown and sortable but not scored. MIPEX scores for access to permanent residence and to nationality are shown for the 56 countries MIPEX covers, but not scored, because they measure paths for all migrants rather than for remote workers. Remote work on a tourist stay and short-stay tax are shown, not scored. Tax on Foreign Income uses my tax scale: no personal income tax 100, exempt under a remote work visa 90, remittance basis or territorial 70, special regime for newcomers 60, taxed on worldwide income if resident 20.</p>'
      '<p class="measure">Entrepreneurship counts in every view and works like Community: five parts, each a fifth, with missing parts left out, and it counts only when at least two parts have data. They are StartupBlink startup activity (log scale against the highest country), a startup or founder visa, a talent visa, World Bank B-READY Business Entry (score out of 100) and foreign ownership. Founder and talent visas count separately. Bank accounts are not part of it, because every remote worker who stays needs one; they count in Stay and Settle.</p>'
      '<h3>Internet Speed</h3>'
      '<p class="measure">Internet counts as a weight only. Full Marks at %d Mbps. A slower speed, or no measured speed, lowers or leaves out the Internet score, but never moves a country below the rest: in every view, countries are ordered by Provisional status, then by score.</p>'%(fu,)+
      '<h3>How Scores Work</h3>'
      '<p class="measure">Each fact is scored from 0 to 1 and then weighted. Internet is scored on a straight line from %d Mbps or less, which scores 0, to %d Mbps or more, which scores 100. Safety is scored directly on its 0 to 100 value. Cost of living, health care and flight access are scaled across the countries in the index, flipped where lower is better. Climate is the average of the country’s Nomad HQ Comfort Index city scores, from 0 to 100, divided by 100. A country\u2019s score is the weighted average of the facts it has data for, times 100. Missing data is missing, not zero. A country is Provisional when less than 80%% of the view\u2019s weight has data, and is listed after the others.</p>'%(INTERNET_ZERO,fu)
      +keep+
      CLUSTSEC85+
      '<h3>Use the Data</h3><p class="measure">The full dataset, with every value, source and check date and the score and rank in each view, is open at <a href="../data.json">data.json</a>, for researchers, journalists and AI agents. I built the first version with a team at the Grok Bot Hackathon Chiang Mai on 12 December 2026.</p>'
      '<p class="measure"><strong>This is research, not legal, tax or immigration advice.</strong> Check official sources before acting.</p>'
      '</section>')

# ---- weights panel (13 Dec 2026): grouped by cluster, coloured, with default ticks and hover notes ----
_WLAB_X=dict(clarity='Clarity',stay='Duration',mipex='MIPEX',settle='Settling')
_WEXTRA={  # groups with no grid column: long name, what it is, source, link; all from existing method text
 'clarity':('Visit Clarity','Remote Work on a Tourist Stay and Short-Stay Tax Clarity. Shown on country pages.','Official government and tax authority pages','methodology/#sources'),
 'stay':('Remote Work Visa','Whether a remote work visa exists and how long it allows in total, including renewals.','My Nomad Visa Database and official programme pages','../nomad-visas/'),
 'mipex':('MIPEX Residence and Nationality','MIPEX scores for access to permanent residence and to nationality, for the 56 countries it covers.','MIPEX official data files','methodology/#sources'),
 'settle':('Path to Settling','Renew Without Leaving, Family Can Join, Counts Toward Permanent Residence and Tax Position Stated.','My Nomad Visa Database and official programme pages','../nomad-visas/'),
}
def _wz(gk,v):
    # stated reasons only, taken from the Methodology text; empty means no stated reason
    if v=='visit' and gk in ('visa','ladder','stay','settle'): return 'Visit ranks a tourist stay of up to about three months, so visas and residency do not count.'
    if gk=='mipex': return 'Shown, not scored, because MIPEX measures paths for all migrants rather than for remote workers.'
    if gk=='visafree' and v=='stay': return 'Visitor Access is Visit’s visa fact. Stay scores the best remote work visa instead.'
    if gk=='visafree' and v=='settle': return 'Settle’s visa fact is the deepest step you can reach, not Visitor Access.'
    if gk=='visa' and v=='settle': return 'Settle’s visa fact is the deepest step you can reach, not the visa score.'
    if gk=='ladder' and v=='stay': return 'Stay’s visa fact is the best remote work visa, not the path to residence.'
    if gk=='bank' and v=='visit': return 'Bank accounts count in Stay and Settle.'
    return ''
def _wfirst():
    fi={}
    for i,(k,l,g,_f,_d,role,cl) in enumerate(GRID): fi.setdefault(g,(k,l,i))
    return fi
def _pm85():
    fi=_wfirst(); pm={}
    for g in GROUPS:
        gk=g['k']
        if gk in fi:
            k,l,_i=fi[gk]; full,df=COLDEF[k]; sn=SRC85.get(k,('',''))
            n,d,s_,u,ck=full,df,sn[0],sn[1],CK85.get(k,'')
        else:
            n,d,s_,u=_WEXTRA[gk]; l=_WLAB_X[gk]; ck=_grp_ck(g)
        z={v:_wz(gk,v) for v in VORDER if not VIEWS[v].get(gk,0)}
        pm[gk]=dict(l=l,n=n,d=d,s=s_,u=u,ck=ck,z=z)
    return pm
def _gm86():
    # v2: one slider per colour group. Members are the weight groups that carry weight in at least one view.
    fi=_wfirst(); pm=_pm85(); gm={}
    for t,key in TAGS4:
        ks=[g['k'] for g in GROUPS if g['tag']==t and any(VIEWS[v].get(g['k'],0)>0 for v in VORDER)]
        ks.sort(key=lambda k:fi[k][2] if k in fi else 999)
        sp={}
        for v in VORDER:
            tot=sum(VIEWS[v].get(k,0) for k in ks)
            if tot>0: sp[v]={k:VIEWS[v].get(k,0)/tot for k in ks}; sp[v+'_from']=v
        if not any(v in sp for v in VORDER):
            for v in VORDER: sp[v]={k:1.0/len(ks) for k in ks}; sp[v+'_from']='equal'
        else:
            for v in VORDER:
                if v not in sp:
                    src=next(u for u in VORDER if u in sp)
                    sp[v]=dict(sp[src]); sp[v+'_from']=src
        mem=[]
        for k in ks:
            m=pm[k]; mem.append(dict(k=k,l=m['l'],n=m['n'],s=m['s'],ck=m['ck'],w={v:VIEWS[v].get(k,0) for v in VORDER}))
        gm[key]=dict(t=t,n='Policy' if t=='Policy Lever' else t,ks=ks,m=mem,sp=sp,
                     d={v:sum(VIEWS[v].get(k,0) for k in ks) for v in VORDER})
    return gm
_CPARTS=['crowd_size','coliving','coworking','nomad_association','nomad_event']
_EPARTS=['sb_quantity','founder_visa','talent_visa','biz_entry','foreign_ownership']
_SUBLAB={'crowd_size':'Crowd','coliving':'Coliving','coworking':'Coworking','nomad_association':'Association','nomad_event':'Festival',
         'sb_quantity':'Startups','founder_visa':'Founder','talent_visa':'Talent','biz_entry':'Business','foreign_ownership':'Foreign'}
def _subs86():
    cw=dict(crowd_size=COMM_SPLIT['crowd'],coliving=COMM_SPLIT['coliving'],coworking=COMM_SPLIT['coworking'],nomad_association=COMM_SPLIT['assoc'],nomad_event=COMM_SPLIT['event'])
    out={}
    for gk,key,ks,ws in (('community','c',_CPARTS,cw),('entre','e',_EPARTS,{k:1.0 for k in _EPARTS})):
        tot=sum(ws.values())
        out[key]=dict(g=gk,p=[dict(k=k,l=_SUBLAB[k],n=COLDEF[k][0],d=COLDEF[k][1],s=SRC85.get(k,('',''))[0],ck=CK85.get(k,''),w=round(100.0*ws[k]/tot,4)) for k in ks])
    return out
_PPARTS=[('visafree','Entry'),('visa','Visa'),('ladder','Path'),('tax','Tax'),('bank','Bank')]
def _psubs86():
    pm=_pm85(); out=[]
    for k,l in _PPARTS:
        m=pm[k]
        out.append(dict(k=k,l=l,n=m['n'],d=m['d'],s=m['s'],ck=m['ck'],w={v:VIEWS[v].get(k,0) for v in VORDER},
                        z={v:(_wz(k,v) or 'Not counted in this view.') for v in VORDER if not VIEWS[v].get(k,0)}))
    return out
def _wpanel_body():
    gm=_gm86(); W=VIEWS['visit']
    tot={key:gm[key]['d']['visit'] for _t,key in TAGS4}; allw=sum(tot.values()) or 1
    track=''.join('<span class="nci-seg s-%s" style="width:%.2f%%"></span>'%(key,100.0*tot[key]/allw) for _t,key in TAGS4)
    bar=('<div class="nci-wbar"><div class="nci-wtrack" aria-hidden="true">'+track+'</div><p class="nci-wtot small" id="nci-wtot">Total %g</p></div>'%allw)
    sl=''
    for t,key in TAGS4:
        d=tot[key]
        sl+=('<div class="nci-sl wc-%s%s" data-t="%s" tabindex="0"><div class="nci-slh"><span class="nci-sln">%s</span><output for="wt-%s">%g</output></div>'
             '<div class="nci-rng"><input id="wt-%s" type="range" min="0" max="100" step="0.5" value="%g" aria-label="%s"><i class="nci-dm" aria-hidden="true"></i></div></div>')%(
             key,'' if d else ' is-zero',key,e(gm[key]['n']),key,d,key,d,e(gm[key]['n']))
        if key in ('c','e'):
            sb=_subs86()[key]
            sl+='<div class="nci-subs wc-%s" data-t="%s">'%(key,key)+''.join(
                ('<div class="nci-sub" data-p="%s" tabindex="0"><span class="nci-sln">%s</span>'
                 '<div class="nci-rng"><input id="ws-%s" type="range" min="0" max="100" step="1" value="%g" aria-label="%s"><i class="nci-dm" aria-hidden="true"></i></div><output for="ws-%s">%g%%</output></div>')%(
                 p['k'],e(p['l']),p['k'],p['w'],e(p['n']),p['k'],round(p['w'])) for p in sb['p'])+'</div>'
    ps=_psubs86()
    sl+='<div class="nci-subs wc-p" data-t="p">'+''.join(
        ('<div class="nci-sub" data-p="%s" data-g="%s" tabindex="0"><span class="nci-sln">%s</span>'
         '<div class="nci-rng"><input id="ws-%s" type="range" min="0" max="100" step="1" value="%g" aria-label="%s"><i class="nci-dm" aria-hidden="true"></i></div><output for="ws-%s">%g%%</output></div>')%(
         x['k'],x['k'],e(x['l']),x['k'],round(x['w']['visit']),e(x['n']),x['k'],round(x['w']['visit'])) for x in ps)+'</div>'
    return bar+'<div class="nci-wsls">'+sl+'</div>'
def index_body(order,res,names,slugs,C,raw):
    sl=_wpanel_body()
    rows=''.join(dense_row(c,res[c],names,slugs,C,raw,res[c]['cov']<THRESH_) for c in order); N=len(order)
    tabs=''.join('<button type="button" class="nci-mode nci-view%s" data-v="%s" aria-pressed="%s">%s</button>'%(' is-on' if v=='visit' else '',v,'true' if v=='visit' else 'false',VNAME[v]) for v in VORDER)
    sortsel=('<label class="nci-fld nci-sortf"><select id="nci-sort" aria-label="Sort"><option value="">Sort: Score</option>'+
             ''.join('<option value="%s">Sort: %s</option>'%(k,e(l)) for k,l,_d in SORTX)+'</select></label>')
    return ('<section class="hero nci-hero"><div class="in"><h1>Nomad Countries Index</h1></div><span class="hero-sentinel" aria-hidden="true"></span></section>'
      '<section class="nci-app nci-lead" aria-label="Ranking">'
      '<div class="nci-rank"><div class="nci-primary"><div class="nci-views" role="group" aria-label="Views">'+tabs+'</div>'
                  '<div class="nci-modes"><button type="button" class="nci-mode" id="nci-adj" aria-expanded="false" aria-controls="nci-wpanel">Set Your Own Weights</button></div></div>'
      '<div class="nci-secondary"><div class="nci-tools"><label class="nci-fld"><span class="vh">Search</span><input type="search" id="nci-q" placeholder="Search Countries" autocomplete="off" aria-label="Search Countries"></label>'
      '<label class="nci-fld"><span class="vh">Region</span><select id="nci-reg" aria-label="Region"><option value="">All Regions</option>'+''.join('<option>%s</option>'%e(x) for x in sorted({C[c]['region'] for c in order}))+'</select></label></div></div>'
      '<div class="nci-panel nci-rail" id="nci-wpanel" aria-labelledby="sp-h" hidden><div class="nci-wh"><h2 id="sp-h">Set Your Own Weights</h2><button type="button" class="nci-x" id="nci-wclose" aria-label="Close Weights">\u00d7</button></div>'
      +sl+
      '<button type="button" class="nci-mode nci-reset" id="nci-reset" disabled>Reset to Default</button>'
      '<p class="nci-gate" title="Hold Countries Below the Internet Floor (%d Mbps) at the Bottom"><label><input type="checkbox" id="nci-gate" checked> Internet Floor</label></p>'%(INTERNET_FLOOR)
      +'<button type="button" class="btn nci-copyb" id="nci-copy">Copy My Ranking Link</button><p class="small" id="nci-msg" aria-live="polite"></p></div>'
      '<p class="small nci-count" id="nci-count" aria-live="polite">Top 20 of %d countries and territories.</p>'%N+grid_legend()+'<p class="small nci-desknote">The full table is best viewed on desktop.</p>'+
      '<div class="ng-wrap"><table class="nci-tbl" id="nci-tbl"><caption class="vh">Nomad Countries Index, one row per country</caption>'+grid_head()+'<tbody id="nci-list">'+rows+'</tbody></table></div>'
      '<p class="nci-more"><button type="button" class="btn2" id="nci-all">Show All %d</button></p>'%N+
      '<p class="small"><strong>Research, not legal, tax or immigration advice.</strong></p></div>'
      '</section>'
      +'<p class="nci-mlink"><a href="methodology/">Methodology</a></p>')
RESV={}
_country80=country_body
def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    h=_country80(c,codes,res,names,slugs,C,MOD,M,raw)
    vr=' \u00b7 '.join('%s %s'%(VNAME[v],ordinal(RESV[v][c]['rank'])) for v in VORDER)
    h=h.replace('<p class="nci-back">','<p class="nci-vr">Rank in Each View: %s of %d</p><p class="nci-back">'%(vr,len(codes)),1)
    h=re.sub(r'Points are the survey weight times .*? Missing data is left out, not counted as zero\.',
      'Points use the Visit view: each fact\u2019s weight times its score from 0 to 1, divided by the weight that has data, times 100, so the points add up to the score. Missing data is left out, not counted as zero.',h)
    i=h.find('<section class="nci-how" id="how"><h2>How the Points Work</h2>')
    if i>=0:
        h=h[:i]+('<section class="nci-how" id="how"><h2>How the Points Work</h2>'
          '<p class="measure">These points use the Visit view, the default. The same facts are weighted differently in Stay and Settle, and the ranks above show where %s stands in each. Weights: %s. Internet scores 0 at %d Mbps or less and full marks at %d Mbps or more; it is a weight only. Policy Score uses policy levers alone. Sourced is the share of weight with data; missing data is missing, not zero.</p>'
          '<p class="measure">Stay scores the visa with my 2023 Digital Nomad Visa Scoring System, and Settle scores the deepest step toward indefinite residence. Every value has a source and a check date. Income floors, fees and the longest stay are shown, not scored. Unverified means a source was found but not yet read on an official page. The full method is in <a href="../methodology/">Methodology</a>, and the data is open at <a href="../data.json">data.json</a>.</p>'
          '<p class="measure"><strong>This is research, not legal, tax or immigration advice.</strong> Check official sources before acting.</p></section>')%(e(names[c]),e(wlist('visit')),globals().get('INTERNET_ZERO',0),INTERNET_FULL)
    return h
def build(page, e_unused, OUT):
    C,MOD,M,codes,raw=load()
    _init85(raw)
    names={c:C[c]['name'] for c in codes}; slugs={c:slug(C[c]['name']) for c in codes}
    THRESH=80
    for v in VORDER:
        W=VIEWS[v]; R={}
        for c in codes:
            s,cov=score(raw[c],W); R[c]=dict(score=s,cov=cov,gated=_gated(raw[c]))
        o=sorted(codes,key=lambda c:(R[c]['gated'],R[c]['cov']<THRESH,-(R[c]['score'] or 0)))
        for i,c in enumerate(o): R[c]['rank']=i+1
        RESV[v]=R
    res={c:dict(RESV['visit'][c]) for c in codes}
    for c in codes:
        ps,pcov=score(raw[c],VIEWS['stay'],POLICY); res[c].update(policy=ps,pcov=pcov)
    order=sorted(codes,key=lambda c:res[c]['rank'])
    os.makedirs(os.path.join(OUT,'assets'),exist_ok=True)
    for f in ['index.css','nci.js','saveview.js','myview.js','country.js','country.css','tokens.css']: shutil.copy2(os.path.join(HERE,'assets',f),os.path.join(OUT,'assets',f))
    data=dict(name='Nomad Countries Index',publisher='Remote Commons',built=BUILT,
      disclaimer='Research, not legal, tax or immigration advice. Check official sources before acting.',
      weights=dict(method='Points out of 100 per view. Missing facts drop out and the rest renormalise. Weights marked decided are Lily Szabo\u2019s; the rest are proposed starting weights. All three views are drafts.',
        defaultView='visit',internetGate=dict(floorMbps=INTERNET_FLOOR,fullMarksMbps=INTERNET_FULL,rule='In every view a country with median fixed broadband under the floor is listed below every country that passes. Countries with no internet data are not gated. Internet score is min(1, Mbps / fullMarksMbps).'),
        walkBonus=dict(view='visit',rule='Walkability is a bonus only in Visit. Bonus = %d x max(0, (Walkability - %d) / %d) points, added after the weighted score is rounded; the final score is capped at 100 and rounded to a whole number. Missing or low Walkability never lowers a score and is not counted in coverage or Provisional.'%(WALK_BONUS,round(100*WALK_BONUS_FROM),round(100*(1-WALK_BONUS_FROM)))),
        groups=[dict(key=g['k'],name=g['n'],tag=g['tag'],factors=g['f']) for g in GROUPS],
        views={v:dict(name=VNAME[v],note=VNOTE[v],weights=VIEWS[v],decided=sorted(DECIDED.get(v,()))) for v in VORDER}),
      scoring='score = sum(weight x normalised value) / sum(weight of facts with data) x 100, per view. Stay visa: my 2023 Digital Nomad Visa Scoring System points, capped 0-100, no programme 0. Settle: deepest sourced step, unlimited renewals 0.6, permanent residence 0.85, citizenship path 1.0 (proposed, open to tuning), no programme 0, unclear missing. Other policy levers are yes/no facts (yes 1, no 0). Tax on foreign income: none 1, exempt under a remote work visa 0.9, remittance or territorial 0.7, special regime 0.6, worldwide if resident 0.2. Visitor Access = half Openness (share of all passports with visa-free, visa on arrival, e-visa or ETA entry) and half Default Stay (median stay of passports with a stated number of days, 30 days 50, 90 days 80, 180 days or more 100, straight line between; fewer than 3 such passports means No Data and Openness alone), Passport Index dataset, my method. Climate = mean of the 12 monthly Holiday Climate Index for cities values (0 to 100) in the highest-ranked Nomad List city, or the capital where Nomad List has no city, rounded to one decimal, divided by 100. Safety = plain average of whichever of these a country has, each 0 to 100: Safest Countries Index (TravelSafe Abroad, via World Population Review), Numbeo Safety Index, U.S. News public safety rank turned into 0 to 100. Internet = min(1, Mbps/400), gate at 50 Mbps. Community Score = 50% Who\u2019s There, 20% Coliving, 20% Coworking, 5% association, 5% festival. Entrepreneurship = equal fifths of StartupBlink Quantity (log scale), startup or founder visa, talent visa, B-READY Business Entry / 100, foreign ownership open. Values shown but not scored: income floor, fees, longest stay, tax treaties, MIPEX, remote work on a tourist stay, short-stay tax. Provisional below 80% of a view\u2019s weight with data.',
      topChanges='priority = (best peer normalised value - country normalised value) x factor weight x number of peers ahead, for policy levers only',
      countries=[dict(code=c,name=names[c],region=C[c]['region'],url='/index/%s/'%slugs[c],rank=res[c]['rank'],belowInternetFloor=bool(res[c]['gated']),score=res[c]['score'],policyScore=res[c]['policy'],coverage=res[c]['cov'],
        views={v:dict(rank=RESV[v][c]['rank'],score=RESV[v][c]['score'],coverage=RESV[v][c]['cov']) for v in VORDER},
        values={k:dict(value=x.get('val',x['show']),display=x['show'],normalised=(None if x.get('nc') or x.get('norm') is None else round(x['norm'],3)),scored=k in BDG and BDG[k] not in BONUS_ONLY,note=x['note']+((' '+x['ctx']) if x.get('ctx') else ''),source=x['src'],verified=x['ok'],lastChecked=(x.get('checked') or UNCHECKED)) for k,x in raw[c].items()}) for c in order])
    import validate_index; validate_index.check(data)  # P1-4/P1-2: fail the build on cut or malformed values and bad check dates
    open(_mk(OUT),'w',encoding='utf-8').write(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    js=dict(g=[dict(k=g['k'],n=g['n'],w=g['w'],t=g['tag'],f=g['f']) for g in GROUPS],tg=[list(t) for t in TAGS4],th=THRESH,fl=INTERNET_FLOOR,
      vw=VIEWS,vn=VSHORT,mp=MINPARTS,vo=VORDER,pm=_pm85(),gm=_gm86(),sb=dict(_subs86(),p=dict(g='policy',p=_psubs86())),sd={k:d for k,_l,d in SORTX},sl={k:l for k,l,_d in SORTX},
      c=[dict(c=c,n=names[c],r=C[c]['region'],s=slugs[c],mb=(round(raw[c]['internet']['num'],1) if 'internet' in raw[c] else None),
        v=dict({k:round(raw[c][k].get('score_norm',raw[c][k]['norm']),4) for k in raw[c] if k in BDG and raw[c][k].get('norm') is not None},**{k:round(raw[c][k]['norm'],4) for k in _CPARTS if k in raw[c] and raw[c][k].get('norm') is not None and not raw[c][k].get('nc')}),
        x=_xs(raw[c])) for c in codes])
    head='<link rel="stylesheet" href="../assets/index.css?v='+INDEX_ASSET_V['index.css']+'">'
    page('index/','Nomad Countries Index · Remote Commons',
      'Compare countries for a visit, a year-long stay, settling or starting up, on sourced facts about visas, tax, cost, internet and community.',
      index_body(order,res,names,slugs,C,raw),'index/',
      extra='<script>window.NCI='+json.dumps(_nci_order(js),ensure_ascii=False,separators=(',',':'))+'</script><script src="../assets/nci.js?v='+INDEX_ASSET_V['nci.js']+'" defer></script><script src="../assets/saveview.js?v='+INDEX_ASSET_V['nci.js']+'" defer></script>',head=head)
    # rev99r: the methodology sits below the Index table; the old page only redirects there
    page('index/methodology/','Methodology · Nomad Countries Index · Remote Commons',
      'How the Nomad Countries Index scores each country: the facts, the weights in each view, Visitor Access, and the sources with check dates.',
      '<section class="nci-how"><p class="measure"><a href="../#methodology">Methodology</a></p></section>','index/',canonical='https://remotecommons.org/index/#methodology',refresh='../#methodology')
    saveview_page(page,js,OUT)  # personal results page, /index/my-view/ (not listed in the sitemap)
    pages=['/index/','/index/methodology/']
    for c in codes:
        page('index/%s/'%slugs[c],'%s · Nomad Countries Index · Remote Commons'%names[c],
          'Internet speed, cost of living, safety, visa and tax facts for %s, with the source and check date for each, then its rank in each view.'%names[c],
          country_body(c,codes,res,names,slugs,C,MOD,M,raw),'index/',head='<link rel="stylesheet" href="../../assets/country.css?v=108">',extra='<script src="../../assets/country.js" defer><\/script>')
        pages.append('/index/%s/'%slugs[c])
    return pages
# rev81: within a group, missing facts drop out and the facts with data share its weight (as Community does);
# coverage is the share of a view's weight in groups with at least one fact.
MINPARTS={'entre':2,'settle':2}  # a cluster counts only with at least this many facts with data
def avail(rc,g):
    ks=[k for k in g['f'] if k in rc and rc[k].get('norm') is not None]
    return ks if len(ks)>=MINPARTS.get(g['k'],1) else []
# P1-5: one scoring rule for Python and the page JavaScript (assets/nci.js). The page carries each fact's score to 4 decimals and rounds with Math.round
# (half up), so the build does the same: 4-decimal inputs, half-up rounding, and a gate on the internet speed rounded to 1 decimal. parity_test.py checks it.
def _q(x): return round(x,4)
def _half_up(x):
    import math
    f=math.floor(x); return int(f)+(1 if x-f>=0.5 else 0)
def _gated(rc): return 'internet' in rc and round(rc['internet']['num'],1)<INTERNET_FLOOR
def score(raw_c,gw,only=None):
    got=av=al=0.0
    for g in GROUPS:
        if only and g['k'] not in only: continue
        w=gw.get(g['k'],0)
        if not w: continue
        al+=w; ks=avail(raw_c,g)
        if not ks: continue
        av+=w; got+=w*sum(_q(raw_c[k]['norm']) for k in ks)/len(ks)
    return (_half_up(100*got/av) if av else None, _half_up(100*av/al) if al else 0)
CUR_RC=[None]
def fweights(gw,rc=None):
    rc=rc if rc is not None else CUR_RC[0]; out={}
    for g in GROUPS:
        w=gw.get(g['k'],g['w']); ks=avail(rc,g) if rc is not None else g['f']
        for k in g['f']: out[k]=((w/len(ks)) if k in ks else 0.0) if ks else w/len(g['f'])
    return out
def group_points(rc,gw):
    fw=fweights(gw,rc); av=0.0; got={t:0.0 for t,_ in TAGS4}
    for g in GROUPS:
        for k in g['f']:
            w=fw[k]
            if w and k in rc: av+=w; got[g['tag']]+=w*rc[k]['norm']
    return {t:(100*v/av if av else 0.0) for t,v in got.items()}
_country81=country_body
def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    CUR_RC[0]=raw[c]
    try: return _country81(c,codes,res,names,slugs,C,MOD,M,raw)
    finally: CUR_RC[0]=None

exec(open(os.path.join(HERE,'onevisa.py'),encoding='utf-8').read())  # one visa per country (P1-3)
exec(open(os.path.join(HERE,'ct_add.py')).read())  # rev85c country-page top

exec(open(os.path.join(HERE,'cb_add.py'),encoding='utf-8').read())  # rev85d country-page data breakdown
exec(open(os.path.join(HERE,'rev104_111.py'),encoding='utf-8').read())  # rev104 English, rev107 Walk, rev109 Thailand, rev110 Flights coverage, rev111 Visit weights and Walk bonus
exec(open(os.path.join(HERE,'saveview.py'),encoding='utf-8').read())  # save-your-view invite and results page
exec(open(os.path.join(HERE,'live99.py'),encoding='utf-8').read())  # Index page presentation, rev99q to rev111
exec(open(os.path.join(HERE,'country99.py'),encoding='utf-8').read())  # country pages, rev99q to rev111
exec(open(os.path.join(HERE,'weights126.py'),encoding='utf-8').read())  # four-source weights: median-aware bar, methodology text, data.json notes
