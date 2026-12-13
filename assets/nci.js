(function(){
var D=window.NCI;if(!D)return;
var G=D.g,C=D.c,TH=D.th,FL=D.fl,GATE=true,VW=D.vw,VN=D.vn,VIEW='visit',SORT='',CUSTOM=false,TAGS=D.tg;
var POL=G.filter(function(g){return g.t==='Policy Lever'}).map(function(g){return g.k});
var GR={};G.forEach(function(g){GR[g.k]=g});
var SD=D.sd||{},SL=D.sl||{},MP=D.mp||{};var PM=D.pm||{};
var W={},OPEN={};function setView(v){VIEW=v;CUSTOM=false;G.forEach(function(g){W[g.k]=+(VW[v][g.k]||0)})}
setView('visit');
function parse(){var h=location.hash.replace(/^#/,'');if(!h)return false;var ok=false;
 h.split('&').forEach(function(p){var kv=p.split('=');if(kv[0]==='v'&&VW[kv[1]]){setView(kv[1]);ok=true}
  if(kv[0]==='s'&&(kv[1]===''||SD[kv[1]]!=null)){SORT=kv[1]||'';ok=true}
  if(kv[0]==='o'&&kv[1]){kv[1].split(',').forEach(function(x){OPEN[x]=true});ok=true}
  if(kv[0]==='w'&&kv[1]){kv[1].split(',').forEach(function(q){var a=q.split(':');if(a[0]==='gate'){GATE=a[1]!=='0';return}if(a[0] in W&&!isNaN(+a[1])){W[a[0]]=Math.max(0,Math.min(40,+a[1]));CUSTOM=true}});ok=true}});
 return ok}
function score(c){var got=0,av=0,al=0,tg={};G.forEach(function(g){var w=W[g.k];if(!w)return;al+=w;var n=0,t=0;g.f.forEach(function(k){var v=c.v[k];if(v==null)return;n++;t+=v});if(!n||n<(MP[g.k]||1))return;av+=w;got+=w*t/n;tg[g.t]=(tg[g.t]||0)+w*t/n});return {s:av?Math.round(100*got/av):null,cov:al?Math.round(100*av/al):0,av:av,tg:tg}}
var tbl=document.getElementById('nci-tbl');var list=document.getElementById('nci-list');var rows={};Array.prototype.forEach.call(list.children,function(tr){rows[tr.getAttribute('data-c')]=tr});
var cols=Array.prototype.slice.call(tbl.querySelectorAll('.f'));
var HEAD={};Array.prototype.forEach.call(tbl.querySelectorAll('thead th.f'),function(th){HEAD[th.getAttribute('data-k')]={full:th.getAttribute('data-full'),def:th.getAttribute('data-def'),g:th.getAttribute('data-g')}});
function round1(x){return Math.round(x*10)/10}
function columns(){cols.forEach(function(el){var g=el.getAttribute('data-g'),part=el.classList.contains('part'),cl=el.getAttribute('data-cl');el.classList.toggle('off',!(W[g]>0)||(part&&!OPEN[cl]))});
 Array.prototype.forEach.call(tbl.querySelectorAll('.ng-w'),function(el){el.textContent=round1(W[el.getAttribute('data-g')]||0)});
  Array.prototype.forEach.call(tbl.querySelectorAll('thead th.f'),function(th){th.removeAttribute('title')});
 Array.prototype.forEach.call(tbl.querySelectorAll('.ng-tg'),function(b){var cl=b.getAttribute('data-cl'),o=!!OPEN[cl];b.setAttribute('aria-expanded',o?'true':'false');b.textContent=o?'\u2039':'\u203a';var nm=cl==='entre'?'Entrepreneurship':'Community';b.setAttribute('aria-label',(o?'Hide ':'Show ')+nm+' Inputs');b.title=(o?'Hide ':'Show ')+nm+' Inputs'})}
function tips(r){var c=r.c,tr=rows[c.c],av=r.av,ng={};
 G.forEach(function(g){var w=W[g.k];if(!w)return;var n=g.f.filter(function(k){return c.v[k]!=null}).length;if(n&&n>=(MP[g.k]||1))ng[g.k]=n});
 Array.prototype.forEach.call(tr.querySelectorAll('td.f'),function(td){if(td.classList.contains('off'))return;var k=td.getAttribute('data-k'),g=td.getAttribute('data-g'),h=HEAD[k],val=td.textContent.trim(),t=c.n+' \u00b7 '+h.full+': '+val+'.';
  if(val==='No Data'){t+=' Left out of the score, not counted as zero.'}
  else{var w=W[g]||0,pts=null,wt=null;
   if(k==='comm_score'){if(ng[g]){pts=w*c.v[k]*100/av;wt=w}}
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

function wpanel(){var tot={},all=0,dv=VW[VIEW],dflt=!!GATE;
 G.forEach(function(g){var w=W[g.k]||0;tot[g.t]=(tot[g.t]||0)+w;all+=w;if(w!==(dv[g.k]||0))dflt=false;
  var box=document.querySelector('.nci-sl[data-g="'+g.k+'"]');if(!box)return;
  box.querySelector('input').value=w;box.querySelector('output').textContent=String(round1(w));
  box.style.setProperty('--f',(100*w/40)+'%');box.style.setProperty('--d',(dv[g.k]||0)/40);box.classList.toggle('is-zero',!w)});
 TAGS.forEach(function(t){var seg=document.querySelector('.nci-wtrack .nci-seg.s-'+t[1]);if(seg)seg.style.width=(all?100*(tot[t[0]]||0)/all:0)+'%';
  var b=document.querySelector('.nci-wleg [data-t="'+t[1]+'"]');if(b)b.textContent=String(round1(tot[t[0]]||0))});
 var tt=document.getElementById('nci-wtot');if(tt)tt.textContent='Total '+round1(all)+(Math.abs(all-100)>0.05?' \u00b7 Rescaled to 100':'');
 var rb=document.getElementById('nci-reset');if(rb)rb.disabled=dflt}
function vname(v){return v.charAt(0).toUpperCase()+v.slice(1)}
function sliderTip(box){var k=box.getAttribute('data-g'),m=PM[k]||{},w=W[k]||0,dv=VW[VIEW][k]||0,eff;
 if(!w)eff=dv?'You set this to 0, so it does not count.':((m.z&&m.z[VIEW])||'Not counted in this view.');
 else eff='Counts for '+round1(w)+' points in this ranking. A better value earns more of them.';
 var df='Default: '+Object.keys(VW).map(function(v){return vname(v)+' '+round1(VW[v][k]||0)}).join(', ')+'.';
 var src=m.s?'Source: '+(m.u?'<a href="'+esc(m.u)+'" rel="noopener">'+esc(m.s)+'</a>':esc(m.s))+(m.ck?' \u00b7 Checked '+esc(m.ck):''):'';
 return '<b class="ng-tip-h">'+esc(m.n||k)+'</b>'+(m.d?'<span>'+esc(m.d)+'</span>':'')+'<span>'+esc(eff)+'</span><span>'+esc(df)+'</span>'+(src?'<span class="ng-tip-s">'+src+'</span>':'')}
function render(){var R=C.map(function(c){var r=score(c);r.c=c;return r});
 R.forEach(function(r){r.gt=GATE&&r.c.mb!=null&&r.c.mb<FL;r.pv=r.cov<TH});
 if(SORT){var d=SD[SORT]||1;R.sort(function(a,b){var x=a.c.x[SORT],y=b.c.x[SORT];if(x==null&&y==null)return (b.s||0)-(a.s||0);if(x==null)return 1;if(y==null)return -1;return d*(y-x)||((b.s||0)-(a.s||0))})}
 else R.sort(function(a,b){return ((a.gt|0)-(b.gt|0))||((a.pv|0)-(b.pv|0))||((b.s||0)-(a.s||0))});
 R.forEach(function(r,i){var tr=rows[r.c.c];tr.classList.toggle('is-prov',r.pv);tr.classList.toggle('is-gated',r.gt);
  tr.querySelector('.g-rk').textContent=(SORT&&r.c.x[SORT]==null)?'\u2013':(i+1);
  tr.querySelector('.g-sc').textContent=r.s==null?'No Data':r.s;
  tr.querySelector('.g-cn .fl').textContent=(r.pv?'Provisional':'')+(r.pv&&r.gt?' \u00b7 ':'')+(r.gt?'Below Internet Floor':'');
  var fm=tr.querySelector('.g-cn .fm'),ft=(r.pv?'Provisional':'')+(r.pv&&r.gt?' \u00b7 ':'')+(r.gt?'Below Internet Floor':'');
  if(ft&&!fm){fm=document.createElement('span');fm.className='fm';fm.setAttribute('tabindex','0');fm.setAttribute('role','img');tr.querySelector('.g-cn').appendChild(fm)}
  if(fm){if(ft){fm.hidden=false;fm.textContent=(r.pv?'P':'')+(r.gt?'!':'');fm.setAttribute('data-note',ft);fm.setAttribute('aria-label',ft)}else fm.hidden=true}
  for(var j=0;j<TAGS.length;j++){var seg=tr.querySelector('.nci-seg.s-'+BARS[j]);if(seg)seg.style.width=(r.av?100*(r.tg[TAGS[j][0]]||0)/r.av:0)+'%'}
  list.appendChild(tr)});
 reorder();view();columns();R.forEach(tips);
 wpanel();
 var gb=document.getElementById('nci-gate');if(gb)gb.checked=GATE;
 Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){var on=b.getAttribute('data-v')===VIEW;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false')});
 var vn=document.getElementById('nci-vnote');if(vn)vn.textContent=VN[VIEW]+(CUSTOM?' You have changed the weights.':'');
 var pol=isPolicy();Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.toggle('is-on',pol);b.setAttribute('aria-pressed',pol?'true':'false')});
 Array.prototype.forEach.call(tbl.querySelectorAll('thead th.ng-s'),function(th){var k=th.getAttribute('data-k')||'',on=k===SORT;th.classList.toggle('is-on',on);var b=th.querySelector('.ng-hk');b.classList.toggle('is-on',on);th.setAttribute('aria-sort',on&&SORT?((SD[SORT]||1)>0?'descending':'ascending'):'none')});
 var ss=document.getElementById('nci-sort');if(ss)ss.value=SORT;
}
function isPolicy(){var any=false;return G.every(function(g){if(POL.indexOf(g.k)<0)return !W[g.k];if(W[g.k])any=true;return true})&&any}
var q=document.getElementById('nci-q'),reg=document.getElementById('nci-reg'),allb=document.getElementById('nci-all'),cnt=document.getElementById('nci-count'),ALL=false,TOP=20;
function fold(t){return (t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function view(){var t=fold(q&&q.value.trim()),rg=reg?reg.value:'',f=!!(t||rg),n=0,shown=0;
 Array.prototype.forEach.call(list.children,function(tr){var ok=(!rg||tr.getAttribute('data-r')===rg)&&(!t||fold(tr.querySelector('.g-n').textContent).indexOf(t)>=0);
  if(ok)n++;var on=ok&&(f||ALL||n<=TOP);tr.hidden=!on;if(on)shown++});
 var by=SORT?' Ranked by '+SL[SORT]+' alone.':'';
 if(cnt)cnt.textContent=(f?(n+(n===1?' match.':' matches.')):(ALL?'All '+C.length+' countries and territories.':'Top '+TOP+' of '+C.length+' countries and territories.'))+by;
 if(allb){allb.hidden=f;allb.textContent=ALL?'Show Top '+TOP:'Show All '+C.length}}
if(q)q.addEventListener('input',view);if(reg)reg.addEventListener('change',view);
if(allb)allb.addEventListener('click',function(){ALL=!ALL;view();if(!ALL)tbl.scrollIntoView({block:'start'})});
function hash(){var o=Object.keys(OPEN).filter(function(k){return OPEN[k]}).join(',');var h='v='+VIEW+(SORT?'&s='+SORT:'')+(o?'&o='+o:'');if(CUSTOM||!GATE)h+='&w='+G.map(function(g){return g.k+':'+(Math.round(W[g.k]*100)/100)}).join(',')+(GATE?'':',gate:0');history.replaceState(null,'','#'+h)}
Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){b.addEventListener('click',function(){setView(b.getAttribute('data-v'));render();hash()})});
Array.prototype.forEach.call(tbl.querySelectorAll('thead th.ng-s'),function(th){th.addEventListener('click',function(ev){if(ev.target.closest&&ev.target.closest('.ng-tg'))return;var k=th.getAttribute('data-k')||'';SORT=(SORT===k)?'':k;render();hash()})});
Array.prototype.forEach.call(tbl.querySelectorAll('.ng-tg'),function(b){b.addEventListener('click',function(ev){ev.stopPropagation();var cl=b.getAttribute('data-cl');OPEN[cl]=!OPEN[cl];columns();hash()})});
list.addEventListener('click',function(ev){var tr=ev.target.closest&&ev.target.closest('tr.gr');if(!tr||(ev.target.closest&&ev.target.closest('a')))return;if(window.getSelection&&String(window.getSelection()))return;var h=tr.getAttribute('data-href');if(h)location.href=h});
var ssel=document.getElementById('nci-sort');if(ssel)ssel.addEventListener('change',function(){SORT=ssel.value;render();hash()});
Array.prototype.forEach.call(document.querySelectorAll('.nci-sl input'),function(inp){inp.addEventListener('input',function(){W[inp.closest('.nci-sl').getAttribute('data-g')]=+inp.value;CUSTOM=true;render();hash()})});
Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.addEventListener('click',function(){
 if(isPolicy()){setView(VIEW)}else{var base=VW[VIEW];G.forEach(function(g){W[g.k]=POL.indexOf(g.k)>=0?+(base[g.k]||0):0});if(!POL.some(function(k){return W[k]})){POL.forEach(function(k){W[k]=+(VW.stay[k]||0)})}CUSTOM=true}
 render();hash()})});
var msg=document.getElementById('nci-msg');
document.getElementById('nci-copy').addEventListener('click',function(){hash();var u=location.href;
 function done(){msg.textContent='Link copied. It opens the ranking with your priorities.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(done,function(){msg.textContent=u})}else{msg.textContent=u}});
var adj=document.getElementById('nci-adj'),wp=document.getElementById('nci-wpanel');
if(adj&&wp)adj.addEventListener('click',function(){var o=wp.hidden;wp.hidden=!o;adj.setAttribute('aria-expanded',o?'true':'false');adj.classList.toggle('is-on',o)});
var gbx=document.getElementById('nci-gate');if(gbx)gbx.addEventListener('change',function(){GATE=gbx.checked;CUSTOM=CUSTOM||!GATE;render();hash()});
parse();
render();
var TIP=document.createElement('div');TIP.className='ng-tip';TIP.id='ng-tip';TIP.setAttribute('role','tooltip');TIP.hidden=true;document.body.appendChild(TIP);
var tipFor=null,tipTimer=null,DESK=window.matchMedia('(min-width:1024px)');
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function srcLine(el){var n=el.getAttribute('data-src'),u=el.getAttribute('data-surl'),ck=el.getAttribute('data-ck');if(!n)return '';return 'Source: '+(u?'<a href="'+esc(u)+'" rel="noopener">'+esc(n)+'</a>':esc(n))+(ck?' \u00b7 Checked '+esc(ck):'')}
function headTip(th){var k=th.getAttribute('data-k'),h=HEAD[k],w=W[h.g]||0,line;
 if(th.classList.contains('part')){line=h.g==='entre'?'One of the Entrepreneurship inputs. The group weight of '+round1(w)+' of 100 in this view is shared equally across the inputs a country has.':'An input to the Community score. It is shown here and not scored on its own.'}
 else line=h.def+' Weight '+round1(w)+' of 100 in this view.';
 return '<b class="ng-tip-h">'+esc(h.full)+'</b><span>'+esc(line)+'</span><span class="ng-tip-s">'+srcLine(th)+'</span>'}
function tipHtml(el){if(el.classList.contains('fm'))return '<b class="ng-tip-h">'+esc(el.getAttribute('data-note'))+'</b>';return el.tagName==='TH'?headTip(el):cellTip(el)}
function cellTip(td){var t=td._tip||'';var i=t.indexOf('. ');var first=i<0?t:t.slice(0,i),pts=i<0?'':t.slice(i+2);
 return '<b class="ng-tip-h">'+esc(first)+'</b>'+(pts?'<span>'+esc(pts)+'</span>':'')+'<span class="ng-tip-s">'+srcLine(td)+'</span>'}
function showTip(el,html){if(!DESK.matches)return;clearTimeout(tipTimer);TIP.innerHTML=html;TIP.hidden=false;tipFor=el;el.setAttribute('aria-describedby','ng-tip');
 var r=el.getBoundingClientRect(),b=TIP.getBoundingClientRect(),x=r.left,y=r.bottom+6;
 if(x+b.width>innerWidth-8)x=innerWidth-8-b.width;if(x<8)x=8;
 if(y+b.height>innerHeight-8)y=r.top-6-b.height;
 TIP.style.left=Math.round(x+scrollX)+'px';TIP.style.top=Math.round(y+scrollY)+'px'}
function hideTip(now){clearTimeout(tipTimer);var f=function(){if(tipFor)tipFor.removeAttribute('aria-describedby');tipFor=null;TIP.hidden=true};if(now)f();else tipTimer=setTimeout(f,180)}
function tipTarget(t){if(!t||!t.closest)return null;if(t.closest('.ng-tg'))return null;var fm=t.closest('.fm');if(fm)return fm;var th=t.closest('thead th.f');if(th)return th;var td=t.closest('td.f');return td}
tbl.addEventListener('mouseover',function(ev){var el=tipTarget(ev.target);if(el&&el!==tipFor)showTip(el,tipHtml(el))});
tbl.addEventListener('mouseout',function(ev){var el=tipTarget(ev.target);if(el&&!(ev.relatedTarget&&(el.contains(ev.relatedTarget)||TIP.contains(ev.relatedTarget))))hideTip()});
TIP.addEventListener('mouseenter',function(){clearTimeout(tipTimer)});
TIP.addEventListener('mouseleave',function(){hideTip()});
tbl.addEventListener('focusin',function(ev){var el=tipTarget(ev.target);if(el)showTip(el,tipHtml(el))});
tbl.addEventListener('focusout',function(ev){if(tipFor&&!(ev.relatedTarget&&TIP.contains(ev.relatedTarget)))hideTip(true)});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape')hideTip(true)});
window.addEventListener('scroll',function(){if(tipFor)hideTip(true)},{passive:true});


var wpn=document.getElementById('nci-wpanel');
function slBox(t){return t&&t.closest?t.closest('.nci-sl'):null}
if(wpn){wpn.addEventListener('mouseover',function(ev){var b=slBox(ev.target);if(b&&b!==tipFor)showTip(b,sliderTip(b))});
 wpn.addEventListener('mouseout',function(ev){var b=slBox(ev.target);if(b&&!(ev.relatedTarget&&(b.contains(ev.relatedTarget)||TIP.contains(ev.relatedTarget))))hideTip()});
 wpn.addEventListener('focusin',function(ev){var b=slBox(ev.target);if(b)showTip(b,sliderTip(b))});
 wpn.addEventListener('focusout',function(ev){if(tipFor&&!(ev.relatedTarget&&TIP.contains(ev.relatedTarget)))hideTip(true)});
 wpn.addEventListener('input',function(){if(tipFor&&tipFor.classList&&tipFor.classList.contains('nci-sl'))TIP.innerHTML=sliderTip(tipFor)})}
var rst=document.getElementById('nci-reset');
if(rst)rst.addEventListener('click',function(){setView(VIEW);GATE=true;render();hash()});

})();
