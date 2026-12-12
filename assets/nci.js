(function(){
var D=window.NCI;if(!D)return;
var G=D.g,C=D.c,TH=D.th,FL=D.fl,GATE=true,VW=D.vw,VN=D.vn,VIEW='visit',SORT='',CUSTOM=false;
var POL=G.filter(function(g){return g.t==='Policy Lever'}).map(function(g){return g.k});
var NF={};G.forEach(function(g){NF[g.k]=g.f.length});
var SD=D.sd||{},SL=D.sl||{},MP=D.mp||{};
var W={};function setView(v){VIEW=v;CUSTOM=false;G.forEach(function(g){W[g.k]=+(VW[v][g.k]||0)})}
setView('visit');
function parse(){var h=location.hash.replace(/^#/,'');if(!h)return false;var ok=false;
 h.split('&').forEach(function(p){var kv=p.split('=');if(kv[0]==='v'&&VW[kv[1]]){setView(kv[1]);ok=true}
  if(kv[0]==='s'&&(kv[1]===''||SD[kv[1]]!=null)){SORT=kv[1]||'';ok=true}
  if(kv[0]==='w'&&kv[1]){kv[1].split(',').forEach(function(q){var a=q.split(':');if(a[0]==='gate'){GATE=a[1]!=='0';return}if(a[0] in W&&!isNaN(+a[1])){W[a[0]]=Math.max(0,Math.min(40,+a[1]));CUSTOM=true}});ok=true}});
 return ok}
function score(c){var got=0,av=0,al=0;G.forEach(function(g){var w=W[g.k];if(!w)return;al+=w;var n=0,t=0;g.f.forEach(function(k){var v=c.v[k];if(v==null)return;n++;t+=v});if(!n||n<(MP[g.k]||1))return;av+=w;got+=w*t/n});return {s:av?Math.round(100*got/av):null,cov:al?Math.round(100*av/al):0}}
var tbl=document.getElementById('nci-tbl');var list=document.getElementById('nci-list');var rows={};Array.prototype.forEach.call(list.children,function(tr){rows[tr.getAttribute('data-c')]=tr});
var cols=Array.prototype.slice.call(tbl.querySelectorAll('.f'));
function round1(x){return Math.round(x*10)/10}
function columns(){cols.forEach(function(el){var g=el.getAttribute('data-g');el.classList.toggle('off',!(W[g]>0))});
 Array.prototype.forEach.call(tbl.querySelectorAll('.ng-w'),function(el){var g=el.getAttribute('data-g');el.textContent=round1((W[g]||0)/(NF[g]||1))+' pts'})}
function render(){var R=C.map(function(c){var r=score(c);r.c=c;return r});
 R.forEach(function(r){r.gt=GATE&&r.c.mb!=null&&r.c.mb<FL;r.pv=r.cov<TH});
 if(SORT){var d=SD[SORT]||1;R.sort(function(a,b){var x=a.c.x[SORT],y=b.c.x[SORT];if(x==null&&y==null)return (b.s||0)-(a.s||0);if(x==null)return 1;if(y==null)return -1;return d*(y-x)||((b.s||0)-(a.s||0))})}
 else R.sort(function(a,b){return ((a.gt|0)-(b.gt|0))||((a.pv|0)-(b.pv|0))||((b.s||0)-(a.s||0))});
 R.forEach(function(r,i){var tr=rows[r.c.c];tr.classList.toggle('is-prov',r.pv);tr.classList.toggle('is-gated',r.gt);
  tr.querySelector('.g-rk').textContent=(SORT&&r.c.x[SORT]==null)?'\u2013':(i+1);
  tr.querySelector('.g-sc').textContent=r.s==null?'No Data':r.s;
  tr.querySelector('.g-cn small').textContent=r.c.r+(r.pv?' \u00b7 Provisional':'')+(r.gt?' \u00b7 Below Internet Floor':'');
  list.appendChild(tr)});
 view();columns();
 G.forEach(function(g){var box=document.querySelector('.nci-sl[data-g="'+g.k+'"]');if(!box)return;box.querySelector('input').value=W[g.k];box.querySelector('output').textContent=String(Math.round(W[g.k]*10)/10)});
 var gb=document.getElementById('nci-gate');if(gb)gb.checked=GATE;
 Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){var on=b.getAttribute('data-v')===VIEW;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false')});
 var vn=document.getElementById('nci-vnote');if(vn)vn.textContent=VN[VIEW]+(CUSTOM?' You have changed the weights.':'');
 var pol=isPolicy();Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.toggle('is-on',pol);b.setAttribute('aria-pressed',pol?'true':'false')});
 Array.prototype.forEach.call(tbl.querySelectorAll('.ng-hk'),function(b){var on=(b.getAttribute('data-k')||'')===SORT;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false');var th=b.parentNode;th.setAttribute('aria-sort',on&&SORT?((SD[SORT]||1)>0?'descending':'ascending'):'none')});
 Array.prototype.forEach.call(list.querySelectorAll('td.f'),function(el){el.classList.toggle('is-sort',el.getAttribute('data-k')===SORT)});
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
function hash(){var h='v='+VIEW+(SORT?'&s='+SORT:'');if(CUSTOM||!GATE)h+='&w='+G.map(function(g){return g.k+':'+(Math.round(W[g.k]*100)/100)}).join(',')+(GATE?'':',gate:0');history.replaceState(null,'','#'+h)}
Array.prototype.forEach.call(document.querySelectorAll('.nci-view'),function(b){b.addEventListener('click',function(){setView(b.getAttribute('data-v'));render();hash()})});
Array.prototype.forEach.call(tbl.querySelectorAll('.ng-hk'),function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-k')||'';SORT=(SORT===k)?'':k;render();hash()})});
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
})();
