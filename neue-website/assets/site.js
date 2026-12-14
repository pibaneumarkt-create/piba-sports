(function(){
var b=document.querySelector('.burger'),m=document.querySelector('.menu');
if(b){b.addEventListener('click',function(){var o=m.classList.toggle('open');b.setAttribute('aria-expanded',o)})}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});
document.querySelectorAll('.reveal').forEach(function(el){io.observe(el)});
})();
document.querySelectorAll('.video[data-yt]').forEach(function(v){var b=v.querySelector('.vplay');if(!b)return;
 b.addEventListener('click',function(){var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+v.dataset.yt+'?autoplay=1&rel=0';
 f.title='Pickleball-Regeln einfach erklärt';f.referrerPolicy='strict-origin-when-cross-origin';f.allow='accelerometer; autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;v.innerHTML='';v.appendChild(f)})});

document.querySelectorAll('.ddbtn').forEach(function(b){var d=b.parentNode;
 b.addEventListener('click',function(ev){ev.stopPropagation();var o=d.classList.toggle('open');b.setAttribute('aria-expanded',o)});
 document.addEventListener('click',function(){d.classList.remove('open');b.setAttribute('aria-expanded','false')});
 d.addEventListener('keydown',function(ev){if(ev.key==='Escape'){d.classList.remove('open');b.focus()}})});

(function(){
var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion:reduce)').matches;
document.querySelectorAll('.ba').forEach(function(f){
 var inp=f.querySelector('input');if(!inp)return;
 var touched=false;
 function set(v){f.style.setProperty('--pos',v+'%')}
 inp.addEventListener('input',function(){touched=true;set(inp.value)});
 if(reduce||!('IntersectionObserver' in window))return;
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting||touched)return;io.disconnect();
  var t0=null,from=88,to=50;
  function step(t){if(touched)return;if(!t0)t0=t;var p=Math.min(1,(t-t0)/1400),v=from+(to-from)*(1-Math.pow(1-p,3));inp.value=v;set(v);if(p<1)requestAnimationFrame(step)}
  set(from);setTimeout(function(){requestAnimationFrame(step)},350)})},{threshold:.55});
 io.observe(f);
});
})();
