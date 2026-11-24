// «Para ti» semanal (24 nov 2026, estratégia de crescimento, bloco 10, proposta R6): uma sugestão por semana, feita no aparelho
// com o que já viste (dc_known): um sítio que vale a pena perto de onde andas e que ainda não viste. Sem nada visto, a sugestão
// da semana para todos. Muda à segunda-feira. Nada sai do aparelho. Usa RAW (locais.js) e, se houver, PORQUE (porque.js).
// Mostra-se na entrada (#eparati) e no Caderno (#cparati); o endereço base vem de data-base no elemento.
(function(){
  if(window.DCPARATI) return;
  const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
  const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  function semana(){ const d=new Date(); d.setHours(12,0,0,0); d.setDate(d.getDate()-(d.getDay()+6)%7); return Math.floor(d.getTime()/6048e5); }
  function pontos(r,PQ){ const c=String(r[5]||'').toLowerCase(); let s=/mundial/.test(c)?12:/monumento nacional/.test(c)?10:/interesse p/.test(c)?6:0;
    if(!s) return 0; return s+(r[6]?3:0)+(r[8]&&PQ[r[8]]?4:0); }
  function sugestao(){
    if(typeof RAW==='undefined'||!RAW.d) return null;
    const PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{}, PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{};
    const K=new Set(ler('dc_known',[])), Q=new Set((ler('dc_querover',[])||[]).map(x=>x.c));
    const vistos=RAW.d.filter(r=>K.has(r[0]+'|'+r[1])), w=semana();
    let cand=[], porque='';
    if(vistos.length){
      const ult=vistos.slice(-20), la=ult.reduce((s,r)=>s+r[1],0)/ult.length, lo=ult.reduce((s,r)=>s+r[2],0)/ult.length;
      const conc={}; for(const r of ult) conc[r[4]]=(conc[r[4]]||0)+1; const terra=Object.entries(conc).sort((a,b)=>b[1]-a[1])[0][0];
      for(const r of RAW.d){ if(K.has(r[0]+'|'+r[1])||!r[6]) continue; const dy=(r[1]-la)*111, dx=(r[2]-lo)*85, d=Math.sqrt(dx*dx+dy*dy); if(d>45) continue;
        const p=pontos(r,PQ); if(p>=13) cand.push({r,s:p-d/10+(Q.has(r[8])?3:0)}); }
      porque='Perto de onde já andaste ('+terra+') e ainda não viste';
    }
    if(!cand.length){ for(const r of RAW.d){ const p=pontos(r,PQ); if(p>=17&&!K.has(r[0]+'|'+r[1])) cand.push({r,s:p}); } porque='A sugestão da semana'; }
    if(!cand.length) return null;
    cand.sort((a,b)=>b.s-a.s||String(a.r[0]).localeCompare(b.r[0]));
    const top=cand.slice(0,Math.min(cand.length,vistos.length?8:40)), r=top[w%top.length].r;
    return {nome:PN[r[8]]||r[0], conc:r[4], lat:r[1], lon:r[2], img:r[6], pq:PQ[r[8]]||'', qid:r[8], porque};
  }
  function cartao(el){
    if(!el) return; const s=sugestao(); if(!s) return;
    const B=el.dataset.base||'', frase=String(s.pq||'').split(/(?<=[a-zà-ÿ0-9]{3}[.!?])\s+/)[0];
    el.href=B+'#ponto='+s.lat+','+s.lon+','+encodeURIComponent(s.nome);
    el.innerHTML='<span class="k">Para ti, esta semana</span><b>'+esc(s.nome)+'</b><em>'+esc(s.porque)+' · '+esc(s.conc)+(frase?'. '+esc(frase):'')+'</em>';
    el.hidden=false;
  }
  window.DCPARATI={sugestao,cartao,semana};
  const go=()=>{ cartao(document.getElementById('eparati')); cartao(document.getElementById('cparati')); };
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();
