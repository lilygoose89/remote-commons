(function(){
var D=window.NCI;if(!D)return;
var CO=D.co||[],BO=D.bo||{},G=D.g,C=D.c,TH=D.th,FL=D.fl,VW=D.vw,VN=D.vn,VIEW='visit',SORT='',REV=false,CUSTOM=false,STASH=null,TAGS=D.tg;
var POL=G.filter(function(g){return g.t==='Policy Lever'}).map(function(g){return g.k});
var GR={};G.forEach(function(g){GR[g.k]=g});
var SD=D.sd||{},SL=D.sl||{},MP=D.mp||{};var PM=D.pm||{},GM=D.gm||{},GK=TAGS.map(function(t){return t[1]}),BASEW=null;var SB=D.sb||{},SK=['c','e'],SW={},SDEF={};SK.forEach(function(t){if(SB[t])SB[t].p.forEach(function(p){SDEF[p.k]=p.w})});SD.country=-1;SL.country='Country';var NC=null;function ncmp(a,b){NC=NC||new Intl.Collator(undefined,{sensitivity:'base'});return NC.compare(a.c.n,b.c.n)}
function resetSubs(){for(var k in SDEF)SW[k]=SDEF[k]}
function subsDefault(){for(var k in SDEF)if(Math.abs((SW[k]||0)-SDEF[k])>0.001)return false;return true}
function subShare(t){var ps=SB[t].p,tot=ps.reduce(function(a,p){return a+(SW[p.k]||0)},0),o={};ps.forEach(function(p){o[p.k]=tot>0?(SW[p.k]||0)/tot:1/ps.length});return o}
var PS=SB.p?SB.p.p:[],PW={},PKEYS=PS.map(function(p){return p.k}),PSHARE=null;
function pdef(v){var o={},tot=0;PS.forEach(function(p){o[p.k]=p.w[v]||0;tot+=o[p.k]});PS.forEach(function(p){o[p.k]=tot>0?o[p.k]/tot:0});return o}
function pactive(k){return (VW[VIEW][k]||0)>0}
function pshares(){if(PSHARE)return PSHARE;var o={},tot=gtot('p');
 if(tot>0){PKEYS.forEach(function(k){o[k]=(W[k]||0)/tot})}else{o=pdef(VIEW)}return o}
function applyPShare(sh){var tot=gtot('p');PKEYS.forEach(function(k){W[k]=pactive(k)?tot*(sh[k]||0):0})}
function pdefaultNow(){var d=pdef(VIEW),sh=pshares();return PKEYS.every(function(k){return Math.abs((sh[k]||0)-(d[k]||0))<0.0005})}
var W={},OPEN={};function setView(v){VIEW=v;CUSTOM=false;BASEW=null;PSHARE=null;resetSubs();G.forEach(function(g){W[g.k]=+(VW[v][g.k]||0)});W.walk=0}
setView('visit');
function parse(){var h=location.hash.replace(/^#/,'');if(!h)return false;var ok=false;
 h.split('&').forEach(function(p){var kv=p.split('=');if(kv[0]==='v'&&VW[kv[1]]){setView(kv[1]);ok=true}
  if(kv[0]==='s'&&(kv[1]===''||SD[kv[1]]!=null)){SORT=kv[1]||'';REV=false;ok=true}
  if(kv[0]==='d'&&kv[1]==='r'){REV=true;ok=true}
  if(kv[0]==='o'&&kv[1]){kv[1].split(',').forEach(function(x){OPEN[x]=true});ok=true}
  if(kv[0]==='w'&&kv[1]){kv[1].split(',').forEach(function(q){var a=q.split(':');if(a[0] in SDEF&&!isNaN(+a[1])){SW[a[0]]=Math.max(0,Math.min(100,+a[1]));CUSTOM=true;return}if(a[0] in W&&a[0]!=='walk'&&!isNaN(+a[1])){W[a[0]]=Math.max(0,Math.min(100,+a[1]));CUSTOM=true}});ok=true}});
 if(CUSTOM)BASEW=clone(W);return ok}
function clone(o){var r={};for(var k in o)r[k]=o[k];return r}
function clusterVal(c,t){var ps=SB[t].p,sh=subShare(t),n=0,sw=0,acc=0;ps.forEach(function(p){var v=c.v[p.k];if(v==null)return;n++;sw+=sh[p.k];acc+=sh[p.k]*v});if(!n||n<(t==='e'?2:1))return null;if(t==='c'&&c.v.crowd_size==null&&!ps.some(function(p){return p.k!=='crowd_size'&&c.v[p.k]>0}))return null;/* rev154: no Nomads.com figure and every other part zero or none found stays blank (median), as in the build */return sw>0?acc/sw:null}
function commSubsDefault(){return SB.c.p.every(function(p){return Math.abs((SW[p.k]||0)-SDEF[p.k])<0.001})}
/* rev158: with changed Community sub-weights the Community cell, its hover and its sort show the rebuilt value the score uses; the originals are kept and put back on reset */
var CORIG={};function commCells(){var cust=!commSubsDefault();C.forEach(function(c){var tr=rows[c.c];if(!tr)return;var td=tr.querySelector('td[data-k="comm_score"]');if(!td)return;if(!CORIG[c.c])CORIG[c.c]={html:td.innerHTML,cls:td.className,tip:td.getAttribute('data-tip'),x:c.x.comm_score,nd:td.classList.contains('nd')};var o=CORIG[c.c];
 if(!cust){if(td.innerHTML!==o.html)td.innerHTML=o.html;td.className=o.cls;if(o.tip==null)td.removeAttribute('data-tip');else td.setAttribute('data-tip',o.tip);if(o.x==null)delete c.x.comm_score;else c.x.comm_score=o.x;c._cv=undefined;return}
 var v=clusterVal(c,'c');c._cv=v;
 if(v==null){if(!o.nd){td.innerHTML='<i role="img" aria-label="No Data">—</i>';td.className=o.cls.replace(/\bp\d+\b/,'').replace(/\s+$/,'')+' nd'}delete c.x.comm_score;return}
 var pc=Math.round(v*100),txt=(Math.round(v*1000)/10).toFixed(1);
 td.innerHTML='<b>'+txt+'</b>';td.className=o.cls.replace(/\bnd\b/,'').replace(/\bp\d+\b/,'p'+pc);if(/\bnd\b/.test(td.className)===false&&!/\bp\d+\b/.test(td.className))td.className+=' p'+pc;
 td.setAttribute('data-tip',c.n+' \u00b7 Community Score: '+txt+'.');c.x.comm_score=v*100})}
var MEDC={};function med(a){a.sort(function(x,y){return x-y});var n=a.length;return n?(n%2?a[(n-1)/2]:(a[n/2-1]+a[n/2])/2):null}
function gmed(k){if((k==='community'||k==='entre')&&!subsDefault()){var key=k+JSON.stringify(SW);if(!(key in MEDC)){var t=k==='community'?'c':'e',a=[];C.forEach(function(c){var v=clusterVal(c,t);if(v!=null)a.push(v)});MEDC[key]=med(a)}return MEDC[key]}return (D.md||{})[k]}
function score(c){var got=0,av=0,al=0,tg={};G.forEach(function(g){var w=W[g.k];if(!w)return;if(CO.indexOf(g.k)>=0&&!g.f.some(function(k){return c.v[k]!=null}))return;al+=w;var n=0,t=0,val=null;if((g.k==='community'||g.k==='entre')&&!subsDefault()){val=clusterVal(c,g.k==='community'?'c':'e')}else{g.f.forEach(function(k){var v=c.v[k];if(v==null)return;n++;t+=v});if(n&&n>=(MP[g.k]||1))val=t/n}if(val!=null)av+=w;else val=gmed(g.k);if(val==null){al-=w;return}got+=w*val;tg[g.t]=(tg[g.t]||0)+w*val});var s=av?Math.round(100*got/al):null,bon=0;if(BO.view&&VIEW===BO.view&&s!=null){var wk=c.v[BO.fact];bon=wk!=null?BO.max*Math.max(0,wk-BO.from)/(1-BO.from):0;var s2=Math.min(100,Math.round(s+bon));bon=s2-s;s=s2;if(bon&&al)tg.Given=(tg.Given||0)+bon/100*al}return {s:s,cov:al?Math.round(100*av/al):0,av:al,tg:tg}}
var tbl=document.getElementById('nci-tbl');var list=document.getElementById('nci-list');var rows={};Array.prototype.forEach.call(list.children,function(tr){rows[tr.getAttribute('data-c')]=tr});
var cols=Array.prototype.slice.call(tbl.querySelectorAll('.f'));
var HEAD={};Array.prototype.forEach.call(tbl.querySelectorAll('thead th.f'),function(th){HEAD[th.getAttribute('data-k')]={full:th.getAttribute('data-full'),def:th.getAttribute('data-def'),after:th.getAttribute('data-after')||'',nowt:th.hasAttribute('data-nowt'),g:th.getAttribute('data-g')}});
function round1(x){return Math.round(x*10)/10}
function columns(){cols.forEach(function(el){var g=el.getAttribute('data-g'),part=el.classList.contains('part'),cl=el.getAttribute('data-cl');el.classList.toggle('off',(el.classList.contains('ph')||g==='walk')?VIEW!=='visit':(!(W[g]>0)||(part&&!OPEN[cl])))});
 Array.prototype.forEach.call(tbl.querySelectorAll('.ng-w'),function(el){el.textContent=round1(W[el.getAttribute('data-g')]||0)});
  Array.prototype.forEach.call(tbl.querySelectorAll('thead th.f'),function(th){th.removeAttribute('title')});
 chevrons()}
function tips(r){var c=r.c,tr=rows[c.c],av=r.av,ng={};
 G.forEach(function(g){var w=W[g.k];if(!w)return;var n=g.f.filter(function(k){return c.v[k]!=null}).length;if(n&&n>=(MP[g.k]||1))ng[g.k]=n});
 Array.prototype.forEach.call(tr.querySelectorAll('td.f'),function(td){if(td.classList.contains('off'))return;var k=td.getAttribute('data-k'),g=td.getAttribute('data-g'),h=HEAD[k];if(!h)return;var val=td.classList.contains('nd')?'No Data':td.textContent.trim(),t=td.getAttribute('data-tip')||(c.n+' \u00b7 '+h.full+': '+(val==='No Data'?'\u2014':val)+'.');
  if(val==='No Data'){var wm=W[g]||0,md=gmed(g);if(g==='walk'||!wm)t+=' Not scored.';else if(td.classList.contains('part'))t+=' Left out of this input; the other inputs share its weight.';else if(ng[g])t+=' Left out; the other facts in this column share its weight.';else if(md!=null)t+=' The score uses the median for this column, '+round1(md*100)+' out of 100. Adds '+round1(wm*md*100/av)+' points. Weight '+round1(wm)+'.';else t+=' Left out of the score.'}
  else{var w=W[g]||0,pts=null,wt=null;
   if(k==='comm_score'){var cv=(c._cv!=null)?c._cv:c.v[k];if(cv!=null&&(ng[g]||c._cv!=null)){pts=w*cv*100/av;wt=w}}
   else if(k==='entre'){if(ng[g]){var s=0;GR[g].f.forEach(function(f){if(c.v[f]!=null)s+=c.v[f]});pts=w*(s/ng[g])*100/av;wt=w}else t+=' Counts only with at least two inputs.'}
   else if(td.classList.contains('part')){if(g==='entre'){if(ng[g]&&c.v[k]!=null){pts=(w/ng[g])*c.v[k]*100/av;wt=w/ng[g]}}else t+=' An input to the Community score.'}
   else if(ng[g]&&c.v[k]!=null){pts=w*c.v[k]*100/av;wt=w}
   if(pts!=null)t+=' Adds '+round1(pts)+' points. Weight '+round1(wt)+'.'}
  td._tip=t})}
var BARS=TAGS.map(function(t){return t[1]});

var GORD=['Given','Infrastructure','Community','Entrepreneurship','Policy Lever'];
var BASE=GRIDORDER();
function GRIDORDER(){return Array.prototype.map.call(tbl.querySelectorAll('thead th.f'),function(t){return t.getAttribute('data-k')})}
function reorder(){var hs={};Array.prototype.forEach.call(tbl.querySelectorAll('thead th.f'),function(t){hs[t.getAttribute('data-k')]=t});
 var keys=BASE.slice();var tag=function(k){return GR[hs[k].getAttribute('data-g')].t};
 var out=[];GORD.forEach(function(tg){var ks=keys.filter(function(k){return tag(k)===tg});
  var units=[],seen={};ks.forEach(function(k){var th=hs[k],cl=th.getAttribute('data-cl');
   if(th.classList.contains('part')){if(!seen[cl]){seen[cl]=1;units.push({cl:cl,ks:ks.filter(function(q){return hs[q].getAttribute('data-cl')===cl})})}return}
   if(cl&&th.getAttribute('data-k')!==undefined&&ks.some(function(q){return hs[q].classList.contains('part')&&hs[q].getAttribute('data-cl')===cl})){if(!seen[cl]){seen[cl]=1;units.push({cl:cl,ks:[k].concat(ks.filter(function(q){return hs[q].classList.contains('part')&&hs[q].getAttribute('data-cl')===cl}))})}return}
   units.push({cl:null,ks:[k]})});
  units.forEach(function(u,i){u.i=i;u.w=W[hs[u.ks[0]].getAttribute('data-g')]||0});
  units.sort(function(a,b){return (b.w-a.w)||(a.i-b.i)});
  units.forEach(function(u){u.ks.forEach(function(k){out.push(k)})})});
 keys.filter(function(k){return out.indexOf(k)<0}).forEach(function(k){out.push(k)});
 var hr=tbl.querySelector('thead tr');out.forEach(function(k){hr.appendChild(hs[k])});var sp=hr.querySelector('.g-sp');if(sp)hr.appendChild(sp);
 Array.prototype.forEach.call(list.children,function(tr){var cs={};Array.prototype.forEach.call(tr.querySelectorAll('td.f'),function(t){cs[t.getAttribute('data-k')]=t});out.forEach(function(k){if(cs[k])tr.appendChild(cs[k])});var s2=tr.querySelector('.g-sp');if(s2)tr.appendChild(s2)})}

function gtot(t,src){src=src||W;return GM[t].ks.reduce(function(a,k){return a+(src[k]||0)},0)}
function splitOf(t){if(t==='p'&&PS.length){var sh=pshares(),o={};PKEYS.forEach(function(k){o[k]=pactive(k)?(sh[k]||0):0});var tt=PKEYS.reduce(function(a,k){return a+o[k]},0);if(tt>0)PKEYS.forEach(function(k){o[k]/=tt});else{var dd=pdef(VIEW);PKEYS.forEach(function(k){o[k]=dd[k]})}return o}var g=GM[t],o={};g.ks.forEach(function(k){o[k]=g.sp[VIEW][k]||0});return o}
function setGroup(t,val){var sp=splitOf(t);GM[t].ks.forEach(function(k){W[k]=val*sp[k]})}
function wpanel(){var all=0,dv=VW[VIEW],dflt=true;
 GK.forEach(function(t){var w=gtot(t),d=gtot(t,dv);all+=w;if(Math.abs(w-d)>0.001)dflt=false;
  var box=document.querySelector('.nci-sl[data-t="'+t+'"]');if(!box)return;
  var inp=box.querySelector('input'),mx=Math.max(100,Math.ceil(w));if(+inp.max!==mx)inp.max=mx;
  inp.value=w;box.querySelector('output').textContent=String(round1(w));
  box.style.setProperty('--f',(100*w/mx)+'%');box.style.setProperty('--d',d/mx);box.classList.toggle('is-zero',!w)});
 G.forEach(function(g){if(Math.abs((W[g.k]||0)-(dv[g.k]||0))>0.001)dflt=false});
 if(!subsDefault())dflt=false;
 SK.forEach(function(t){if(!SB[t])return;var sh=subShare(t);SB[t].p.forEach(function(p){var box=document.querySelector('.nci-sub[data-p="'+p.k+'"]');if(!box)return;var w=SW[p.k]||0;box.querySelector('input').value=w;box.querySelector('output').textContent=Math.round(100*sh[p.k])+'%';box.style.setProperty('--f',w+'%');box.style.setProperty('--d',p.w/100);box.classList.toggle('is-zero',!w)})});
 if(PS.length){var psh=pshares(),pd=pdef(VIEW),pt=PKEYS.reduce(function(a,k){return a+(pactive(k)?(psh[k]||0):0)},0);
  PS.forEach(function(p){var box=document.querySelector('.nci-sub[data-p="'+p.k+'"]');if(!box)return;var on=pactive(p.k),inp=box.querySelector('input'),w=on?(psh[p.k]||0)*100:0;
   inp.disabled=!on;box.classList.toggle('is-off',!on);box.classList.toggle('is-zero',on&&!w);
   inp.value=w;box.querySelector('output').textContent=on?Math.round(pt>0?100*(w/100)/pt:0)+'%':'\u2013';
   box.style.setProperty('--f',w+'%');box.style.setProperty('--d',(pd[p.k]||0))});
  if(!pdefaultNow())dflt=false}
 GK.forEach(function(t){var seg=document.querySelector('.nci-wtrack .nci-seg.s-'+t);if(seg)seg.style.width=(all?100*gtot(t)/all:0)+'%'});
 var tt=document.getElementById('nci-wtot');if(tt)tt.textContent='Total '+round1(all)+(Math.abs(all-100)>0.05?' \u00b7 Rescaled to 100':'');
 var rb=document.getElementById('nci-reset');if(rb)rb.disabled=dflt}
function vname(v){return v.charAt(0).toUpperCase()+v.slice(1)}
function sliderTip(box){var t=box.getAttribute('data-t'),g=GM[t],w=gtot(t),d=g.d[VIEW],bw=BASEW||VW[VIEW],bt=gtot(t,bw),inc,spl;
 inc=g.m.filter(function(m){return (bw[m.k]||0)>0||(bt<=0&&g.sp[VIEW][m.k]>0)});
 spl=inc.map(function(m){var p=bt>0?(bw[m.k]||0)/bt:g.sp[VIEW][m.k];return m.l+' '+Math.round(p*100)+'%'}).join(', ');
 var l1=(t==='p'?g.m:inc).length?'Includes '+(t==='p'?g.m:inc).map(function(m){return m.l}).join(', ')+'.':'';
 var l2=inc.length>1?'Default split: '+spl+(bt<=0&&g.sp[VIEW+'_from']!==VIEW?(g.sp[VIEW+'_from']==='equal'?'.':' (the '+vname(g.sp[VIEW+'_from'])+' split)'):'')+'.':'';
 var eff=w?'Counts for '+round1(w)+' points in this ranking.':'Does not count in this ranking.';
 var df='Default: '+Object.keys(VW).map(function(v){return vname(v)+' '+round1(g.d[v])}).join(', ')+'.';
 var seen={},src=[];g.m.forEach(function(m){if(!m.s)return;var key=m.s+'|'+m.ck;if(seen[key])return;seen[key]=1;src.push(esc(m.s)+(m.ck?' ('+esc(m.ck)+')':''))});
 return '<b class="ng-tip-h">'+esc(g.n)+'</b>'+(l1?'<span>'+esc(l1)+'</span>':'')+(l2?'<span>'+esc(l2)+'</span>':'')+'<span>'+esc(eff)+'</span><span>'+esc(df)+'</span>'+(src.length?'<span class="ng-tip-s">Sources: '+src.join('; ')+'</span>':'')}
function render(){var R=C.map(function(c){var r=score(c);r.c=c;return r});
 R.forEach(function(r){r.pv=r.cov<TH});
 if(SORT==='country'){var dn=REV?-1:1;R.sort(function(a,b){return dn*ncmp(a,b)||((b.s||0)-(a.s||0))})}
 else if(SORT){var d=(SD[SORT]||1)*(REV?-1:1);R.sort(function(a,b){var x=a.c.x[SORT],y=b.c.x[SORT];if(x==null&&y==null)return (b.s||0)-(a.s||0);if(x==null)return 1;if(y==null)return -1;return d*(y-x)||((b.s||0)-(a.s||0))})}
 else R.sort(function(a,b){return ((a.pv|0)-(b.pv|0))||(REV?-1:1)*((b.s||0)-(a.s||0))});
 var topF=0;R.forEach(function(r){if(r.av){var f=0;for(var t in r.tg)f+=r.tg[t]||0;if(f/r.av>topF)topF=f/r.av}});
 R.forEach(function(r,i){var tr=rows[r.c.c];tr.classList.toggle('is-prov',r.pv);
  tr.querySelector('.g-sc').textContent=r.s==null?'—':r.s;
  tr.querySelector('.g-cn .fl').textContent=(r.pv?'Provisional':'');
  var fm=tr.querySelector('.g-cn .fm'),ft=(r.pv?'Provisional':'');
  if(ft&&!fm){fm=document.createElement('span');fm.className='fm';fm.setAttribute('tabindex','0');fm.setAttribute('role','img');var wbr=document.createElement('wbr');tr.querySelector('.g-cn').appendChild(wbr);tr.querySelector('.g-cn').appendChild(fm)}
  if(fm){if(ft){fm.hidden=false;fm.textContent=(r.pv?'P':'');fm.setAttribute('data-note',ft);fm.setAttribute('aria-label',ft)}else fm.hidden=true}
  for(var j=0;j<TAGS.length;j++){var seg=tr.querySelector('.nci-seg.s-'+BARS[j]);if(seg)seg.style.width=(r.av?100*(r.tg[TAGS[j][0]]||0)/r.av:0)+'%'}
  list.appendChild(tr)});
 commCells(); reorder();view();columns();R.forEach(tips);
 wpanel();
 Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){var on=!CUSTOM&&b.getAttribute('data-v')===VIEW;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false')});
 var ab=document.getElementById('nci-adj');if(ab){ab.classList.toggle('is-custom',CUSTOM);ab.setAttribute('aria-pressed',CUSTOM?'true':'false')}
 var fr=document.getElementById('nci-from');if(fr)fr.textContent='Starts From '+vname(VIEW);var rt=document.getElementById('nci-reset');if(rt)rt.textContent='Reset to '+vname(VIEW);
 var vn=document.getElementById('nci-vnote');if(vn)vn.textContent=VN[VIEW]+(CUSTOM?' You have changed the weights.':'');
 var pol=isPolicy();Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.toggle('is-on',pol);b.setAttribute('aria-pressed',pol?'true':'false')});
 Array.prototype.forEach.call(tbl.querySelectorAll('thead th.ng-s'),function(th){var k=th.getAttribute('data-k')||'',on=k===SORT;th.classList.toggle('is-on',on);var b=th.querySelector('.ng-hk');b.classList.toggle('is-on',on);th.setAttribute('aria-sort',on?(((SORT?(SD[SORT]||1):1)*(REV?-1:1))>0?'descending':'ascending'):'none')});
 tbl.classList.toggle('by-fact',!!SORT);var ss=document.getElementById('nci-sort');if(ss)ss.value=SORT;
}
function isPolicy(){var any=false;return G.every(function(g){if(POL.indexOf(g.k)<0)return !W[g.k];if(W[g.k])any=true;return true})&&any}
var q=document.getElementById('nci-q'),reg=document.getElementById('nci-reg'),allb=document.getElementById('nci-all'),cnt=document.getElementById('nci-count'),ALL=false,TOP=20;
function fold(t){return (t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function view(){var t=fold(q&&q.value.trim()),rg=reg?reg.value:'',f=!!(t||rg),n=0,shown=0;
 Array.prototype.forEach.call(list.children,function(tr){var ok=(!rg||tr.getAttribute('data-r')===rg)&&(!t||fold(tr.querySelector('.g-n').textContent).indexOf(t)>=0);
  if(ok)n++;var on=ok&&(f||ALL||n<=TOP);tr.hidden=!on;if(on)shown++});
 if(cnt){var txt;
  if(SORT){var hi=((SD[SORT]||1)*(REV?-1:1))>0,nm=' by '+SL[SORT]+'.';
   txt=f?(n+(n===1?' match':' matches')+nm):(ALL?'All '+C.length+' countries and territories'+nm:((hi||SORT==='country'?'Top ':'Lowest ')+TOP+' of '+C.length+' countries and territories'+nm))}
  else txt=f?(n+(n===1?' match.':' matches.')):(ALL?'All '+C.length+' countries and territories.':'Top '+TOP+' of '+C.length+' countries and territories.');
  cnt.textContent=txt}
 if(allb){allb.hidden=f;allb.textContent=ALL?'Show Top '+TOP:'Show All '+C.length}}
if(q)q.addEventListener('input',view);if(reg)reg.addEventListener('change',view);
if(allb)allb.addEventListener('click',function(){ALL=!ALL;view();if(!ALL)tbl.scrollIntoView({block:'start'})});
function hash(){var o=Object.keys(OPEN).filter(function(k){return OPEN[k]}).join(',');var h='v='+VIEW+(SORT?'&s='+SORT:'')+(REV?'&d=r':'')+(o?'&o='+o:'');if(CUSTOM)h+='&w='+G.map(function(g){return g.k+':'+(Math.round(W[g.k]*100)/100)}).join(',')+'';if(!subsDefault()){var ks=[];SK.forEach(function(t){SB[t].p.forEach(function(p){ks.push(p.k+':'+(Math.round(SW[p.k]*100)/100))})});h+=(CUSTOM?'':('&w=')) +','+ks.join(',')};history.replaceState(null,'','#'+h)}
Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){b.addEventListener('click',function(){if(CUSTOM)STASH={v:VIEW,W:clone(W),SW:clone(SW),P:PSHARE?clone(PSHARE):null,B:BASEW?clone(BASEW):null};setView(b.getAttribute('data-v'));render();hash()})});
function restore(){var s=STASH;if(!s)return;setView(s.v);var k;for(k in s.W)W[k]=s.W[k];for(k in s.SW)SW[k]=s.SW[k];PSHARE=s.P;BASEW=s.B;CUSTOM=true;STASH=null}
var RAF=0;function later(){if(RAF)return;RAF=requestAnimationFrame(function(){RAF=0;render();hash()})}
Array.prototype.forEach.call(tbl.querySelectorAll('thead th.ng-s'),function(th){th.addEventListener('click',function(ev){if(ev.target.closest&&ev.target.closest('.ng-tg'))return;var k=th.getAttribute('data-k')||'';if(SORT===k){REV=!REV}else{SORT=k;REV=false}render();hash()})});
tbl.addEventListener('click',function(ev){var b=ev.target.closest&&ev.target.closest('.ng-tg');if(!b)return;ev.stopPropagation();var cl=b.getAttribute('data-cl');OPEN[cl]=!OPEN[cl];columns();hash()});
list.addEventListener('click',function(ev){var tr=ev.target.closest&&ev.target.closest('tr.gr');if(!tr||(ev.target.closest&&ev.target.closest('a')))return;if(TOUCH.matches&&ev.target.closest('td.f,.fm'))return;if(window.getSelection&&String(window.getSelection()))return;var h=tr.getAttribute('data-href');if(h)location.href=h});
var ssel=document.getElementById('nci-sort');if(ssel)ssel.addEventListener('change',function(){SORT=ssel.value;render();hash()});
Array.prototype.forEach.call(document.querySelectorAll('.nci-sub input'),function(inp){inp.addEventListener('input',function(){var box=inp.closest('.nci-sub'),k=box.getAttribute('data-p');
   if(box.closest('.nci-subs').getAttribute('data-t')==='p'){var sh=clone(pshares());sh[k]=+inp.value/100;var tt=PKEYS.reduce(function(a,q){return a+(pactive(q)?(sh[q]||0):0)},0);
     if(tt<=0){sh=pdef(VIEW)}PSHARE=sh;applyPShare(sh)}
   else SW[k]=+inp.value;CUSTOM=true;later()})});
Array.prototype.forEach.call(document.querySelectorAll('.nci-sl input'),function(inp){inp.addEventListener('input',function(){setGroup(inp.closest('.nci-sl').getAttribute('data-t'),+inp.value);CUSTOM=true;later()})});
Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.addEventListener('click',function(){
 if(isPolicy()){setView(VIEW)}else{var base=VW[VIEW];G.forEach(function(g){W[g.k]=POL.indexOf(g.k)>=0?+(base[g.k]||0):0});if(!POL.some(function(k){return W[k]})){POL.forEach(function(k){W[k]=+(VW.stay[k]||0)})}CUSTOM=true}
 BASEW=null;render();hash()})});
function ranked(n){var R=[];C.forEach(function(c){var r=score(c);if(r.s!=null)R.push({n:c.n,s:r.s,pv:r.cov<TH})});R.sort(function(a,b){return (a.pv|0)-(b.pv|0)||b.s-a.s});return R.slice(0,n).map(function(r){return {n:r.n,s:r.s}})}
window.NCIAPI={state:function(){return {view:VIEW,custom:CUSTOM,w:clone(W)}},mine:ranked,base:function(n){var sw=clone(W),ss=clone(SW),sp=PSHARE,d=VW[VIEW];G.forEach(function(g){W[g.k]=+(d[g.k]||0)});W.walk=0;resetSubs();PSHARE=null;var r=ranked(n);var k;for(k in sw)W[k]=sw[k];for(k in ss)SW[k]=ss[k];PSHARE=sp;return r}};
var msg=document.getElementById('nci-msg');
document.getElementById('nci-copy').addEventListener('click',function(){hash();var u=location.href;
 function done(){msg.textContent='Link copied. It opens the ranking with your priorities.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(done,function(){msg.textContent=u})}else{msg.textContent=u}});
var adj=document.getElementById('nci-adj'),wp=document.getElementById('nci-wpanel');
function railOpen(o){wp.hidden=!o;adj.setAttribute('aria-expanded',o?'true':'false');var app=wp.closest('.nci-app');if(app)app.classList.toggle('w-open',o)}
if(adj&&wp)adj.addEventListener('click',function(){if(STASH&&!CUSTOM){restore();render();hash();railOpen(true)}else railOpen(wp.hidden)});
var wcl=document.getElementById('nci-wclose');if(wcl&&wp)wcl.addEventListener('click',function(){railOpen(false);adj.focus()});
parse();
render();
var TIP=document.createElement('div');TIP.className='ng-tip';TIP.id='ng-tip';TIP.setAttribute('role','tooltip');TIP.hidden=true;document.body.appendChild(TIP);
var tipFor=null,tipTimer=null,TOUCH=window.matchMedia('(hover:none)');
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function srcLine(el){var n=el.getAttribute('data-src'),u=el.getAttribute('data-surl'),ck=el.getAttribute('data-ck');if(!n)return '';return 'Source: '+(u?'<a href="'+esc(u)+'" rel="noopener">'+esc(n)+'</a>':esc(n))+(ck?(ck==='Unchecked'?' \u00b7 Unchecked':' \u00b7 Checked '+esc(ck)):'')}
function WT(){var t=0;for(var q in W)t+=W[q]||0;return t}
function headTip(th){var k=th.getAttribute('data-k'),h=HEAD[k],w=W[h.g]||0,line=h.def;
 if(th.classList.contains('ph')){return '<b class="ng-tip-h">'+esc(h.full)+'</b><span>The data is coming.</span>'}
 if(th.classList.contains('part')){line+=' '+(h.g==='entre'?'One of the Entrepreneurship inputs. The group weight of '+round1(w)+' of '+round1(WT())+' in this view is shared equally across the inputs a country has.':'An input to the Community score. It is shown here and not scored on its own.')}
 else if(!h.nowt)line+=' Weight '+round1(w)+' of '+round1(WT())+' in this view.';
 if(h.after)line+=' '+h.after;
 return '<b class="ng-tip-h">'+esc(h.full)+'</b><span>'+esc(line)+'</span><span class="ng-tip-s">'+srcLine(th)+'</span>'}
function tipHtml(el){if(el.classList.contains('ng-tg'))return '<b class="ng-tip-h">'+esc(el.getAttribute('data-tip'))+'</b>';if(el.classList.contains('fm'))return '<b class="ng-tip-h">'+esc(el.getAttribute('data-note'))+'</b>';return el.tagName==='TH'?headTip(el):cellTip(el)}
function cellTip(td){var t=td._tip||'';var i=t.indexOf('. ');var first=i<0?t:t.slice(0,i),pts=i<0?'':t.slice(i+2);
 return '<b class="ng-tip-h">'+esc(first)+'</b>'+(pts?'<span>'+esc(pts)+'</span>':'')+'<span class="ng-tip-s">'+srcLine(td)+'</span>'}
function showTip(el,html){clearTimeout(tipTimer);TIP.innerHTML=html;TIP.hidden=false;tipFor=el;el.setAttribute('aria-describedby','ng-tip');
 var r=el.getBoundingClientRect(),b=TIP.getBoundingClientRect(),x=r.left,y=r.bottom+6;
 if(x+b.width>innerWidth-8)x=innerWidth-8-b.width;if(x<8)x=8;
 if(y+b.height>innerHeight-8)y=r.top-6-b.height;
 if(el.closest&&el.closest('.nci-rail')){x=r.left-6-b.width;y=r.top;if(x<8)x=r.right+6;if(y+b.height>innerHeight-8)y=innerHeight-8-b.height;if(y<8)y=8}
 TIP.style.left=Math.round(x+scrollX)+'px';TIP.style.top=Math.round(y+scrollY)+'px'}
function hideTip(now){clearTimeout(tipTimer);var f=function(){if(tipFor)tipFor.removeAttribute('aria-describedby');tipFor=null;TIP.hidden=true};if(now)f();else tipTimer=setTimeout(f,180)}
function tipTarget(t){if(!t||!t.closest)return null;var tg=t.closest('.ng-tg');if(tg)return tg;var fm=t.closest('.fm');if(fm)return fm;var th=t.closest('thead th.f');if(th)return th;var td=t.closest('td.f');return td}
tbl.addEventListener('mouseover',function(ev){if(TOUCH.matches)return;var el=tipTarget(ev.target);if(el&&el!==tipFor)showTip(el,tipHtml(el))});
tbl.addEventListener('mouseout',function(ev){if(TOUCH.matches)return;var el=tipTarget(ev.target);if(el&&!(ev.relatedTarget&&(el.contains(ev.relatedTarget)||TIP.contains(ev.relatedTarget))))hideTip()});
TIP.addEventListener('mouseenter',function(){clearTimeout(tipTimer)});
TIP.addEventListener('mouseleave',function(){hideTip()});
tbl.addEventListener('focusin',function(ev){if(TOUCH.matches)return;var el=tipTarget(ev.target);if(el)showTip(el,tipHtml(el))});
tbl.addEventListener('focusout',function(ev){if(tipFor&&!(ev.relatedTarget&&TIP.contains(ev.relatedTarget)))hideTip(true)});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape')hideTip(true)});
/* rev147: on touch screens a tap opens the same box and a second tap, or a tap elsewhere, closes it */
document.addEventListener('click',function(ev){if(!TOUCH.matches)return;var el=tipTarget(ev.target);if(el&&tbl.contains(el)){if(el===tipFor)hideTip(true);else showTip(el,tipHtml(el))}else if(!(ev.target.closest&&ev.target.closest('.ng-tip')))hideTip(true)});
window.addEventListener('scroll',function(){if(tipFor)hideTip(true)},{passive:true});


var wpn=document.getElementById('nci-wpanel');
function slBox(t){return t&&t.closest?(t.closest('.nci-sub[data-p]')||t.closest('.nci-sl[data-t]')):null}
function subTip(box){var k=box.getAttribute('data-p'),t=box.closest('.nci-subs').getAttribute('data-t'),p=SB[t].p.filter(function(q){return q.k===k})[0],sh=t==='p'?pshares()[k]:subShare(t)[k],gn=t==='c'?'Community':t==='e'?'Entrepreneurship':'Policy';if(t==='p'&&!pactive(k)){var why=(p.z&&p.z[VIEW])||'Not counted in this view.';return '<b class="ng-tip-h">'+esc(p.n)+'</b><span>'+esc(why)+'</span>'}
 var psh3=t==='p'?pshares():null,pt2=1,dv2=p.w;
 if(t==='p'){pt2=PKEYS.reduce(function(a,q){return a+(pactive(q)?(psh3[q]||0):0)},0);var d3=pdef(VIEW),dt3=PKEYS.reduce(function(a,q){return a+(pactive(q)?(d3[q]||0):0)},0);dv2=dt3>0?(d3[k]||0)/dt3:0}
 var l='Share of '+gn+': '+Math.round(100*(t==='p'?(pt2>0?(sh||0)/pt2:0):(sh||0)))+'%. Default '+Math.round(100*dv2)+'%.';var src=p.s?'Source: '+esc(p.s)+(p.ck?(p.ck==='Unchecked'?' \u00b7 Unchecked':' \u00b7 Checked '+esc(p.ck)):''):'';return '<b class="ng-tip-h">'+esc(p.n)+'</b>'+(p.d?'<span>'+esc(p.d)+'</span>':'')+'<span>'+esc(l)+'</span>'+(src?'<span class="ng-tip-s">'+src+'</span>':'')}
if(wpn){wpn.addEventListener('mouseover',function(ev){var b=slBox(ev.target);if(b&&b!==tipFor)showTip(b,b.classList.contains('nci-sub')?subTip(b):sliderTip(b))});
 wpn.addEventListener('mouseout',function(ev){var b=slBox(ev.target);if(b&&!(ev.relatedTarget&&(b.contains(ev.relatedTarget)||TIP.contains(ev.relatedTarget))))hideTip()});
 wpn.addEventListener('focusin',function(ev){var b=slBox(ev.target);if(b)showTip(b,b.classList.contains('nci-sub')?subTip(b):sliderTip(b))});
 wpn.addEventListener('focusout',function(ev){if(tipFor&&!(ev.relatedTarget&&TIP.contains(ev.relatedTarget)))hideTip(true)});
 Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(vb){var vt=function(){var v=vb.getAttribute('data-v');if(VN[v])showTip(vb,'<b class="ng-tip-h">'+esc(vb.textContent.trim())+'</b><span>'+esc(VN[v])+'</span>')};vb.addEventListener('mouseenter',vt);vb.addEventListener('focus',vt);vb.addEventListener('mouseleave',function(){hideTip()});vb.addEventListener('blur',function(){hideTip(true)})});
wpn.addEventListener('input',function(){if(tipFor&&tipFor.classList&&tipFor.classList.contains('nci-sl'))TIP.innerHTML=sliderTip(tipFor);if(tipFor&&tipFor.classList&&tipFor.classList.contains('nci-sub'))TIP.innerHTML=subTip(tipFor)})}
var rst=document.getElementById('nci-reset');
if(rst)rst.addEventListener('click',function(){setView(VIEW);STASH=null;render();hash()});


/* rev112: one width rule, no measured pixels. The table lays itself out (auto layout); each column is as wide as its widest header or value, Mix takes the rest.
   So sorting, Show All, search and expanding never move a column, every header carries a hidden copy of that column's distinct values from all rows (sizers),
   including rows that are not shown. Widths are therefore content-relative (em/ch from the type itself) and scale with it. */
function sizers(){var rowsAll=Array.prototype.slice.call(list.children);
 Array.prototype.forEach.call(tbl.querySelectorAll('thead th'),function(th){
  if(th.classList.contains('g-bar')||th.classList.contains('g-sp'))return;
  var cn=th.classList.contains('g-cn'),sc=th.classList.contains('g-sc'),k=th.getAttribute('data-k');
  var sel=cn?'th.g-cn':sc?'td.g-sc':'td.f[data-k="'+k+'"]',seen={},out=[];
  function add(key,html,cls){if(seen[key])return;seen[key]=1;out.push('<span class="gz '+cls+'">'+html+'</span>')}
  rowsAll.forEach(function(tr){var c=tr.querySelector(sel);if(!c)return;
   if(cn){var a=c.querySelector('.g-n');if(!a)return;var ls=a.innerHTML.split(/<br\s*\/?>/i);
    ls.forEach(function(l){add(l,'<span class="g-n">'+l+'</span>','gz-cn')});return}
   var wrap=!cn&&!sc&&getComputedStyle(c).whiteSpace==='normal';
   if(wrap){var tag=c.querySelector('i')?'i':'b';c.textContent.trim().split(/\s+/).forEach(function(w){add(tag+w,'<'+tag+'>'+esc(w)+'</'+tag+'>','')});return}
   add(c.innerHTML.replace(/\d/g,'0'),c.innerHTML,sc?'gz-sc':'')});
  var z=document.createElement('span');z.className='ng-sz';z.setAttribute('aria-hidden','true');z.innerHTML=out.join('');th.appendChild(z)})}
/* Accordion: a small chevron inside the Comm. and Entrep. header cells opens and closes the group's input columns. */
function chevrons(){var any=false;
 Array.prototype.forEach.call(tbl.querySelectorAll('thead th.f[data-cl]:not(.part)'),function(th){var cl=th.getAttribute('data-cl'),b=th.querySelector('.ng-tg');
  if(!b){b=document.createElement('button');b.type='button';b.className='ng-tg';b.setAttribute('data-cl',cl);th.querySelector('.ng-h').appendChild(b)}
  var o=!!OPEN[cl],nm=cl==='entre'?'Entrepreneurship':'Community',tip=(o?'Hide ':'Show ')+nm+' Inputs';if(o)any=true;
  b.setAttribute('aria-expanded',o?'true':'false');b.setAttribute('aria-label',tip);b.setAttribute('data-tip',tip);b.textContent=o?'\u2039':'\u203a'});
 tbl.classList.toggle('has-open',any);var app=tbl.closest('.nci-app');if(app)app.classList.toggle('has-open',any);fitWrap()}
/* Expanded groups stay inside the container; scroll inside the wrapper only if the table is wider than it. */
var nwrap=tbl.closest('.ng-wrap');
function fitWrap(){if(!nwrap)return;requestAnimationFrame(function(){nwrap.classList.toggle('is-scroll',tbl.classList.contains('has-open')&&tbl.getBoundingClientRect().width>nwrap.clientWidth+1)})}
window.addEventListener('resize',fitWrap);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fitWrap);
sizers();columns();

})();
