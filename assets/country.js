(function(){
  var tip=document.createElement('div');tip.className='ng-tip';tip.setAttribute('role','tooltip');tip.hidden=true;document.body.appendChild(tip);
  var cur=null;
  function h(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}
  function show(el){
    var t=el.getAttribute('data-th'),l=el.getAttribute('data-tl'),w=el.getAttribute('data-tw'),s=el.getAttribute('data-ts'),u=el.getAttribute('data-tu'),c=el.getAttribute('data-tc');
    var x='<span class="ng-tip-h">'+h(t||'')+'</span>';
    if(l)x+='<span class="ng-tip-s">'+h(l)+'</span>';
    if(w)x+='<span class="ng-tip-s">'+h(w)+'</span>';
    if(s)x+='<span class="ng-tip-s">Source: '+(u?'<a href="'+h(u)+'" target="_blank" rel="noopener">'+h(s)+'</a>':h(s))+(c?(c==='Unchecked'?', unchecked':', checked '+h(c)):'')+'</span>';
    tip.innerHTML=x;tip.hidden=false;cur=el;
    var r=el.getBoundingClientRect(),sx=window.pageXOffset,sy=window.pageYOffset,tw=tip.offsetWidth;
    var left=Math.max(8,Math.min(r.left+sx,sx+document.documentElement.clientWidth-tw-8));
    tip.style.left=left+'px';tip.style.top=(r.bottom+sy+6)+'px';
  }
  function hide(){tip.hidden=true;cur=null}
  var els=document.querySelectorAll('[data-th]');
  Array.prototype.forEach.call(els,function(el){
    el.addEventListener('mouseenter',function(){show(el)});el.addEventListener('mouseleave',function(){if(!tip.matches(':hover'))hide()});
    el.addEventListener('focus',function(){show(el)});el.addEventListener('blur',function(){setTimeout(function(){if(!tip.contains(document.activeElement))hide()},120)});
  });
  tip.addEventListener('mouseleave',hide);
  document.addEventListener('keydown',function(ev){if(ev.key==='Escape')hide()});
})();
