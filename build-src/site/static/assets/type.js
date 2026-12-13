// DRAFT prototype: switch between three type pairings. Choice persists via localStorage.
(function(){var d=document.documentElement,B=document.querySelectorAll('.typesw button');
var F={newsreader:1,literata:1,fraunces:1};
function mark(t){B.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.type==t?'true':'false')})}
function load(t){if(document.querySelector('link[data-font="'+t+'"]'))return;var u=(window.RC_FONTS||{})[t];if(!u)return;var l=document.createElement('link');l.rel='stylesheet';l.href=u;l.dataset.font=t;document.head.appendChild(l)}
B.forEach(function(b){b.addEventListener('click',function(){var t=b.dataset.type;if(!F[t])return;load(t);d.setAttribute('data-type',t);try{localStorage.setItem('rc-type',t)}catch(x){}mark(t)})});
mark(d.getAttribute('data-type')||'newsreader')})();
