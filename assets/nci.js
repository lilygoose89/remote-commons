(function(){
var D=window.NCI;if(!D)return;
var G=D.g,C=D.c,TH=D.th,FL=D.fl,GATE=true;var POL=G.filter(function(g){return g.t==='Policy Lever'}).map(function(g){return g.k});
var W={};G.forEach(function(g){W[g.k]=g.w});
function parse(){var m=location.hash.match(/w=([^&]+)/);if(!m)return false;var ok=false;m[1].split(',').forEach(function(p){var a=p.split(':');if(a[0]==='gate'){GATE=a[1]!=='0';ok=true;return}if(a[0] in W&&!isNaN(+a[1])){W[a[0]]=Math.max(0,Math.min(40,+a[1]));ok=true}});return ok}
function score(c){var got=0,av=0,al=0,pg=0,pa=0,pl=0;G.forEach(function(g){var w=W[g.k];if(!w)return;var ks=g.f.length?g.f:['_'+g.k];var fw=w/ks.length;ks.forEach(function(k){al+=fw;var isP=POL.indexOf(g.k)>=0;if(isP)pl+=fw;var v=c.v[k];if(v==null)return;av+=fw;got+=fw*v;if(isP){pa+=fw;pg+=fw*v}})});return {s:av?Math.round(100*got/av):null,cov:al?Math.round(100*av/al):0,p:pa?Math.round(100*pg/pa):null}}
var list=document.getElementById('nci-list');var rows={};Array.prototype.forEach.call(list.children,function(li){rows[li.getAttribute('data-c')]=li});
var open={};
function render(){var R=C.map(function(c){var r=score(c);r.c=c;return r});
 R.forEach(function(r){r.gt=GATE&&r.c.mb!=null&&r.c.mb<FL});
 R.sort(function(a,b){return ((a.gt|0)-(b.gt|0))||((a.cov<TH)-(b.cov<TH))||((b.s||0)-(a.s||0))});
 R.forEach(function(r,i){var li=rows[r.c.c];li.classList.toggle('is-prov',r.cov<TH);li.classList.toggle('is-gated',r.gt);
  li.querySelector('.nci-rk').textContent=i+1;
  li.querySelector('.nci-sc').textContent=r.s==null?'No Data Yet':r.s;
  li.querySelector('.nci-cn small').textContent=r.c.r+(r.cov<TH?' · Provisional':'')+(r.gt?' · Below Internet Floor':'');
  list.appendChild(li)});
 view();
 G.forEach(function(g){var box=document.querySelector('.nci-sl[data-g="'+g.k+'"]');box.querySelector('input').value=W[g.k];box.querySelector('output').textContent=String(Math.round(W[g.k]*10)/10)});
 var gb=document.getElementById('nci-gate');if(gb)gb.checked=GATE;
 var pol=POL.every(function(k){return W[k]===G.filter(function(g){return g.k===k})[0].w})&&G.every(function(g){return POL.indexOf(g.k)>=0||W[g.k]===0});
 Array.prototype.forEach.call(document.querySelectorAll('.nci-modes .nci-pre'),function(b){var p=b.getAttribute('data-p');
  if(p==='policy'){b.classList.toggle('is-on',pol);b.setAttribute('aria-pressed',pol?'true':'false')}
  if(p==='survey'){b.hidden=!pol}});
 breakdowns();
}
var q=document.getElementById('nci-q'),reg=document.getElementById('nci-reg'),allb=document.getElementById('nci-all'),cnt=document.getElementById('nci-count'),ALL=false,TOP=20;
function fold(t){return (t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function view(){var t=fold(q&&q.value.trim()),rg=reg?reg.value:'',f=!!(t||rg),n=0,shown=0;
 Array.prototype.forEach.call(list.children,function(li){var ok=(!rg||li.getAttribute('data-r')===rg)&&(!t||fold(li.querySelector('.nci-cn .nci-name').textContent).indexOf(t)>=0);
  if(ok)n++;var on=ok&&(f||ALL||n<=TOP);li.hidden=!on;if(on)shown++});
 if(cnt)cnt.textContent=f?(n+(n===1?' match.':' matches.')):(ALL?'All '+C.length+' countries and territories.':'Top '+TOP+' of '+C.length+' countries and territories.');
 if(allb){allb.hidden=f;allb.textContent=ALL?'Show Top '+TOP:'Show All '+C.length}}
if(q)q.addEventListener('input',view);if(reg)reg.addEventListener('change',view);
if(allb)allb.addEventListener('click',function(){ALL=!ALL;view();if(!ALL)list.scrollIntoView({block:'start'})});
function hash(){history.replaceState(null,'','#w='+G.map(function(g){return g.k+':'+(Math.round(W[g.k]*100)/100)}).join(',')+(GATE?'':',gate:0'))}
function preset(p){GATE=true;G.forEach(function(g){W[g.k]=(p==='policy'&&POL.indexOf(g.k)<0)?0:g.w});
 Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.toggle('is-on',b.getAttribute('data-p')===p)})}
Array.prototype.forEach.call(document.querySelectorAll('.nci-sl input'),function(inp){inp.addEventListener('input',function(){W[inp.closest('.nci-sl').getAttribute('data-g')]=+inp.value;
 Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.remove('is-on')});render();hash()})});
Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.addEventListener('click',function(){var p=b.getAttribute('data-p');
 if(p==='policy'&&b.closest('.nci-modes')&&b.classList.contains('is-on'))p='survey';
 preset(p);render();hash()})});
var msg=document.getElementById('nci-msg');
document.getElementById('nci-copy').addEventListener('click',function(){hash();var u=location.href;
 function done(){msg.textContent='Link copied. It opens the ranking with your priorities.'}
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(done,function(){msg.textContent=u})}else{msg.textContent=u}});
// rev75: Adjust the Weights panel, collapsed by default
var adj=document.getElementById('nci-adj'),wp=document.getElementById('nci-wpanel');
if(adj&&wp)adj.addEventListener('click',function(){var o=wp.hidden;wp.hidden=!o;adj.setAttribute('aria-expanded',o?'true':'false');adj.classList.toggle('is-on',o)});

// rev75: breakdown, raw figures -> Policy Lever / Infrastructure / Given -> total
var BD=null;try{BD=JSON.parse(document.getElementById('nci-bd').textContent)}catch(x){}
var GK={};G.forEach(function(g){g.f.forEach(function(k){GK[k]=g.k})});
var TAGOF={};G.forEach(function(g){TAGOF[g.k]=g.t});
var TAGS=D.tg||[['Policy Lever','p'],['Infrastructure','i'],['Given','g'],['Community','c']];
var NODATA={'Given':['Climate and Nature']};
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]})}
function f1(x){return (Math.round(x*100)/100).toFixed(2)}
function fw(gk){var g=G.filter(function(x){return x.k===gk})[0];if(!g)return 0;return W[gk]/g.f.length}
function tagOfFactor(k){return TAGOF[k]}
function fmtw(w){return (Math.round(w*100)/100).toString()}
function calc(code){var c=BD.c[code];if(!c)return null;var av=0,items=[];
 c.f.forEach(function(r){var w=r.g?fw(r.g):0;var it={r:r,w:w};if(r.g&&w&&!r.nd){av+=w;it.num=w*r.v}items.push(it)});
 // survey groups with no data at all still count in coverage, never in the score
 var res={av:av,items:items,tags:{}};TAGS.forEach(function(t){res.tags[t[0]]={num:0,has:false,w:0}});
 items.forEach(function(it){if(!it.r.g)return;var tg=tagOfFactor(it.r.g);it.tag=tg;res.tags[tg].w+=it.w;if(it.num!=null){it.pts=av?100*it.num/av:0;res.tags[tg].num+=it.pts;res.tags[tg].has=true}});
 var tot=0;TAGS.forEach(function(t){tot+=res.tags[t[0]].num});res.tot=tot;res.score=av?Math.round(tot):null;
 // round displayed points to 1 decimal so the shown figures add up exactly
 var parts=[];items.forEach(function(it){if(it.pts!=null)parts.push(it)});
 var SC=100;var target=Math.round(tot*SC),fl=parts.map(function(it){return Math.floor(it.pts*SC+1e-9)}),rem=target-fl.reduce(function(a,b){return a+b},0);
 var idx=parts.map(function(it,i){return i}).sort(function(a,b){return (parts[b].pts*SC-fl[b])-(parts[a].pts*SC-fl[a])});
 parts.forEach(function(it,i){it.d=fl[i]});for(var j=0;j<rem&&j<idx.length;j++)parts[idx[j]].d++;
 res.tags['Given'].w+=W.nature;
 TAGS.forEach(function(t){res.tags[t[0]].d=0});parts.forEach(function(it){res.tags[it.tag].d+=it.d});res.totd=parts.reduce(function(a,it){return a+it.d},0);
 return res}
function srcHtml(r){return '<a href="'+esc(r.s)+'" rel="noopener">'+esc(r.sn)+'</a> · Checked '+esc(r.c)+(r.u?' · Unverified':'')}
function bdHtml(code,li){var c=BD.c[code],R=calc(code);if(!c||!R)return '';
 var nm=li.querySelector('.nci-name').textContent,h='';
 TAGS.forEach(function(t){var tg=t[0],T=R.tags[tg];
  h+='<div class="nci-bg"><div class="nci-bgh"><h3>'+tg+'</h3><span class="nci-bgw">Weight '+fmtw(T.w)+'</span><span class="nci-bgs">'+(T.has?f1(T.d/100)+' Points':(T.w?'No Data Yet':'Not Scored Yet'))+'</span></div>';
  h+='<div class="nci-bt" role="table"><div class="nci-btr nci-bth" role="row"><span>Factor</span><span>Figure</span><span>Score</span><span>Weight</span><span>Points</span><span>Source</span></div>';
  R.items.forEach(function(it){var r=it.r;var tag=r.tg||(r.g?tagOfFactor(r.g):'Infrastructure');
   if(tag!==tg)return;
   var scored=!!r.g;
   h+='<div class="nci-btr'+(r.nd?' is-nd':'')+'" role="row"><span class="nci-bf" data-l="Factor">'+esc(r.n)+(scored?'':(r.pt?' <small>Part of Community Score</small>':' <small>Not Scored</small>'))+'</span>';
   if(r.nd){h+='<span class="nci-bv" data-l="Figure">No Data Yet</span><span data-l="Score">–</span><span data-l="Weight">'+(scored?fmtw(it.w):'–')+'</span><span data-l="Points">–</span><span class="nci-bs" data-l="Source"></span></div>';return}
   h+='<span class="nci-bv" data-l="Figure">'+esc(r.d)+(r.t?'<small>'+esc(r.t)+'</small>':'')+'</span>';
   h+='<span data-l="Score">'+(scored?Math.round(r.v*100):'–')+'</span><span data-l="Weight">'+(scored?fmtw(it.w):'–')+'</span>';
   h+='<span data-l="Points">'+(scored?(it.d!=null?f1(it.d/100):(it.w?'–':'Not Counted')):'–')+'</span>';
   h+='<span class="nci-bs" data-l="Source">'+srcHtml(r)+'</span></div>'});
  (NODATA[tg]||[]).forEach(function(n){var gk=n==='Climate and Nature'?'nature':'cowork';
   h+='<div class="nci-btr is-nd" role="row"><span class="nci-bf" data-l="Factor">'+esc(n)+'</span><span class="nci-bv" data-l="Figure">No Data Yet</span><span data-l="Score">–</span><span data-l="Weight">'+fmtw(W[gk])+'</span><span data-l="Points">–</span><span class="nci-bs" data-l="Source"></span></div>'});
  h+='</div>'+((T.w>0||T.has)?'<p class="nci-bsub"><span>'+tg+' Subtotal</span><b>'+(T.has?f1(T.d/100):'No Data Yet')+'</b></p>':'')+'</div>'});
 var sum=TAGS.filter(function(t){var T=R.tags[t[0]];return T.w>0||T.has}).map(function(t){var T=R.tags[t[0]];return '<span class="nci-beq"><small>'+t[0]+'</small><b>'+(T.has?f1(T.d/100):'No Data Yet')+'</b></span>'}).join('<span class="nci-bop">+</span>');
 h+='<div class="nci-btot">'+sum+'<span class="nci-bop">=</span><span class="nci-beq"><small>Total</small><b>'+(R.score==null?'No Data Yet':f1(R.totd/100))+'</b></span>'+
  (R.score==null?'':'<span class="nci-bop">→</span><span class="nci-beq nci-bscore"><small>Score</small><b>'+R.score+'</b></span>')+'</div>';
 h+='<p class="nci-bfoot"><a href="'+esc(c.s)+'/">'+esc(nm)+' Country Page</a> · Points use the weights now set'+(isDefault()?' (my default weights)':'')+'. Missing data is left out, not counted as zero. <strong>Research, not legal, tax or immigration advice.</strong></p>';
 return h}
function isDefault(){return G.every(function(g){return W[g.k]===g.w})}
var gbx=document.getElementById('nci-gate');if(gbx)gbx.addEventListener('change',function(){GATE=gbx.checked;render();hash()});
function breakdowns(){if(!BD)return;
 Array.prototype.forEach.call(list.children,function(li){var code=li.getAttribute('data-c'),R=calc(code);if(!R)return;
  TAGS.forEach(function(t){var T=R.tags[t[0]],el=li.querySelector('.nci-seg.s-'+t[1]);if(el)el.style.width=(T.d/100)+'%'});
  var d=li.querySelector('.nci-det');if(d.open){var box=li.querySelector('.nci-bd');box.innerHTML=bdHtml(code,li)}})}
Array.prototype.forEach.call(list.querySelectorAll('.nci-det'),function(d){d.addEventListener('toggle',function(){if(d.open){var li=d.closest('li');li.querySelector('.nci-bd').innerHTML=bdHtml(li.getAttribute('data-c'),li)}})});
if(parse()){Array.prototype.forEach.call(document.querySelectorAll('.nci-pre'),function(b){b.classList.remove('is-on')})}
render();
})();
