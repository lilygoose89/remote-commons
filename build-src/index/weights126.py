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
def _weights_section126():
    return ('<h3>How the Weights Are Set</h3>'
 '<p class="measure">I did not set these weights by hunch. They come from what digital nomads and researchers say matters when choosing a destination, combined by a method I state here so anyone can repeat it. Each view\u2019s weights are points out of 100.</p>'
 '<p class="measure">I use four sources:</p><ul>'
 '<li><strong>Grider, 2022 Global Digital Nomad Study</strong>, in <em>Digital Nomad Nation</em> (2025), Appendix A, p.365. The study surveyed over 200 nomads and collected over 4,000 poll and survey responses from the English-speaking nomad community. It reports the share who named each factor as their number one when choosing a location: cost of living and fast, accessible internet together 56%, safety 15%, access to nature and the outdoors 11%, a nomad-friendly visa situation 9%, and cafe and coworking culture 3%.</li>'
 '<li><strong>Bruns &amp; Lee, 2023 Digital Nomad Visa Survey</strong>, in my 2023 Digital Nomad Visa Whitepaper with Leanna Lee, p.22 (86 responses). It gives a rank order only: safety first, then geography, cost, climate, ease of finding accommodation, presence of other nomads, ease of a long stay and ease of entry, with language and time zone at the bottom.</li>'
 '<li><strong>Flatio Digital Nomad Report 2023</strong>, p.6 of the report (1,200 responses from a database of over 25,000). The factors that influence a nomad\u2019s next destination: cost 46.6%, sunshine 15%, safety 12%, Wi-Fi quality 9.4%, good healthcare 6.1%, other 10.9%.</li>'
 '<li><strong>Cook &amp; Hannonen, 2026, \u201cThe digital nomad gaze\u201d</strong>, Annals of Tourism Research 116, 104066, pp.1 and 10 (ethnography in Chiang Mai, 48 nomads interviewed). The paper names cost of living, coworking spaces, coffee shops, stable bandwidth and a like-minded community, without ranking them, so I treat them as tied.</li></ul>'
 '<p class="measure"><strong>Mapping.</strong> I map each source\u2019s factors to Index columns and rank them in the source\u2019s own order, with ties sharing the average of the ranks they occupy. Safety, cost, internet, health care, community and English map one to one. Climate stands in for nature, geography and sunshine. A nomad-friendly visa, and ease of entry or of a long stay, map to the visa column of each view. Factors with no Index column (accommodation, political stability, LGBTQ friendliness) I drop, and the rest keep their order. Flights, Walkability, Entrepreneurship, MIPEX and the other policy columns are named by none of the four sources, so the sources give them no weight.</p>'
 '<p class="measure"><strong>Grider\u2019s 56%.</strong> The 56% is one combined share for cost of living and internet, not 56% for each. His five shares add to 94%, which only works if each person gave one answer, and his own page says most nomads equally prioritize fast internet and a cost-efficient city. So I tie Cost and Internet in his ranking and give him no separate figure for either.</p>'
 '<p class="measure"><strong>Borda count.</strong> I combine the four rankings with a Borda count. With n = 8 ranked columns, a column at rank r earns n \u2212 r points from each source, and tied columns share their points. When a source does not list a column, I give it an equal share of the points left over, which is the average-score treatment of partial votes described in \u201cThe Computational Impact of Partial Votes on Strategic Voting\u201d (arXiv:1405.7714, section 4). The four sources count equally, and I add their points.</p>'
 '<p class="measure"><strong>Rank-order centroid.</strong> The Borda totals give an order, not weights. I turn the order into weights with rank-order centroid weighting (Barron &amp; Barrett 1996, Management Science 42(11), 1515\u20131523, doi 10.1287/mnsc.42.11.1515): the column at position i of n gets (1/n) \u00d7 (1/i + 1/(i+1) + \u2026 + 1/n). Columns tied on Borda points would share the average of their positions\u2019 weights, which is my tie rule and not from the paper. I scale the weights to 100 and round to whole numbers by largest remainder.</p>'
 +_wtable126()+
 '<p class="measure"><strong>Editorial weights.</strong> In Stay and Settle I scale the survey weights to 90 and add editorial weights, marked (editorial) in the table: Tax on Foreign Income 5 and Bank Account 5 in both views, and Path to Indefinite Residence 5 in Settle. No source I use ranks these, so they are my choices and open to challenge. Flatio\u2019s separate list of frustrations puts tax issues third (18.5%), which is why I did not leave tax out, though it is a different question from the one the ranking uses. Settle ends up close to Stay because no source speaks to settling. Every column not in the table has no weight in the three views, and you can weight it yourself under Set Your Own Weights.</p>'
 '<p class="measure"><strong>Limits.</strong> The four sources ask different questions, and the samples are small and self-selected. A Borda count uses order only, so Grider\u2019s 56% against 15%, or Flatio\u2019s 46.6% against 15%, each count as one step. English appears in one source, near the bottom as \u201clanguage\u201d, so it gets 2 points in Visit and 1 in Stay and Settle. Climate is a stand-in for nature, geography and sunshine, and none of the sources measures exactly what the Climate column measures.</p>')
def _missing_section126():
    return ('<h3>Missing Values</h3>'
 '<p class="measure">Some countries have no value for some columns. I fill each missing column with the median of the countries that have that column, so a gap is neither scored as zero nor ignored, and the column\u2019s weight stays in the score. This is median imputation, one of the single-imputation methods in the OECD and European Commission Joint Research Centre <em>Handbook on Constructing Composite Indicators: Methodology and User Guide</em> (OECD, 2008, ISBN 978-92-64-04345-9, doi 10.1787/9789264043466-en; overview on p.24 and Step 3, imputation of missing data, on pp.55\u201356). The Handbook warns that substituting the median understates the variance and asks that the method be documented, which is what this section does. Last checked 13 Dec 2026.</p>'
 '<p class="measure">The median is taken per column, on the column\u2019s 0 to 100 score, over every country that has the column. A column built from several facts, such as Community, uses the average of the facts a country has. A cell I filled still shows a dash, and hovering it says the score uses the median for that column. Coverage and Provisional do not change: a country is Provisional when less than 80% of the view\u2019s weight has real data. Flights and Access has no weight in the three views and is never filled; if you weight it, a missing value is skipped. A country with no data in any weighted column has no score.</p>')
_how126=how_html
def how_html(groups_li,order):
    h=_how126(groups_li,order)
    assert h.count(METH_WALK_BONUS)==1
    h=h.replace(METH_WALK_BONUS,'<p class="measure small">Walkability is shown in Visit for reference. It has no weight in any view, because none of the sources I use ranks it.</p>')
    old='<p class="measure">Weights marked decided are mine and settled. The rest are starting weights I am still testing, and all three views are drafts.</p>'
    assert h.count(old)==1
    h=h.replace(old,_ids(_weights_section126()))
    i=METH_SCORES_NEW.index('A country\u2019s score is the weighted average'); tail=METH_SCORES_NEW[i:]
    assert tail.endswith('</p>') and h.count(tail)==1
    new=('A country\u2019s score is the weighted average of its column values, times 100. A column with no value takes the median of the countries that have it (see Missing Values), so a gap is not counted as zero. A country is Provisional when less than 80% of the view\u2019s weight has real data. Flights and Access has no weight in the three views, so it is never filled and never counts against coverage.</p>')
    h=h.replace(tail,new+_ids(_missing_section126()))
    for a,b in [('and like any missing factor it is left out, not counted as zero.','and like any other missing column it takes the median (see Missing Values).'),
                ('like any missing fact, they are left out, not counted as zero.','like any other missing column, they take the median (see Missing Values).'),
                ('show No Data, left out of the score, not counted as zero, including','show No Data, including'),
                ('Entrepreneurship counts in every view and works like Community:','Entrepreneurship works like Community, but no source I use ranks it, so it has no weight in the three views; you can weight it under Set Your Own Weights.')]:
        assert h.count(a)==1,a[:50]
        h=h.replace(a,b)
    i=h.index('<h3 id="sources">'); j=h.index('</ul>',i)
    src=('<li>Weights: Grider, 2022 Global Digital Nomad Study (<em>Digital Nomad Nation</em>, 2025, Appendix A, p.365); Bruns &amp; Lee 2023 Digital Nomad Visa Whitepaper (p.22); Flatio Digital Nomad Report 2023 (p.6); Cook &amp; Hannonen 2026, Annals of Tourism Research 116, 104066 (pp.1, 10); Barron &amp; Barrett 1996, Management Science 42(11), 1515\u20131523; arXiv:1405.7714. Read 13 Dec 2026.</li>'
         '<li>Missing values: <a href="https://doi.org/10.1787/9789264043466-en" rel="noopener">OECD/JRC Handbook on Constructing Composite Indicators</a> (2008), pp.24 and 55\u201356. Checked 13 Dec 2026.</li>')
    return h[:j]+src+h[j:]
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
