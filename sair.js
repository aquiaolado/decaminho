// Sair na próxima (17 nov 2026, ideia 1.1 do relatório «ideias de outros mundos»): numa autoestrada, em vez de pontos
// soltos, o que vale a pena em cada saída: «Saída 12, Pombal: Castelo de Pombal a uns 7 min da autoestrada».
// - Na ida A→B: as saídas do caminho que valem a pena, pela ordem em que aparecem (SAIR.idaHtml).
// - Na estrada (GPS ou viagem de ensaio): a próxima saída e a próxima que vale a pena; a voz avisa uns 4 km antes.
// - Em casa: as saídas no mapa (zoom 10 ou mais), com o que há em cada uma, e as páginas estradas/ («A1, saída a saída»).
// Dados: saidas.js (OpenStreetMap, ODbL; ferramentas/saidas_site.py). Tudo corre no aparelho; a posição não sai do telemóvel.
(function(){
  if(typeof M==='undefined') return;
  let P=null;                                  // dados preparados
  const VMIN=7, RAIO=7;                        // valor mínimo de um sítio (scoreOf) e distância máxima à saída, em km
  const g2=(a,b,c,d)=>dist(a,b,c,d);
  function prep(){
    if(P) return P; if(typeof SAIDAS==='undefined') return null;
    const E=SAIDAS.e, S=SAIDAS.s.map((r,i)=>({i,e:r[0],lat:r[1],lon:r[2],ref:r[3]||'',dest:r[4]||'',km:r[5]}));
    // quadrículas de ~280 m por onde passa cada estrada (ver saidas_site.py): id → estradas
    const grade=new Map();
    for(const [e,txt] of SAIDAS.t){ let v=0; for(const d of txt.split(',')){ v+=parseInt(d,36); const l=grade.get(v); if(l){ if(!l.includes(e)) l.push(e); } else grade.set(v,[e]); } }
    return P={E,S,grade,sit:new Map(),anunc:new Set(),ult:0,via:null,cand:null};
  }
  const nomeE=e=>{ const x=P.E[e]; return x?x[0]:''; };
  // o que vale a pena perto de uma saída: até 3 sítios, os melhores pesando a distância
  function sitios(s){
    if(P.sit.has(s.i)) return P.sit.get(s.i);
    const out=[];
    for(const m of M){ if(Math.abs(m.lat-s.lat)>RAIO/90||Math.abs(m.lon-s.lon)>RAIO/70) continue;
      const v=scoreOf(m); if(v<VMIN) continue; const d=g2(s.lat,s.lon,m.lat,m.lon); if(d>RAIO) continue;
      out.push({m,d,v:v-d*.7,min:minutos(d)}); }
    out.sort((a,b)=>b.v-a.v); const r=out.slice(0,3); P.sit.set(s.i,r); return r;
  }
  // estrada secundária: caminho cerca de 35 % mais longo do que a linha reta, a uns 45 km/h, e um minuto para sair
  function minutos(d){ return Math.max(2,Math.round(d*1.35/45*60+1)); }
  // tempo perdido ao todo: ir e voltar, mais uns 20 minutos para ver
  const aoTodo=x=>2*x.min+20;
  function rotulo(s){ return s.ref?'Saída '+s.ref+(s.dest?', '+s.dest:''):(s.dest?'Saída para '+s.dest:'Saída'); }
  function frase(s,x){ return nomeVis(x.m)+' a uns '+x.min+' min da '+(nomeE(s.e)||'autoestrada'); }

  // ---------- na ida A→B ----------
  function idaSaidas(I){
    if(!prep()||!I||!I.R||!I.R.line||I.R.line.length<2) return [];
    const L=I.R.line, cum=[0]; for(let i=1;i<L.length;i++) cum.push(cum[i-1]+g2(L[i-1].lat,L[i-1].lon,L[i].lat,L[i].lon));
    let la0=90,la1=-90,lo0=180,lo1=-180; for(const p of L){ la0=Math.min(la0,p.lat);la1=Math.max(la1,p.lat);lo0=Math.min(lo0,p.lon);lo1=Math.max(lo1,p.lon); }
    const vis=new Map();
    for(const s of P.S){ if(s.lat<la0-.01||s.lat>la1+.01||s.lon<lo0-.01||s.lon>lo1+.01) continue;
      let bd=.2,at=null;
      for(let i=0;i<L.length-1;i++){ const a=L[i],b=L[i+1]; if(Math.abs(a.lat-s.lat)>.08&&Math.abs(b.lat-s.lat)>.08) continue;
        const r=segDist(s,a,b); if(r.d<bd){ bd=r.d; at=cum[i]+r.t*(cum[i+1]-cum[i]); } }
      if(at==null||at<10||at>cum[cum.length-1]-10) continue;   // à saída da partida e à chegada não faz sentido
      const k=s.e+'|'+(s.ref||s.dest||s.i); const o=vis.get(k); if(!o||bd<o.d) vis.set(k,{s,at,d:bd}); }
    const out=[];
    for(const x of vis.values()){ const st=sitios(x.s); if(st.length&&st[0].v>=8) out.push({...x,st}); }
    // as melhores, até 8, pela ordem do caminho; sem duas saídas a menos de 8 km com o mesmo sítio à frente
    out.sort((a,b)=>b.st[0].v-a.st[0].v); const esc=[], usados=new Set();
    for(const x of out){ if(esc.length>=8) break; const m=x.st[0].m; if(usados.has(m)) continue; usados.add(m); esc.push(x); }
    return esc.sort((a,b)=>a.at-b.at);
  }
  function segDist(p,a,b){ // distância de p ao segmento ab, em km, e a fração t
    const k=Math.cos(p.lat*Math.PI/180), ax=a.lon*k, ay=a.lat, bx=b.lon*k, by=b.lat, px=p.lon*k, py=p.lat;
    const dx=bx-ax, dy=by-ay, l2=dx*dx+dy*dy; let t=l2?((px-ax)*dx+(py-ay)*dy)/l2:0; t=Math.max(0,Math.min(1,t));
    return {d:Math.hypot(px-ax-t*dx,py-ay-t*dy)*111.2,t};
  }
  function idaHtml(I){
    const L=idaSaidas(I); if(!L.length) return '';
    return '<div class="lenda sair"><div class="lk">↗ Sair na próxima</div><div>Vais por autoestrada ou via rápida? Estas saídas valem a pena:</div><ul>'+
      L.map(x=>{ const a=x.st[0]; return `<li><b>${esc(rotulo(x.s))}</b>${I.R.real?' · km '+Math.round(x.at):''}<br>`+
        `<a href="#" data-sair-m="${M.indexOf(a.m)}">${esc(nomeVis(a.m))}</a> a uns ${a.min} min da saída · cerca de ${hmin(aoTodo(a))} ao todo, com 20 min lá`+
        (x.st[1]?`<br><small>Também: ${x.st.slice(1).map(y=>esc(nomeVis(y.m))+' ('+y.min+' min)').join(', ')}</small>`:'')+'</li>'; }).join('')+
      '</ul><div class="lf">Tempos aproximados, pela estrada a partir da saída. Saídas: OpenStreetMap.</div></div>';
  }

  // ---------- na estrada ----------
  const QL=.0025, QO=.0032;
  function emQueEstrada(lat,lon){ // as estradas da quadrícula onde se está e das 8 à volta
    const i=Math.floor(lat/QL), j=Math.floor((lon+32)/QO), out=new Set();
    for(let a=-1;a<=1;a++) for(let b=-1;b<=1;b++){ const l=P.grade.get((i+a)*10000+j+b); if(l) l.forEach(e=>out.add(e)); }
    return out;
  }
  function aFrente(lat,lon,hd,e){
    const out=[];
    for(const s of P.S){ if(s.e!==e) continue; if(Math.abs(s.lat-lat)>.3||Math.abs(s.lon-lon)>.4) continue;
      const d=g2(lat,lon,s.lat,s.lon); if(d<.4||d>30) continue;
      if(hd!=null){ const df=Math.abs(((bearing(lat,lon,s.lat,s.lon)-hd+540)%360)-180); if(df>35) continue; }
      out.push({s,d}); }
    out.sort((a,b)=>a.d-b.d);
    const vis=new Set(); return out.filter(x=>{ const k=x.s.ref||x.s.dest||x.s.i; if(vis.has(k)) return false; vis.add(k); return true; });
  }
  function caixa(){ let b=document.getElementById('sairbox'); if(!b){ const l=$('list'); if(!l) return null; b=document.createElement('div'); b.id='sairbox'; b.className='lenda sair'; b.hidden=true; l.parentNode.insertBefore(b,l); } return b; }
  function tick(lat,lon,hd){
    if(!prep()) return; const t=Date.now(); if(t-P.ult<4000) return; P.ult=t;
    const b=caixa(); if(!b) return;
    // só se conta uma estrada quando se está nela em duas leituras seguidas (quem passa por cima numa ponte não conta)
    const agora=hd==null?new Set():emQueEstrada(lat,lon), ant=P.cand||new Set(); P.cand=agora;
    let e=null, F=[];
    for(const x of agora){ if(!ant.has(x)) continue; const f=aFrente(lat,lon,hd,x); if(f.length&&(!F.length||f[0].d<F[0].d)){ e=x; F=f; } }
    if(e==null){ if(P.via!=null){ P.via=null; b.hidden=true; } return; }
    P.via=e;
    const prox=F[0], boa=F.find(x=>sitios(x.s).length);
    let h=`<div class="lk">↗ Sair na próxima · ${esc(nomeE(e))}</div><div>Próxima: <b>${esc(rotulo(prox.s))}</b>, a ${km(prox.d)}.</div>`;
    if(boa){ const a=sitios(boa.s)[0];
      h+=`<div>${boa===prox?'Vale a pena:':'A que vale a pena: <b>'+esc(rotulo(boa.s))+'</b>, a '+km(boa.d)+'.'}<br><a href="#" data-sair-m="${M.indexOf(a.m)}">${esc(nomeVis(a.m))}</a> a uns ${a.min} min da saída; cerca de ${hmin(aoTodo(a))} ao todo.</div>`;
      if(boa.d<=4.5&&!P.anunc.has(boa.s.e+'|'+(boa.s.ref||boa.s.i))){
        const vz=$('voz')&&$('voz').checked&&window.Voz&&Voz.disponivel;
        if(!vz||!Voz.aFalar()){ P.anunc.add(boa.s.e+'|'+(boa.s.ref||boa.s.i)); if(typeof announced!=='undefined') announced.add(a.m.nome+a.m.lat);
          const txt=(boa.s.ref?'Na saída '+boa.s.ref+(boa.s.dest?', '+boa.s.dest:''):'Na saída'+(boa.s.dest?' para '+boa.s.dest:''))+', daqui a '+Math.max(1,Math.round(boa.d))+' quilómetros: '+frase(boa.s,a)+'. Cerca de '+hmin(aoTodo(a))+' ao todo, com tempo para ver.';
          if(vz) Voz.falar(txt); else if(typeof toast==='function') toast(txt); } } }
    b.innerHTML=h; b.hidden=false;
  }

  // ---------- em casa: no mapa ----------
  let camada=null;
  function desenhar(){
    if(typeof map==='undefined'||!map||!prep()) return; if(!camada) camada=L.layerGroup().addTo(map); camada.clearLayers();
    if(map.getZoom()<10||(typeof ida!=='undefined'&&ida)) return;
    const bb=map.getBounds().pad(.05), vis=new Set(); let n=0;
    for(const s of P.S){ if(!bb.contains([s.lat,s.lon])) continue; const k=s.e+'|'+(s.ref||s.dest); if(vis.has(k)) continue; vis.add(k);
      const st=sitios(s); if(!st.length&&!(typeof CTX!=='undefined'&&CTX)) continue; if(++n>150) break; // sem nada de valor: só com o contexto ligado
      L.marker([s.lat,s.lon],{icon:L.divIcon({className:'sairi'+(st.length?' bom':''),html:'<span>'+esc(s.ref||'↗')+'</span>',iconSize:[24,18]}),keyboard:false,title:rotulo(s)})
        .bindPopup(()=>'<b>'+esc(nomeE(s.e))+' · '+esc(rotulo(s))+'</b>'+(st.length?'<ul class="sairp">'+st.map(x=>`<li><a href="#" data-sair-m="${M.indexOf(x.m)}">${esc(nomeVis(x.m))}</a> · uns ${x.min} min</li>`).join('')+'</ul>':'<br>Nada classificado de grande valor a menos de '+RAIO+' km.')+
          `<br><a href="estradas/${slugE(nomeE(s.e))}/">${esc(nomeE(s.e))}, saída a saída</a>`,{maxWidth:280}).addTo(camada); }
  }
  const slugE=s=>norm(s).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
  function ligarMapa(){ if(typeof map==='undefined'||!map){ setTimeout(ligarMapa,1500); return; } if(map._sair) return; map._sair=1; map.on('moveend',desenhar); document.addEventListener('dc-ctx',desenhar); desenhar(); }
  document.addEventListener('click',ev=>{ const a=ev.target.closest&&ev.target.closest('[data-sair-m]'); if(!a) return; ev.preventDefault();
    const m=M[+a.dataset.sairM]; if(!m) return; if(typeof map!=='undefined'&&map) map.setView([m.lat,m.lon],14);
    if(typeof showHero==='function'){ showHero({m,d:pos?dist(pos.lat,pos.lon,m.lat,m.lon):0}); window.scrollTo(0,0); const mn=document.querySelector('main'); if(mn) mn.scrollTo(0,0); } });
  const st=document.createElement('style');
  st.textContent='.sairi span{display:block;background:#1f5f3a;color:#fff;border:2px solid #fff;border-radius:4px;font:600 10px/14px Inter,sans-serif;text-align:center;box-shadow:0 1px 3px rgba(0,0,0,.35)}.sairi:not(.bom) span{background:#6b6b6b}.lenda.sair{border-left-color:#1f5f3a}.sairp{margin:.3em 0;padding-left:1.1em}';
  document.head.appendChild(st);
  ligarMapa();
  window.SAIR={idaHtml,idaSaidas,tick,sitios,desenhar,prep};
})();
