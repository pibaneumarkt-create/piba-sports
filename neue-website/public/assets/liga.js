(function(){
var f=document.getElementById('ligaform');if(!f)return;
var MAIL='play@pibaneumarkt.de',err=document.getElementById('lerr');
function picked(){return [].slice.call(f.querySelectorAll('input[name=liga]:checked')).map(function(x){return x.value})}
function ok(){var n=f.elements.name.value.trim(),m=f.elements.email.value.trim(),p=picked();
 if(!p.length){err.textContent='Bitte wähle Doppelliga, Einzelliga oder beides aus.';err.hidden=false;return false}
 if(!n||!/^\S+@\S+\.\S+$/.test(m)){err.textContent='Bitte gib Name und eine gültige E-Mail an.';err.hidden=false;return false}
 err.hidden=true;return true}
function text(){return 'Interesse an der Piba-Liga 2027\n\nInteresse an: '+picked().join(', ')+'\n\nName: '+f.elements.name.value+'\nE-Mail: '+f.elements.email.value+'\nTelefon: '+(f.elements.tel.value||'-')+'\nDUPR: '+(f.elements.dupr.value||'-')+'\nNachricht: '+(f.elements.msg.value||'-')}
f.addEventListener('change',function(){err.hidden=true});
f.addEventListener('submit',function(e){e.preventDefault();if(!ok())return;var t=text();
 var a='mailto:'+MAIL+'?subject='+encodeURIComponent('Interesse an der Piba-Liga 2027')+'&body='+encodeURIComponent(t);
 var d=document.getElementById('ldone'),l=document.getElementById('lmail');l.href=a;l.textContent=MAIL;d.hidden=false;
 try{window.location.href=a}catch(x){}});
document.getElementById('lcopy').addEventListener('click',function(){var b=this;try{navigator.clipboard.writeText(text()).then(function(){b.textContent='Kopiert ✓'})}catch(x){}});
})();
