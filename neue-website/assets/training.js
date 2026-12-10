(function(){
var f=document.getElementById('wizard');if(!f)return;
var steps=[].slice.call(f.querySelectorAll('.wstep')),i=0,N=steps.length;
var back=document.getElementById('wback'),next=document.getElementById('wnext'),send=document.getElementById('wsend'),err=document.getElementById('werr');
var MAIL='pibaneumarkt@gmail.com';
function show(n){i=n;steps.forEach(function(s,k){s.hidden=k!==n});
 document.getElementById('wstep').textContent='Schritt '+(n+1)+' von '+N;document.getElementById('wbar').style.width=((n+1)/N*100)+'%';
 back.hidden=n===0;next.hidden=n===N-1;send.hidden=n!==N-1;err.hidden=true;
 var t=steps[n].querySelector('legend');if(t){t.setAttribute('tabindex','-1');}}
function ok(){var s=steps[i];if(i<N-1){if(!s.querySelector('input:checked')){err.textContent='Bitte wähle eine Option aus.';err.hidden=false;return false}}
 else{var n=f.elements.name.value.trim(),m=f.elements.email.value.trim();if(!n||!/^\S+@\S+\.\S+$/.test(m)){err.textContent='Bitte gib Name und eine gültige E-Mail an.';err.hidden=false;return false}}
 err.hidden=true;return true}
next.addEventListener('click',function(){if(ok())show(i+1)});
back.addEventListener('click',function(){show(i-1)});
f.addEventListener('change',function(e){if(e.target.type==='radio'&&i<N-1){err.hidden=true}});
function text(){var g=function(n){var r=f.querySelector('input[name='+n+']:checked');return r?r.value:'-'};
 return 'Trainingsanfrage Piba Neumarkt\n\nSpiellevel: '+g('level')+'\nWer trainiert: '+g('wer')+'\nZiel: '+g('ziel')+'\nWunschzeit: '+g('zeit')+'\n\nName: '+f.elements.name.value+'\nE-Mail: '+f.elements.email.value+'\nTelefon: '+(f.elements.tel.value||'-')+'\nNachricht: '+(f.elements.msg.value||'-')}
f.addEventListener('submit',function(e){e.preventDefault();if(!ok())return;var t=text();
 var a='mailto:'+MAIL+'?subject='+encodeURIComponent('Trainingsanfrage')+'&body='+encodeURIComponent(t);
 var d=document.getElementById('wdone'),l=document.getElementById('wmail');l.href=a;l.textContent=MAIL;d.hidden=false;
 try{window.location.href=a}catch(x){}});
document.getElementById('wcopy').addEventListener('click',function(){var b=this;try{navigator.clipboard.writeText(text()).then(function(){b.textContent='Kopiert ✓'})}catch(x){}});
})();
