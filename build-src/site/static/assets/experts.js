// Progressive enhancement for the expert directory on small screens.
// Without this script, full bios stay visible on the cards.
(function(){
  document.documentElement.classList.add('js');
  var cards=document.querySelectorAll('.grid.experts .person');
  if(!cards.length)return;

  var dialog=document.createElement('dialog');
  dialog.className='expert-dialog';
  dialog.setAttribute('aria-labelledby','expert-dialog-title');
  dialog.innerHTML='<form method="dialog" class="expert-dialog-bar"><button type="submit" class="x expert-dialog-close" aria-label="Close">×</button></form><div class="expert-dialog-body"></div>';
  document.body.appendChild(dialog);

  var lastBtn=null;
  var body=dialog.querySelector('.expert-dialog-body');

  function unlock(){
    document.body.style.overflow='';
    if(lastBtn){lastBtn.focus();lastBtn=null;}
  }

  function openFrom(btn){
    var card=btn.closest('.person');
    if(!card)return;
    lastBtn=btn;
    body.innerHTML='';
    var clone=card.cloneNode(true);
    var extra=clone.querySelector('.details-wrap');
    if(extra)extra.remove();
    var title=clone.querySelector('.ttl');
    if(title)title.id='expert-dialog-title';
    body.appendChild(clone);
    document.body.style.overflow='hidden';
    dialog.showModal();
    var closeBtn=dialog.querySelector('.expert-dialog-close');
    if(closeBtn)closeBtn.focus();
  }

  document.addEventListener('click',function(ev){
    var btn=ev.target.closest('[data-expert-open]');
    if(!btn)return;
    ev.preventDefault();
    openFrom(btn);
  });

  dialog.addEventListener('click',function(ev){
    if(ev.target===dialog)dialog.close();
  });

  dialog.addEventListener('close',unlock);

  if(window.matchMedia){
    var mq=window.matchMedia('(min-width:768px)');
    var onChange=function(ev){if(ev.matches&&dialog.open)dialog.close();};
    if(mq.addEventListener)mq.addEventListener('change',onChange);
    else if(mq.addListener)mq.addListener(onChange);
  }
})();
