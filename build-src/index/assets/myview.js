(function(){
var V=window.NCIV,root=document.getElementById('sv-body');if(!V||!root)return;
var CONVEX='https://calm-hare-950.convex.cloud',id=location.hash.replace(/^#/,'');
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function call(kind,path){return fetch(CONVEX+'/api/'+kind,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({path:path,args:{id:id},format:'json'})}).then(function(r){return r.json()}).then(function(j){if(j.status!=='success')throw new Error('x');return j.value})}
function vname(v){return v.charAt(0).toUpperCase()+v.slice(1)}
function num(x){return (Math.round(x*10)/10).toFixed(1)}
function dl(x){if(Math.abs(x)<0.05)return '0.0';return (x>0?'+':'\u2212')+Math.abs(Math.round(x*10)/10).toFixed(1)}
function msg(t){root.innerHTML='<p class="sv-note">'+esc(t)+'</p>'}
if(!id)return msg('This page opens from a saved view. Set your own weights on the Index and save them to get yours.');
Promise.all([call('query','views:get'),call('query','views:compare')]).then(function(r){var d=r[0],c=r[1];
 if(!d)return msg('I cannot find that view. The link may be mistyped.');
 var vn=vname(d.view),saved=new Date(d.createdAt);
 document.getElementById('sv-title').textContent=d.first+'\u2019s View';
 document.title=d.first+'\u2019s View · Nomad Countries Index · Remote Commons';
 document.getElementById('sv-sub').textContent='Started from the '+vn+' weights. Saved '+saved.toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'})+'. Countries ranked on the Index as of '+d.asOf+'.';
 var oth=c&&c.avg?c.avg:null,mx=0;
 V.g.forEach(function(g){mx=Math.max(mx,d.weights[g.k]||0,d.defaults[g.k]||0,oth?(oth[g.k]||0):0)});
 var h='';
 if(!oth)h+='<p class="sv-note"><b>Not enough saved views yet.</b> I show the average of other people\u2019s weights once at least '+c.min+' other people have saved a view. So far '+c.n+' '+(c.n===1?'has':'have')+'.</p>';
 else h+='<p class="sv-note">Others\u2019 average is taken over '+c.n+' other people, each person\u2019s latest saved view, scaled to total 100.</p>';
 h+='<div class="sv-scroll"><table class="sv-tbl"><thead><tr><th scope="col">Factor</th><th scope="col" class="n">This View</th><th scope="col" class="n">'+vn+' Default</th><th scope="col" class="n">Difference</th><th scope="col" class="n">Others\u2019 Average</th><th scope="col" class="n">Difference</th></tr></thead><tbody>';
 var last='';
 V.g.forEach(function(g){if(g.t!==last){last=g.t;h+='<tr class="grp"><td colspan="6">'+esc(g.t)+'</td></tr>'}
  var w=d.weights[g.k]||0,df=d.defaults[g.k]||0,o=oth?(oth[g.k]||0):null;
  h+='<tr><th scope="row">'+esc(g.n)+'</th><td class="n" data-l="This View"><span class="sv-w"><span class="sv-v">'+num(w)+'</span><span class="sv-bar" style="--v:'+(mx?100*w/mx:0)+'"></span></span></td><td class="n" data-l="'+vn+' Default">'+num(df)+'</td><td class="n sv-d" data-l="Difference">'+dl(w-df)+'</td><td class="n" data-l="Others’ Average">'+(o==null?'\u2014':num(o))+'</td><td class="n sv-d" data-l="Difference">'+(o==null?'\u2014':dl(w-o))+'</td></tr>'});
 h+='</tbody></table></div>';
 var pos={};d.defaultTop.forEach(function(r,i){pos[r.n]=i});
 function name(n){var s=V.slugs[n];return s?'<a href="../'+esc(s)+'/">'+esc(n)+'</a>':esc(n)}
 h+='<div class="sv-lists"><div><h2>Top Countries With This View</h2><ol>'+d.top.map(function(r,i){var p=pos[r.n],m=p==null?'New':(p===i?'\u2013':(p>i?'\u25b2 '+(p-i):'\u25bc '+(i-p)));return '<li><span class="r">'+(i+1)+'</span><span class="c">'+name(r.n)+'</span><span class="s">'+num(r.s)+'</span><span class="m" title="Position against the '+vn+' default top ten">'+m+'</span></li>'}).join('')+'</ol></div>'
  +'<div><h2>Top Countries With The '+vn+' Default</h2><ol>'+d.defaultTop.map(function(r,i){return '<li><span class="r">'+(i+1)+'</span><span class="c">'+name(r.n)+'</span><span class="s">'+num(r.s)+'</span></li>'}).join('')+'</ol></div></div>';
 var url=location.href;
 h+='<div class="sv-share"><h2>Share This View</h2><p>Anyone with this link sees these weights and your first name, and nothing else.</p><div class="sv-copy"><input type="text" readonly value="'+esc(url)+'" aria-label="Personal link" id="sv-url"><button type="button" class="btn" id="sv-cp">Copy Link</button></div><p class="small" id="sv-cpm" aria-live="polite"></p>'
  +'<p><a class="btn2" href="../#'+esc(d.hash)+'">Open These Weights in the Index</a></p></div>';
 root.innerHTML=h;
 document.getElementById('sv-cp').addEventListener('click',function(){var m=document.getElementById('sv-cpm'),u=document.getElementById('sv-url');function ok(){m.textContent='Link copied.'}if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(ok,function(){u.select();m.textContent='Press copy on the selected link.'});else{u.select();m.textContent='Press copy on the selected link.'}});
}).catch(function(){msg('I could not load this view right now. Please try again in a moment.')});
})();
