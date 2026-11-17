// Páginas «… em N paragens» (17 nov 2026). Gerado por ferramentas/paginas_site.py. Tudo fica neste aparelho.
(function(){
  var L=window.PARAGENS_LISTA||{}, $=function(i){return document.getElementById(i);};
  var ler=function(k,d){ try{ var v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
  var vistos=new Set(ler('dc_known',[])), lis=[].slice.call(document.querySelectorAll('.parag li')), n=0;
  lis.forEach(function(li){ if(vistos.has(li.dataset.k)){ li.classList.add('ja'); n++; } });
  var P=ler('dc_paragens',{}), pr=$('pprog');
  if(n===lis.length&&lis.length&&!P[L.s]){ P[L.s]=new Date().toISOString().slice(0,10); try{ localStorage.setItem('dc_paragens',JSON.stringify(P)); }catch(e){} }
  if(pr) pr.textContent=P[L.s]?'🏅 Viste as '+lis.length+' paragens! O selo está no teu passaporte.':n?'Já viste '+n+' de '+lis.length+'.':'';
  var b=$('pbusca'); if(b) b.addEventListener('change',function(){ var o=[].slice.call(document.querySelectorAll('#pcs option')).filter(function(x){return x.value.toLowerCase()===b.value.trim().toLowerCase();})[0];
    if(o){ var s=b.value.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''); location.href=s+'/'; } });
  var bt=$('pouvir'); if(!bt||!('speechSynthesis' in window)){ if(bt) bt.hidden=true; return; }
  var a=false, i=0;
  function frase(li){ var t=li.querySelector('.pq').textContent, nm=li.querySelector('b a').textContent, d=li.querySelector('div').lastChild;
    var txt=d&&d.nodeType===3?d.textContent:''; return 'Paragem '+li.querySelector('.pn').textContent+'. '+(t==='data por confirmar'?'':t.charAt(0).toUpperCase()+t.slice(1)+'. ')+nm+'. '+txt; }
  function seguinte(){ lis.forEach(function(x){x.classList.remove('agora');}); if(!a||i>=lis.length){ a=false; bt.textContent='▶ Ouvir a história'; return; }
    var li=lis[i++]; li.classList.add('agora'); li.scrollIntoView({block:'center',behavior:'smooth'});
    window.Voz.falar(frase(li),{aoAcabar:function(){ setTimeout(seguinte,1400); }}); }
  bt.onclick=function(){ if(a){ a=false; window.Voz.calar(); seguinte(); return; }
    var go=function(){ a=true; bt.textContent='⏸ Parar'; window.Voz.acordar(); window.Voz.falar(L.t+'. Do mais antigo ao mais recente.',{aoAcabar:function(){ setTimeout(seguinte,900); }}); };
    if(window.Voz) return go(); var s=document.createElement('script'); s.src=bt.ownerDocument.querySelector('script[src$="paragens.js"]').src.replace(/paragens\/paragens\.js.*$/,'voz.js'); s.onload=go; document.head.appendChild(s); };
})();
