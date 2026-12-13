# ---- Country pages from rev99q to rev111 (13 Dec 2026), ported into the build. Exec'd last. ----
# English and Walkability breakdown rows (rev104, rev107, rev111 wording), methodology links to the section below the Index (rev99r, rev100b, rev100d).
_CB_ROWS['Given'][0][1][2:2]=['english','walk']
_CB_ALWAYS|={'english','walk'}
_CB_EW={
 'english':('English Proficiency','How well people in the country speak English, 0 to 100. Higher is better. For most countries it is the EF English Proficiency Index 2026 score divided by 8, since EF scores run to 800. Places where English is the most common first language get 100.'),
 'walk':('Walkability','Share of urban residents within a 15-minute walk of key services, 0 to 100, from the UN SDSN pedestrian accessibility indicators. Higher is more walkable.')}
def _cb_ew_tw(k):
    if k=='walk': return 'A bonus in Visit only: a score above %d adds up to %d points. A missing or low score never lowers a country.'%(round(100*WALK_BONUS_FROM),WALK_BONUS)
    return 'Worth %g of %g points in Visit.'%(VIEWS['visit'][k],sum(VIEWS['visit'].values()))
_cb_row99=_cb_row
def _cb_row(k,c,X,SL):
    if k not in _CB_EW: return _cb_row99(k,c,X,SL)
    import bisect
    full,rowdef=_CB_EW[k]; tw=_cb_ew_tw(k); x=X.get(k)
    if x is None:
        return '<div class="cb-r nd" tabindex="0" data-th="%s" data-tl="%s" data-tw="%s"><span class="cb-l">%s</span><span class="cb-v"><i>No Data</i></span><span class="cb-t" aria-hidden="true"></span><span class="cb-c"></span></div>'%(e(full),e(rowdef+' No Data: I have no sourced value for this country yet. It is left out of the score, not counted as zero.'),e(tw),e(full))
    vals=_CB_ST[k]; n=len(vals); v=x['norm']
    rank=1+n-bisect.bisect_right(vals,v); pos=bisect.bisect_left(vals,v)/(n-1)
    nm=COUNTRY_NAMES[c]
    if k=='english':
        r_=EN104[c][1]
        mid=('%s: English is the most common first language here, so it gets full marks, 100. %s.'%(nm,r_['note'])) if x.get('native') else '%s: EF English Proficiency Index 2026 score %s of 800, shown as %d of 100.'%(nm,r_['ef_epi_2026'],x['val'])
    else:
        mid='%s: UN SDSN puts a share of %s of urban residents within a 15-minute walk of key services, shown as %d of 100.'%(nm,WK104[c][1]['share_within_15min'],x['val'])
    tl=rowdef+' '+mid+' Rank %d of %d countries with data, where 1st is the best for a nomad.'%(rank,n)
    s_=_cellsrc99(X,k)
    return '<div class="cb-r" tabindex="0" style="--pos:%.4f" data-th="%s" data-tl="%s" data-tw="%s" data-ts="%s" data-tu="%s" data-tc="%s"><span class="cb-l">%s</span><span class="cb-v"><b>%d</b><em>of 100</em></span><span class="cb-t" aria-hidden="true"><i class="cb-f"></i></span><span class="cb-c">%s of %d</span></div>'%(pos,e(full),e(tl),e(tw),e(s_[0]),e(s_[1]),s_[2],e(full),x['val'],ordinal(rank),n)
COUNTRY_NAMES={}
_country99=country_body
def country_body(c,codes,res,names,slugs,C,MOD,M,raw):
    if not COUNTRY_NAMES: COUNTRY_NAMES.update(names)
    va=raw[c].get('visitor_access'); t=va.get('th109') if va else None
    if t: old=va['src']; va['src']=t['src']  # rev109: on the country's own page the tiles and breakdown name the MFA update as the source
    try: h=_country99(c,codes,res,names,slugs,C,MOD,M,raw)
    finally:
        if t: va['src']=old
    h=h.replace('href="../methodology/"','href="../#methodology"')
    h=h.replace('Method on the Methodology page','Method in the Index\u2019s Methodology section')
    h=h.replace('The method is on the Methodology page.','The method is in the Index\u2019s Methodology section.')
    return h

_src_line99=src_line
def src_line(x,up='../'):
    t=x.get('th109')
    if t: return ('<a href="https://github.com/ilyankou/passport-index-dataset" rel="noopener">Passport Index dataset</a> \u00b7 Checked 12 Dec 2026; Thailand stays updated from the <a href="%s" rel="noopener">Thai Ministry of Foreign Affairs summary</a>, effective 15 Sep 2026 \u00b7 Checked %s')%(e(t['src']),dshort(t['checked']))
    return _src_line99(x,up)
