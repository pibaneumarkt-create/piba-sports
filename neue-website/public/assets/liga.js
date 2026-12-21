(function(){
var f=document.getElementById('ligaform');if(!f)return;
var EP=f.getAttribute('data-endpoint')||'',MAIL='play@pibaneumarkt.de',err=document.getElementById('lerr');
function picked(){return [].slice.call(f.querySelectorAll('input[name=liga]:checked')).map(function(x){return x.value})}
function val(n){var e=f.elements[n];return e?e.value.trim():''}
function ok(){var n=val('name'),m=val('email'),p=picked();
 if(!p.length){err.textContent='Bitte wähle Doppelliga, Einzelliga oder beides aus.';err.hidden=false;return false}
 if(!n||!/^\S+@\S+\.\S+$/.test(m)){err.textContent='Bitte gib Name und eine gültige E-Mail an.';err.hidden=false;return false}
 if(EP&&!f.elements.consent.checked){err.textContent='Bitte stimme zu, dass wir deine Angaben speichern dürfen.';err.hidden=false;return false}
 err.hidden=true;return true}
function text(){return 'Interesse an der Piba-Liga 2027\n\nInteresse an: '+picked().join(', ')+'\n\nName: '+val('name')+'\nE-Mail: '+val('email')+'\nTelefon: '+(val('tel')||'-')+'\nDUPR: '+(val('dupr')||'-')+'\nNachricht: '+(val('msg')||'-')}
f.addEventListener('change',function(){err.hidden=true});

if(EP){
 /* Neu: Angaben werden direkt gespeichert, kein E-Mail-Programm nötig */
 var btn=document.getElementById('lbtn'),done=document.getElementById('ldone'),fail=document.getElementById('lfail');
 function showDone(){f.querySelectorAll('.opts,.fields,label,.wsub,.wnav').forEach(function(x){x.style.display='none'});err.hidden=true;fail.hidden=true;done.hidden=false;done.scrollIntoView({behavior:'smooth',block:'center'})}
 function showFail(){btn.disabled=false;btn.textContent='Ich bin dabei';fail.hidden=false}
 f.addEventListener('submit',function(e){e.preventDefault();if(!ok())return;
  if(val('website')){showDone();return} /* Spam-Falle: unsichtbares Feld gefüllt */
  btn.disabled=true;btn.textContent='Wird gesendet …';
  if(EP==='vorschau'){setTimeout(showDone,700);return} /* nur lokale Vorschau, nichts wird gesendet */
  var body=JSON.stringify({liga:picked().join(', '),name:val('name'),email:val('email'),tel:val('tel'),dupr:val('dupr'),partner:val('partner'),msg:val('msg'),consent:true,seite:location.href});
  fetch(EP,{method:'POST',mode:'no-cors',headers:{'Content-Type':'text/plain;charset=utf-8'},body:body}).then(showDone).catch(showFail)});
 return;
}

/* Bisher: öffnet das E-Mail-Programm mit vorbereiteter Nachricht */
f.addEventListener('submit',function(e){e.preventDefault();if(!ok())return;var t=text();
 var a='mailto:'+MAIL+'?subject='+encodeURIComponent('Interesse an der Piba-Liga 2027')+'&body='+encodeURIComponent(t);
 var d=document.getElementById('ldone'),l=document.getElementById('lmail');l.href=a;l.textContent=MAIL;d.hidden=false;
 try{window.location.href=a}catch(x){}});
var cp=document.getElementById('lcopy');if(cp)cp.addEventListener('click',function(){var b=this;try{navigator.clipboard.writeText(text()).then(function(){b.textContent='Kopiert ✓'})}catch(x){}});
})();
