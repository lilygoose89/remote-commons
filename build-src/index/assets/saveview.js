(function(){
var D=window.NCI,API=window.NCIAPI,box=document.getElementById('nci-save');if(!D||!API||!box)return;
var CONVEX='https://calm-hare-950.convex.cloud';
var G=D.g,GN={};G.forEach(function(g){GN[g.k]=g.n});
var form=document.getElementById('sv-form'),errEl=document.getElementById('sv-err'),btn=document.getElementById('sv-go');
function norm(o){var t=0,r={};G.forEach(function(g){t+=+o[g.k]||0});G.forEach(function(g){r[g.k]=t>0?Math.round(1000*(+o[g.k]||0)/t)/10:0});return r}
function names(a){return a.map(function(r){return r.n})}
function list(a){if(a.length<2)return a.join('');return a.slice(0,-1).join(', ')+' and '+a[a.length-1]}
function vname(v){return v.charAt(0).toUpperCase()+v.slice(1)}
function update(){var st=API.state();if(!st.custom){box.hidden=true;return}
 var mine=API.mine(10),base=API.base(10),m3=names(mine.slice(0,3)),b3=names(base.slice(0,3));
 var w=norm(st.w),d=norm(D.vw[st.view]),sh=G.map(function(g){return {k:g.k,x:w[g.k]-d[g.k]}}).filter(function(r){return Math.abs(r.x)>=1}).sort(function(a,b){return Math.abs(b.x)-Math.abs(a.x)}).slice(0,3);
 document.getElementById('sv-top').textContent=list(m3);
 var same=m3.join('|')===b3.join('|');
 document.getElementById('sv-vs').textContent=same?'That is the same top three as the '+vname(st.view)+' default, so the difference is in the order further down.':'The '+vname(st.view)+' default puts '+list(b3)+' on top.';
 var ul=document.getElementById('sv-shifts');ul.textContent='';
 sh.forEach(function(r){var li=document.createElement('li');var b=document.createElement('b');b.textContent=(r.x>0?'+':'\u2212')+Math.abs(Math.round(r.x*10)/10).toFixed(1);li.appendChild(b);li.appendChild(document.createTextNode(' '+GN[r.k]));ul.appendChild(li)});
 ul.hidden=!sh.length;fill('sv-l-mine',mine.slice(0,5));fill('sv-l-base',base.slice(0,5));box.hidden=false}
function fill(id,a){var ol=document.getElementById(id);ol.textContent='';a.forEach(function(r){var li=document.createElement('li');var s=document.createElement('span');s.textContent=r.n;var b=document.createElement('b');b.textContent=String(Math.round(r.s*10)/10);li.appendChild(s);li.appendChild(b);ol.appendChild(li)})}
var tm=0;function later(){clearTimeout(tm);tm=setTimeout(update,250)}
document.addEventListener('input',later);document.addEventListener('click',later);
function fail(t){errEl.textContent=t;btn.disabled=false;btn.textContent='Save Your View and See How You Compare'}
form.addEventListener('submit',function(ev){ev.preventDefault();errEl.textContent='';
 var name=form.elements.name.value.trim(),email=form.elements.email.value.trim();
 if(!name)return fail('Please add your name.');if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email))return fail('Please add a valid email.');
 var st=API.state();btn.disabled=true;btn.textContent='Saving\u2026';
 var h=location.hash.replace(/^#/,'');if(h.length>800||!/^[A-Za-z0-9_:=,&.\-]*$/.test(h))h='v='+st.view;
 var args={name:name,email:email,view:st.view,weights:norm(st.w),defaults:norm(D.vw[st.view]),top:API.mine(10),defaultTop:API.base(10),hash:h,asOf:new Date().toISOString().slice(0,10)};
 fetch(CONVEX+'/api/mutation',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({path:'views:save',args:args,format:'json'})})
  .then(function(r){return r.json()}).then(function(j){if(j.status==='success'&&j.value){location.href='my-view/#'+j.value}else{fail((j.errorMessage||'').indexOf('valid email')>=0?'Please add a valid email.':'I could not save that. Please try again in a moment.')}})
  .catch(function(){fail('I could not reach the server. Please try again in a moment.')})});
update();
})();
