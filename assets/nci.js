(function(){
var D=window.NCI;if(!D)return;
var G=D.g,C=D.c,TH=D.th,FL=D.fl,GATE=true,VW=D.vw,VN=D.vn,VIEW='visit',SORT='',CUSTOM=false;
var POL=G.filter(function(g){return g.t==='Policy Lever'}).map(function(g){return g.k});
var SD=D.sd||{},SL=D.sl||{},MP=D.mp||{};
var W={};function setView(v){VIEW=v;CUSTOM=false;G.forEach(function(g){W[g.k]=+(VW[v][g.k]||0)})}
setView('visit');
function parse(){var h=location.hash.replace(/^#/,'');if(!h)return false;var ok=false;
 h.split('&').forEach(function(p){var kv=p.split('=');if(kv[0]==='v'&&VW[kv[1]]){setView(kv[1]);ok=true}
  if(kv[0]==='s'&&(kv[1]===''||SD[kv[1]]!=null)){SORT=kv[1]||'';ok=true}
  if(kv[0]==='w'&&kv[1]){kv[1].split(',').forEach(function(q){var a=q.split(':');if(a[0]==='gate'){GATE=a[1]!=='0';return}if(a[0] in W&&!isNaN(+a[1])){W[a[0]]=Math.max(0,Math.min(40,+a[1]));CUSTOM=true}});ok=true}});
 return ok}
function score(c){var got=0,av=0,al=0;G.forEach(function(g){var w=W[g.k];if(!w)return;al+=w;var n=0,t=0;g.f.forEach(function(k){var v=c.v[k];if(v==null)return;n++;t+=v});if(!n||n<(MP[g.k]||1))return;av+=w;got+=w*t/n});return {s:av?Math.round(100*got/av):null,cov:al?Math.round(100*av/al):0}}
var list=document.getElementById('nci-list');var rows={};Array.prototype.forEach.call(list.children,function(li){rows[li.getAttribute('data-c')]=li});
function render(){var R=C.map(function(c){var r=score(c);r.c=c;return r});
 R.forEach(function(r){r.gt=GATE&&r.c.mb!=null&&r.c.mb<FL;r.pv=r.cov<TH});
 if(SORT){var d=SD[SORT]||1;R.sort(function(a,b){var x=a.c.x[SORT],y=b.c.x[SORT];if(x==null&&y==null)return (b.s||0)-(a.s||0);if(x==null)return 1;if(y==null)return -1;return d*(y-x)||((b.s||0)-(a.s||0))})}
 else R.sort(function(a,b){return ((a.gt|0)-(b.gt|0))||((a.pv|0)-(b.pv|0))||((b.s||0)-(a.s||0))});
 R.forEach(function(r,i){var li=rows[r.c.c];li.classList.toggle('is-prov',r.pv);li.classList.toggle('is-gated',r.gt);
  li.querySelector('.nci-rk').textContent=(SORT&&r.c.x[SORT]==null)?'–':(i+1);
  li.querySelector('.nci-sc').textContent=r.s==null?'No Data':r.s;
  li.querySelector('.nci-cn small').textContent=r.c.r+(r.pv?' · Provisional':'')+(r.gt?' · Below Internet Floor':'');
  list.appendChild(li)});
 view();
 G.forEach(function(g){var box=document.querySelector('.nci-sl[data-g="'+g.k+'"]');if(!box)return;box.querySelector('input').value=W[g.k];box.querySelector('output').textContent=String(Math.round(W[g.k]*10)/10)});
 var gb=document.getElementById('nci-gate');if(gb)gb.checked=GATE;
 Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){var on=b.getAttribute('data-v')===VIEW;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false')});
 var vn=document.getElementById('nci-vnote');if(vn)vn.textContent=VN[VIEW]+(CUSTOM?' You have changed the weights.':'');
 var pol=isPolicy();Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.toggle('is-on',pol);b.setAttribute('aria-pressed',pol?'true':'false')});
 Array.prototype.forEach.call(document.querySelectorAll('.nci-hk'),function(b){var on=(b.getAttribute('data-k')||'')===SORT;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false')});
 Array.prototype.forEach.call(list.querySelectorAll('.nci-cell'),function(el){el.classList.toggle('is-sort',el.getAttribute('data-k')===SORT)});
 var ss=document.getElementById('nci-sort');if(ss)ss.value=SORT;
 breakdowns();
}
function isPolicy(){var any=false;return G.every(function(g){if(POL.indexOf(g.k)<0)return !W[g.k];if(W[g.k])any=true;return true})&&any}
var q=document.getElementById('nci-q'),reg=document.getElementById('nci-reg'),allb=document.getElementById('nci-all'),cnt=document.getElementById('nci-count'),ALL=false,TOP=20;
function fold(t){return (t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function view(){var t=fold(q&&q.value.trim()),rg=reg?reg.value:'',f=!!(t||rg),n=0,shown=0;
 Array.prototype.forEach.call(list.children,function(li){var ok=(!rg||li.getAttribute('data-r')===rg)&&(!t||fold(li.querySelector('.nci-cn .nci-name').textContent).indexOf(t)>=0);
  if(ok)n++;var on=ok&&(f||ALL||n<=TOP);li.hidden=!on;if(on)shown++});
 var by=SORT?' Ranked by '+SL[SORT]+' alone.':'';
 if(cnt)cnt.textContent=(f?(n+(n===1?' match.':' matches.')):(ALL?'All '+C.length+' countries and territories.':'Top '+TOP+' of '+C.length+' countries and territories.'))+by;
 if(allb){allb.hidden=f;allb.textContent=ALL?'Show Top '+TOP:'Show All '+C.length}}
if(q)q.addEventListener('input',view);if(reg)reg.addEventListener('change',view);
if(allb)allb.addEventListener('click',function(){ALL=!ALL;view();if(!ALL)list.scrollIntoView({block:'start'})});
function hash(){var h='v='+VIEW+(SORT?'&s='+SORT:'');if(CUSTOM||!GATE)h+='&w='+G.map(function(g){return g.k+':'+(Math.round(W[g.k]*100)/100)}).join(',')+(GATE?'':',gate:0');history.replaceState(null,'','#'+h)}
Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){b.addEventListener('click',function(){setView(b.getAttribute('data-v'));render();hash()})});
Array.prototype.forEach.call(document.querySelectorAll('.nci-hk'),function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-k')||'';SORT=(SORT===k)?'':k;render();hash()})});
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
var BD=null;try{BD=JSON.parse(document.getElementById('nci-bd').textContent)}catch(x){}
var TAGOF={};G.forEach(function(g){TAGOF[g.k]=g.t});
var TAGS=D.tg;
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]})}
function f1(x){return (Math.round(x*100)/100).toFixed(2)}
function fw(gk){var g=G.filter(function(x){return x.k===gk})[0];if(!g)return 0;return W[gk]/g.f.length}
function fmtw(w){return (Math.round(w*100)/100).toString()}
function calc(code){var c=BD.c[code];if(!c)return null;var av=0,items=[],NG={};
 c.f.forEach(function(r){if(r.g&&!r.nd)NG[r.g]=(NG[r.g]||0)+1});Object.keys(NG).forEach(function(k){if(NG[k]<(MP[k]||1))NG[k]=-1});
 c.f.forEach(function(r){var w=r.g?(NG[r.g]>0?W[r.g]/NG[r.g]:fw(r.g)):0;var it={r:r,w:w};if(r.g&&w&&!r.nd&&NG[r.g]>0){av+=w;it.num=w*r.v}items.push(it)});
 var res={av:av,items:items,tags:{}};TAGS.forEach(function(t){res.tags[t[0]]={num:0,has:false,w:0}});
 items.forEach(function(it){if(!it.r.g)return;var tg=TAGOF[it.r.g];it.tag=tg;res.tags[tg].w+=it.w;if(it.num!=null){it.pts=av?100*it.num/av:0;res.tags[tg].num+=it.pts;res.tags[tg].has=true}});
 var tot=0;TAGS.forEach(function(t){tot+=res.tags[t[0]].num});res.tot=tot;res.score=av?Math.round(tot):null;
 var parts=[];items.forEach(function(it){if(it.pts!=null)parts.push(it)});
 var SC=100;var target=Math.round(tot*SC),fl=parts.map(function(it){return Math.floor(it.pts*SC+1e-9)}),rem=target-fl.reduce(function(a,b){return a+b},0);
 var idx=parts.map(function(it,i){return i}).sort(function(a,b){return (parts[b].pts*SC-fl[b])-(parts[a].pts*SC-fl[a])});
 parts.forEach(function(it,i){it.d=fl[i]});for(var j=0;j<rem&&j<idx.length;j++)parts[idx[j]].d++;
 TAGS.forEach(function(t){res.tags[t[0]].d=0});parts.forEach(function(it){res.tags[it.tag].d+=it.d});res.totd=parts.reduce(function(a,it){return a+it.d},0);
 return res}
function srcHtml(r){return '<a href="'+esc(r.s)+'" rel="noopener">'+esc(r.sn)+'</a> · Checked '+esc(r.c)+(r.u?' · Unverified':'')}
function bdHtml(code,li){var c=BD.c[code],R=calc(code);if(!c||!R)return '';
 var nm=li.querySelector('.nci-name').textContent,h='';
 TAGS.forEach(function(t){var tg=t[0],T=R.tags[tg];
  var mine=R.items.filter(function(it){return (it.r.tg||(it.r.g?TAGOF[it.r.g]:'Infrastructure'))===tg});
  if(!mine.length)return;
  h+='<div class="nci-bg"><div class="nci-bgh"><h3>'+tg+'</h3><span class="nci-bgw">Weight '+fmtw(T.w)+'</span><span class="nci-bgs">'+(T.has?f1(T.d/100)+' Points':(T.w?'No Data':'Not Weighted in This View'))+'</span></div>';
  h+='<div class="nci-bt" role="table"><div class="nci-btr nci-bth" role="row"><span>Fact</span><span>Figure</span><span>Score</span><span>Weight</span><span>Points</span><span>Source</span></div>';
  mine.forEach(function(it){var r=it.r;var scored=!!r.g;
   h+='<div class="nci-btr'+(r.nd?' is-nd':'')+'" role="row"><span class="nci-bf" data-l="Fact">'+esc(r.n)+(scored?'':(r.pt?' <small>Part of Community Score</small>':' <small>Shown, Not Scored</small>'))+'</span>';
   if(r.nd){h+='<span class="nci-bv" data-l="Figure">No Data</span><span data-l="Score">–</span><span data-l="Weight">'+(scored?fmtw(it.w):'–')+'</span><span data-l="Points">–</span><span class="nci-bs" data-l="Source"></span></div>';return}
   h+='<span class="nci-bv" data-l="Figure">'+esc(r.d)+(r.t?'<small>'+esc(r.t)+'</small>':'')+'</span>';
   h+='<span data-l="Score">'+(scored&&r.v!=null?Math.round(r.v*100):'–')+'</span><span data-l="Weight">'+(scored?fmtw(it.w):'–')+'</span>';
   h+='<span data-l="Points">'+(scored?(it.d!=null?f1(it.d/100):'–'):'–')+'</span>';
   h+='<span class="nci-bs" data-l="Source">'+srcHtml(r)+'</span></div>'});
  h+='</div>'+((T.w>0||T.has)?'<p class="nci-bsub"><span>'+tg+' Subtotal</span><b>'+(T.has?f1(T.d/100):'No Data')+'</b></p>':'')+'</div>'});
 var sum=TAGS.filter(function(t){var T=R.tags[t[0]];return T.w>0||T.has}).map(function(t){var T=R.tags[t[0]];return '<span class="nci-beq"><small>'+t[0]+'</small><b>'+(T.has?f1(T.d/100):'No Data')+'</b></span>'}).join('<span class="nci-bop">+</span>');
 h+='<div class="nci-btot">'+sum+'<span class="nci-bop">=</span><span class="nci-beq"><small>Total</small><b>'+(R.score==null?'No Data':f1(R.totd/100))+'</b></span>'+
  (R.score==null?'':'<span class="nci-bop">→</span><span class="nci-beq nci-bscore"><small>Score</small><b>'+R.score+'</b></span>')+'</div>';
 h+='<p class="nci-bfoot"><a href="'+esc(c.s)+'/">'+esc(nm)+' Country Page</a> · Points use the '+(CUSTOM?'weights you set':'weights of the '+VIEW.charAt(0).toUpperCase()+VIEW.slice(1)+' view')+'. Missing data is left out, not counted as zero. <strong>Research, not legal, tax or immigration advice.</strong></p>';
 return h}
var gbx=document.getElementById('nci-gate');if(gbx)gbx.addEventListener('change',function(){GATE=gbx.checked;CUSTOM=CUSTOM||!GATE;render();hash()});
function breakdowns(){if(!BD)return;
 Array.prototype.forEach.call(list.children,function(li){var code=li.getAttribute('data-c'),R=calc(code);if(!R)return;
  TAGS.forEach(function(t){var T=R.tags[t[0]],el=li.querySelector('.nci-seg.s-'+t[1]);if(el)el.style.width=(T.d/100)+'%'});
  var d=li.querySelector('.nci-det');if(d.open){var box=li.querySelector('.nci-bd');box.innerHTML=bdHtml(code,li)}})}
Array.prototype.forEach.call(list.querySelectorAll('.nci-det'),function(d){d.addEventListener('toggle',function(){if(d.open){var li=d.closest('li');li.querySelector('.nci-bd').innerHTML=bdHtml(li.getAttribute('data-c'),li)}})});
parse();
render();
})();
