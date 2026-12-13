# Nomad Countries Index for the Remote Commons preview.
# Ported 12 Dec 2026 from the hackathon build (lilygoose89/nomad-countries-index, frozen), front end only.
# Reads the hackathon data read-only; never writes to the hackathon repo.
import json, os, re, shutil, html
from urllib.parse import urlparse
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)  # build-src/
NCI=os.path.join(ROOT,'data','nci','data')
DIM=os.path.join(ROOT,'data','nci-data2','dimensions.json')
CHECKED='2026-12-12'; CHECKED_H='12 Dec 2026'  # legacy constants: no longer used as a fallback for any figure
UNCHECKED='unchecked'  # shown when a source record has no check date; never a guessed date
BUILT=__import__('datetime').date.today().isoformat()  # when the data file was built, not when a figure was checked
e=lambda s:html.escape(str(s if s is not None else ''),quote=True)
J=lambda p:json.load(open(p,encoding='utf-8'))
def host(u):
    try: return urlparse(u).netloc.replace('www.','')
    except Exception: return ''
def slug(n): return re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')

# Survey-based default weights: Global Digital Nomad Study (Carlos Grider), #1 factor named by each nomad.
# Cost of living and internet were reported together (56%); split evenly. Tax and Business and Banking were not asked; 6 each (editorial, pending Lily).
# rev78: default weights are my judgement, points out of 100 (Lily, 12 Dec 2026). Missing factors drop out and the rest renormalise.
POLICY_KEYS=['nomad_visa','long_stay','tax_clarity','startup_visa','bank_account','business_registration','foreign_ownership']
GROUPS=[
 dict(k='cost',n='Resident Cost of Living',w=25,tag='Given',f=['cost']),
 dict(k='community',n='Community',w=24,tag='Community',f=['comm_score']),
 dict(k='internet',n='Internet',w=15,tag='Infrastructure',f=['internet']),
 dict(k='safety',n='Safety',w=10,tag='Infrastructure',f=['safety']),
 dict(k='nature',n='Climate',w=10,tag='Given',f=['climate']),
 dict(k='flights',n='Flights and Access',w=5,tag='Infrastructure',f=['nonstop_destinations']),
 dict(k='visafree',n='Visa-Free Stay',w=5,tag='Policy Lever',f=['visa_free']),
 dict(k='health',n='Health Care',w=3,tag='Infrastructure',f=['healthcare']),
 dict(k='policy',n='Policy Levers',w=3,tag='Policy Lever',f=POLICY_KEYS),
]
POLICY=[g['k'] for g in GROUPS if g['tag']=='Policy Lever']
LEVNAME={'nomad_visa':'Remote Work Visa','long_stay':'Long Stay or Residence Path','startup_visa':'Startup or Founder Visa',
 'bank_account':'Bank Account Access','business_registration':'Business Registration','tax_clarity':'Clear Tax Rules',
 'nomad_event':'Nomad Festival','nomad_association':'Nomad Association','foreign_ownership':'Foreign Ownership','visa_free':'Visa-Free Stay'}
LEVEL=['Absent','Partial','Strong']
# Numeric factors: name, direction (1 higher is better), formatter, rank adjective
NUM={
 'internet':('Internet Speed',1,lambda v:'%s Mbps'%v,'Fastest'),
 'cost':('Resident Cost of Living',-1,lambda v:'Index %s'%v,'Lowest Cost'),
 'safety':('Peace and Stability',-1,lambda v:'GPI %s'%v,'Most Peaceful'),
 'double_tax_treaties':('Tax Treaties',1,lambda v:'%s Treaties'%v,'Most Treaties'),
 'healthcare':('Health Care',1,lambda v:'Index %s'%v,'Highest'),
 'startup_eco':('Startup Ecosystem',-1,lambda v:'#%s Worldwide'%v,'Highest Ranked'),
 'nonstop_destinations':('Flight Access',1,lambda v:'%s Destinations'%v,'Most Routes'),
}
FO_OVERRIDE={ # read by a person in the 2025 Investment Climate Statements during the hackathon (build.mjs)
 'TH':(0.5,"Partial. Thai laws restrict foreign ownership in certain sectors (banking, insurance, telecommunications), and the Foreign Business Act reserves three lists of activities, including accounting, legal, architectural and engineering services, advertising, hotels and guided tours. Restricted businesses must have under 50 percent foreign share capital unless exempt."),
 'MX':(0.5,"Partial. Certain professional and technical services, development banks and land transportation of passengers and cargo are reserved entirely for Mexican nationals."),
 'CR':(0.5,"Partial. Most activities are open, but some sectors are reserved for the state or require a share held by Costa Rican citizens or residents."),
}
def ordinal(n): return '%d%s'%(n,'th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th'))

GL=os.path.join(ROOT,'data','nci-global')+'/'
SMAXS=['']
INTERNET_FLOOR=100   # Mbps median fixed broadband: below this a country is held under every country that passes (default view). One constant, easy to change.
INTERNET_FULL=400    # Mbps at or above which the internet score is 100
PASS6=['US','GB','DE','FR','CA','AU']
PASSNAME={'US':'United States','GB':'United Kingdom','DE':'Germany','FR':'France','CA':'Canada','AU':'Australia'}
def visa_days_score(d):
    pts=[(0,0),(30,50),(90,80),(180,100)]
    if d>=180: return 100.0
    for (a,sa),(b,sb) in zip(pts,pts[1:]):
        if d<=b: return sa+(sb-sa)*(d-a)/(b-a)
    return 100.0
COMM_SPLIT=dict(crowd=0.50,coliving=0.20,coworking=0.20,assoc=0.05,event=0.05)  # rev79: Community Score parts (Lily, 12 Dec 2026)
CW_CAP=50  # spaces per million at which the density half of the coworking score tops out
RENAME={'TR':'Türkiye','CZ':'Czechia','CV':'Cabo Verde','CW':'Curaçao','CI':"Côte d'Ivoire",'CD':'DR Congo','CG':'Republic of the Congo','KR':'South Korea','KP':'North Korea',
 'MK':'North Macedonia','BA':'Bosnia and Herzegovina','PS':'Palestine','SZ':'Eswatini','TL':'Timor-Leste','MM':'Myanmar','HK':'Hong Kong','MO':'Macao','XK':'Kosovo','TW':'Taiwan',
 'US':'United States','GB':'United Kingdom','RU':'Russia','VN':'Vietnam','IR':'Iran','SY':'Syria','LA':'Laos','MD':'Moldova','BO':'Bolivia','VE':'Venezuela','TZ':'Tanzania',
 'BN':'Brunei','GM':'The Gambia','BS':'Bahamas','FM':'Micronesia','AI':'Anguilla','MS':'Montserrat','AW':'Aruba','LC':'Saint Lucia','GD':'Grenada','DM':'Dominica','NL':'Netherlands'}
def region(a2,R):
    if a2 in ('GE','AM','AZ'): return 'Caucasus and Central Asia'
    if a2 in ('CY','TR'): return 'Europe'
    if a2=='TW': return 'East Asia'
    reg,sub,inter=R.get(a2,('','',''))
    return {'South-eastern Asia':'Southeast Asia','Eastern Asia':'East Asia','Southern Asia':'South Asia','Central Asia':'Caucasus and Central Asia',
            'Western Asia':'Middle East and North Africa','Northern Africa':'Middle East and North Africa','Sub-Saharan Africa':'Sub-Saharan Africa',
            'Latin America and the Caribbean':'Latin America and the Caribbean','Northern America':'North America'}.get(sub) or {'Europe':'Europe','Oceania':'Oceania'}.get(reg,'Other')
def load():
    C0=J(NCI+'/countries.json'); M=J(NCI+'/metrics.json'); MOD=J(NCI+'/model.json'); D=J(DIM)
    G=J(GL+'core.json'); CORE=G['core']; LEV=J(GL+'levers.json')
    codes=sorted(set(CORE)|set(C0)|set(LEV))
    C={}
    for c in codes:
        if c in C0: C[c]=dict(name=C0[c]['name'],region=region(c,G['regions']),f=C0[c]['f'])
        else:
            nm=RENAME.get(c) or next((CORE.get(c,{}).get(k,{}).get('name') for k in ('cost','internet','safety') if CORE.get(c,{}).get(k)),None) or G['names'].get(c,c)
            nm=re.sub(r'\s*\(.*?\)','',nm).strip()
            nm=re.sub(r'(?<=\s)(And|Of|The)(?=\s)',lambda m:m.group(1).lower(),nm)
            C[c]=dict(name=nm,region=region(c,G['regions']),f={k:v for k,v in LEV.get(c,{}).items() if k!='foreign_ownership'})
    DIRL=J(GL+'dir_levers.json')  # Lily's Notion Nomad Visa Database (2026 rebuild): wins for visa existence and long stay
    for c,f in DIRL.items():
        if c in C:
            for k,v in f.items(): C[c]['f'][k]=v
    # rev77: community.json replaces the hackathon community and event codes; verify_levers.json carries read-and-verified corrections
    for c in C:
        for k in ('community','nomad_event'): C[c]['f'].pop(k,None)
    CM=J(GL+'community.json')
    for _c,_a in J(GL+'rev80/associations.json')['countries'].items(): CM.setdefault(_c,{})['nomad_association']=_a  # rev80: national associations only, every other country Absent
    for c,v in CM.items():
        if len(c)==2 and c in C:
            for k in ('nomad_association','nomad_event'):
                if k in v: C[c]['f'][k]=list(v[k])
    VER=J(GL+'verify_levers.json')
    for c,f in VER.items():
        if len(c)==2 and c in C:
            for k,v in f.items(): C[c]['f'][k]=v
    if 'BM' in C:  # official page over the directory: Work From Bermuda ended 28 Feb 2025
        C['BM']['f']['nomad_visa']=[0,'Work From Bermuda officially concluded on 28 Feb 2025 and the government accepts no more applications.','https://forms.gov.bm/work-from-bermuda/faq',True,'2026-12-12','Work From Bermuda']
    raw={c:{} for c in codes}
    for c in codes:
        for k,x in C[c]['f'].items():
            if not x or x[0] is None or not x[2]: continue
            raw[c][k]=dict(num=x[0]/2,show=LEVEL[x[0]],note=x[1],src=x[2],ok=bool(x[3]),checked=x[4] if len(x)>4 else None,fromdir=len(x)>4,prog=(x[5] if len(x)>5 else None))
    SRC={'internet':'https://www.speedtest.net/global-index','cost':'https://www.numbeo.com/cost-of-living/rankings_by_country.jsp',
         'safety':'https://www.economicsandpeace.org/wp-content/uploads/2025/08/GPI_public_release_2025.xlsx','healthcare':'https://www.numbeo.com/health-care/rankings_by_country.jsp'}
    IFILL=J(GL+'rev80/internet_fill.json')['countries']  # rev80: second public source where the main Speedtest extract has no fixed broadband value
    for c in codes:
        X=CORE.get(c,{})
        if 'internet' in X: v=X['internet']; raw[c]['internet']=dict(num=float(v['v']),val=v['v'],show=NUM['internet'][2](v['v']),note='Median fixed broadband download %s Mbps, world rank %d (Speedtest Global Index, Oct 2026).'%(v['v'],v['rank']),src=SRC['internet'],ok=True)
        if 'internet' not in X and c in IFILL:
            f_=IFILL[c]; raw[c]['internet']=dict(num=float(f_['mbps']),val=f_['mbps'],show=NUM['internet'][2](f_['mbps']),note=f_['note'],src=f_['src'],ok=bool(f_['ok']),checked=f_['checked'])
        if 'cost' in X: v=X['cost']; raw[c]['cost']=dict(num=float(v['v']),val=v['v'],show=NUM['cost'][2](v['v']),note='Cost of Living Index %s (Numbeo, 2026 mid-year). Lower means stronger geoarbitrage.'%v['v'],src=SRC['cost'],ok=True)
        if 'safety' in X: v=X['safety']; raw[c]['safety']=dict(num=float(v['v']),val=v['v'],show=NUM['safety'][2](v['v']),note='Global Peace Index 2025: rank %d, score %s (lower is more peaceful).'%(v['rank'],v['v']),src=SRC['safety'],ok=True)
        if 'healthcare' in X: v=X['healthcare']; raw[c]['healthcare']=dict(num=float(v['v']),val=v['v'],show=NUM['healthcare'][2](v['v']),note='Health Care Index %s (Numbeo).'%v['v'],src=SRC['healthcare'],ok=True)
        if 'double_tax_treaties' in X: v=X['double_tax_treaties']; raw[c]['double_tax_treaties']=dict(num=float(v['v']),val=v['v'],show=NUM['double_tax_treaties'][2](v['v']),note='%d double taxation agreements in force, per the Nomadino leaderboard.'%v['v'],src='https://www.nomadino.com/en/countries/%s/number-of-tax-treaties/'%v['slug'],ok=False)
    # rev77: coworking (density blended with raw count), crowd size and Community Score
    import math
    CW=J(GL+'climate_coworking.json'); cwv={c:v['coworking'] for c,v in CW.items() if len(c)==2 and 'coworking' in v and v['coworking'].get('spaces')}
    SMAX=max(v['spaces'] for v in cwv.values()); SMAXS[0]=format(SMAX,',')
    for c,v in cwv.items():
        if c not in raw: continue
        a=min(1.0,math.log(1+v['spaces_per_million'])/math.log(1+CW_CAP)); b=math.log(1+v['spaces'])/math.log(1+SMAX)
        sc=100*(0.5*a+0.5*b)
        raw[c]['coworking']=dict(num=sc/100,val=v['spaces'],show='%d Spaces'%v['spaces'],spm=v['spaces_per_million'],score=sc,
          note=v['note']+' Coworking score %d of 100: half from spaces per million people (log scale, %d per million is the top), half from the raw count (log scale, against the %s spaces of the country with the most).'%(round(sc),CW_CAP,format(SMAX,',')),
          src=v['src'],ok=bool(v['ok']),checked=v['checked'])
    # rev79: climate = comfortable months (HCI:Urban 60 or more, Lily's 8 Dec method), scored months / 12; coliving = Coliving.com space pages, log scale
    for c,v in CW.items():
        if len(c)!=2 or c not in raw or 'climate' not in v: continue
        cl=v['climate']; hci=cl['monthly_hci']; assert len(hci)==12
        sc=round(sum(hci.values())/12.0,1)   # rev95: mean of the 12 monthly HCI:Urban values (0-100), one decimal
        low=[m_ for m_,h_ in hci.items() if h_<60]
        if cl['city_basis']=='nomadlist_city': why='the highest-ranked Nomad List city (rank #%s, %s)'%(cl.get('nomadlist_rank'),cl.get('nomadlist_url'))
        else: why='the capital, because Nomad List has no city for this country'
        raw[c]['climate']=dict(num=sc/100.0,val=sc,show='%.1f of 100 (%s)'%(sc,cl['city']),score=sc,
          note='Average of the 12 monthly Holiday Climate Index values for %s, %s, scored 0 to 100 where higher is more comfortable. City picked %s. Each month is the mean daily HCI:Urban (temperature, humidity, cloud, rain and wind) for 1991 to 2020, from Open-Meteo daily data (ERA5). Scott, Rutty, Amelung and Tang, 2016.'%(cl['city'],why,dshort(cl['city_picked'])),
          ctx=('%s of 12 months sit below 60, the line that index rates Good: %s. '%(len(low),', '.join('%s %.0f'%(m_,hci[m_]) for m_ in low)) if low else 'All 12 months are at 60 or above, the line that index rates Good. ')+'By month: %s.'%', '.join('%s %.0f'%(m_,h_) for m_,h_ in hci.items()),
          src=cl['src'],ok=bool(cl['ok']),checked=cl['checked'])
    COLJ=J(GL+'coliving.json'); CLMAX=max(v['count'] for c,v in COLJ.items() if len(c)==2 and c in raw and v.get('count') is not None)
    for c,v in COLJ.items():
        if len(c)!=2 or c not in raw: continue
        srcs=[u for u in v['src'] if ' ' not in u]; csrc=srcs[0] if srcs else v['src'][0]
        if v.get('count') is None:
            raw[c]['coliving']=dict(num=0.0,val=None,show='Not Yet Counted',nc=True,score=None,note=v['note']+' It adds no points; the other Community parts count for more.',src=csrc,ok=True,checked=v['checked'])
        else:
            n_=v['count']; sc=100*math.log(1+n_)/math.log(1+CLMAX)
            raw[c]['coliving']=dict(num=sc/100,val=n_,show='%d Coliving Space%s'%(n_,'' if n_==1 else 's'),score=sc,
              note=v['note']+' Scored on a log scale: 100 \u00d7 ln(1 + spaces) \u00f7 ln(1 + %d), where %d is the most in any country. Coliving.com leans toward the US, France and Spain.'%(CLMAX,CLMAX),src=csrc,ok=True,checked=v['checked'])
    # rev78: crowd size is Nomads.com only (Lily, 12 Dec 2026): 70% "here now" estimate, 30% logged visits, each 100 x ln(1+x) / ln(1+max). Group sizes are dropped.
    NOWMAX=max(v['nomadscom_now']['value'] for c,v in CM.items() if len(c)==2 and v.get('nomadscom_now'))
    VISMAX=max(v['nomadscom_visits']['value'] for c,v in CM.items() if len(c)==2 and v.get('nomadscom_visits'))
    def lg(x,m): return 100*math.log(1+x)/math.log(1+m)
    for c,v in CM.items():
        if len(c)!=2 or c not in raw: continue
        nv=v.get('nomadscom_visits'); nn=v.get('nomadscom_now')
        if not nv and not nn: continue
        src=(nv or nn)['src']; chk=(nv or nn)['checked']; okk=bool((nv or nn)['ok'])
        sv=lg(nv['value'],VISMAX) if nv else None; sn=lg(nn['value'],NOWMAX) if nn else None
        if nv and nn:
            cval=0.7*sn+0.3*sv
            sh='%s Here Now, %s Member Visits'%(format(int(nn['value']),','),format(int(nv['value']),','))
            nt='Nomads.com estimates %s remote workers there now (log score %.0f of 100, 70%% of crowd size) and its members have logged %s city visits (log score %.0f, 30%%). Crowd size %.1f of 100. '%(format(int(nn['value']),','),sn,format(int(nv['value']),','),sv,cval)
        elif nv:
            cval=sv
            sh='%s Member Visits, Visits Only'%format(int(nv['value']),',')
            nt='Nomads.com shows no here-now estimate for this country, so crowd size uses logged visits alone: %s city visits, log score %.1f of 100. '%(format(int(nv['value']),','),sv)
        else:
            cval=sn
            sh='%s Here Now, Here Now Only'%format(int(nn['value']),',')
            nt='Nomads.com shows no logged visits for this country, so crowd size uses the here-now estimate alone: %s, log score %.1f of 100. '%(format(int(nn['value']),','),sn)
        nt+=((nn['note']+' ') if nn else '')+(nv['note'] if nv else '')
        raw[c]['crowd_size']=dict(num=cval/100,val=round(cval,1),show=sh,score=cval,note=nt.strip(),src=src,ok=okk,checked=chk)
        parts=[('Who\u2019s There',COMM_SPLIT['crowd'],cval)]
        if 'coworking' in raw[c]: parts.append(('Coworking',COMM_SPLIT['coworking'],raw[c]['coworking']['score']))
        if 'coliving' in raw[c] and not raw[c]['coliving'].get('nc'): parts.append(('Coliving',COMM_SPLIT['coliving'],raw[c]['coliving']['score']))
        for kk,nmk,wk in (('nomad_association','Nomad Association','assoc'),('nomad_event','Nomad Festival','event')):
            t=v.get(kk)
            if t and t[0] is not None: parts.append((nmk,COMM_SPLIT[wk],{0:0,1:50,2:100}[t[0]]))
        wsum=sum(w for _,w,_ in parts); cscore=sum(w*x for _,w,x in parts)/wsum; complete=len(parts)==5
        raw[c]['comm_score']=dict(num=cscore/100,val=round(cscore,1),show='%.1f of 100'%cscore,score=cscore,complete=complete,
          note='Community Score %.1f of 100, from '%cscore+', '.join('%s %.0f (%s%%)'%(n_,x_,format(100*w_/wsum,'.3g')) for n_,w_,x_ in parts)+'. Missing parts are left out and the rest count for more.'+('' if nn else ' Who\u2019s There rests on logged visits alone.'),src=src,ok=okk,checked=chk)
    import csv
    PIDX={}
    for row in csv.DictReader(open(GL+'passport/passport-index-tidy-iso2.csv',encoding='utf-8')):
        if row['Passport'] in PASS6: PIDX.setdefault(row['Destination'],{})[row['Passport']]=row['Requirement']
    ED=J(GL+'rev80/eta_evisa_days.json'); EDC=ED['countries']; EDED=ED['deduction']
    def reqtxt(v,c=None,pp=None):
        if v is None: return 'no entry'
        if v.isdigit(): return '%s days'%v
        if v in ('eta','e-visa') and c in EDC:
            d=EDC[c]['per'].get(pp,EDC[c]['days']); return '%s, %d days'%('ETA' if v=='eta' else 'eVisa',d)
        return {'visa free':'visa free with no day count, left out','-1':'own passport, left out','e-visa':'eVisa','visa on arrival':'visa on arrival','eta':'ETA'}.get(v,v)
    for c in codes:
        m=PIDX.get(c)
        if not m: continue
        items=[]
        for pp in PASS6:
            v=m.get(pp)
            if v is None or v in ('-1','visa free'): continue
            if v.isdigit(): items.append((visa_days_score(int(v)),pp,int(v),'visa-free'))
            elif v in ('e-visa','eta') and c in EDC:
                d=EDC[c]['per'].get(pp,EDC[c]['days']); items.append((max(0.0,visa_days_score(d)-EDED),pp,d,v))
            elif v in ('visa on arrival','e-visa','eta'): items.append((25.0,pp,None,v))
            else: items.append((0.0,pp,None,v))
        if len(items)<3: continue
        items.sort(key=lambda t:t[0]); sc,_pp,days,kind=items[(len(items)-1)//2]
        if days is not None: label='%d Days %s'%(days,{'visa-free':'Visa-Free','eta':'With ETA','e-visa':'With eVisa'}[kind])
        else: label='Visa on Arrival or eVisa' if sc>0 else 'Visa Required'
        show='%s (median of %d passports)'%(label,len(items))
        used=sorted(set(c for _ in [0] if c in EDC and any(t[3] in ('eta','e-visa') and t[2] is not None for t in items)))
        extra=''
        if used:
            e_=EDC[c]; extra=' ETA and eVisa stays count as the days they allow, less %d points for the paperwork. Stay length, checked 12 Dec 2026: %s (%s)'%(EDED,e_['src'],e_['note'].rstrip('.')+('' if e_['ok'] else '; Unverified'))
        raw[c]['visa_free']=dict(num=sc/100,val=days if days is not None else label,show=show,score=sc,ok=(EDC[c]['ok'] if used else True),checked=None,src=(EDC[c]['src'] if used and kind in ('eta','e-visa') else 'https://github.com/ilyankou/passport-index-dataset'),
          note='Median of up to six passports, taking the lower of the two middle values: '+'; '.join('%s %s'%(PASSNAME[pp],reqtxt(m.get(pp),c,pp)) for pp in PASS6)+'. Entry rules from the open Passport Index dataset (tidy CSV, iso2).'+extra)
    for c,v in M['metrics']['startup_eco']['values'].items():
        if c in raw and v and v[0] is not None and v[2]: raw[c]['startup_eco']=dict(num=float(v[0]),val=v[0],show=NUM['startup_eco'][2](v[0]),note=v[1],src=v[2],ok=bool(v[3]))
    d=D['nonstop_destinations']
    for c,v in d['values'].items():
        if c in raw and v and v.get('value') not in (None,''):
            raw[c]['nonstop_destinations']=dict(num=float(v['value']),val=v['value'],show=NUM['nonstop_destinations'][2](v['value']),note=v.get('note') or '',src=v.get('url') or d['source_url'],ok=True,**({'checked':v['checked']} if v.get('checked') else {}))
    d=D['foreign_ownership']; YN={'yes':1.0,'partial':0.5,'no':0.0}; FOS={1.0:'Open',0.5:'Partial',0.0:'Restricted'}
    for c,v in d['values'].items():
        if c not in raw or not v or str(v.get('value','')).lower() not in YN: continue
        x=YN[str(v['value']).lower()]; note=str(v['value']).capitalize()+'. '+(v.get('note') or ''); ok=False
        if c in FO_OVERRIDE: x,note=FO_OVERRIDE[c]; ok=True
        raw[c]['foreign_ownership']=dict(num=x,show=FOS[x],note=note,src=v.get('url') or d['source_url'],ok=ok)
    for c,f in LEV.items():
        x=f.get('foreign_ownership')
        if x and c in raw and 'foreign_ownership' not in raw[c]:
            raw[c]['foreign_ownership']=dict(num=x[0]/2,show=FOS[x[0]/2],note=x[1],src=x[2],ok=False)
    # normalise numeric factors across the countries (min-max, flipped where lower is better) and rank them
    for k,(nm,dr,fmt,adj) in NUM.items():
        have=[c for c in codes if k in raw[c]]
        if not have: continue
        vs=[raw[c][k]['num'] for c in have]; lo,hi=min(vs),max(vs)
        order=sorted(have,key=lambda c:-dr*raw[c][k]['num'])
        for c in have:
            v=raw[c][k]['num']; raw[c][k]['norm']=1.0 if hi==lo else ((v-lo)/(hi-lo) if dr>0 else (hi-v)/(hi-lo))
            raw[c][k]['rank']='%s %s of %d'%(ordinal(order.index(c)+1),adj,len(have))
    for c in codes:
        for k,x in raw[c].items():
            if 'norm' not in x: x['norm']=x['num']
    for c in codes:  # rev78: internet is scored on a straight line, INTERNET_FULL Mbps or more is 100
        x=raw[c].get('internet')
        if x:
            x['norm']=min(1.0,x['num']/INTERNET_FULL)
            x['note']+=' Scored on a straight line from 0 to 100: %d Mbps or more scores 100. Floor %d Mbps, Full Marks at %d Mbps.'%(INTERNET_FULL,INTERNET_FLOOR,INTERNET_FULL)
    return C,MOD,M,codes,raw

def fweights(gw):
    out={}
    for g in GROUPS:
        w=gw.get(g['k'],g['w'])
        if g['f']:
            for k in g['f']: out[k]=w/len(g['f'])
        else: out['_'+g['k']]=w
    return out
def score(raw_c,gw,only=None):
    fw=fweights(gw); got=av=al=0.0
    for g in GROUPS:
        if only and g['k'] not in only: continue
        keys=g['f'] or ['_'+g['k']]
        for k in keys:
            w=fw[k]
            if not w: continue
            al+=w; x=raw_c.get(k)
            if x is None: continue
            av+=w; got+=w*x['norm']
    return (round(100*got/av) if av else None, round(100*av/al) if al else 0)

def build(page, e_unused, OUT):
    C,MOD,M,codes,raw=load()
    GW={g['k']:g['w'] for g in GROUPS}
    names={c:C[c]['name'] for c in codes}; slugs={c:slug(C[c]['name']) for c in codes}
    res={}
    for c in codes:
        s,cov=score(raw[c],GW); ps,pcov=score(raw[c],GW,POLICY)
        res[c]=dict(score=s,cov=cov,policy=ps,pcov=pcov)
    THRESH=80
    for c in codes: res[c]['gated']='internet' in raw[c] and raw[c]['internet']['num']<INTERNET_FLOOR
    order=sorted(codes,key=lambda c:(res[c]['gated'],res[c]['cov']<THRESH,-(res[c]['score'] or 0)))
    for i,c in enumerate(order): res[c]['rank']=i+1
    os.makedirs(os.path.join(OUT,'assets'),exist_ok=True)
    for f in ['index.css','nci.js']: shutil.copy2(os.path.join(HERE,'assets',f),os.path.join(OUT,'assets',f))
    # Data file (front end only; no backend)
    fw=fweights(GW)
    data=dict(name='Nomad Countries Index',publisher='Remote Commons',built=BUILT,
      disclaimer='Research, not legal, tax or immigration advice. Check official sources before acting.',
      weights=dict(method='My judgement from the research, not a published formula. Group weights are points out of 100 and are the default; missing factors drop out and the rest renormalise.',
        internetGate=dict(floorMbps=INTERNET_FLOOR,fullMarksMbps=INTERNET_FULL,rule='In the default view a country with median fixed broadband under the floor is listed below every country that passes. Countries with no internet data are not gated. Internet score is linear: fullMarksMbps or more scores 100.'),
        groups=[dict(key=g['k'],name=g['n'],weight=g['w'],tag=g['tag'],factors=g['f']) for g in GROUPS]),
      scoring='score = sum(weight x normalised value) / sum(weight of factors with data) x 100. Default group weights are my judgement, in points out of 100 (Cost 25, Community 24 including Coworking, Internet 15, Safety 10, Climate 10, Flights and Access 5, Visa-Free Stay 5, Health Care 3, Policy Levers 3). Internet is also a gate: countries under the floor are listed below every country that passes. Community Score = 50% Who\u2019s There (Nomads.com only: 70% here-now estimate plus 30% logged visits, each log scaled, or logged visits alone where there is no estimate) + 20% Coliving (Coliving.com space pages, log scaled; countries with only an operator count show Not Yet Counted and earn no coliving points) + 20% Coworking + 5% nomad association + 5% annual nomad event, each 0 to 100, with missing parts left out and the others counting for more. Climate = comfortable months (HCI:Urban of 60 or more, Open-Meteo 1991 to 2020, top Nomad List city) divided by 12. Coworking score = 100 x (0.5 x min(1, ln(1+spaces per million)/ln(51)) + 0.5 x ln(1+spaces)/ln(1+most spaces in any country)). Missing data is missing, not zero. Numeric factors are min-max normalised across the countries and flipped where lower is better, except internet, which is min(1, Mbps / 400). Levers: Strong 1, Partial 0.5, Absent 0. A country is Provisional when less than 80% of the weight has data, and is listed after the others. Visa-Free Stay: median of six passports (US, UK, Germany, France, Canada, Australia) from the open Passport Index dataset, scored 0 for visa required, 50 for 30 days, 80 for 90 days, 100 for 180 days or more, straight-line between, 25 for visa on arrival or eVisa.',
      topChanges='priority = (best peer normalised value - country normalised value) x factor weight x number of peers ahead, for policy levers only',
      countries=[dict(code=c,name=names[c],region=C[c]['region'],url='/index/%s/'%slugs[c],rank=res[c]['rank'],belowInternetFloor=bool(res[c]['gated']),score=res[c]['score'],policyScore=res[c]['policy'],coverage=res[c]['cov'],
        values={k:dict(value=x.get('val',x['show']),display=x['show'],normalised=(None if x.get('nc') else round(x['norm'],3)),note=x['note']+((' '+x['ctx']) if x.get('ctx') else ''),source=x['src'],verified=x['ok'],lastChecked=(x.get('checked') or UNCHECKED)) for k,x in raw[c].items()}) for c in order])
    open(_mk(OUT),'w',encoding='utf-8').write(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    # Browser data for the sliders
    js=dict(g=[dict(k=g['k'],n=g['n'],w=g['w'],t=g['tag'],f=g['f']) for g in GROUPS],tg=[list(t) for t in TAGS4],th=THRESH,fl=INTERNET_FLOOR,
      c=[dict(c=c,n=names[c],r=C[c]['region'],s=slugs[c],mb=(round(raw[c]['internet']['num'],1) if 'internet' in raw[c] else None),v={k:round(raw[c][k]['norm'],4) for k in raw[c]}) for c in codes])
    head='<link rel="stylesheet" href="../assets/index.css">'
    page('index/','Nomad Countries Index · Remote Commons',
      'See where your country ranks at attracting and keeping remote workers who stay, and which visa, tax and residency policies make the difference.',
      index_body(order,res,names,slugs,C,raw),'index/',
      extra='<script>window.NCI='+json.dumps(js,ensure_ascii=False,separators=(',',':'))+'</script><script type="application/json" id="nci-bd">'+json.dumps(bd_data(codes,raw,slugs),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script><script src="../assets/nci.js" defer></script>',head=head)
    pages=['/index/']
    for c in codes:
        page('index/%s/'%slugs[c],'%s · Nomad Countries Index · Remote Commons'%names[c],
          'Internet speed, cost of living, peace and nomad visa figures for %s, with the source and check date for each, then its score and top policy changes.'%names[c],
          country_body(c,codes,res,names,slugs,C,MOD,M,raw),'index/',head='<link rel="stylesheet" href="../../assets/index.css">')
        pages.append('/index/%s/'%slugs[c])
    return pages
def _mk(OUT):
    os.makedirs(os.path.join(OUT,'index'),exist_ok=True); return os.path.join(OUT,'index','data.json')

def src_line(x,up='../'):
    ck=(x.get('checked') or UNCHECKED); ckh=dshort(ck)
    s='<a href="%s" rel="noopener">%s</a> · Checked %s'%(e(x['src']),e(host(x['src'])),ckh)
    if not x['ok']: s+=' · Unverified'
    return s


# ---- rev75: raw data in the ranking rows, three tag groups ----
TAGORDER=['Policy Lever','Infrastructure','Given']
# factor -> (name, tag group it belongs to in the breakdown)
PARTS=('crowd_size','coliving','coworking','nomad_association','nomad_event')
BDF=[('visa_free','Visa-Free Stay'),('nomad_visa','Remote Work Visa'),('long_stay','Long Stay or Residence Path'),('tax_clarity','Clear Tax Rules'),('double_tax_treaties','Tax Treaties'),
 ('startup_visa','Startup or Founder Visa'),('bank_account','Bank Account Access'),('business_registration','Business Registration'),('foreign_ownership','Foreign Ownership'),
 ('internet','Internet Speed'),('safety','Peace and Stability'),('startup_eco','Startup Ecosystem'),
 ('cost','Resident Cost of Living'),('climate','Climate'),('comm_score','Community Score'),('crowd_size','Who\u2019s There'),('coliving','Coliving Spaces'),('coworking','Coworking Spaces'),('nomad_association','Nomad Association'),('nomad_event','Nomad Festival'),
 ('healthcare','Health Care'),('nonstop_destinations','Flight Access')]
BDG={'visa_free':'visafree','nomad_visa':'policy','long_stay':'policy','tax_clarity':'policy','startup_visa':'policy','bank_account':'policy','business_registration':'policy','foreign_ownership':'policy',
 'internet':'internet','safety':'safety','cost':'cost','climate':'nature','comm_score':'community','healthcare':'health','nonstop_destinations':'flights'}
BDNODATA={}
SRCNAME={'archive-api.open-meteo.com':'Open-Meteo (ERA5)','coliving.com':'Coliving.com','speedtest.net':'Speedtest Global Index','numbeo.com':'Numbeo','economicsandpeace.org':'Global Peace Index 2025','nomadino.com':'Nomadino',
 'state.gov':'US State Dept, Investment Climate 2025','startupblink.com':'StartupBlink','en.wikipedia.org':'Wikipedia'}
def srcname(u):
    h=host(u); return SRCNAME.get(h,h)
def dshort(ck):
    if ck==UNCHECKED: return 'Unchecked'
    return __import__('datetime').date.fromisoformat(ck).strftime('%-d %b %Y')
def bd_data(codes,raw,slugs):
    fw=fweights({g['k']:g['w'] for g in GROUPS})
    W={g['k']:g['w'] for g in GROUPS}
    out={}
    for c in codes:
        X=raw[c]; rows=[]
        for k,nm in BDF:
            x=X.get(k)
            g=BDG.get(k)
            r=dict(k=k,n=nm,g=g,tg=FTAG.get(k,'Infrastructure'))
            if k in PARTS: r['pt']=1
            if x is None:
                r['nd']=1
            else:
                r.update(d=x['show'],s=x['src'],sn=srcname(x['src']),c=dshort((x.get('checked') or UNCHECKED)),u=0 if x['ok'] else 1)
                if g: r['v']=round(x['norm'],4)
                note=(x.get('note') or '').strip()
                if note and k not in ('internet','cost','safety'): r['t']=note
            rows.append(r)
        out[c]=dict(s=slugs[c],f=rows)
    return dict(g={g['k']:g['w'] for g in GROUPS},fw={k:round(v,4) for k,v in fw.items() if not k.startswith('_')},c=out)

def _cell(cls,label,val):
    return '<span class="nci-cell %s"><small>%s</small><b>%s</b></span>'%(cls,label,val)

# ---- rev76: groups, weak-value thresholds, quieter rows ----
TAGS4=[('Policy Lever','p'),('Infrastructure','i'),('Given','g'),('Community','c')]
GKEY=dict(TAGS4)
FTAG={k:g['tag'] for g in GROUPS for k in g['f']}
FTAG.update(double_tax_treaties='Policy Lever',startup_eco='Infrastructure',healthcare='Infrastructure',nonstop_destinations='Infrastructure',crowd_size='Community',nomad_association='Community',nomad_event='Community',coworking='Community',coliving='Community')
# Weak values (coral). Simple floors, mine, not from a source: internet under 50 Mbps, Numbeo cost index 70 or more, GPI 2.50 or more, any policy lever coded Absent.
THR=dict(internet=float(INTERNET_FLOOR),cost=70.0,safety=2.5)
LEVER_KEYS=('nomad_visa','long_stay','tax_clarity','startup_visa','bank_account','business_registration','foreign_ownership')
def is_weak(k,x):
    if not x: return False
    if k=='internet': return x['num']<THR['internet']
    if k=='cost': return x['num']>=THR['cost']
    if k=='safety': return x['num']>=THR['safety']
    if k in LEVER_KEYS or k=='visa_free': return x['num']==0
    return False
def group_points(rc,gw):
    fw=fweights(gw); av=0.0; got={t:0.0 for t,_ in TAGS4}
    for g in GROUPS:
        for k in (g['f'] or ['_'+g['k']]):
            w=fw[k]
            if w and k in rc: av+=w; got[g['tag']]+=w*rc[k]['norm']
    return {t:(100*v/av if av else 0.0) for t,v in got.items()}
def rnd(v): return int(float(v)+0.5)
def dense_row(c,r,names,slugs,C,raw,prov):
    X=raw[c]; gp=group_points(X,{g['k']:g['w'] for g in GROUPS})
    def cell(cls,label,k,fmt):
        x=X.get(k); wk=' is-weak' if is_weak(k,x) else ''
        v=('<b>%s</b>'%fmt(x)) if x else '<b><i>No Data Yet</i></b>'
        return '<span class="nci-cell %s%s"><small>%s</small>%s</span>'%(cls,wk,label,v)
    cells=(cell('c-net','Internet','internet',lambda x:'%d <em>Mbps</em>'%rnd(x['num']))
      +cell('c-cost','Cost Index','cost',lambda x:'%.1f'%x['num'])
      +cell('c-gpi','Peace (GPI)','safety',lambda x:'%.2f'%x['num'])
      +cell('c-visa','Remote Work Visa','nomad_visa',lambda x:e(x['show'])))
    stack='<span class="nci-stack" aria-hidden="true">'+''.join('<span class="nci-seg s-%s" style="width:%.2f%%"></span>'%(GKEY[t],gp[t]) for t,_ in TAGS4)+'</span>'
    return ('<li class="nci-row%s" data-c="%s" data-r="%s"%s><details class="nci-det"><summary class="nci-sum">'
            '<span class="nci-rk">%d</span><span class="nci-cn"><span class="nci-name">%s</span><small>%s%s</small></span>'
            '<span class="nci-sc">%s</span>%s<span class="nci-cells">%s</span>'
            '<span class="nci-tog" aria-hidden="true"></span></summary>'
            '<div class="nci-bd" id="bd-%s"><noscript><p class="small">Turn on JavaScript to see the breakdown, or open the <a href="%s/">%s page</a>.</p></noscript></div>'
            '</details></li>')%(
            (' is-prov' if prov else '')+(' is-gated' if r.get('gated') else ''),c,e(C[c]['region']),' hidden' if r['rank']>20 else '',r['rank'],e(names[c]),e(C[c]['region']),(' · Provisional' if prov else '')+(' · Below Internet Floor' if r.get('gated') else ''),
            r['score'] if r['score'] is not None else 'No Data Yet',stack,cells,c,slugs[c],e(names[c]))

THRESH_=80
LEGEND=('<p class="nci-legend small" aria-label="Legend">'+''.join('<span class="nci-lg"%s><i class="nci-sw s-%s"></i>%s</span>'%(' data-lg="c" hidden' if t=='Community' and not any(g['tag']=='Community' for g in GROUPS) else '',GKEY[t],t) for t,_ in TAGS4)+'<span class="nci-lg nci-lgw"><i class="nci-sw nci-swc"></i>Weak Value</span></p>')
def how_html(groups_li,order):
    fl,fu=INTERNET_FLOOR,INTERNET_FULL
    return ('<section class="nci-how" id="how"><h2>How This Works</h2>'
      '<p class="measure">I rank countries through the eyes of remote workers who stay 12 months or more, so policymakers can see where their country stands and which gaps they can close. Nomads can use the same ranking to compare countries.</p>'
      '<p class="measure">The index covers every country and territory with data in at least one core source (internet speed, resident cost of living, or national peace and stability), plus countries with a remote work visa. Where I have no policy data yet, the page says No Data Yet and the country is Provisional when less than 80% of the weight has data.</p>'
      '<h3>Why These Weights</h3>'
      '<p class="measure">Most nomads enter a country on a tourist stay, and few apply for a nomad visa. So I weight what a nomad lives with every day, like cost, community and internet, far above the visa itself. The weights are my judgement from the research, not a published formula. They are points out of 100, and you can change them under Set Your Own Weights.</p>'
      '<ul class="measure nci-wl">'+groups_li+'</ul>'
      '<p class="measure">Remote work visas and the other policy levers count for little in this default view. They will matter more in the Settle and Startups views I plan to add. Those views are not built yet.</p>'
      '<h3>The Internet Floor</h3>'
      '<p class="measure">Internet is a gate as well as a weight. Floor %d Mbps, Full Marks at %d Mbps. A country whose median fixed broadband speed is under %d Mbps is listed below every country that passes, under Below Internet Floor. Countries with no internet data are not gated and show No Data Yet. You can switch the gate off under Set Your Own Weights.</p>'%(fl,fu,fl)+
      '<h3>How Scores Work</h3>'
      '<p class="measure">Each factor is scored from 0 to 1 and then weighted. Internet is scored on a straight line, with %d Mbps or more scoring 100 and %d Mbps scoring 50. Cost of living, peace, health care and flight access are scaled across the countries in the index, flipped where lower is better (cost of living, Global Peace Index score). Climate is comfortable months divided by 12. Policy levers count Strong as 1, Partial as 0.5 and Absent as 0. A country\u2019s score is the weighted average of the factors it has data for, times 100. Missing data is missing, not zero, and the share of weight with data is shown as Sourced.</p>'%(fu,fu//2)+
      '<p class="measure">In each open row, factors are grouped under Policy Lever, Infrastructure, Given and Community. Each factor\u2019s points are its weight times its score, shared across the weight that has data, so the points add up to the score. Factors marked Not Scored are shown for context and do not count.</p>'
      '<h3>Visa-Free Stay</h3>'
      '<p class="measure">Visa-Free Stay is how many days a nomad can stay without applying for a visa. For each country I take the rule for six common nomad passports (United States, United Kingdom, Germany, France, Canada and Australia) from the open <a href="https://github.com/ilyankou/passport-index-dataset" rel="noopener">Passport Index dataset</a> and use the median, taking the lower of the two middle values. I read the tidy CSV on 12 Dec 2026; the repository\u2019s latest commit was 18 Feb 2026, so rules may have changed since. Visa required scores 0, 30 days scores 50, 90 days scores 80 and 180 days or more scores 100, with straight-line steps between. An electronic travel authorisation (the US ESTA, Canada eTA, UK ETA, Australia ETA, New Zealand NZeTA and similar) is not visa on arrival. It scores as visa-free for the days it allows, less 5 points for the paperwork. An eVisa scores the same way, by the days it grants, less 5 points. Visa on arrival scores 25, because the dataset gives no days for it. I read each stay length on an official page where I could, and each country row links it with its check date, 12 Dec 2026. Where I found no stay length (China, Syria, South Sudan, Togo, Somalia, Chile and Sao Tome and Principe), the eVisa keeps the score of 25. The EU\u2019s ETIAS is not counted, because the dataset does not list it yet. Where the dataset says visa free with no day count, or the country is one of the six, I leave that passport out. With fewer than three passports left, the country shows No Data Yet.</p>'
      '<h3>Community and Coworking</h3>'
      '<p class="measure">Community is worth 24 points, and its Community Score runs from 0 to 100. Who\u2019s There, from Nomads.com, counts for 50%. Coliving counts for 20%, Coworking for 20%, and Nomad Associations and Nomad Festivals for 5% each. Who\u2019s There blends Nomads.com\u2019s \u201chere now\u201d estimate of remote workers in a country\u2019s cities (70%) with the city visits its members have logged (30%), each on a log scale against the highest country. Where there is no here-now estimate I use logged visits alone and mark it Visits Only. Coliving counts the coliving space pages Coliving.com lists for the country, on a log scale. Where only its company directory lists operators and no space count was found, the country shows Not Yet Counted and earns no coliving points, and the other parts count for more. Where Coliving.com lists none, it scores 0. Nomad Association counts only a national, countrywide digital nomad association. It scores 100 (Strong) if it has its own website with dated activity since 12 Dec 2025, 50 (Partial) if it is shown only by a LinkedIn page or post, or its site shows no recent dated activity, and 0 (Absent) if I found none. City meetups, brunch clubs, Facebook, WhatsApp and Telegram groups, companies, coworking operators, festivals, international bodies and telework associations do not count. A Nomad Festival scores 100 if it recurs, 50 (Partial) if it is not shown to recur, and 0 if none is found. Any part with no data is left out and the others count for more. Where Nomads.com has no data the country has no Community Score and shows No Data Yet. I dropped Facebook and other group sizes because people stay in groups after they leave. Community is the least certain factor, because it rests on proxies. I plan to refresh it about once a year.</p>'
      '<p class="measure">Coworking is a fifth of Community. It counts the spaces on Coworker.com (CoworkAtlas where Coworker has none). The score is half density and half count, so microstates do not dominate: 100 \u00d7 (0.5 \u00d7 min(1, ln(1 + spaces per million people) \u00f7 ln(51)) + 0.5 \u00d7 ln(1 + spaces) \u00f7 ln(1 + '+SMAXS[0]+')), where '+SMAXS[0]+' is the most spaces in any country. A country with no listed spaces shows No Data Yet, never zero.</p>'
      '<h3>Climate</h3>'
      '<p class="measure">Climate is the average, over the 12 calendar months, of the Holiday Climate Index for cities (HCI:Urban; Scott, Rutty, Amelung and Tang, 2016), which runs from 0 to 100 and blends daytime temperature with humidity, cloud, rain and wind. Each month\u2019s value is the mean of the daily values for 1991 to 2020, worked out from Open-Meteo\u2019s open daily weather data, in each country\u2019s highest-ranked Nomad List city (read 12 Dec 2026), or in the capital where Nomad List has no city. That index rates 60 or more as Good, so a month a little under 60 costs only a little, and a month far under it costs a lot, while a month above 60 still earns more the milder it is. The score is the average of the 12 months, rounded to one decimal, and Climate counts it divided by 100. I replaced my earlier count of comfortable months out of 12, because 135 of the 194 countries had all 12 and it could not rank them. Climate measures one city, so it will not suit someone who wants a particular season. Country pages list the 12 monthly values.</p>'
      '<h3>Sources</h3><ul class="measure nci-src">'
      '<li>Internet: <a href="https://www.speedtest.net/global-index" rel="noopener">Speedtest Global Index</a>, median fixed broadband download, October 2026 edition. That edition has no fixed broadband figure for Chile, Russia, Belarus, Cuba or Puerto Rico, so I filled them from a second source named on each row: Wikipedia\u2019s list of the Speedtest Global Index for March 2026 for the first four, and LiveWorldStats, citing Ookla 2024, for Puerto Rico. Those editions run lower than October, so the figures are conservative.</li>'
      '<li>Resident Cost of Living: <a href="https://www.numbeo.com/cost-of-living/rankings_by_country.jsp" rel="noopener">Numbeo Cost of Living Index by Country</a>, 2026 mid-year. It measures what a resident pays, which suits a 12-month stay.</li>'
      '<li>Safety: <a href="https://www.economicsandpeace.org/wp-content/uploads/2025/08/GPI_public_release_2025.xlsx" rel="noopener">Global Peace Index 2025</a> (Institute for Economics and Peace, public release data), a measure of national peace and stability rather than local personal safety.</li>'
      '<li>Visa-Free Stay: <a href="https://github.com/ilyankou/passport-index-dataset" rel="noopener">Passport Index dataset</a> (tidy CSV), checked 12 Dec 2026.</li>'
      '<li>Coworking: <a href="https://www.coworker.com/" rel="noopener">Coworker.com</a> country pages, with <a href="https://coworkatlas.com/coworking/" rel="noopener">CoworkAtlas</a> where Coworker lists none; population from the World Bank (UN World Population Prospects for five places the World Bank does not cover). Read 12 Dec 2026.</li>'
      '<li>Climate: <a href="https://open-meteo.com/en/docs/historical-weather-api" rel="noopener">Open-Meteo Historical Weather API</a> (ERA5 reanalysis, daily values 1991 to 2020), scored with the Holiday Climate Index for urban destinations (<a href="https://doi.org/10.3390/atmos7060080" rel="noopener">Scott, Rutty, Amelung and Tang, 2016</a>); city chosen from the <a href="https://nomads.com/" rel="noopener">Nomad List</a> rank on each country\u2019s city pages. Read 12 Dec 2026.</li>'
      '<li>Coliving: space pages listed on <a href="https://coliving.com/" rel="noopener">Coliving.com</a>, counted by country from its sitemap and country pages, cross-checked against its company directory and the Outsite location list. Read 12 Dec 2026. It leans toward the US, France and Spain, and includes student and young-professional coliving, so it under-counts what nomads use in Asia and Latin America.</li>'
      '<li>Community: the here-now estimate and logged visits from <a href="https://nomads.com/" rel="noopener">Nomads.com</a> city pages, associations from each association\u2019s own site or LinkedIn page, linked on its country row, and events coded from pages found by web search. Nomads.com is a paid community, so its counts lean toward members who log trips; both are proxies, not a census.</li>'
      '<li>Health care: <a href="https://www.numbeo.com/health-care/rankings_by_country.jsp" rel="noopener">Numbeo Health Care Index</a>, for the countries Numbeo covers.</li>'
      '<li>Flights and Access: nonstop destinations from the main airport (Wikipedia airport tables). I have this for the first 12 countries and Singapore only; elsewhere it drops out and the other weights renormalise.</li>'
      '<li>Remote work visa and long stay: my Nomad Visa Database (2026 rebuild), which lists programmes that require proof of remote work, each with an official government source, checked 3 Dec 2026. A dedicated open programme counts as Strong. For countries the directory does not cover, I used official pages found with Exa.</li>'
      '<li>Startup visa, bank account access, business registration and tax rules: official government pages for each country, found with Exa and linked on each country page. I code these first for countries with a digital nomad visa. Beyond the first 12 countries, Exa read each official page and suggested the level, so those values are marked Unverified until the official page is read closely. On 12 Dec 2026 I read many of them on the official page, corrected some, and marked them verified.</li>'
      '<li>Foreign ownership: <a href="https://www.state.gov/reports/2025-investment-climate-statements/" rel="noopener">US Department of State, 2025 Investment Climate Statements</a>, coded by Exa beyond the first 12 countries.</li>'
      '<li>Tax treaties, shown but not scored: <a href="https://www.nomadino.com/en/leaderboard/personal-taxes/number-of-tax-treaties/" rel="noopener">Nomadino, Double Taxation Agreements 2026</a>, a secondary aggregator not yet checked against official lists. Startup ecosystem rank (StartupBlink Global Startup Ecosystem Index 2026, first 12 countries only) is also shown, not scored.</li>'
      '</ul><p class="measure">Each figure shows its own check date, or Unchecked where its source record has none. Unverified means a source was found but nobody has yet read it closely.</p>'%())

def index_body(order,res,names,slugs,C,raw):
    sl=''.join('<div class="nci-sl" data-g="%s"><label for="w-%s"><span class="nci-sln">%s</span><span class="nci-slt">%s</span></label><input id="w-%s" type="range" min="0" max="40" step="0.1" value="%g"><output for="w-%s">%g</output></div>'%(g['k'],g['k'],e(g['n']),e(g['tag']),g['k'],g['w'],g['k'],g['w']) for g in GROUPS)
    rows=''; N=len(order)
    for c in order:
        r=res[c]; prov=r['cov']<THRESH_
        rows+=dense_row(c,r,names,slugs,C,raw,prov)
    def _li(g):
        extra=''
        if g['k']=='community':
            f=lambda q:'%g'%round(g['w']*COMM_SPLIT[q],2)
            extra=' (Who\u2019s There %s, Coliving %s, Coworking %s, Associations and Festivals %s)'%(f('crowd'),f('coliving'),f('coworking'),'%g'%round(g['w']*(COMM_SPLIT['assoc']+COMM_SPLIT['event']),2))
        return '<li><strong>%s</strong>: %g points%s</li>'%(e(g['n']),g['w'],extra)
    groups_li=''.join(_li(g) for g in GROUPS)
    head=('<div class="nci-head" aria-hidden="true"><span>#</span><span>Country</span><span>Score</span><span>Where the Score Comes From</span><span class="nci-cells"><span>Internet</span><span>Cost Index</span><span>Peace (GPI)</span><span>Remote Work Visa</span>'
          '</span><span></span></div>')
    return ('<section class="hero nci-hero"><div class="in"><h1>Nomad Countries Index</h1></div><span class="hero-sentinel" aria-hidden="true"></span></section>'
      '<section class="nci-app nci-lead" aria-label="Ranking">'
      '<div class="nci-rank"><div class="nci-bar2">'
      '<div class="nci-tools"><label class="nci-fld"><span class="vh">Search</span><input type="search" id="nci-q" placeholder="Search Countries" autocomplete="off" aria-label="Search Countries"></label>'
      '<label class="nci-fld"><span class="vh">Region</span><select id="nci-reg" aria-label="Region"><option value="">All Regions</option>'+''.join('<option>%s</option>'%e(x) for x in sorted({C[c]['region'] for c in order}))+'</select></label></div>'
      '<div class="nci-modes"><button type="button" class="nci-mode" id="nci-adj" aria-expanded="false" aria-controls="nci-wpanel">Set Your Own Weights</button>'
      '<button type="button" class="nci-mode nci-pre" data-p="policy" aria-pressed="false">Policy Levers Only</button>'
      '<button type="button" class="nci-mode nci-pre is-on" data-p="survey" hidden>Default Weights</button></div></div>'
      '<div class="nci-panel" id="nci-wpanel" aria-labelledby="sp-h" hidden><h2 id="sp-h">Set Your Own Weights</h2>'
      '<p class="small">The sliders start from my default weights, in points out of 100. Move them and the ranking updates.</p>'
      '<div class="nci-presets" role="group" aria-label="Presets"><button type="button" class="btn2 nci-pre is-on" data-p="survey">Default Weights</button><button type="button" class="btn2 nci-pre" data-p="policy">Policy Levers Only</button></div>'
      '<p class="nci-gate"><label><input type="checkbox" id="nci-gate" checked> Hold Countries Below the Internet Floor at the Bottom</label><span class="small"> Floor %d Mbps, Full Marks at %d Mbps.</span></p>'%(INTERNET_FLOOR,INTERNET_FULL)
      +sl+
      '<p class="nci-acts"><button type="button" class="btn" id="nci-copy">Copy My Ranking Link</button></p><p class="small" id="nci-msg" aria-live="polite"></p></div>'
      '<p class="small nci-count" id="nci-count" aria-live="polite">Top 20 of %d countries and territories.</p>'%N+LEGEND+('<p class="small nci-floor">Floor %d Mbps, Full Marks at %d Mbps. Countries below the floor are listed last, under Below Internet Floor.</p>'%(INTERNET_FLOOR,INTERNET_FULL))+
      head+'<ol class="nci-list" id="nci-list">'+rows+'</ol>'
      '<p class="nci-more"><button type="button" class="btn2" id="nci-all">Show All %d</button></p>'%N+
      '<p class="small">Open any row for every raw figure, its source and check date, and how the groups add up to the score. The bar is the score, split into the points each group adds. A coral figure is a weak value: internet under '+str(INTERNET_FLOOR)+' Mbps, a cost index of 70 or more, a GPI of 2.50 or more, or a policy lever with no provision. Provisional means less than 80% of the weight has data yet; those countries are listed after the rest. <strong>Research, not legal, tax or immigration advice.</strong></p></div>'
      '</section>'
      +how_html(groups_li,order)+
      '<h3>Use the Data</h3><p class="measure">The full dataset, with every value, source and check date, is open at <a href="data.json">data.json</a>, for researchers, journalists and AI agents. I built the first version with a team at the Grok Bot Hackathon Chiang Mai on 12 December 2026.</p>'
      '<p class="measure"><strong>This is research, not legal, tax or immigration advice.</strong> Check official sources before acting.</p>'
      '</section>')

def short_prog(p):
    if not p: return None
    m=re.search(r'\(([A-Z][A-Z0-9 \-]{1,7})\)',p)
    if m: return m.group(1)
    p=re.split(r'\s[\u2014\u2013-]\s',p)[0]
    return re.sub(r'\s*\([^)]*\)','',p).strip() or None
def stay_of(note):
    m=re.search(r'Initial stay: ([^.]{1,34})\.',note or '') or re.search(r'valid (?:for )?(\d+ (?:years?|months?))',note or '')
    return m.group(1).strip() if m else None
TILEFMT={'internet':(lambda x:'%d'%rnd(x['num']),'Mbps'),'cost':(lambda x:'%.1f'%x['num'],'Cost Index'),'safety':(lambda x:str(x['val']),'GPI'),
 'double_tax_treaties':(lambda x:str(x['val']),'Treaties'),'healthcare':(lambda x:str(x['val']),'Index'),'startup_eco':(lambda x:'#%s'%x['val'],'Worldwide'),
 'nonstop_destinations':(lambda x:str(int(x['num'])),'Destinations')}
HEADNAME={'Policy Lever':'Policy Levers','Infrastructure':'Infrastructure','Given':'Given','Community':'Community'}
ROWSPEC=[('Policy Lever',['visa_free','nomad_visa','long_stay','tax_clarity','double_tax_treaties','startup_visa','bank_account','business_registration','foreign_ownership']),
 ('Infrastructure',['internet','safety','healthcare','nonstop_destinations','startup_eco']),
 ('Given',['cost','climate']),
 ('Community',['comm_score','crowd_size','coliving','coworking','nomad_association','nomad_event'])]
ROWNAME={'visa_free':'Visa-Free Stay','internet':'Internet Speed','cost':'Resident Cost of Living','safety':'Peace and Stability','climate':'Climate','coliving':'Coliving Spaces','coworking':'Coworking Spaces',
 'nomad_visa':'Remote Work Visa','long_stay':'Long Stay or Residence Path','tax_clarity':'Clear Tax Rules','double_tax_treaties':'Tax Treaties','startup_visa':'Startup or Founder Visa',
 'bank_account':'Bank Account Access','business_registration':'Business Registration','foreign_ownership':'Foreign Ownership','comm_score':'Community Score','crowd_size':'Who\u2019s There',
 'nomad_association':'Nomad Association','nomad_event':'Nomad Festival','healthcare':'Health Care','nonstop_destinations':'Flight Access','startup_eco':'Startup Ecosystem'}
def row_figure(k,x):
    if k in TILEFMT:
        f,u=TILEFMT[k]; return '%s %s'%(f(x),u)
    if k in LEVER_KEYS or k in ('nomad_association','nomad_event'):
        bits=[]
        pr=short_prog(x.get('prog'))
        if pr and x['num']>0: bits.append(pr)
        st=stay_of(x.get('note')) if k=='nomad_visa' and x['num']>0 else None
        if st: bits.append(st)
        bits.append(x['show'])
        if pr and x['num']==0: bits.insert(0,x['show']); bits=[x['show'],pr+(' (closed)' if ': closed.' in (x.get('note') or '') else '')]
        return ' \u00b7 '.join(bits)
    return x['show']
def frow(k,X,pts,fw,av):
    name=ROWNAME[k]; x=X.get(k) if not k.startswith('_') else None
    part=' is-part' if k in PARTS else ''
    if not x:
        return '<div class="nci-fr is-nd%s"><div class="nci-fs"><span class="nci-fn">%s</span><span class="nci-fb"><span class="nci-rate"></span></span><span class="nci-fv"><span class="nci-nd">No Data Yet</span></span></div></div>'%(part,e(name))
    wk=is_weak(k,x)
    fig=e(row_figure(k,x)); figh='<span class="nci-wk">%s</span>'%fig if wk else fig
    ck=dshort((x.get('checked') or UNCHECKED))
    det=[]
    note=(x.get('note') or '').strip()
    if note: det.append('<p>%s</p>'%e(note))
    if x.get('ctx'): det.append('<p>%s</p>'%e(x['ctx']))
    det.append('<p class="nci-fsrc">Source: <a href="%s" rel="noopener">%s</a> \u00b7 Checked %s%s</p>'%(e(x['src']),e(srcname(x['src'])),ck,'' if x['ok'] else ' \u00b7 Unverified'))
    meta=[]
    if x.get('rank'): meta.append(e(x['rank']))
    scored=any(k in g['f'] for g in GROUPS)
    if scored:
        gw=next(g for g in GROUPS if k in g['f'])
        meta.append('Score %d of 100'%round(100*x['norm']))
        if av and fw.get(k): meta.append('Weight %.1f \u00b7 Points %.1f'%(fw[k],100*fw[k]*x['norm']/av))
    elif k in PARTS: meta.append('Part of the Community Score'+(' \u00b7 Not Yet Counted, no points' if x.get('nc') else ''))
    else: meta.append('Not Scored')
    if meta: det.append('<p class="nci-fm">%s</p>'%' \u00b7 '.join(meta))
    return ('<details class="nci-fr%s%s"><summary class="nci-fs"><span class="nci-fn">%s</span><span class="nci-fb"><span class="nci-rate"><span class="%s" style="width:%d%%"></span></span></span>'
            '<span class="nci-fv">%s</span><span class="nci-fx" aria-hidden="true"></span></summary><div class="nci-fd">%s</div></details>')%(
            ' is-weak' if wk else '',part,e(name),'is-weak' if wk else '',round(100*x['norm']),figh,''.join(det))

def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    nm=names[c]; r=res[c]; X=raw[c]; n=len(codes); prov=r['cov']<THRESH_
    GW={g['k']:g['w'] for g in GROUPS}
    fw=fweights(GW); av=sum(fw[k] for g in GROUPS for k in (g['f'] or ['_'+g['k']]) if fw[k] and k in X)
    gp=group_points(X,GW); tot=sum(gp.values())
    lede='%s. Every figure opens to its source and check date.'%C[c]['region']
    if r.get('gated'): lede+=' Below Internet Floor: median fixed broadband is %s Mbps, under the %d Mbps floor, so in the default ranking %s is listed below every country that passes.'%(('%g'%X['internet']['num']),INTERNET_FLOOR,nm)
    if prov: lede+=' Provisional: less than 80%% of the weight has data yet, so %s is listed after the ranked countries.'%nm
    hero=('<section class="hero nci-hero nci-chero"><div class="in"><h1>%s</h1><p class="lede">%s</p>'
          '<p class="nci-hs"><span><b>%s</b> Score</span><span><b>%s</b> Rank of %d</span><span><b>%d%%</b> Sourced</span></p>'
          '<p class="nci-back"><a href="../">Back to the Ranking</a></p></div><span class="hero-sentinel" aria-hidden="true"></span></section>')%(
          e(nm),e(lede),e(r['score'] if r['score'] is not None else 'No Data Yet'),e(ordinal(r['rank'])),n,r['cov'])
    stack=''.join('<span class="nci-seg s-%s" style="width:%.2f%%"></span>'%(GKEY[t],gp[t]) for t,_ in TAGS4)
    legend=('<p class="nci-legend small">'+''.join('<span class="nci-lg"><i class="nci-sw s-%s"></i>%s <b>%s</b></span>'%(GKEY[t],HEADNAME[t],('%.1f'%gp[t]) if any(k in X for g in GROUPS if g['tag']==t for k in g['f']) else 'No Data Yet') for t,_ in TAGS4)+
            '<span class="nci-lg nci-lgw"><i class="nci-sw nci-swc"></i>Weak Value</span></p>')
    groups=''
    for t,keys in ROWSPEC:
        has=any(k in X for g in GROUPS if g['tag']==t for k in g['f'])
        head=('<b>%.1f</b> Points \u00b7 %d%% of the Score'%(gp[t],round(100*gp[t]/tot)) if (has and tot) else 'No Data Yet')
        rows=''.join(frow(k,X,gp,fw,av) for k in keys)
        groups+=('<section class="nci-grp"><div class="nci-gh"><h3><i class="nci-sw s-%s"></i>%s</h3><p class="nci-gp">%s</p></div><div class="nci-fl">%s</div></section>')%(GKEY[t],HEADNAME[t],head,rows)
    score=('<section class="nci-sec nci-scores" id="score"><h2>Scores by Group</h2><div class="nci-stackbig" aria-hidden="true">%s</div>%s%s'
           '<p class="small">Open any row for its note, source, check date and points. Points are the survey weight times %s\u2019s score on each factor, from 0 to 1 across the %d countries, shared across the weight that has data. Missing data is left out, not counted as zero.</p></section>')%(stack,legend,'<div class="nci-groups">%s</div>'%groups,e(nm),n)
    # Top changes: policy levers only
    fw=fweights({g['k']:g['w'] for g in GROUPS}); out=[]; need=[]
    for g in GROUPS:
        if g['tag']!='Policy Lever': continue
        for k in g['f']:
            x=X.get(k)
            if x is None: need.append(k); continue
            peers=[p for p in codes if p!=c and k in raw[p] and raw[p][k]['norm']>x['norm']]
            if not peers: continue
            best=max(raw[p][k]['norm'] for p in peers)
            bp=sorted([p for p in peers if raw[p][k]['norm']==best],key=lambda p:(not raw[p][k]['ok'],not M['dates'].get(p+'.'+k)))[0]
            pr=round((best-x['norm'])*fw[k]*len(peers),1)
            if pr>0: out.append(dict(k=k,pr=pr,peers=peers,model=bp))
    out.sort(key=lambda o:-o['pr'])
    fname=lambda k:LEVNAME.get(k) or NUM[k][0]
    tmx=max([o['pr'] for o in out]+[1])
    tbars=''.join('<a class="nci-bar nci-tbar" href="#plan-%s"><span class="nci-bn"><span class="nci-tk">%d</span>%s</span><span class="nci-track"><span class="nci-fill" style="width:%d%%"></span></span><span class="nci-bp">%s</span></a>'%(o['k'],i+1,e(fname(o['k'])),round(100*o['pr']/tmx),o['pr']) for i,o in enumerate(out))
    def plan(i,o):
        k=o['k']; x=X[k]; mdl=raw[o['model']][k]; lev=MOD['levers'].get(k,{})
        opts=''.join('<li>%s</li>'%e(t) for t in lev.get('options',[]))
        tl=M['dates'].get(o['model']+'.'+k)
        ev=''.join('<li><a href="../%s/">%s</a>: %s. %s <span class="small">%s</span></li>'%(slugs[p],e(names[p]),e(raw[p][k]['show']),e(raw[p][k]['note']),src_line(raw[p][k])) for p in sorted(o['peers'],key=lambda p:-raw[p][k]['norm']))
        return ('<details class="nci-plan" id="plan-%s"><summary><span class="nci-tk">%d</span>%s<span class="nci-pp">Priority %s</span></summary><dl>'
          '<dt>Today in %s</dt><dd>%s. %s <span class="small">%s</span></dd>'
          '<dt>Model</dt><dd><a href="../%s/">%s</a>: %s. %s <span class="small">%s</span></dd>%s%s'
          '<dt>Countries Ahead (%d)</dt><dd><ul>%s</ul></dd></dl></details>')%(
          k,i+1,e(fname(k)),o['pr'],e(nm),e(x['show']),e(x['note']),src_line(x),slugs[o['model']],e(names[o['model']]),e(mdl['show']),e(mdl['note']),src_line(mdl),
          ('<dt>Timeline</dt><dd>%s: %s.</dd>'%(e(names[o['model']]),e(tl))) if tl else '',
          ('<dt>Options</dt><dd><ul>%s</ul></dd>'%opts) if opts else '',len(o['peers']),ev)
    plans=''.join(plan(i,o) for i,o in enumerate(out))
    top=('<section class="nci-sec"><h2>Top Changes, Ranked</h2>'+(('<div class="nci-bars">%s</div>'%tbars) if out else '<p>No policy lever where another country in the index is ahead.</p>')+
         ('<h3>Action Plans</h3><div class="nci-plans">%s</div>'%plans if out else '')+'</section>')
    how=('<section class="nci-how" id="how"><h2>How the Points Work</h2>'
      '<p class="measure">The score is the weighted average of the factors %s has data for, times 100, using my default weights, which are points out of 100 and my judgement from the research, not a published formula. Cost of Living counts for 25, Community 24 and Internet 15. Internet is also a gate: floor %d Mbps, Full Marks at %d Mbps. Policy Score uses policy levers alone. Sourced is the share of weight with data; missing data is missing, not zero. Top Changes rank each policy lever by how far %s is behind the best country, times the factor\u2019s weight, times how many countries are ahead.</p>'
      '<p class="measure">Community Score is 50%% Who\u2019s There (Nomads.com here-now estimate and logged visits), 20%% Coliving, 20%% Coworking, and 5%% each for nomad association and annual nomad event. It is the least certain factor, because it rests on proxies. Coworking blends spaces per million people with the raw count of spaces, on a log scale, so microstates do not dominate. Climate is comfortable months a year, divided by 12; the average monthly HCI is shown as context only. The full formulas are in <a href="../#how">the Index method</a>.</p>'
      '<h3>Weak Values</h3><p class="measure">A bar and figure turn coral when the value is weak: internet under %d Mbps, a Numbeo cost index of 70 or more, a Global Peace Index score of 2.50 or more, or a policy lever with no provision. Visa-Free Stay is the median of six passports (United States, United Kingdom, Germany, France, Canada, Australia) from the Passport Index dataset. These floors are my own simple cut-offs, not from a source. No Data Yet means I have not found a sourced figure, and it is never counted as zero. Unverified means a source was found but nobody has read it closely yet.</p>'
      '<h3>Sources</h3><p class="measure">Speedtest Global Index (internet), Passport Index dataset (Visa-Free Stay), Numbeo (cost of living, health care), Global Peace Index 2025, my Nomad Visa Database and official government pages (visas, tax, business, banking), US State Department Investment Climate Statements (foreign ownership), Coworker.com (coworking), Coliving.com (coliving), Open-Meteo (climate), Nomads.com and web search (community), Wikipedia airport tables (flights and access) and StartupBlink (shown, not scored). Each row links its own source and check date. <a href="../#how">All sources and methods</a>.</p>'
      '<p class="measure">Machine-readable: <a href="../data.json">data.json</a>.</p>'
      '<p class="measure"><strong>This is research, not legal, tax or immigration advice.</strong> Check official sources before acting.</p></section>')%(e(nm),INTERNET_FLOOR,INTERNET_FULL,e(nm),INTERNET_FLOOR)
    return hero+score+top+how

exec(open(os.path.join(HERE,'rev81.py'),encoding='utf-8').read())  # rev81
exec(open(os.path.join(HERE,'codebook_bridge.py'),encoding='utf-8').read())  # codebook: every Index number from build-src/codebook/
