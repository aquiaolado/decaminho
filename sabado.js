// De Caminho: «O meu sábado» (19 nov 2026, relatório «ideias para um site incontornável», ideia 4). Três toques (quanto tempo,
// com quem, de onde) e sai um dia inteiro: de manhã um monumento, ao almoço um produto da terra, à tarde natureza, o pôr do sol
// num miradouro e a feira que houver. Cada peça troca-se com um toque; leva-se para o Google Maps, partilha-se por ligação
// (#sabado=lat,lon,tempo,quem,semente: nunca a posição exata de quem partilha, só a terra arredondada) e ouve-se na Rádio.
// Usa M, XT, dist, scoreOf, nomeVis, estadoHorario, findPlace, norm, esc, thumb, toast do index.html; HORA, PRODUTOS, AGORA, RADIO.
(function(){
  const $=id=>document.getElementById(id);
  const TEMPOS={meio:['Meio dia',35],dia:['O dia todo',70],fds:['Fim de semana',140]};
  const QUEM={so:'Sozinho',dois:'A dois',criancas:'Com crianças',avos:'Com os avós',cao:'Com o cão'};
  const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
  const gravar=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
  const rng=a=>()=>{ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; };
  const kmTxt=d=>(d<10?String(Math.round(d*10)/10).replace('.',','):Math.round(d))+' km';
  let st={tempo:'dia',quem:'dois',p:null,semente:1,troca:{}};

  // o dia (o próximo sábado, ou hoje se já é fim de semana)
  function oDia(){ const d=new Date(); d.setHours(10,0,0,0); const w=d.getDay(); if(w!==6&&w!==0) d.setDate(d.getDate()+(6-w)); return d; }
  const abreA=(m,d,min)=>{ if(!m.hor) return true; const e=estadoHorario(m,min,d.getDay()); return !e||e.aberto; };

  // candidatos ordenados, com um pouco de acaso (a semente) para cada pessoa ter um dia diferente
  function ordena(l,R,peso){ return l.map(x=>(x.v=peso(x)*(0.6+R()*0.8),x)).sort((a,b)=>b.v-a.v); }
  function monumentos(c,raio,d,quem){ const out=[]; for(const m of M){ if(Math.abs(m.lat-c.lat)>raio/111||Math.abs(m.lon-c.lon)>raio/80) continue; const s=scoreOf(m); if(s<5) continue;
      const k=dist(c.lat,c.lon,m.lat,m.lon); if(k>raio) continue; if(!abreA(m,d,630)) continue; const n=norm(m.nome+' '+m.tipo);
      let f=1; if(quem==='criancas'&&/castelo|forte|gruta|anta|dolmen|castro|moinho/.test(n)) f=1.8; if(quem==='avos'&&/castelo|castro|ruinas/.test(n)) f=.6; if(quem==='avos'&&/igreja|mosteiro|convento|se |museu|palacio|solar/.test(n+' ')) f=1.4; if(quem==='cao'&&/igreja|museu|mosteiro|palacio/.test(n)) f=.5;
      out.push({m,d:k,f}); } return out; }
  function natureza(c,quem){ const tipos=quem==='criancas'?['jardim','praia_fluvial','cascata','arvore_notavel','praia','geossitio']:quem==='avos'?['jardim','miradouro','praia_fluvial','arvore_notavel','museu']:quem==='cao'?['percurso','area_protegida','praia_fluvial','cascata','miradouro']:['percurso','cascata','praia_fluvial','miradouro','area_protegida','geossitio','jardim'];
    const out=[]; if(typeof XT==='undefined') return out; for(const x of XT){ if(!tipos.includes(x.t)) continue; if(Math.abs(x.lat-c.lat)>.2||Math.abs(x.lon-c.lon)>.25) continue; const k=dist(c.lat,c.lon,x.lat,x.lon); if(k>18) continue; out.push({x,d:k,f:(tipos.length-tipos.indexOf(x.t))/tipos.length}); } return out; }
  function provar(c){ const out=[]; if(typeof PRODUTOS==='undefined') return out; for(const o of PRODUTOS.o){ if(Math.abs(o[1]-c.lat)>.15||Math.abs(o[2]-c.lon)>.2) continue; const k=dist(c.lat,c.lon,o[1],o[2]); if(k>12) continue; out.push({o,d:k,f:(o[5]||[]).length?1.5:1}); } return out; }
  function miradouros(c){ const out=[]; if(typeof XT!=='undefined') for(const x of XT){ if(x.t!=='miradouro') continue; if(Math.abs(x.lat-c.lat)>.2||Math.abs(x.lon-c.lon)>.25) continue; const k=dist(c.lat,c.lon,x.lat,x.lon); if(k<20) out.push({n:x.nome||'Miradouro',lat:x.lat,lon:x.lon,d:k,f:1}); }
    for(const m of M){ if(Math.abs(m.lat-c.lat)>.2||Math.abs(m.lon-c.lon)>.25) continue; if(!/castelo|farol|santuario|miradouro/.test(norm(m.nome))) continue; const k=dist(c.lat,c.lon,m.lat,m.lon); if(k<20) out.push({n:nomeVis(m),lat:m.lat,lon:m.lon,d:k,f:.8}); } return out; }

  // um dia à volta de uma âncora (o monumento da manhã)
  function umDia(p,raio,d,quem,R,usados,troca,ix){
    const chave=x=>x.m?'m:'+norm(nomeVis(x.m)):x.x?'x:'+norm(x.x.nome||'')+x.x.lat:x.o?'o:'+norm(x.o[0]):'n:'+norm(x.n);
    const pega=(l,k,peso)=>{ const o=ordena(l,R,peso).filter(x=>!usados.has(chave(x))); const t=(troca[ix+k]||0)%Math.max(1,o.length); const x=o[t]; if(x) usados.add(chave(x)); return x; };
    const ma=pega(monumentos(p,raio,d,quem),'ma',x=>scoreOf(x.m)*x.f/(1+x.d/(raio/2))); if(!ma) return null;
    const c={lat:ma.m.lat,lon:ma.m.lon};
    const m2=pega(monumentos(c,10,d,quem).filter(x=>x.m!==ma.m),'m2',x=>scoreOf(x.m)*x.f/(1+x.d/3));
    const al=pega(provar(c),'al',x=>x.f/(1+x.d/3));
    const ta=pega(natureza(c,quem),'ta',x=>x.f/(1+x.d/6));
    const po=pega(miradouros(ta?{lat:ta.x.lat,lon:ta.x.lon}:c),'po',x=>x.f/(1+x.d/4));
    const sol=typeof HORA!=='undefined'?HORA.sol(d,c.lat,c.lon):null;
    const fe=typeof AGORA!=='undefined'?AGORA.lista(c,new Date(d.getFullYear(),d.getMonth(),d.getDate(),11)).filter(x=>x.ico==='🎪'&&/decorrer/i.test(x.k)):[];
    const pr=al?(al.o[5]||[]).map(i=>PRODUTOS.p[i]&&PRODUTOS.p[i][0]).filter(Boolean).slice(0,2):[];
    const pecas=[
      {k:'ma',h:'10h00',ico:'🏛️',t:nomeVis(ma.m),p:(typeof porqueDe==='function'&&porqueDe(ma.m))||classifTxt(ma.m),lat:ma.m.lat,lon:ma.m.lon,img:ma.m.img,m:ma.m},
      m2&&{k:'m2',h:'11h30',ico:'⛪',t:nomeVis(m2.m),p:'A '+kmTxt(m2.d)+'. '+((typeof porqueDe==='function'&&porqueDe(m2.m))||classifTxt(m2.m)),lat:m2.m.lat,lon:m2.m.lon,img:m2.m.img,m:m2.m},
      al&&{k:'al',h:'13h00',ico:'🍽️',t:al.o[0],p:'Para almoçar ou levar: '+(pr.length?pr.join(' e '):'o que é da terra')+'. A '+kmTxt(al.d)+' da manhã.',lat:al.o[1],lon:al.o[2]},
      ta&&{k:'ta',h:'15h00',ico:(typeof XICO!=='undefined'&&XICO[ta.x.t])||'🌿',t:ta.x.nome||XNOME[ta.x.t],p:(typeof XNOME!=='undefined'?XNOME[ta.x.t]:'')+(ta.x.info?': '+ta.x.info.slice(0,140):'')+'. A '+kmTxt(ta.d)+'.',lat:ta.x.lat,lon:ta.x.lon},
      po&&sol&&sol.poe&&{k:'po',h:typeof HORA!=='undefined'?HORA.h(new Date(sol.poe.getTime()-20*6e4),c.lon):'',ico:'🌅',t:'Pôr do sol: '+po.n,p:'O sol põe-se às '+HORA.h(sol.poe,c.lon)+'. Chega uns 20 minutos antes.',lat:po.lat,lon:po.lon}
    ].filter(Boolean);
    fe.slice(0,1).forEach(f=>pecas.splice(3,0,{k:'fe',h:'',ico:'🎪',t:f.t,p:f.p,href:f.href}));
    return {terra:ma.m.conc,pecas,c};
  }
  function plano(){ const R=rng(st.semente), d=oDia(), raio=TEMPOS[st.tempo][1], usados=new Set();
    const d1=umDia(st.p,raio,d,st.quem,R,usados,st.troca,'1'); if(!d1) return null; const dias=[d1];
    if(st.tempo==='fds'){ const dom=new Date(d); dom.setDate(d.getDate()+1);
      // o domingo noutra terra, a pelo menos 25 km do sábado, ainda dentro do raio
      const R2=rng(st.semente+7); let d2=null; for(let k=0;k<6&&!d2;k++){ const x=umDia(st.p,raio,dom,st.quem,R2,usados,st.troca,'2'); if(x&&dist(x.c.lat,x.c.lon,d1.c.lat,d1.c.lon)>=25) d2=x; } if(d2) dias.push(d2); }
    return {d,dias}; }

  // ---------- o painel ----------
  function css(){ if($('sabcss')) return; const s=document.createElement('style'); s.id='sabcss'; s.textContent=
    '#sab{position:fixed;inset:0;z-index:3200;overflow:auto;background:var(--bg);color:var(--ink);-webkit-overflow-scrolling:touch}#sab .sw{max-width:860px;margin:0 auto;padding:18px 16px 120px}'+
    '#sab h2{font:600 34px/1.1 Fraunces,serif;margin:6px 0 4px}#sab .k{font:600 12px/1.2 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}#sab .sx{float:right;border:1px solid var(--line);background:var(--card);color:inherit;border-radius:999px;padding:8px 14px;font:inherit;cursor:pointer}'+
    '#sab .so{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}#sab .so button{border:1px solid var(--line);background:var(--card);color:inherit;border-radius:999px;padding:9px 14px;font:inherit;cursor:pointer}#sab .so button.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}'+
    '#sab form{display:flex;gap:6px;flex-wrap:wrap}#sab input{padding:10px 12px;border:1px solid var(--line);border-radius:8px;font:inherit;background:var(--card);color:inherit;flex:1;min-width:10em}#sab .pri{background:var(--acc);color:var(--on);border:0;border-radius:999px;padding:11px 18px;font:600 15px Inter,sans-serif;cursor:pointer}'+
    '#sab .dia{margin-top:22px}#sab .dia h3{font:600 24px/1.2 Fraunces,serif;margin:0 0 10px}#sab .pc{display:grid;grid-template-columns:64px 1fr auto;gap:12px;align-items:start;padding:12px;border:1px solid var(--line);border-radius:10px;background:var(--card);margin-bottom:10px}'+
    '#sab .pc img,#sab .pc .ph{width:64px;height:64px;border-radius:8px;object-fit:cover;background:var(--soft);display:grid;place-items:center;font-size:28px}#sab .pc b{display:block;font-size:16px}#sab .pc small{color:var(--mut);font-weight:600}#sab .pc p{margin:4px 0 0;color:var(--mut);font-size:14px}'+
    '#sab .pc .tr{border:1px solid var(--line);background:none;color:inherit;border-radius:999px;padding:6px 10px;font:inherit;font-size:13px;cursor:pointer}#sab .acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}#sab .acts button{border:1px solid var(--line);background:var(--card);color:inherit;border-radius:999px;padding:10px 14px;font:inherit;cursor:pointer}#sab .nota{color:var(--mut);font-size:13px}';
    document.head.appendChild(s); }
  function abrir(){ css(); let b=$('sab'); if(!b){ b=document.createElement('section'); b.id='sab'; b.setAttribute('aria-label','O meu sábado'); document.body.appendChild(b); }
    b.hidden=false; document.documentElement.style.overflow='hidden'; if(!st.p){ const g=ler('dc_agora_p',null)||ler('dc_sabado_p',null); if(g) st.p=g; } desenhar(); }
  function fechar(){ const b=$('sab'); if(b) b.hidden=true; document.documentElement.style.overflow=$('entrada')&&!$('entrada').hidden?'hidden':''; try{ if(/^#sabado/.test(location.hash)) history.replaceState(null,'',location.pathname); }catch(e){} }
  const bot=(grp,obj,cur)=>`<div class="so" role="radiogroup">${Object.entries(obj).map(([k,v])=>`<button type="button" role="radio" aria-checked="${k===cur}" class="${k===cur?'on':''}" data-${grp}="${k}">${Array.isArray(v)?v[0]:v}</button>`).join('')}</div>`;
  function desenhar(){ const b=$('sab'); const P=st.p?plano():null;
    const dTxt=d=>d.toLocaleDateString('pt-PT',{weekday:'long',day:'numeric',month:'long'});
    b.innerHTML=`<div class="sw"><button type="button" class="sx" data-x>Fechar</button><div class="k">Um dia já pronto</div><h2>O meu sábado</h2>
      <p class="nota">Diz-nos quanto tempo tens, com quem vais e de onde partes. Fazemos o dia: manhã, almoço, tarde e pôr do sol. Fica tudo neste aparelho.</p>
      ${bot('tp',TEMPOS,st.tempo)}${bot('qm',QUEM,st.quem)}
      <form data-f autocomplete="off"><input name="t" placeholder="${st.p?'Partes de '+esc(st.p.n||'aqui'):'De onde partes? Ex.: Leiria'}" aria-label="De onde partes"><button class="pri">Fazer o dia</button><button type="button" class="tr" data-g style="border:1px solid var(--line);background:var(--card);color:inherit;border-radius:999px;padding:9px 14px;font:inherit">📍 Onde estou</button></form>
      ${P?P.dias.map((D,j)=>{ const dd=new Date(P.d); dd.setDate(P.d.getDate()+j); return `<div class="dia"><h3>${j||P.dias.length>1?(j?'Domingo':'Sábado')+', em ':''}${esc(D.terra||'')}<br><small class="nota">${esc(dTxt(dd))}</small></h3>${D.pecas.map(x=>`<div class="pc">${x.img?`<img loading="lazy" src="${thumb(x.img,160)}" alt="" onerror="this.outerHTML='<div class=ph>${x.ico}</div>'">`:`<div class="ph">${x.ico}</div>`}
        <div><small>${x.h?esc(x.h)+' · ':''}${x.ico}</small><b><a href="${x.href?esc(x.href):'#ponto='+x.lat.toFixed(5)+','+x.lon.toFixed(5)+','+encodeURIComponent(x.t)}" data-ver>${esc(x.t)}</a></b><p>${esc(x.p||'')}</p></div>
        ${x.k!=='fe'?`<button type="button" class="tr" data-tr="${j+1}${x.k}">Trocar</button>`:'<span></span>'}</div>`).join('')}</div>`; }).join('')+
        `<div class="acts"><button type="button" class="pri" data-gm>🧭 Levar para o Google Maps</button><button type="button" data-rd>📻 Ouvir pelo caminho</button><button type="button" data-sh>Partilhar o dia</button><button type="button" data-nv>Outro dia diferente</button></div>
        <p class="nota">Horários vistos para ${esc(dTxt(P.d))} quando os temos; confirma antes de ir. As distâncias são em linha reta.</p>`
      :st.p?'<p class="nota" style="margin-top:20px">Não encontrámos o suficiente para um dia aqui. Experimenta mais tempo ou outra terra.</p>':''}</div>`;
    b.onclick=e=>{ const t=e.target;
      if(t.closest('[data-x]')){ fechar(); return; }
      const tp=t.closest('[data-tp]'); if(tp){ st.tempo=tp.dataset.tp; st.troca={}; desenhar(); return; }
      const qm=t.closest('[data-qm]'); if(qm){ st.quem=qm.dataset.qm; st.troca={}; desenhar(); return; }
      const tr=t.closest('[data-tr]'); if(tr){ st.troca[tr.dataset.tr]=(st.troca[tr.dataset.tr]||0)+1; desenhar(); return; }
      if(t.closest('[data-nv]')){ st.semente=(st.semente*7+13)%100000; st.troca={}; desenhar(); return; }
      if(t.closest('[data-ver]')){ fechar(); return; }
      if(t.closest('[data-g]')){ if(!navigator.geolocation){ toast('Este aparelho não dá a localização.'); return; } navigator.geolocation.getCurrentPosition(g=>{ st.p={lat:Math.round(g.coords.latitude*100)/100,lon:Math.round(g.coords.longitude*100)/100,n:'onde estás'}; gravar('dc_sabado_p',st.p); st.troca={}; desenhar(); },()=>toast('Não consegui saber onde estás. Escreve a tua terra.'),{maximumAge:6e5,timeout:15000}); return; }
      if(t.closest('[data-gm]')&&P){ const L=P.dias[0].pecas.filter(x=>x.lat!=null), c=x=>x.lat.toFixed(5)+','+x.lon.toFixed(5), last=L[L.length-1];
        window.open('https://www.google.com/maps/dir/?api=1&travelmode=driving&origin='+c(st.p)+'&destination='+c(last)+(L.length>1?'&waypoints='+encodeURIComponent(L.slice(0,-1).slice(0,9).map(c).join('|')):''),'_blank'); return; }
      if(t.closest('[data-rd]')&&P){ if(window.RADIO){ fechar(); RADIO.tocar({p:P.dias[0].c}); } return; }
      if(t.closest('[data-sh]')&&P){ partilhar(P); return; } };
    const f=b.querySelector('[data-f]'); f.onsubmit=e=>{ e.preventDefault(); const q=f.t.value.trim(); if(!q){ if(st.p){ desenhar(); } else f.t.focus(); return; } const X=findPlace(norm(q)); if(!X){ toast('Não encontrei «'+q+'». Escreve uma localidade, por exemplo Coimbra.'); return; } st.p={lat:Math.round(X.lat*100)/100,lon:Math.round(X.lon*100)/100,n:q}; gravar('dc_sabado_p',st.p); st.troca={}; desenhar(); };
  }
  async function partilhar(P){ const tr=Object.entries(st.troca).filter(([,v])=>v).map(([k,v])=>k+'~'+v).join('.');
    const url=location.origin+location.pathname+'#sabado='+[st.p.lat,st.p.lon,st.tempo,st.quem,st.semente,encodeURIComponent(st.p.n||''),tr].join(',');
    const txt='O nosso '+(st.tempo==='fds'?'fim de semana':'sábado')+' em '+P.dias.map(D=>D.terra).join(' e ')+': '+P.dias[0].pecas.slice(0,3).map(x=>x.t).join(', ')+'…';
    if(window.DCROT){ DCROT.partilhar({t:'O nosso '+(st.tempo==='fds'?'fim de semana':'sábado')+' em '+P.dias.map(D=>D.terra).join(' e '),ms:P.dias.flatMap(D=>D.pecas.map(x=>x.m).filter(Boolean)),a:url.split('#')[1],p:'r',txt}); return; } // página leve r/ (24 nov 2026)
    try{ if(navigator.share){ await navigator.share({title:'De Caminho',text:txt,url}); return; } }catch(e){ if(e&&e.name==='AbortError') return; }
    try{ await navigator.clipboard.writeText(url); toast('Ligação copiada: cola-a numa mensagem.'); }catch(e){ toast(url); } }
  function doEndereco(){ const q=location.hash.match(/^#sabado=(so|dois|criancas|avos|cao)$/); if(q){ st.quem=q[1]; st.troca={}; abrir(); return true; } // #sabado=criancas: já com «com quem» escolhido (27 nov 2026, personas)
    const h=location.hash.match(/^#sabado(?:=([-\d.]+),([-\d.]+),(\w+),(\w+),(\d+),([^,]*),?([\w.~]*))?$/); if(!h) return false;
    if(h[1]){ let n=''; try{ n=decodeURIComponent(h[6]||''); }catch(e){} st={tempo:TEMPOS[h[3]]?h[3]:'dia',quem:QUEM[h[4]]?h[4]:'dois',p:{lat:+h[1],lon:+h[2],n},semente:+h[5]||1,troca:{}};
      (h[7]||'').split('.').forEach(x=>{ const r=x.split('~'); if(r.length===2&&/^\d\w{2}$/.test(r[0])) st.troca[r[0]]=+r[1]||0; }); }
    abrir(); return true; }
  addEventListener('hashchange',doEndereco); doEndereco();
  document.addEventListener('click',e=>{ if(e.target.closest('[data-sabado]')){ e.preventDefault(); abrir(); } });
  window.SABADO={abrir,fechar,plano:()=>plano(),estado:()=>st};
})();
