// Enquanto carrega (17 nov 2026, ideia 1.3 do relatório «ideias de outros mundos»): o que ver a pé enquanto o carro
// elétrico carrega (20 a 40 min). Quem diz «Tenho carro elétrico» (fica neste aparelho, localStorage dc_ev) vê, na ida A→B,
// os postos rápidos do caminho com um passeio a pé à volta, e no mapa os postos ⚡ (zoom 11 ou mais) com o que há perto.
// Dados: carregadores.js (OpenStreetMap, ODbL; ferramentas/carregadores_site.py), carregado só quando é preciso.
(function(){
  if(typeof M==='undefined') return;
  const ler=()=>{ try{ return localStorage.getItem('dc_ev')==='1'; }catch(e){ return false; } };
  let ON=ler(), DL=null, cam=null;
  const PE=0.8;                                     // até 800 m a pé (uns 10 a 12 minutos para cada lado)
  function dados(){ if(typeof CARREGADORES!=='undefined') return Promise.resolve();
    DL=DL||new Promise((ok,ko)=>{ const s=document.createElement('script'); s.src=SRC; s.onload=ok; s.onerror=ko; document.head.appendChild(s); }); return DL; }
  const SRC='carregadores.js?v=e8c1bad18c';
  const aPe=d=>Math.max(1,Math.round(d*1.3/4.5*60));
  const cache=new Map();
  function passeio(c){ const k=c[0]+','+c[1]; if(cache.has(k)) return cache.get(k);
    const out=[]; for(const m of M){ if(Math.abs(m.lat-c[0])>.008||Math.abs(m.lon-c[1])>.011) continue; const d=dist(c[0],c[1],m.lat,m.lon); if(d>PE) continue; out.push({m,d,v:scoreOf(m)-d*3}); }
    out.sort((a,b)=>b.v-a.v); const r=out.slice(0,3); cache.set(k,r); return r; }
  const valor=c=>passeio(c).reduce((s,x,i)=>s+x.v/(i+1),0);
  const desc=c=>[c[3],c[4]].filter(Boolean).join(' · ')||'Posto de carregamento';
  const pot=c=>(c[2]?c[2]+' kW':'rápido')+(c[5]?' · '+c[5]:'');
  function lista(L){ return L.map(x=>`<a href="#" data-sair-m="${M.indexOf(x.m)}">${esc(nomeVis(x.m))}</a> a ${aPe(x.d)} min`).join(', '); }
  function postosIda(I){
    if(typeof CARREGADORES==='undefined'||!I||!I.R||!I.R.line||I.R.line.length<2) return [];
    const L=I.R.line, cum=[0]; for(let i=1;i<L.length;i++) cum.push(cum[i-1]+dist(L[i-1].lat,L[i-1].lon,L[i].lat,L[i].lon));
    const tot=cum[cum.length-1], c=[];
    for(const p of CARREGADORES.c){ let bd=1.5,at=null;
      for(let i=0;i<L.length;i+=1){ if(Math.abs(L[i].lat-p[0])>.03) continue; const d=dist(p[0],p[1],L[i].lat,L[i].lon); if(d<bd){ bd=d; at=cum[i]; } }
      if(at==null||at<15||at>tot-15) continue; const v=valor(p); if(v<6) continue; c.push({p,at,v}); }
    // um por troço de ~60 km (os melhores), até 6
    const n=Math.max(1,Math.min(6,Math.round(tot/60))), out=[];
    for(let i=0;i<n;i++){ const lo=i*tot/n, hi=(i+1)*tot/n; let b=null; for(const x of c) if(x.at>=lo&&x.at<hi&&(!b||x.v>b.v)) b=x; if(b) out.push(b); }
    return out;
  }
  function idaHtml(I){
    if(!ON) return '<p class="meta evq"><button type="button" class="lnk" data-ev="1">⚡ Tenho carro elétrico</button>: mostrar onde carregar com coisas para ver a pé.</p>';
    if(typeof CARREGADORES==='undefined'){ dados().then(()=>{ if(typeof ida!=='undefined'&&ida&&ida.R) renderIda(); }).catch(()=>{}); return ''; }
    const P=postosIda(I);
    return '<div class="lenda ev"><div class="lk">⚡ Enquanto carrega</div><div>'+(P.length?'Postos rápidos no caminho, com um passeio a pé de meia hora à volta:':'Não encontrámos postos rápidos no caminho com património a pé.')+'</div>'+
      (P.length?'<ul>'+P.map(x=>`<li><b>${esc(desc(x.p))}</b> · ${esc(pot(x.p))}${I.R.real?' · km '+Math.round(x.at):''}<br>${lista(passeio(x.p))}</li>`).join('')+'</ul>':'')+
      '<div class="lf">Postos e potências: OpenStreetMap; confirme na app do operador. <button type="button" class="lnk" data-ev="0">Não tenho carro elétrico</button></div></div>';
  }
  function desenhar(){
    if(typeof map==='undefined'||!map) return; if(!cam) cam=L.layerGroup().addTo(map); cam.clearLayers();
    if(!ON||map.getZoom()<11||typeof CARREGADORES==='undefined') return;
    const b=map.getBounds(); let n=0;
    for(const c of CARREGADORES.c){ if(!b.contains([c[0],c[1]])) continue; if(++n>200) break;
      L.marker([c[0],c[1]],{icon:L.divIcon({className:'evi',html:'<span>⚡</span>',iconSize:[20,20]}),keyboard:false,title:desc(c)})
        .bindPopup(()=>{ const p=passeio(c); return '<b>'+esc(desc(c))+'</b><br>'+esc(pot(c))+'<br>'+(p.length?'Enquanto carrega, a pé: '+lista(p):'Nada classificado a menos de 800 m.'); },{maxWidth:280}).addTo(cam); }
  }
  function ligar(v){ ON=v; try{ localStorage.setItem('dc_ev',v?'1':'0'); }catch(e){}
    (v?dados():Promise.resolve()).then(()=>{ desenhar(); if(typeof ida!=='undefined'&&ida&&ida.R) renderIda(); }).catch(()=>{}); }
  document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-ev]'); if(!b) return; e.preventDefault(); ligar(b.dataset.ev==='1'); });
  function ligarMapa(){ if(typeof map==='undefined'||!map){ setTimeout(ligarMapa,1500); return; } if(map._ev) return; map._ev=1; map.on('moveend',desenhar); if(ON) dados().then(desenhar).catch(()=>{}); }
  const st=document.createElement('style');
  st.textContent='.evi span{display:block;width:20px;height:20px;line-height:18px;text-align:center;background:#1d4f91;color:#ffd84a;border:2px solid #fff;border-radius:50%;font-size:11px;box-shadow:0 1px 3px rgba(0,0,0,.35)}.lenda.ev{border-left-color:#1d4f91}.lnk{background:none;border:0;padding:0;color:var(--acc,#7a2e1f);text-decoration:underline;font:inherit;cursor:pointer}';
  document.head.appendChild(st);
  ligarMapa();
  window.CARREGAR={idaHtml,postosIda,desenhar,ligar,ligado:()=>ON};
})();
