/* Brief: builds a one-page brief for a country from the numbers already on the page.
   Stateless: nothing is stored or sent. Settings live in the URL hash. Index numbers are read, never edited. */
(function(){
'use strict';
var btn=document.querySelector('[data-bf-code]');if(!btn)return;
var CODE=btn.getAttribute('data-bf-code');
var STAGES=['visit','stay','settle'],SN={visit:'Visit',stay:'Stay',settle:'Settle'};
var MAXD=3,ASKMAX=140,PEERMAX=4;
var B=null,ME=null,BY={},FACTS=[],RECS=[],ROOT=null,E={},loading=false;
var S={stage:'visit',w:{},peers:null,order:[],on:{},asks:['','',''],author:'',anon:false};
var OFF={};

function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function ord(n){var a=n%100,b=n%10;return n+((a>=11&&a<=13)?'th':b===1?'st':b===2?'nd':b===3?'rd':'th')}
function txt(el,sel){var x=el.querySelector(sel);return x?x.textContent.replace(/\s+/g,' ').trim():''}
function num(x){return Math.round(x*10)/10}

/* ---- read what the page already shows (locked wording) ---- */
function scrape(){
  FACTS=[];RECS=[];
  var re=/(\d+(?:\.\d+)?)(?: of 100 points)? in (Visit|Stay|Settle)/g;
  Array.prototype.forEach.call(document.querySelectorAll('#breakdown .cb-cl'),function(cl){
    var rows=[],gn=txt(cl,'.cb-hd h3');
    Array.prototype.forEach.call(cl.querySelectorAll('.cb-r'),function(r){
      var tw=r.getAttribute('data-tw')||'';if(/^One of/i.test(tw))return;
      var pts={},m;re.lastIndex=0;while((m=re.exec(tw)))pts[m[2].toLowerCase()]=+m[1];
      if(!Object.keys(pts).length)return;
      var v=r.querySelector('.cb-v'),em=v&&v.querySelector('em'),b=v&&v.querySelector('b');
      rows.push({label:txt(r,'.cb-l'),val:b?b.textContent.trim():txt(r,'.cb-v'),unit:em?em.textContent.trim():'',rank:txt(r,'.cb-c'),
        pos:parseFloat(r.style.getPropertyValue('--pos')),nd:r.classList.contains('nd')||/^No Data$/i.test(txt(r,'.cb-v')),
        src:r.getAttribute('data-ts')||'',chk:r.getAttribute('data-tc')||'',pts:pts});
    });
    if(rows.length)FACTS.push({name:gn,rows:rows});
  });
  Array.prototype.forEach.call(document.querySelectorAll('.nci-tbar'),function(a){
    var id=(a.getAttribute('href')||'').replace('#plan-','');
    var det=document.getElementById('plan-'+id),today='',model='';
    if(det){Array.prototype.forEach.call(det.querySelectorAll('dl>dt'),function(dt){
      var dd=dt.nextElementSibling;if(!dd)return;
      if(/^Today in /i.test(dt.textContent)){var c=dd.cloneNode(true);Array.prototype.forEach.call(c.querySelectorAll('.small'),function(x){x.remove()});today=c.textContent.replace(/\s+/g,' ').trim();
        var sm=dd.querySelector('.small');today={t:today,s:sm?sm.textContent.replace(/\s+/g,' ').trim():''}}
      if(dt.textContent.trim()==='Model'){var l=dd.querySelector('a');model=l?l.textContent.trim():''}
    })}
    var n=a.querySelector('.nci-bn');var t=n?n.textContent.replace(/^\s*\d+/,'').trim():id;
    RECS.push({id:id,title:t,pri:txt(a,'.nci-bp'),today:today||{t:'',s:''},model:model});
  });
}

/* ---- Index scoring, exactly as the Index weights panel does it (default sub-weights) ---- */
function calc(W){
  var R=B.c.map(function(c){var got=0,av=0,al=0;
    B.g.forEach(function(g){var w=W[g.k]||0;if(!w)return;if(g.k==='flights'&&!g.f.some(function(k){return c.v[k]!=null}))return;al+=w;var n=0,t=0;
      g.f.forEach(function(k){var v=c.v[k];if(v==null)return;n++;t+=v});
      if(!n||n<(B.mp[g.k]||1))return;av+=w;got+=w*t/n});
    return {c:c,s:av?Math.round(100*got/av):null,cov:al?Math.round(100*av/al):0,gt:c.mb!=null&&c.mb<B.fl}});
  R.forEach(function(r){r.pv=r.cov<B.th});
  R.sort(function(a,b){return ((a.gt|0)-(b.gt|0))||((a.pv|0)-(b.pv|0))||((b.s||0)-(a.s||0))});
  var o={};R.forEach(function(r,i){o[r.c.c]={rank:i+1,score:r.s,cov:r.cov,gt:r.gt,pv:r.pv}});return o}
function offW(st){var o={};B.g.forEach(function(g){o[g.k]=+(B.vw[st][g.k]||0)});return o}
function shown(){return B.g.filter(function(g){return B.gl[g.k]})}
function changed(){var o=offW(S.stage);return shown().some(function(g){return Math.abs((S.w[g.k]||0)-(o[g.k]||0))>0.001})}
function suggest(st){
  var s=ME.o[st][1],list=B.c.filter(function(c){return c.c!==CODE});
  function ok(c){return c.o[st][2]>=B.th&&!(c.mb!=null&&c.mb<B.fl)}
  list.sort(function(a,b){var ra=a.r===ME.r?0:1,rb=b.r===ME.r?0:1,oa=ok(a)?0:1,ob=ok(b)?0:1;return (oa-ob)||(ra-rb)||(Math.abs(a.o[st][1]-s)-Math.abs(b.o[st][1]-s))||(a.o[st][0]-b.o[st][0])});
  return list.slice(0,PEERMAX).map(function(c){return c.c})}
function peers(){return S.peers||suggest(S.stage)}

/* ---- permalink ---- */
function toHash(){
  var q=['brief','s='+S.stage];
  if(changed()){var o=offW(S.stage);q.push('w='+shown().filter(function(g){return Math.abs((S.w[g.k]||0)-o[g.k])>0.001}).map(function(g){return g.k+':'+num(S.w[g.k]||0)}).join(','))}
  if(S.peers)q.push('p='+S.peers.join(','));
  var ks=S.order.filter(function(k){return S.on[k]});if(ks.length)q.push('k='+ks.join(','));
  S.asks.forEach(function(a){if(a)q.push('a='+encodeURIComponent(a))});
  if(S.anon)q.push('an=1');else if(S.author)q.push('n='+encodeURIComponent(S.author));
  return '#'+q.join('&')}
function fromHash(){
  var h=location.hash.replace(/^#/,'');if(!/^brief(&|$)/.test(h))return false;
  var P={a:[]};h.split('&').forEach(function(kv){var i=kv.indexOf('=');if(i<0)return;var k=kv.slice(0,i),v=kv.slice(i+1);try{v=decodeURIComponent(v)}catch(e){}if(k==='a')P.a.push(v);else P[k]=v});
  if(STAGES.indexOf(P.s)>=0)S.stage=P.s;
  S.w=offW(S.stage);
  if(P.w)P.w.split(',').forEach(function(p){var a=p.split(':');if(B.gl[a[0]]&&B.vw[S.stage][a[0]]>0){var n=+a[1];if(isFinite(n))S.w[a[0]]=Math.max(0,Math.min(40,n))}});
  if(P.p){var ps=P.p.split(',').filter(function(c){return BY[c]&&c!==CODE}).slice(0,PEERMAX);S.peers=ps}
  var ids=RECS.map(function(r){return r.id}),ks=(P.k||'').split(',').filter(function(k){return ids.indexOf(k)>=0});
  S.on={};ks.forEach(function(k){S.on[k]=true});S.order=ks.concat(ids.filter(function(k){return ks.indexOf(k)<0}));
  S.asks=[0,1,2].map(function(i){return (P.a[i]||'').slice(0,ASKMAX)});
  if(P.an==='1')S.anon=true;else if(P.n)S.author=P.n.slice(0,60);
  return true}
function sync(){try{history.replaceState(null,'',location.pathname+location.search+toHash())}catch(e){}}

/* ---- the one-page sheet ---- */
var BAD=/remote\s*commons\s+(recommends?|endorses?|ranks?|supports?|says|believes)/i;
function authorErr(){var all=[S.author].concat(S.asks).join(' ');return BAD.test(all)?'Remote Commons does not speak in these boxes. Rewrite it as your own words.':''}
function byline(){return S.anon||!S.author.trim()?'Anonymous Author':S.author.trim()}
function sheet(){
  var st=S.stage,ch=changed(),cu=ch?calc(S.w)[CODE]:null,tot=B.c.length;
  var cells=STAGES.map(function(k){var o=ME.o[k],on=k===st,x='';
    var flag=[];if(o[2]<B.th)flag.push('Provisional');if(ME.mb!=null&&ME.mb<B.fl)flag.push('Below Internet Floor');
    if(on&&ch&&cu)x='<span class="bf-aw">Author’s Weights: '+ord(cu.rank)+' of '+tot+' · '+(cu.score==null?'No Data':'Score '+cu.score)+'</span>';
    return '<div class="bf-cell'+(on?' is-on':'')+'"><span class="bf-cn">'+(on?'<i></i>':'')+SN[k]+'<span>Official'+(on?', Selected':'')+'</span></span><span class="bf-r">'+ord(o[0])+'<small>of '+tot+' · Score '+o[1]+' of 100</small></span>'+(flag.length&&on?'<span class="bf-fl">'+esc(flag.join(' · '))+'</span>':'')+x+'</div>'}).join('');
  /* facts that count in this stage */
  var fh='<div class="bf-fg bf-fgh"><span>Group</span><span>Fact</span><span>Value</span><span>Position</span><span>Rank</span><span>Source · Checked</span></div>';
  FACTS.forEach(function(g){var rows=g.rows.filter(function(r){return r.pts[st]>0});
    rows.forEach(function(r,i){
      var bar=r.nd?'<span class="bf-nd">No Data</span>':'<span class="bf-fb"><i style="width:'+(Math.max(0,Math.min(1,r.pos||0))*100).toFixed(1)+'%"></i></span>';
      var sc=r.src?esc(r.src)+' · '+esc(r.chk==='Unchecked'?'Unchecked':r.chk):'—';
      fh+='<div class="bf-fg bf-fr'+(i===0?' is-first':'')+'"><span class="bf-fgrp">'+(i===0?esc(g.name):'')+'</span><span class="bf-fl2">'+esc(r.label)+'</span><span class="bf-fv">'+esc(r.val)+(r.unit&&!r.nd?'<small>'+esc(r.unit)+'</small>':'')+'</span>'+bar+'<span class="bf-fk">'+(r.nd?'':esc(r.rank))+'</span><span class="bf-fs">'+sc+'</span></div>'})});
  /* weights: one compact row of cells */
  var ow=offW(st),sum=0;shown().forEach(function(g){sum+=S.w[g.k]||0});
  var wc=shown().filter(function(g){return ow[g.k]>0}).sort(function(a,b){return ow[b.k]-ow[a.k]}).map(function(g){
    var au=num(S.w[g.k]||0),df=ch&&Math.abs(au-ow[g.k])>0.049;
    return '<div class="bf-wc"><span>'+esc(B.gl[g.k][0])+'</span><b>'+num(ow[g.k])+'</b>'+(df?'<em>→ '+au+'</em>':'')+'</div>'}).join('');
  /* peers */
  var pc=peers(),pcalc=ch?calc(S.w):null;
  var pr='<div class="bf-tr bf-th bf-tp'+(ch?'':' is-one')+'"><span>Country</span><span class="bf-num">Visit</span><span class="bf-num">Stay</span><span class="bf-num">Settle</span>'+(ch?'<span class="bf-num">Author’s</span>':'')+'</div>';
  [CODE].concat(pc).forEach(function(c){var d=BY[c];if(!d)return;
    pr+='<div class="bf-tr bf-tp'+(ch?'':' is-one')+'"><span>'+(c===CODE?'<b>'+esc(d.n)+'</b>':esc(d.n))+'</span>'+STAGES.map(function(k){return '<span class="bf-num'+(k===st?' bf-sel':'')+'">'+ord(d.o[k][0])+'</span>'}).join('')+(ch?'<span class="bf-num">'+ord(pcalc[c].rank)+'</span>':'')+'</div>'});
  /* picks and asks */
  var picks=S.order.filter(function(k){return S.on[k]}).map(function(k){return RECS.filter(function(r){return r.id===k})[0]}).filter(Boolean);
  var ph=picks.length?'<div><p class="bf-h">Picks <span>From Top Changes, Ranked. Wording is locked.</span></p>'+picks.map(function(r,i){
    return '<div class="bf-pk"><span class="bf-pn">'+(i+1)+'</span><div><b>'+esc(r.title)+'</b>'+(r.today.t?'<p>'+esc(r.today.t)+'</p>':'')+'<span class="bf-pm">'+(r.model?'Model: '+esc(r.model)+'. ':'')+esc(r.today.s)+'</span></div></div>'}).join('')+'</div>':'';
  var as=S.asks.filter(function(a){return a.trim()});
  var ah=as.length?'<div class="bf-ask-box"><span class="bf-lab">Author’s Own Asks · Not Remote Commons’ Position</span><ol>'+as.map(function(a){return '<li>'+esc(a.trim())+'</li>'}).join('')+'</ol></div>':'';
  var made=new Date().toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});
  return '<div class="bf-shh"><div><span class="bf-eb">Nomad Countries Index · One-Page Brief</span><h3>'+esc(ME.n)+'<small>'+esc(ME.r)+'</small></h3></div><div class="bf-by"><b>'+esc(byline())+'</b>Made '+made+'</div></div>'
   +'<div><p class="bf-h">Official Ranks <span>Same for everyone. Locked.</span></p><div class="bf-strip">'+cells+'</div></div>'
   +'<div><p class="bf-h">What Counts In '+SN[st]+' <span>Bars run from the worst country (left) to the best (right) among countries with data.</span></p>'+fh+'</div>'
   +'<div><p class="bf-h">Weights <span>Points out of 100 in '+SN[st]+(ch?'. Official, then the author’s where changed. Scores re-scale to 100.':'. Official.')+'</span></p><div class="bf-wrow">'+wc+'</div></div>'
   +'<div class="bf-two"><div><p class="bf-h">Peers <span>'+(S.peers?'Chosen by author':'Suggested by region and score')+'. Official ranks of '+tot+'.</span></p><div class="bf-tbl">'+pr+'</div></div>'+(ph||'<div></div>')+'</div>'
   +ah
   +'<div class="bf-ft"><span><b>Research, not legal, tax or immigration advice.</b> Check official sources before acting. Every figure shows its source and the date I checked it; Unchecked means its source record has no check date.</span><span>Nomad Countries Index (draft), Remote Commons · Data built '+esc(dateOf(B.built))+' · remotecommons.org/index/'+esc(location.pathname.replace(/\/$/,'').split('/').pop())+'/</span></div>'}
function dateOf(iso){var d=new Date(iso+'T00:00:00Z');return isNaN(d)?iso:d.toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})}

/* ---- panel ---- */
function tipFor(el){return el.getAttribute('data-bf-tip')}
function build(){
  ROOT=document.createElement('div');ROOT.className='bf-root';ROOT.setAttribute('role','dialog');ROOT.setAttribute('aria-modal','true');ROOT.setAttribute('aria-label','Brief');
  ROOT.innerHTML='<button type="button" class="bf-scrim" aria-label="Close Brief" tabindex="-1"></button><div class="bf-panel">'
   +'<div class="bf-top"><h2>Brief</h2><div class="bf-fix" id="bf-fix"></div><button type="button" class="bf-x" id="bf-close">Close</button></div>'
   +'<div class="bf-body"><div class="bf-ctl" id="bf-ctl"></div><div class="bf-prev"><div class="bf-prev-bar" id="bf-bar"></div><div class="bf-scaler" id="bf-scaler"><div class="bf-sheet" id="bf-sheet"></div></div></div></div></div>'
   +'<div class="bf-hover" id="bf-hover" hidden></div>';
  document.body.appendChild(ROOT);
  ['fix','close','ctl','bar','scaler','sheet','hover'].forEach(function(k){E[k]=ROOT.querySelector('#bf-'+k)});
  ctl();
  ROOT.querySelector('.bf-scrim').addEventListener('click',close);E.close.addEventListener('click',close);
  document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&document.documentElement.classList.contains('bf-on'))close()});
  window.addEventListener('resize',fit);
  ROOT.addEventListener('mouseover',function(ev){var t=ev.target.closest&&ev.target.closest('[data-bf-tip]');if(t)hov(t);else E.hover.hidden=true});
  ROOT.addEventListener('mouseleave',function(){E.hover.hidden=true});
  ROOT.addEventListener('focusin',function(ev){var t=ev.target.closest&&ev.target.closest('[data-bf-tip]');if(t)hov(t)});
  ROOT.addEventListener('focusout',function(){E.hover.hidden=true});
}
function hov(el){var h=E.hover;h.textContent=tipFor(el);h.hidden=false;var r=el.getBoundingClientRect(),w=h.offsetWidth,hh=h.offsetHeight;
  var l=Math.min(Math.max(8,r.left),innerWidth-w-8),t=r.bottom+6;if(t+hh>innerHeight-8)t=Math.max(8,r.top-hh-6);h.style.left=l+'px';h.style.top=t+'px'}

function secHtml(id,title,sum,body,open){return '<details class="bf-sec" data-s="'+id+'"'+(open?' open':'')+'><summary data-bf-tip="'+esc(SECTIP[id])+'">'+title+'<span class="bf-sm" id="bf-sm-'+id+'">'+esc(sum||'')+'</span></summary><div class="bf-sb" id="bf-sb-'+id+'">'+body+'</div></details>'}
var SECTIP={stage:'Which stage of a nomad’s journey this brief is about. It starts from the stage you are viewing.',weights:'Reorder what matters by changing the weights. The official weights always print beside yours.',peers:'Countries to compare with. Four suggested by region and score; remove or search to change.',picks:'Recommendations the page already lists under Top Changes, Ranked. Tick, then drag to rank. Their wording is locked.',asks:'Up to three short asks in your own words. They print in a box labelled as yours.',author:'Who the brief is from. Anonymous is allowed.',export:'Print to PDF, or copy a link that rebuilds this brief. Nothing is stored.'};
function ctl(){
  E.ctl.innerHTML=secHtml('stage','Stage','','',true)+secHtml('weights','Weights','','')+secHtml('peers','Peers','','')+secHtml('picks','Picks','','')+secHtml('asks','Asks','','')+secHtml('author','Author','','')+secHtml('export','Export','','');
  Array.prototype.forEach.call(E.ctl.querySelectorAll('details.bf-sec'),function(d){d.addEventListener('toggle',function(){if(d.open)Array.prototype.forEach.call(E.ctl.querySelectorAll('details.bf-sec'),function(o){if(o!==d)o.open=false})})});
  fillStage();fillWeights();fillPeers();fillPicks();fillAsks();fillAuthor();fillExport();
}
function sb(id){return ROOT.querySelector('#bf-sb-'+id)}
function sm(id,t){var e=ROOT.querySelector('#bf-sm-'+id);if(e)e.textContent=t}
function fillStage(){
  sb('stage').innerHTML='<div class="bf-seg">'+STAGES.map(function(k){return '<button type="button" data-st="'+k+'" aria-pressed="'+(k===S.stage)+'" data-bf-tip="'+esc(B.vn[k])+'">'+SN[k]+'</button>'}).join('')+'</div><p class="bf-note">Changing the stage resets weights to that stage’s official weights.</p>';
  Array.prototype.forEach.call(sb('stage').querySelectorAll('button'),function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-st');if(k===S.stage)return;S.stage=k;S.w=offW(k);fillStage();fillWeights();fillPeers();refresh()})});
  sm('stage',SN[S.stage])}
function fillWeights(){
  var ow=offW(S.stage),gs=shown().slice().sort(function(a,b){return (ow[b.k]>0)-(ow[a.k]>0)||ow[b.k]-ow[a.k]});
  var h=gs.map(function(g){var off=ow[g.k]>0,tip=B.gl[g.k][1]+(off?'. Official weight in '+SN[S.stage]+': '+num(ow[g.k])+' of 100 points.':'. Not counted in '+SN[S.stage]+'.');
    return '<div class="bf-w'+(off?'':' is-off')+'" data-k="'+g.k+'" data-bf-tip="'+esc(tip)+'"><div class="bf-wl"><span>'+esc(B.gl[g.k][0])+'</span><em>'+(off?'Official '+num(ow[g.k]):'Not Counted')+'</em><b>'+(off?num(S.w[g.k]):'')+'</b></div>'+(off?'<input type="range" min="0" max="40" step="1" value="'+S.w[g.k]+'" aria-label="'+esc(B.gl[g.k][1])+' weight">':'')+'</div>'}).join('');
  sb('weights').innerHTML=h+'<div class="bf-tot"><span id="bf-wt"></span><button type="button" class="bf-link" id="bf-wr">Reset To Official</button></div><p class="bf-note">Scores re-scale to 100 whatever the total. Greyed factors do not count in this stage.</p>';
  Array.prototype.forEach.call(sb('weights').querySelectorAll('.bf-w'),function(row){var inp=row.querySelector('input');if(!inp)return;var k=row.getAttribute('data-k');
    inp.addEventListener('input',function(){S.w[k]=+inp.value;wsum();refresh()})});
  sb('weights').querySelector('#bf-wr').addEventListener('click',function(){S.w=offW(S.stage);fillWeights();refresh()});
  wsum()}
function wsum(){var ow=offW(S.stage),t=0,o=0;shown().forEach(function(g){t+=S.w[g.k]||0;o+=ow[g.k]||0});
  var e=sb('weights').querySelector('#bf-wt');if(e)e.textContent='Total '+num(t)+' · Official '+num(o);
  Array.prototype.forEach.call(sb('weights').querySelectorAll('.bf-w'),function(row){var k=row.getAttribute('data-k'),b=row.querySelector('b');if(row.classList.contains('is-off'))return;b.textContent=num(S.w[k]);row.classList.toggle('is-chg',Math.abs((S.w[k]||0)-ow[k])>0.001)});
  sm('weights',changed()?'Author’s':'Official')}
function fillPeers(){
  var pc=peers(),h=pc.map(function(c){var d=BY[c];return '<div class="bf-li"><span>'+esc(d.n)+'<small>'+esc(d.r)+' · '+SN[S.stage]+' '+ord(d.o[S.stage][0])+' of '+B.c.length+'</small></span><button type="button" class="bf-ic" data-rm="'+c+'" aria-label="Remove '+esc(d.n)+'" data-bf-tip="Remove">×</button></div>'}).join('');
  sb('peers').innerHTML=(S.peers?'<div class="bf-row2"><span class="bf-tag">Chosen By Author</span><button type="button" class="bf-link" id="bf-pr">Use Suggested</button></div>':'<p class="bf-note">Suggested by region and score.</p>')+h
   +(pc.length<PEERMAX?'<input class="bf-in" id="bf-ps" type="search" placeholder="Search to add a country" autocomplete="off" aria-label="Search to add a peer"><div class="bf-res" id="bf-pres" hidden></div>':'<p class="bf-note">Four peers is the maximum.</p>');
  Array.prototype.forEach.call(sb('peers').querySelectorAll('[data-rm]'),function(b){b.addEventListener('click',function(){S.peers=peers().filter(function(c){return c!==b.getAttribute('data-rm')});fillPeers();refresh()})});
  var pr=sb('peers').querySelector('#bf-pr');if(pr)pr.addEventListener('click',function(){S.peers=null;fillPeers();refresh()});
  var ps=sb('peers').querySelector('#bf-ps');
  if(ps)ps.addEventListener('input',function(){var q=ps.value.trim().toLowerCase(),res=sb('peers').querySelector('#bf-pres'),cur=peers();
    var m=q?B.c.filter(function(c){return c.c!==CODE&&cur.indexOf(c.c)<0&&c.n.toLowerCase().indexOf(q)>=0}).slice(0,6):[];
    res.hidden=!m.length;res.innerHTML=m.map(function(c){return '<button type="button" data-add="'+c.c+'">'+esc(c.n)+' <small>'+esc(c.r)+'</small></button>'}).join('');
    Array.prototype.forEach.call(res.querySelectorAll('[data-add]'),function(b){b.addEventListener('click',function(){S.peers=peers().concat([b.getAttribute('data-add')]).slice(0,PEERMAX);fillPeers();refresh()})})});
  sm('peers',S.peers?'Chosen':'Suggested')}
function fillPicks(){
  if(!RECS.length){sb('picks').innerHTML='<p class="bf-note">This page lists no recommendations under Top Changes, Ranked.</p>';sm('picks','None');return}
  var ids=RECS.map(function(r){return r.id});if(!S.order.length)S.order=ids.slice();
  sb('picks').innerHTML='<p class="bf-note">Tick to include. Drag to rank. The wording is locked.</p><div class="bf-picks" id="bf-pl">'+S.order.map(function(k){var r=RECS.filter(function(x){return x.id===k})[0];if(!r)return '';
    var tip=r.title+'. '+(r.today.t||'')+(r.today.s?' '+r.today.s:'');
    return '<div class="bf-pick" draggable="true" data-k="'+k+'" data-bf-tip="'+esc(tip)+'"><input type="checkbox" '+(S.on[k]?'checked':'')+' aria-label="Include '+esc(r.title)+'"><span>'+esc(r.title)+'</span><span><button type="button" class="bf-ic" data-mv="-1" aria-label="Move up">↑</button> <button type="button" class="bf-ic" data-mv="1" aria-label="Move down">↓</button></span></div>'}).join('')+'</div>';
  var list=sb('picks').querySelector('#bf-pl'),drag=null;
  Array.prototype.forEach.call(list.querySelectorAll('.bf-pick'),function(el){var k=el.getAttribute('data-k');
    el.querySelector('input').addEventListener('change',function(ev){S.on[k]=ev.target.checked;picksum();refresh()});
    Array.prototype.forEach.call(el.querySelectorAll('[data-mv]'),function(b){b.addEventListener('click',function(){var d=+b.getAttribute('data-mv'),i=S.order.indexOf(k),j=i+d;if(j<0||j>=S.order.length)return;S.order.splice(i,1);S.order.splice(j,0,k);fillPicks();refresh()})});
    el.addEventListener('dragstart',function(ev){drag=k;el.classList.add('is-drag');ev.dataTransfer.effectAllowed='move';try{ev.dataTransfer.setData('text/plain',k)}catch(e){}});
    el.addEventListener('dragend',function(){drag=null;el.classList.remove('is-drag');Array.prototype.forEach.call(list.children,function(c){c.classList.remove('is-over')})});
    el.addEventListener('dragover',function(ev){if(drag){ev.preventDefault();Array.prototype.forEach.call(list.children,function(c){c.classList.toggle('is-over',c===el&&c.getAttribute('data-k')!==drag)})}});
    el.addEventListener('drop',function(ev){ev.preventDefault();if(!drag||drag===k)return;var i=S.order.indexOf(drag);S.order.splice(i,1);S.order.splice(S.order.indexOf(k),0,drag);fillPicks();refresh()})});
  picksum()}
function picksum(){var n=Object.keys(S.on).filter(function(k){return S.on[k]}).length;sm('picks',n?n+' Picked':'None')}
function fillAsks(){
  sb('asks').innerHTML='<div class="bf-box"><b>Author’s Own Asks. Not Remote Commons’ Position.</b>'+[0,1,2].map(function(i){return '<label class="bf-ask"><textarea class="bf-in" rows="2" maxlength="'+ASKMAX+'" data-i="'+i+'" placeholder="Ask '+(i+1)+'" aria-label="Ask '+(i+1)+'">'+esc(S.asks[i])+'</textarea><span id="bf-ac'+i+'">'+S.asks[i].length+'/'+ASKMAX+'</span></label>'}).join('')+'</div><p class="bf-err" id="bf-aerr" hidden></p>';
  Array.prototype.forEach.call(sb('asks').querySelectorAll('textarea'),function(t){t.addEventListener('input',function(){var i=+t.getAttribute('data-i');S.asks[i]=t.value;sb('asks').querySelector('#bf-ac'+i).textContent=t.value.length+'/'+ASKMAX;refresh()})});
  asksum()}
function asksum(){var n=S.asks.filter(function(a){return a.trim()}).length;sm('asks',n?n+' Written':'None')}
function fillAuthor(){
  sb('author').innerHTML='<input class="bf-in" id="bf-an" type="text" maxlength="60" placeholder="Name or organisation" value="'+esc(S.author)+'" aria-label="Name or organisation"'+(S.anon?' disabled':'')+'><label class="bf-chk"><input type="checkbox" id="bf-anon" '+(S.anon?'checked':'')+'> Anonymous</label><p class="bf-note">Prints as “Anonymous Author”.</p><p class="bf-err" id="bf-nerr" hidden></p>';
  var inp=sb('author').querySelector('#bf-an'),cb=sb('author').querySelector('#bf-anon');
  inp.addEventListener('input',function(){S.author=inp.value;refresh()});
  cb.addEventListener('change',function(){S.anon=cb.checked;inp.disabled=S.anon;refresh()});authsum()}
function authsum(){sm('author',byline()==='Anonymous Author'?'Anonymous':'Named')}
function fillExport(){
  sb('export').innerHTML='<div class="bf-row2"><button type="button" class="bf-btn is-solid" id="bf-print" data-bf-tip="Opens your print dialog. Choose Save as PDF.">Print To PDF</button><button type="button" class="bf-btn" id="bf-link" data-bf-tip="Copies a link that rebuilds this brief from the live Index numbers.">Copy Permalink</button></div><p class="bf-note" id="bf-exs">Nothing is stored or sent. The link carries your settings.</p>';
  sb('export').querySelector('#bf-print').addEventListener('click',function(){if(authorErr())return;window.print()});
  sb('export').querySelector('#bf-link').addEventListener('click',function(){sync();var u=location.href,s=sb('export').querySelector('#bf-exs');
    function ok(){s.textContent='Link copied.'}function no(){s.textContent='Copy this address from the browser bar: '+u}
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(ok,no);else no()});
  sm('export','')}

function fit(){if(!E.scaler)return;var pv=E.scaler.parentNode,w=pv.clientWidth-parseFloat(getComputedStyle(pv).paddingLeft)*2;
  var sw=E.sheet.offsetWidth||794,sc=Math.min(1,w/sw);E.scaler.style.setProperty('--sw',sw);E.scaler.style.setProperty('--shh',E.sheet.offsetHeight||1123);E.scaler.style.setProperty('--sc',sc)}
function refresh(){
  var err=authorErr();
  ['aerr','nerr'].forEach(function(id){var e=ROOT.querySelector('#bf-'+id);if(e){e.hidden=!err;e.textContent=err}});
  var st=S.stage,o=ME.o[st],ch=changed(),cu=ch?calc(S.w)[CODE]:null;
  E.fix.innerHTML='<i class="bf-sq"></i><span>Official</span><b>'+ord(o[0])+' of '+B.c.length+'</b><span>'+SN[st]+' · Score '+o[1]+' of 100</span>'+(ch&&cu?'<span class="bf-cu">Author’s Weights: '+ord(cu.rank)+' of '+B.c.length+'</span>':'');
  if(err){E.sheet.innerHTML='<p class="bf-over">'+esc(err)+'</p>'}else E.sheet.innerHTML=sheet();
  var over=!err&&E.sheet.scrollHeight>E.sheet.clientHeight+1;
  E.bar.innerHTML=over?'<span class="bf-over">Over One Page. Remove a pick or shorten an ask.</span>':'<span><b>Live Preview</b> · One A4 Page</span>';
  fit();asksum();authsum();sync()}

function open(){
  if(!B){if(loading)return;loading=true;
    fetch('../brief-data.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){B=d;init();open()}).catch(function(){loading=false;alert('The Brief could not load its data.')});return}
  document.documentElement.classList.add('bf-on');E.close.focus();refresh()}
function close(){document.documentElement.classList.remove('bf-on');E.hover.hidden=true;btn.focus();try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}}
function init(){
  B.c.forEach(function(c){BY[c.c]=c});ME=BY[CODE];loading=false;
  scrape();
  var hv=(location.hash.match(/(?:^#|&)v=(visit|stay|settle)/)||[])[1];
  S.stage=hv||'visit';S.w=offW(S.stage);S.order=RECS.map(function(r){return r.id});
  fromHash();build()}
btn.addEventListener('click',open);
/* the hover box for the button needs the panel's tip element, so make one for the page itself */
(function(){var t=document.createElement('div');t.className='bf-hover';t.hidden=true;t.id='bf-page-hover';document.body.appendChild(t);
  btn.addEventListener('mouseenter',function(){t.textContent=tipFor(btn);t.hidden=false;var r=btn.getBoundingClientRect();t.style.left=Math.max(8,Math.min(r.left,innerWidth-t.offsetWidth-8))+'px';t.style.top=(r.bottom+6)+'px'});
  btn.addEventListener('mouseleave',function(){t.hidden=true});btn.addEventListener('click',function(){t.hidden=true})})();
if(/^#brief(&|$)/.test(location.hash))open();
})();
