(function(){
var D=window.NCI;if(!D)return;
var G=D.g,C=D.c,TH=D.th;var POL=G.filter(function(g){return g.t==='Policy Lever'}).map(function(g){return g.k});
var W={};G.forEach(function(g){W[g.k]=g.w});
function parse(){var m=location.hash.match(/w=([^&]+)/);if(!m)return false;var ok=false;m[1].split(',').forEach(function(p){var a=p.split(':');if(a[0] in W&&!isNaN(+a[1])){W[a[0]]=Math.max(0,Math.min(40,+a[1]));ok=true}});return ok}
function score(c){var got=0,av=0,al=0,pg=0,pa=0,pl=0;G.forEach(function(g){var w=W[g.k];if(!w)return;var ks=g.f.length?g.f:['_'+g.k];var fw=w/ks.length;ks.forEach(function(k){al+=fw;var isP=POL.indexOf(g.k)>=0;if(isP)pl+=fw;var v=c.v[k];if(v==null)return;av+=fw;got+=fw*v;if(isP){pa+=fw;pg+=fw*v}})});return {s:av?Math.round(100*got/av):null,cov:al?Math.round(100*av/al):0,p:pa?Math.round(100*pg/pa):null}}
var list=document.getElementById('nci-list');var rows={};Array.prototype.forEach.call(list.children,function(li){rows[li.getAttribute('data-c')]=li});
function render(){var R=C.map(function(c){var r=score(c);r.c=c;return r});
 R.sort(function(a,b){return ((a.cov<TH)-(b.cov<TH))||((b.s||0)-(a.s||0))});
 R.forEach(function(r,i){var li=rows[r.c.c];li.classList.toggle('is-prov',r.cov<TH);
  li.querySelector('.nci-rk').textContent=i+1;li.querySelector('.nci-fill').style.width=(r.s||0)+'%';
  li.querySelector('.nci-sc').textContent=r.s==null?'–':r.s;
  li.querySelector('.nci-cn small').textContent=r.c.r+(r.cov<TH?' · Provisional':'');
  var m=li.querySelectorAll('.nci-meta span');m[0].textContent='Policy '+(r.p==null?'–':r.p);m[1].textContent=r.cov+'% Sourced';
  list.appendChild(li)});
 view();
 G.forEach(function(g){var box=document.querySelector('.nci-sl[data-g="'+g.k+'"]');box.querySelector('input').value=W[g.k];box.querySelector('output').textContent=W[g.k]});
}
var q=document.getElementById('nci-q'),reg=document.getElementById('nci-reg'),allb=document.getElementById('nci-all'),cnt=document.getElementById('nci-count'),ALL=false,TOP=20;
function fold(t){return (t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function view(){var t=fold(q&&q.value.trim()),rg=reg?reg.value:'',f=!!(t||rg),n=0,shown=0;
 Array.prototype.forEach.call(list.children,function(li){var ok=(!rg||li.getAttribute('data-r')===rg)&&(!t||fold(li.querySelector('.nci-cn a').textContent).indexOf(t)>=0);
  if(ok)n++;var on=ok&&(f||ALL||n<=TOP);li.hidden=!on;if(on)shown++});
 if(cnt)cnt.textContent=f?(n+(n===1?' match.':' matches.')):(ALL?'All '+C.length+' countries and territories.':'Top '+TOP+' of '+C.length+' countries and territories.');
 if(allb){allb.hidden=f;allb.textContent=ALL?'Show Top '+TOP:'Show All '+C.length}}
if(q)q.addEventListener('input',view);if(reg)reg.addEventListener('change',view);
if(allb)allb.addEventListener('click',function(){ALL=!ALL;view();if(!ALL)list.scrollIntoView({block:'start'})});
function hash(){history.replaceState(null,'','#w='+G.map(function(g){return g.k+':'+W[g.k]}).join(','))}
function preset(p){G.forEach(function(g){W[g.k]=(p==='policy'&&POL.indexOf(g.k)<0)?0:g.w});
 Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.toggle('is-on',b.getAttribute('data-p')===p)})}
Array.prototype.forEach.call(document.querySelectorAll('.nci-sl input'),function(inp){inp.addEventListener('input',function(){W[inp.closest('.nci-sl').getAttribute('data-g')]=+inp.value;
 Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.remove('is-on')});render();hash()})});
Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.addEventListener('click',function(){preset(b.getAttribute('data-p'));render();hash()})});
var msg=document.getElementById('nci-msg');
document.getElementById('nci-copy').addEventListener('click',function(){hash();var u=location.href;
 function done(){msg.textContent='Link copied. It opens the ranking with your priorities.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(done,function(){msg.textContent=u})}else{msg.textContent=u}});
if(parse()){Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.remove('is-on')})}
render();
})();
