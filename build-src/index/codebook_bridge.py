# ---- Codebook bridge (13 Dec 2026): every Index number now comes from build-src/codebook/ ----
# Exec'd last in nci_port.py, so it replaces the legacy loaders, weights, thresholds and the Python scorer.
# The legacy layers above only run for codebook/tools/migrate_legacy.py (NCI_LEGACY=1). Markup functions stay where they are.
import sys as _sysb
if os.environ.get('NCI_LEGACY')!='1':
    _sysb.path.insert(0,os.path.join(ROOT,'codebook'))
    import codebook as CB
    CBK=CB.load(); CB_REPORT=CB.validate(CBK)
    _V=CBK['views']
    assert [(g['k'],g['f']) for g in GROUPS]==[(g['k'],g['f']) for g in _V['groups']], 'codebook groups differ from the page groups'
    for _v in VORDER: VIEWS[_v].clear(); VIEWS[_v].update(_V['weights'][_v])
    for g in GROUPS: g['w']=VIEWS['visit'].get(g['k'],0)
    DECIDED={k:set(v) for k,v in _V['weights_source']['decided'].items()}
    THRESH_=_V['provisional_threshold']; MINPARTS=dict(_V['min_parts'])
    COVERAGE_OPTIONAL=set(_V['coverage_optional']); BONUS_ONLY=set(_V['bonus']['groups'])
    WALK_BONUS=_V['bonus']['max_points']; WALK_BONUS_FROM=_V['bonus']['from']
    INTERNET_FULL=_V['internet']['full_mbps']; INTERNET_ZERO=_V['internet']['zero_mbps']
    INTERNET_FLOOR=0   # rev126: no gate; slow internet only costs points
    THR['internet']=float(INTERNET_ZERO)   # weak-value cue: at or under the zero point
    VNOTE.update(_V['vnote']); VSHORT.update(_V['vshort']); VBIAS.update(_V['vbias'])
    _CB_F.update({k:(c['text']['country']['label'],c['text']['country']['full'],c['text']['country']['measures']) for k,c in CBK['columns'].items() if (c.get('text') or {}).get('country')})   # country-page labels and hovers
    exec(open(os.path.join(HERE,'codebook_present.py'),encoding='utf-8').read())   # grid, headers, hovers, sort values from the codebook
    def load():
        codes,raw=CB.build_raw(CBK); CB.compute_medians(CBK,raw)
        C={c['code']:dict(name=c['name'],region=c['region'],f={}) for c in CBK['countries']}
        return C,J(NCI+'/model.json'),J(NCI+'/metrics.json'),codes,raw
    def avail(rc,g): return CB.avail(CBK,rc,g)
    def score(raw_c,gw,only=None): return CB.score(CBK,raw_c,gw,only,view=('visit' if gw is VIEWS['visit'] else None))
    def _walk_bonus(rc): return CB.bonus_points(CBK,rc)
    def _snorm(x): return x['norm']
    def _gated(rc): return False
    def _cb_core(page, e_unused, OUT):   # the cb_add.py wrappers (breakdown.css) still run around it
        C,MOD,M,codes,raw=load()
        _init85(raw)
        names={c:C[c]['name'] for c in codes}; slugs={c:slug(C[c]['name']) for c in codes}
        for v in VORDER:
            W=VIEWS[v]; R={}
            for c in codes:
                s,cov=score(raw[c],W); R[c]=dict(score=s,cov=cov,gated=False)
            o=sorted(codes,key=lambda c:(R[c]['cov']<THRESH_,-(R[c]['score'] or 0)))
            for i,c in enumerate(o): R[c]['rank']=i+1
            RESV[v]=R
        res={c:dict(RESV['visit'][c]) for c in codes}
        for c in codes:
            ps,pcov=score(raw[c],VIEWS['stay'],POLICY); res[c].update(policy=ps,pcov=pcov)
        order=sorted(codes,key=lambda c:res[c]['rank'])
        os.makedirs(os.path.join(OUT,'assets'),exist_ok=True)
        for f in ['index.css','nci.js','saveview.js','myview.js','country.js','country.css','tokens.css']: shutil.copy2(os.path.join(HERE,'assets',f),os.path.join(OUT,'assets',f))
        B=_V['bonus']; I=_V['internet']
        data=dict(name='Nomad Countries Index',publisher='Remote Commons',built=BUILT,
          disclaimer='Research, not legal, tax or immigration advice. Check official sources before acting.',
          codebook='https://github.com/lilygoose89/remote-commons/tree/build-src/build-src/codebook',
          weights=dict(method='Points out of 100 per view. Missing facts drop out and the rest renormalise. '+_V['weights_source']['status']+'.',
            defaultView='visit',
            internet=dict(zeroMbps=I['zero_mbps'],fullMarksMbps=I['full_mbps'],rule='Internet score = clamp((Mbps - %g) / (%g - %g), 0, 1). %s; %s. There is no gate: slow internet only lowers the Internet score.'%(I['zero_mbps'],I['full_mbps'],I['zero_mbps'],I['zero_source'],I['full_source'])),
            walkBonus=dict(view=B['view'],rule='Walkability is a bonus only in Visit. Bonus = %g x max(0, (Walkability - %g) / %g) points, added after the weighted score is rounded; the final score is capped at 100 and rounded to a whole number. Missing or low Walkability never lowers a score and is left out of coverage.'%(B['max_points'],100*B['from'],100*(1-B['from']))),
            provisional=dict(threshold=THRESH_,rule='A country is Provisional when less than %d%% of the view\u2019s weight has data. Default order: Provisional status, then score.'%THRESH_),
            coverageOptional=sorted(COVERAGE_OPTIONAL),
            groups=[dict(key=g['k'],name=g['n'],tag=g['tag'],factors=g['f'],minParts=MINPARTS.get(g['k'],1)) for g in GROUPS],
            views={v:dict(name=VNAME[v],note=VNOTE[v],weights=VIEWS[v],decided=sorted(DECIDED.get(v,()))) for v in VORDER}),
          scoring='score = round_half_up(100 x sum(weight x points) / sum(weight of groups with data)) per view; points run 0 to 1 per fact, from each column\u2019s transform in the codebook. A group with several facts uses the plain mean of those it has (Entrepreneurship needs at least 2). Missing Flights is left out of coverage. Visit adds the Walkability bonus.',
          topChanges='priority = (best peer normalised value - country normalised value) x factor weight x number of peers ahead, for policy levers only',
          countries=[dict(code=c,name=names[c],region=C[c]['region'],url='/index/%s/'%slugs[c],rank=res[c]['rank'],score=res[c]['score'],policyScore=res[c]['policy'],coverage=res[c]['cov'],
            views={v:dict(rank=RESV[v][c]['rank'],score=RESV[v][c]['score'],coverage=RESV[v][c]['cov']) for v in VORDER},
            values={k:dict(value=x.get('val',x['show']),display=x['show'],normalised=(None if x.get('nc') or x.get('norm') is None else round(x['norm'],3)),scored=k in BDG and BDG[k] not in BONUS_ONLY,note=x['note']+((' '+x['ctx']) if x.get('ctx') else ''),source=x['src'],verified=x['ok'],lastChecked=(x.get('checked') or UNCHECKED)) for k,x in raw[c].items() if isinstance(x,dict)}) for c in order])
        import validate_index; validate_index.check(data)
        open(_mk(OUT),'w',encoding='utf-8').write(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
        js=dict(g=[dict(k=g['k'],n=g['n'],w=g['w'],t=g['tag'],f=g['f']) for g in GROUPS],tg=[list(t) for t in TAGS4],th=THRESH_,fl=None,co=sorted(COVERAGE_OPTIONAL),
          bo=dict(fact=B['fact'],view=B['view'],max=B['max_points'],**{'from':B['from']}),
          vw=VIEWS,vn=VSHORT,mp=MINPARTS,vo=VORDER,pm=_pm85(),gm=_gm86(),sb=dict(_subs86(),p=dict(g='policy',p=_psubs86())),sd={k:d for k,_l,d in SORTX},sl={k:l for k,l,_d in SORTX},
          c=[dict(c=c,n=names[c],r=C[c]['region'],s=slugs[c],mb=(round(raw[c]['internet']['num'],1) if 'internet' in raw[c] else None),
            v=dict({k:round(raw[c][k]['norm'],4) for k in raw[c] if k in BDG and raw[c][k].get('norm') is not None},**{k:round(raw[c][k]['norm'],4) for k in _CPARTS if k in raw[c] and raw[c][k].get('norm') is not None and not raw[c][k].get('nc')}),
            x=_xs(raw[c])) for c in codes])
        head='<link rel="stylesheet" href="../assets/index.css?v='+INDEX_ASSET_V['index.css']+'">'
        page('index/','Nomad Countries Index \u00b7 Remote Commons',
          'Compare countries for a visit, a year-long stay, settling or starting up, on sourced facts about visas, tax, cost, internet and community.',
          index_body(order,res,names,slugs,C,raw),'index/',
          extra='<script>window.NCI='+json.dumps(_nci_order(js),ensure_ascii=False,separators=(',',':'))+'</script><script src="../assets/nci.js?v='+INDEX_ASSET_V['nci.js']+'" defer></script><script src="../assets/saveview.js?v='+INDEX_ASSET_V['nci.js']+'" defer></script>',head=head)
        saveview_page(page,js,OUT)  # personal results page, /index/my-view/ (not in the sitemap)
        page('index/methodology/','Methodology \u00b7 Nomad Countries Index \u00b7 Remote Commons',
          'How the Nomad Countries Index scores each country: the facts, the weights in each view, Visitor Access, and the sources with check dates.',
          '<section class="nci-how"><p class="measure"><a href="../#methodology">Methodology</a></p></section>','index/',canonical='https://remotecommons.org/index/#methodology',refresh='../#methodology')
        pages=['/index/','/index/methodology/']
        for c in codes:
            page('index/%s/'%slugs[c],'%s \u00b7 Nomad Countries Index \u00b7 Remote Commons'%names[c],
              'Internet speed, cost of living, safety, visa and tax facts for %s, with the source and check date for each, then its rank in each view.'%names[c],
              country_body(c,codes,res,names,slugs,C,MOD,M,raw),'index/',head='<link rel="stylesheet" href="../../assets/country.css?v=108">',extra='<script src="../../assets/country.js" defer></script>')
            pages.append('/index/%s/'%slugs[c])
        return pages
    _build85d=_cb_core
