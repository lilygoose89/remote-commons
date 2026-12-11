// DRAFT preview. Progressive enhancement: the static list in #out works without JS.
(function(){
const D=window.RC_DATA,START=window.RC_START;
const AM={free:'Free',registration:'Free after Sign-Up',paid:'Paid',not_found:'No Copy Found'};
const amchip=d=>!AM[d.access]||d.access==='free'?'':`<span class="am ${d.access}">${AM[d.access]}</span>`;
const AO={free:0,registration:1,paid:2,not_found:3};
TYPEL={'Journal article':'Journal Article','Book':'Book','Book chapter':'Book Chapter','Conference paper':'Conference Paper','Report':'Report','Working paper':'Working Paper','Thesis':'Thesis','Essays & articles':'Essays & Articles'}
const TYPES=['Journal article','Book','Book chapter','Conference paper','Report','Working paper','Thesis','Essays & articles'];
const TOPICS=['Definitions','Typologies','Demographics','Remote Work','Lifestyle','Policy','Visas','Tax','Talent Attraction','Economic Impact','Geoarbitrage','Housing','Tourism','Destination Marketing','Relocation Programs','Coworking & Coliving'];
const MINN=3;// topic and place menus list only values with at least this many works; all stay in the data
const tally=(k)=>{const c={};D.forEach(d=>(d[k]||[]).forEach(v=>c[v]=(c[v]||0)+1));return c};
const TC=tally('topics'),PC=tally('places');
const PLACES=Object.keys(PC).filter(v=>PC[v]>=MINN).sort((a,b)=>a.localeCompare(b));
const YEARS=[...new Set(D.map(d=>d.year).filter(Boolean))].sort().reverse();
const F={access:Object.keys(AM),type:TYPES,topic:TOPICS.filter(t=>TC[t]>=MINN),place:PLACES,year:YEARS},FN={access:'Access',type:'Type',topic:'Topic',place:'Place',year:'Year'};
const MF={topic:'topics',place:'places'};// filters whose field holds a list of values
const S={q:'',access:new Set(),type:new Set(),topic:new Set(),place:new Set(),year:new Set(),sort:'new',dir:1,view:'grid',group:true,open:new Set(),menu:''};
const H=new URLSearchParams(location.hash.slice(1));if(H.get('view'))S.view=H.get('view');
const e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const org=o=>o.replace(/\s*\(.*?\)\s*/g,' ').replace(/,? in collaboration.*$/,'').trim();
const au=a=>{if(!a)return'';const l=a.split(';').map(s=>s.trim().split(' ').pop());return l.length>2?l[0]+' et al.':l.join(' & ')};
const byl=d=>au(d.authors)||org(d.org);
function ok(d,skip){if(S.q&&!(d.title+' '+d.authors+' '+d.org).toLowerCase().includes(S.q.toLowerCase()))return 0;
 for(const f in F){if(f==skip||!S[f].size)continue;if(MF[f]?![...S[f]].some(t=>(d[MF[f]]||[]).includes(t)):!S[f].has(d[f]))return 0}return 1}
const fil=()=>S.q||S.access.size||S.type.size||S.topic.size||S.place.size||S.year.size;
function cmp(a,b){const y=x=>+x.year||0;switch(S.sort){
 case'new':return y(b)-y(a)||a.title.localeCompare(b.title);case'old':return (y(a)||9999)-(y(b)||9999);
 case'title':return a.title.localeCompare(b.title)*S.dir;
 case'access':return ((AO[a.access]??2)-(AO[b.access]??2))*S.dir||y(b)-y(a)}}
function bar(){const fb=Object.keys(F).map(f=>{const n=S[f].size;const it=F[f].map(v=>`<label><input type="checkbox" ${S[f].has(v)?'checked':''} data-f="${f}" data-v="${e(v)}">${e(f=='access'?AM[v]:v)}<span class="n">${D.filter(d=>ok(d,f)&&(MF[f]?(d[MF[f]]||[]).includes(v):d[f]==v)).length}</span></label>`).join('');
  return `<span class="f"><button class="fb ${n?'on':''}" data-menu="${f}" aria-haspopup="true">${FN[f]}${n?' · '+n:''} ▾</button><div class="menu ${S.menu==f?'open':''}">${it}</div></span>`}).join('');
 document.getElementById('bar').innerHTML=`<label class="search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q" type="search" value="${e(S.q)}" placeholder="Search Titles, Authors, Organisations" aria-label="Search the library"></label>${fb}${fil()?'<button class="clr" id="clr">Clear</button>':''}<span class="sp"></span>
 <select id="sort" aria-label="Sort">${[['new','Newest'],['old','Oldest'],['title','A–Z']].map(([v,t])=>`<option value="${v}" ${S.sort==v?'selected':''}>${t}</option>`).join('')}${S.sort=='access'?'<option selected>By access</option>':''}</select>
 <span class="f"><button class="fb" data-menu="opt" aria-label="View options">⋯</button><div class="menu r ${S.menu=='opt'?'open':''}"><label><input type="checkbox" id="grp" ${S.group?'checked':''}>Group Report Series</label></div></span>
 <span class="tg" role="group" aria-label="View"><button class="${S.view=='grid'?'on':''}" data-view="grid">Grid</button><button class="${S.view=='list'?'on':''}" data-view="list">List</button></span>`}
function items(){let rs=D.filter(d=>ok(d)).sort(cmp);if(!fil())rs=rs.filter(d=>!START.includes(d.id));
 if(!S.group||fil())return rs.map(d=>({d}));const o=[],seen=new Set();
 for(const d of rs){if(!d.series){o.push({d});continue}if(seen.has(d.series))continue;seen.add(d.series);const all=D.filter(x=>x.series==d.series).sort((a,b)=>b.year-a.year);o.push({s:d.series,all,d:all[0]})}return o}
const span=all=>{const y=all.map(x=>+x.year).filter(Boolean);return Math.min(...y)+'–'+Math.max(...y)};
const detail=d=>`${d.id}/`;
const isPdf=u=>/\.pdf([?#].*)?$|\/article\/download\/|\/article-pdf\/|frontiersin\.org\/.*\/pdf$/i.test(u||'');
const nt=u=>isPdf(u)?' target="_blank" rel="noopener"':'';
function card(it){const d=it.d;
 if(it.s)return `<a class="card" href="#" data-series="${e(it.s)}"><span class="ty">Report Series</span><span class="ttl">${e(it.s)}</span><div class="sub">${it.all.length} editions · ${span(it.all)}</div><div class="foot">Editions</div></a>`;
 const foot=amchip(d)?`<div class="foot">${amchip(d)}</div>`:'';
 return `<a class="card" href="${detail(d)}"${nt(detail(d))}><span class="ty">${e(TYPEL[d.type]||d.type)}</span><span class="ttl">${e(d.title)}</span><div class="sub">${e(byl(d))}${d.year?' · '+d.year:''}</div>${foot}</a>`}
function row(d){return `<tr><td><a class="t" href="${detail(d)}"${nt(detail(d))}>${e(d.title)}</a><div class="by">${e([au(d.authors),org(d.org)].filter(Boolean).join(' · '))}</div></td><td>${e(d.year||'–')}</td><td class="nw">${amchip(d)}</td><td class="d"><a href="${detail(d)}"${nt(detail(d))}>Details</a></td></tr>`}
function th(k,t){const on=S.sort==k||(k=='year'&&['new','old'].includes(S.sort));const a=on?(k=='year'?(S.sort=='new'?' ↓':' ↑'):(S.dir>0?' ↑':' ↓')):'';return `<th class="${on?'on':''}" data-sort="${k}">${t}${a}</th>`}
function draw(){const its=items(),n=its.reduce((s,i)=>s+(i.s?i.all.length:1),0);let h='';
 const start=document.getElementById('start');if(start)start.hidden=!!fil();
 h+=`<h2 class="allh">${fil()?'Results':'All Other Works'} <span>${n}${fil()?'':' more · '+(D.length-2)+' works plus two books'}</span></h2>`;
 if(!its.length)h+=`<p class="small">Nothing matches. <button class="xs" id="clr2">Clear Filters</button></p>`;
 else if(S.view=='grid')h+=`<div class="grid">${its.map(card).join('')}</div>`;
 else{h+=`<table><thead><tr>${th('title','Title')}${th('year','Year')}${th('access','Access')}<th class="nos"><span class="hm">Record</span></th></tr></thead><tbody>`;
  for(const it of its){if(it.s&&!S.open.has(it.s))h+=`<tr><td><a class="t" href="#" data-series="${e(it.s)}">${e(it.s)}</a><div class="by">${it.all.length} editions · <button class="xs" data-expand="${e(it.s)}">Show All</button></div></td><td class="nw">${span(it.all)}</td><td>${amchip(it.d)}</td><td></td></tr>`;
   else if(it.s)it.all.forEach(d=>h+=row(d));else h+=row(it.d)}
  h+='</tbody></table>'}
 document.getElementById('out').innerHTML=h}
function render(){bar();draw()}
function ps(s){const all=D.filter(x=>x.series==s).sort((a,b)=>b.year-a.year);
 document.getElementById('panel').innerHTML=`<button class="x" id="px" aria-label="Close">×</button><h3>${e(s)}</h3><p class="small">${all.length} editions, newest first</p><ul>${all.map(x=>`<li><span><a href="${detail(x)}">${e(x.title)}</a> <span class="small">${x.year}</span></span><a class="small" href="${detail(x)}">Details</a></li>`).join('')}</ul>`;
 document.body.classList.add('pk')}
const cl=()=>document.body.classList.remove('pk');
document.addEventListener('click',ev=>{const t=ev.target.closest('[data-menu],[data-series],[data-view],[data-sort],[data-expand],#clr,#clr2,#px,.scrim,.menu');
 if(!t){if(S.menu){S.menu='';bar()}return}
 if(t.matches('.menu'))return;
 if(t.dataset.menu){ev.preventDefault();S.menu=S.menu==t.dataset.menu?'':t.dataset.menu;bar();return}
 if(t.dataset.series){ev.preventDefault();ps(t.dataset.series);return}
 if(t.dataset.view){S.view=t.dataset.view;H.set('view',S.view);history.replaceState(null,'','#'+H);render();return}
 if(t.dataset.sort){const k=t.dataset.sort;if(k=='year')S.sort=S.sort=='new'?'old':'new';else{S.dir=S.sort==k?-S.dir:1;S.sort=k}render();return}
 if(t.dataset.expand){S.open.add(t.dataset.expand);render();return}
 if(t.id=='clr'||t.id=='clr2'){S.q='';for(const f in F)S[f].clear();render();return}
 if(t.id=='px'||t.matches('.scrim'))cl()});
document.addEventListener('change',ev=>{const t=ev.target;if(t.dataset.f){const s=S[t.dataset.f];s.has(t.dataset.v)?s.delete(t.dataset.v):s.add(t.dataset.v);render()}
 else if(t.id=='sort'){S.sort=t.value;S.dir=1;render()}else if(t.id=='grp'){S.group=t.checked;render()}});
document.addEventListener('input',ev=>{if(ev.target.id=='q'){S.q=ev.target.value;draw()}});
document.addEventListener('keydown',ev=>{if(ev.key=='Escape'){cl();if(S.menu){S.menu='';bar()}}});
render();
})();
