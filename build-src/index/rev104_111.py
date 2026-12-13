# ---- rev104 to rev111 (13 Dec 2026), ported into the build on 13 Dec 2026 (they were first made on the published files) ----
# rev104 English (EF EPI 2026 / 8, native-English places 100), rev107 Walkability (UN SDSN 15-minute walk share),
# rev109 Thailand visitor stay after 15 Sep 2026, rev110 missing Flights left out of coverage,
# rev111 Visit weights total 100 and Walkability is a Visit-only bonus of up to WALK_BONUS points.
# Exec'd at the end of rev81.py (after cb_add.py), so it overrides names defined before it.
import csv as _csv104
_R104=GL+'rev104/'
ENGLISH_SRC_EF='https://www.ef.com/assetscdn/cefcom-epi-site/reports/2026/ef-epi-2026-english.pdf'
WALK_SRC='https://sdg-transformation-center-sdsn.hub.arcgis.com/datasets/sdsn::pedestrian-accessibility-indicators-by-country/about'
WALK_BONUS=3          # rev111: most points Walkability can add in Visit (Lily, 13 Dec 2026; the size 3 is my default, she skipped that card)
WALK_BONUS_FROM=0.5   # Walkability above 50 of 100 earns a bonus, in a straight line up to WALK_BONUS at 100
BONUS_ONLY={'walk'}   # groups that never count in coverage or the weighted average; shown and used as a bonus only
COVERAGE_OPTIONAL={'flights'}  # rev110: a missing value in these groups does not count against coverage
def _hu104(x):
    import math
    return int(math.floor(x+0.5))
def _rows104(fn,col):
    out={}
    for r_ in _csv104.DictReader(open(_R104+fn,encoding='utf-8')):
        if r_[col]!='': out[r_['code']]=(float(r_[col]),r_)
    return out
EN104=_rows104('english.csv','normalised_0_1')
WK104=_rows104('walkability_country.csv','share_within_15min')
TH109=J(GL+'rev109/thailand_stays.json')
SG115=J(GL+'rev115_singapore.json')  # Singapore records read 13 Dec 2026
_gi=[g['k'] for g in GROUPS].index('nature')
GROUPS[_gi+1:_gi+1]=[dict(k='english',n='English Proficiency',tag='Given',f=['english']),dict(k='walk',n='Walkability',tag='Given',f=['walk'])]
VIEWS['visit']=dict(community=23,cost=18,internet=14,safety=9,nature=9,english=9,walk=0,flights=5,visafree=5,entre=4,health=4)  # rev111, total 100
for _v in VIEWS:
    for g in GROUPS: VIEWS[_v].setdefault(g['k'],0)
for g in GROUPS: g['w']=VIEWS['visit'].get(g['k'],0)
DECIDED['visit']|={'english','walk'}
VNOTE['visit']=VNOTE['visit'].replace('safety, climate, flights','safety, climate, English proficiency, walkability, flights')
FTAG.update(english='Given',walk='Given')
BDG.update(english='english',walk='walk')
assert sum(VIEWS['visit'].values())==100
_load110=load
def load():
    C,MOD,M,codes,raw=_load110()
    for c in codes:
        if c in EN104:
            x,r_=EN104[c]; d_=_hu104(x*100)
            note=('English is the most common first language here, so it gets full marks, 100. '+r_['note']+'.') if r_['basis'].startswith('Native') else 'EF English Proficiency Index 2026 score %s of 800, divided by 8 to give %d of 100.'%(r_['ef_epi_2026'],d_)
            raw[c]['english']=dict(num=x,norm=x,val=d_,show='%d of 100'%d_,note=note,src=(r_['source'] if r_['basis'].startswith('Native') else ENGLISH_SRC_EF),ok=True,checked='2026-12-13',native=r_['basis'].startswith('Native'))
        if c in WK104:
            x,r_=WK104[c]; d_=_hu104(x*100)
            raw[c]['walk']=dict(num=x,norm=x,val=d_,show='%d of 100'%d_,note='UN SDSN pedestrian accessibility indicators: share of urban residents within a 15-minute walk of key services %s, shown as %d of 100.'%(r_['share_within_15min'],d_),src=WALK_SRC,ok=True,checked='2026-12-13')
        for k_,x_ in SG115.get(c,{}).items():
            if not k_.startswith('_'): raw[c][k_]=dict(x_)
        t=TH109.get(c)
        if t and 'visitor_access' in raw[c]:  # rev109: stay half from the MFA-updated passport stays
            va=raw[c]['visitor_access']; so=va['share']; med=t['median_days']; ss=visa_days_score(med); norm=(so+ss)/200.0; old=va['norm']
            va.update(num=norm,norm=norm,val=round(norm*100,1),med=med,checked=t['checked'],th109=t,
              show='Open to %d%% of Passports, Median Stay %d Days'%(round(so),med),
              note=re.sub(r'Default Stay: the median stay is \d+ days across the \d+ passports with a stated number of days, scoring \d+ of 100 \(30 days = 50, 90 days = 80, 180 days or more = 100\)\. Together \d+ of 100\.',
                'Default Stay: the median stay is %d days across the %d passports with a stated number of days, scoring %.0f of 100 (30 days = 50, 90 days = 80, 180 days or more = 100). Together %.0f of 100.'%(med,t['n_days'],ss,norm*100),va['note']))
            if t.get('score_with_old_stay'): va['score_norm']=old  # see thailand_stays.json: known bug, kept to match live
    return C,MOD,M,codes,raw
def _snorm(x): return x.get('score_norm',x['norm'])  # the value the score uses (differs only for the known Thailand bug)
def _walk_bonus(rc):
    x=rc.get('walk')
    if x is None or x.get('norm') is None: return 0.0
    return WALK_BONUS*max(0.0,_q(x['norm'])-WALK_BONUS_FROM)/(1-WALK_BONUS_FROM)
def score(raw_c,gw,only=None):
    got=av=al=0.0
    for g in GROUPS:
        if only and g['k'] not in only: continue
        if g['k'] in BONUS_ONLY: continue
        w=gw.get(g['k'],0)
        if not w: continue
        ks=avail(raw_c,g)
        if not ks and g['k'] in COVERAGE_OPTIONAL: continue
        al+=w
        if not ks: continue
        av+=w; got+=w*sum(_q(_snorm(raw_c[k])) for k in ks)/len(ks)
    s=_half_up(100*got/av) if av else None
    if s is not None and only is None and gw is VIEWS['visit']: s=min(100,_half_up(s+_walk_bonus(raw_c)))
    return (s, _half_up(100*av/al) if al else 0)
# Index grid columns for English and Walk (rev103 placed them after Climate in the Given group, Visit only)
_ci=[r_[0] for r_ in GRID].index('climate')
GRID[_ci+1:_ci+1]=[('english','English','english',lambda x:'%d'%x['val'],1,'single',None),('walk','Walk','walk',lambda x:'%d'%x['val'],1,'single',None)]
GRIDK|={'english','walk'}
COLDEF.update(
 english=('English Proficiency','How well people in the country speak English, 0 to 100: the EF English Proficiency Index 2026 score divided by 8, since EF scores run to 800. The 12 places where English is the most common first language get 100. Higher is better.'),
 walk=('Walkability','Share of urban residents within a 15-minute walk of key services, 0 to 100, from the UN SDSN pedestrian accessibility indicators. Higher is more walkable.'))
HSRC85.update(
 english=('EF English Proficiency Index 2026, EF Education First; native-English countries given full marks','#english'),
 walk=('UN SDSN Pedestrian Accessibility Indicators (2023), share of residents within a 15-minute walk of services','#walkability'))
SORTX+= [('english','English Proficiency',1),('walk','Walkability',1)]

for _k,(_n,_u) in list(HSRC85.items()):
    if _u.startswith('methodology/#'): HSRC85[_k]=(_n,_u[len('methodology/'):])  # rev99r: methodology sits below the table on the same page
for _k,_v in list(_WEXTRA.items()):
    if _v[3].startswith('methodology/#'): _WEXTRA[_k]=_v[:3]+(_v[3][len('methodology/'):],)
_pm104=_pm85
def _pm85():
    pm=_pm104()
    for k in ('english','walk'): pm[k]['z']={}
    return pm
def _gm86():
    fi=_wfirst(); pm=_pm85(); gm={}
    for t,key in TAGS4:
        ks=[g['k'] for g in GROUPS if g['tag']==t and (g['k'] in BONUS_ONLY or any(VIEWS[v].get(g['k'],0)>0 for v in VORDER))]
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
        mem=[dict(k=k,l=pm[k]['l'],n=pm[k]['n'],s=pm[k]['s'],ck=pm[k]['ck'],w={v:VIEWS[v].get(k,0) for v in VORDER}) for k in ks]
        gm[key]=dict(t=t,n='Policy' if t=='Policy Lever' else t,ks=ks,m=mem,sp=sp,d={v:sum(VIEWS[v].get(k,0) for k in ks) for v in VORDER})
    return gm
_sortval104=sortval
def sortval(k,x):
    if k in ('english','walk') and x is not None: return round(x['norm']*100,1)
    if k=='visitor_access' and x is not None and 'score_norm' in x: return x['score_norm']
    return _sortval104(k,x)

# Methodology copy added with rev104, rev107, rev110 and rev111 (wording as approved on the preview)
METH_WALK_BONUS='<p class="measure small">In Visit, Walkability is a bonus only: a score above 50 adds up to 3 points, and a missing or low score never lowers a country or makes it Provisional.</p>'
METH_ENGLISH='<h3>English</h3><p class="measure">English shows how well people in a country speak English, from 0 to 100. For 115 countries and territories I use the <a href="https://www.ef.com/epi/" rel="noopener">EF English Proficiency Index 2026</a> from EF Education First (<a href="https://www.ef.com/assetscdn/cefcom-epi-site/reports/2026/ef-epi-2026-english.pdf" rel="noopener">report PDF</a>). EF builds it from an online English test, the EF SET, taken by more than 2,300,000 people in 2025, and calls the sample self-selected and not guaranteed to be representative. EF scores run from 0 to 800, so I divide each by 800: a score of 406 becomes 51. EF’s 2026 table has none of the 12 places where English is the most common first language: the United States, the United Kingdom, Australia, Ireland, New Zealand, Canada, Singapore, the Cayman Islands, Bermuda, the Isle of Man, Jersey and Guernsey. I give them 100, full marks, because English is the most common first language of their residents. Each of those countries’ pages shows the figure or listing I used, from Wikipedia’s list of countries by English-speaking population, Wikipedia’s pages for the territories, or the Ceteris list. The other 67 countries and territories show No Data; like any missing fact, they are left out, not counted as zero. Seven countries had an EF score in 2025 but are not in the 2026 report, and I have not carried an old score forward. Checked 13 Dec 2026.</p>'
METH_WALK='<h3>Walkability</h3><p class="measure">Walkability is the share of a country’s urban residents who can reach key services within a 15-minute walk, from 0 to 100. It comes from the <a href="https://sdg-transformation-center-sdsn.hub.arcgis.com/datasets/sdsn::pedestrian-accessibility-indicators-by-country/about" rel="noopener">UN Sustainable Development Solutions Network (SDSN) pedestrian accessibility indicators</a>, published with the 2023 Sustainable Development Report. SDSN uses OpenStreetMap street and place data and counts services in education, health, open public spaces, public transport and food, then takes the population-weighted average for each country. I use its country figure for the share within 15 minutes, as a value from 0 to 1 and multiplied by 100, so 0.32 shows as 32. SDSN states two limits that matter here. The figures cover urban settlements only, so in a country where one city holds most of the urban population, such as Thailand, the figure is mostly about that city. And OpenStreetMap is edited by volunteers, so accuracy varies by place. SDSN leaves out countries where less than 40% of the urban population is covered. I have a figure for 162 of the 194 countries and territories. The rest show No Data, left out of the score, not counted as zero, including Ukraine, whose row in the SDSN file carries Romania’s code and values. Checked 13 Dec 2026.</p>'
SRC_WALK='<li>Walkability: <a href="https://sdg-transformation-center-sdsn.hub.arcgis.com/datasets/sdsn::pedestrian-accessibility-indicators-by-country/about" rel="noopener">UN SDSN Pedestrian Accessibility Indicators by country</a> (2023 Sustainable Development Report), the share of urban residents within a 15-minute walk of key services. Checked 13 Dec 2026.</li>'
SRC_ENGLISH='<li>English: <a href="https://www.ef.com/epi/" rel="noopener">EF English Proficiency Index 2026</a>, EF Education First, divided by 800; the 12 places where English is the most common first language are given 100, each with its evidence linked on its row. Checked 13 Dec 2026.</li>'
METH_SCORES_OLD='divided by 100. A country\u2019s score is the weighted average of the facts it has data for, times 100. Missing data is missing, not zero. A country is Provisional when less than 80% of the view\u2019s weight has data, and is listed after the others.</p>'
METH_SCORES_NEW='divided by 100. English is the EF English Proficiency Index 2026 score divided by 800, shown out of 100. Walkability is the share of urban residents within a 15-minute walk of key services, shown out of 100. A country\u2019s score is the weighted average of the facts it has data for, times 100. Missing data is missing, not zero. A country is Provisional when less than 80% of the view\u2019s weight has data. Flights and Access covers only some countries so far, so a missing Flights value doesn\u2019t count against coverage.</p>'
_how104=how_html
def how_html(groups_li,order):
    h=_how104(groups_li,order)
    def rep(a,b):
        global _h_
        assert h.count(a)==1,a[:60]
        return h.replace(a,b)
    i=h.index('<h3 id="visit">Visit</h3>'); j=h.index('</p>',h.index('<strong>Weights:</strong>',i))+4
    h=h[:j]+METH_WALK_BONUS+h[j:]
    h=rep(METH_SCORES_OLD,METH_SCORES_NEW)
    h=rep('<h3 id="sources">Sources</h3>',_ids(METH_ENGLISH+METH_WALK)+'<h3 id="sources">Sources</h3>')
    i=h.index('<li>Climate: '); j=h.index('</li>',i)+5
    return h[:j]+SRC_WALK+SRC_ENGLISH+h[j:]
