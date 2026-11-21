// De Caminho: «Agora perto de ti» e as pontes para as outras aplicações (19 nov 2026, relatório «ideias para um site
// incontornável», ideias 2 e 3). Carregado depois (DEPOIS no index.html); usa M, dist, scoreOf, nomeVis, estadoHorario,
// findPlace, norm, esc e toast do index.html, HORA (hora.js), MAIS (mais.js), PRODUTOS (produtos.js) e ENTRADA (entrada-dados.js).
// Tudo se calcula no aparelho: a posição nunca sai daqui (fica guardada, arredondada, só neste aparelho: dc_agora_p).
(function(){
  const $=id=>document.getElementById(id);
  const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
  const hh=d=>typeof HORA!=='undefined'?HORA.h(d,-8.6):d.getHours()+'h'+String(d.getMinutes()).padStart(2,'0');
  const hm=min=>String(Math.floor(min/60))+'h'+String(min%60).padStart(2,'0');
  const dur=min=>min>=60?'cerca de '+hm(min):min+' minutos';
  const kmTxt=d=>d<1?'aqui ao pé':(d<10?String(Math.round(d*10)/10).replace('.',','):Math.round(d))+' km';
  const aKm=d=>d<1?'aqui ao pé':'a '+kmTxt(d);
  const minCarro=d=>Math.max(3,Math.round(d*1.3/50*60));   // 30 % mais de caminho, a 50 km/h
  const ponto=(lat,lon,n)=>'#ponto='+lat.toFixed(5)+','+lon.toFixed(5)+','+encodeURIComponent(n);
  const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
  const gravar=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };

  // centro de cada concelho (média dos locais), para as feiras e as épocas
  let CC=null; function centros(){ if(CC) return CC; CC={}; const s={}; for(const m of M){ if(!m.conc) continue; const x=s[m.conc]||(s[m.conc]=[0,0,0]); x[0]+=m.lat; x[1]+=m.lon; x[2]++; }
    for(const c in s) CC[c]=[s[c][0]/s[c][2],s[c][1]/s[c][2]]; return CC; }
  function perto(p,raio,f){ const out=[]; const dl=raio/111, dg=raio/80; for(const m of M){ if(Math.abs(m.lat-p.lat)>dl||Math.abs(m.lon-p.lon)>dg) continue; if(f&&!f(m)) continue; const d=dist(p.lat,p.lon,m.lat,m.lon); if(d<=raio) out.push({m,d}); } return out; }
  const melhor=(l,n)=>l.map(x=>(x.v=scoreOf(x.m)/(1+x.d/8),x)).sort((a,b)=>b.v-a.v).slice(0,n);

  // feiras: «19 a 22 de novembro de 2026» dá datas certas; «fim de semana de finais de outubro» só o mês
  function feiras(){ if(typeof PRODUTOS==='undefined') return []; const vistas=new Map();
    for(const p of PRODUTOS.p) for(const f of (p[5]||[])){ const k=f[0]+'|'+f[2]; if(!vistas.has(k)) vistas.set(k,{n:f[0],q:f[1],terra:f[2],prod:[]}); vistas.get(k).prod.push(p[0]); }
    return [...vistas.values()]; }
  function quandoFeira(q,hoje){ const s=norm(q), a=hoje.getFullYear();
    let r=s.match(/(\d{1,2})(?: de ([a-zç]+))? a (\d{1,2}) de ([a-zç]+)(?: de (\d{4}))?/);
    if(r){ const m2=MESES.indexOf(r[4]), m1=r[2]?MESES.indexOf(r[2]):m2, y=r[5]?+r[5]:a; if(m1>=0&&m2>=0) return {ini:new Date(y,m1,+r[1]),fim:new Date(y,m2,+r[3],23,59)}; }
    r=s.match(/(\d{1,2}) de ([a-zç]+)(?: de (\d{4}))?/);
    if(r){ const m=MESES.indexOf(r[2]), y=r[3]?+r[3]:a; if(m>=0) return {ini:new Date(y,m,+r[1]),fim:new Date(y,m,+r[1],23,59)}; }
    const ms=MESES.map((m,i)=>s.includes(m)?i:-1).filter(i=>i>=0); return ms.length?{meses:ms}:null; }

  // o que é só hoje, ou só agora: cada coisa leva quando acaba (fim) para se ordenarem pela pressa
  function lista(p,quando){
    const agora=quando||new Date(), t=agora.getTime(), out=[], dia=agora.getDay(), fds=dia===0||dia>=5;
    const hoje0=new Date(agora.getFullYear(),agora.getMonth(),agora.getDate()), fimDia=hoje0.getTime()+864e5;
    // 1. o pôr do sol num sítio de vista
    if(p&&typeof HORA!=='undefined'){ const s=HORA.sol(agora,p.lat,p.lon);
      if(s.poe&&t<s.poe.getTime()&&s.poe.getTime()-t<4*36e5){
        const falta=Math.round((s.poe.getTime()-t)/6e4);
        let cand=[]; if(typeof XT!=='undefined') for(const x of XT){ if(x.t!=='miradouro') continue; if(Math.abs(x.lat-p.lat)>.25||Math.abs(x.lon-p.lon)>.3) continue; const d=dist(p.lat,p.lon,x.lat,x.lon); if(d<25&&minCarro(d)<falta-10) cand.push({n:x.nome||'Miradouro',lat:x.lat,lon:x.lon,d,v:3/(1+d/10)}); }
        perto(p,25,m=>/castelo|farol|miradouro|santuario|torre de menagem/.test(norm(m.nome))).forEach(x=>{ if(minCarro(x.d)<falta-10) cand.push({n:nomeVis(x.m),lat:x.m.lat,lon:x.m.lon,d:x.d,v:scoreOf(x.m)/3/(1+x.d/10)}); });
        cand.sort((a,b)=>b.v-a.v); const c=cand[0];
        if(c) out.push({ico:'🌅',k:'Até às '+hh(s.poe),t:'Pôr do sol: '+c.n,p:`O sol põe-se às ${hh(s.poe)}. Fica ${aKm(c.d)}, uns ${minCarro(c.d)} min de carro: ainda dá para chegar antes.`,href:ponto(c.lat,c.lon,c.n),fim:s.poe.getTime()}); } }
    // 2. ainda está aberto, mas fecha daqui a pouco
    if(p){ const min=agora.getHours()*60+agora.getMinutes();
      const l=perto(p,30,m=>m.hor&&scoreOf(m)>=6).filter(x=>{ const e=estadoHorario(x.m); if(!e||!e.aberto||!e.fecha) return false; const resta=e.fecha-min-minCarro(x.d); x.fecha=e.fecha; return resta>=30&&resta<=180; });
      melhor(l,2).forEach(x=>out.push({ico:'⏳',k:'Fecha às '+hm(x.fecha),t:nomeVis(x.m),p:`Ainda está aberto e fica ${aKm(x.d)}. Se fores agora, tens ${dur(x.fecha-min-minCarro(x.d))} lá dentro.`,href:ponto(x.m.lat,x.m.lon,nomeVis(x.m)),fim:hoje0.getTime()+x.fecha*6e4})); }
    // 3. de noite, os monumentos iluminados
    if(p&&typeof HORA!=='undefined'){ const s=HORA.sol(agora,p.lat,p.lon);
      if(s.poe&&t>s.poe.getTime()&&agora.getHours()<24&&agora.getHours()>=12){ melhor(perto(p,20,m=>!!m.noite),2).forEach(x=>out.push({ico:'🌙',k:'Esta noite',t:nomeVis(x.m),p:`De noite fica iluminado. ${aKm(x.d)[0].toUpperCase()+aKm(x.d).slice(1)}.`,href:ponto(x.m.lat,x.m.lon,nomeVis(x.m)),fim:fimDia})); } }
    // 4. o santo do dia: a festa e as igrejas e capelas dele aqui perto
    if(typeof ENTRADA!=='undefined'&&ENTRADA.santos){ const hojeTxt=agora.getDate()+' de '+MESES[agora.getMonth()];
      ENTRADA.santos.filter(s=>norm(s.d)===norm(hojeTxt)).forEach(s=>{ const nuc=norm(s.n.replace(/^(São|Santo|Santa|Senhora|Senhor|Rainha Santa)\s+(d[aoe]s?\s+)?/,''));
        let ig=p?melhor(perto(p,30,m=>norm(m.nome).includes(nuc)&&/igreja|capela|ermida|santuario|matriz|convento/.test(norm(m.nome))),1):[];
        const x=ig[0]; out.push({ico:'🙏',k:'Hoje',t:'Dia de '+s.n,p:'Festa de '+s.n+' ('+s.pr+').'+(x?` Aqui perto: ${nomeVis(x.m)}, ${aKm(x.d)}.`:''),href:x?ponto(x.m.lat,x.m.lon,nomeVis(x.m)):'palavras/#jogo',fim:fimDia}); }); }
    // 5. feiras a decorrer, ou já este fim de semana
    const cc=centros();
    feiras().forEach(f=>{ const q=quandoFeira(f.q,agora), c=cc[f.terra]; if(!q||!c) return; const d=p?dist(p.lat,p.lon,c[0],c[1]):null;
      if(p&&d>80) return;
      if(q.ini){ const ja=t>=q.ini.getTime()&&t<=q.fim.getTime(), breve=!ja&&q.ini.getTime()>t&&q.ini.getTime()-t<(fds?3:7)*864e5;
        if(!ja&&!breve) return;
        out.push({ico:'🎪',k:ja?'A decorrer, até '+q.fim.getDate()+' de '+MESES[q.fim.getMonth()]:'Começa a '+q.ini.getDate()+' de '+MESES[q.ini.getMonth()],t:f.n,p:`${f.terra}${d!=null?', '+aKm(d):''}. ${f.q[0].toUpperCase()+f.q.slice(1)}. Para provar: ${f.prod.slice(0,3).join(', ')}.`,href:ponto(c[0],c[1],f.terra),fim:ja?q.fim.getTime():q.ini.getTime()+7*864e5}); }
      else if(p&&q.meses.includes(agora.getMonth())&&d<50) out.push({ico:'🎪',k:'Este mês',t:f.n,p:`${f.terra}, ${aKm(d)}. ${f.q[0].toUpperCase()+f.q.slice(1)}: confirma a data no site da câmara.`,href:ponto(c[0],c[1],f.terra),fim:new Date(agora.getFullYear(),agora.getMonth()+1,1).getTime()+1}); });
    // 6. a época da paisagem e da mesa
    if(typeof MAIS!=='undefined'&&MAIS.epocaAgora){ MAIS.epocaAgora(p?p.lat:null,p?p.lon:null).filter(x=>!p||x.d<90).slice(0,p?2:1).forEach(x=>{ const o=x.onde[0];
      out.push({ico:x.e[5],k:'Agora é época',t:x.e[1],p:x.e[3]+(o?` Onde: ${o.c}${p?', '+aKm(o.d):''}.`:''),href:o?ponto(o.lat,o.lon,o.c):'calendario/',fim:new Date(agora.getFullYear(),agora.getMonth()+1,1).getTime()+2}); }); }
    // 7. dias do património nesta semana
    const a=agora.getFullYear(), ultSab=m=>{ const d=new Date(a,m+1,0); while(d.getDay()!==6) d.setDate(d.getDate()-1); return d; };
    [[new Date(a,3,18),'🏛️','Dia dos Monumentos e Sítios','Muitos monumentos abrem de graça ou com visitas especiais.'],[new Date(a,4,18),'🖼️','Dia Internacional dos Museus','Museus abertos, muitas vezes à noite e de graça.'],
     [ultSab(8),'🏰','Jornadas Europeias do Património','Um fim de semana de portas abertas e visitas guiadas por todo o país.']].forEach(([d,ico,tit,txt])=>{ const dd=(d.getTime()-hoje0.getTime())/864e5;
      if(dd>=0&&dd<=7) out.push({ico,k:dd===0?'Hoje':'Daqui a '+dd+(dd===1?' dia':' dias'),t:tit,p:txt,href:'calendario/',fim:d.getTime()+864e5}); });
    return out.sort((x,y)=>x.fim-y.fim);
  }

  // ---------- a caixa na entrada ----------
  const caixa=$('eagora');
  function onde(){ if(typeof pos!=='undefined'&&pos) return {lat:pos.lat,lon:pos.lon,n:'onde estás'}; return ler('dc_agora_p',null); }
  function desenhar(){ if(!caixa) return; const p=onde(), L=lista(p), el=$('eagl');
    $('eagp').textContent=p?(p.n==='onde estás'?'Perto de onde estás.':'Perto de '+p.n+'.'):'Em Portugal, hoje. Diz-nos onde estás para veres o que há perto.';
    el.innerHTML=L.length?L.slice(0,matchMedia('(max-width:560px)').matches?3:6).map(x=>`<a class="ecd eag" href="${esc(x.href)}"><div class="k">${x.ico} ${esc(x.k)}</div><h3>${esc(x.t)}</h3><p>${esc(x.p)}</p></a>`).join('')
      :'<p class="eagv">Agora não há nada com hora marcada'+(p?' aqui perto':'')+'. Vê a paragem de hoje, ou volta ao fim da tarde: há sempre um pôr do sol.</p>';
    caixa.hidden=false; }
  if(caixa){
    $('eaggps').onclick=()=>{ if(!navigator.geolocation){ toast('Este aparelho não dá a localização. Escreve a tua terra.'); return; }
      $('eaggps').disabled=true; navigator.geolocation.getCurrentPosition(g=>{ $('eaggps').disabled=false;
        gravar('dc_agora_p',{lat:Math.round(g.coords.latitude*100)/100,lon:Math.round(g.coords.longitude*100)/100,n:'onde estavas'}); desenhar(); },
        ()=>{ $('eaggps').disabled=false; toast('Não consegui saber onde estás. Escreve a tua terra.'); },{maximumAge:6e5,timeout:15000}); };
    $('eagf').addEventListener('submit',e=>{ e.preventDefault(); const q=$('eagq').value.trim(); if(!q) return; const P=findPlace(norm(q));
      if(!P){ toast('Não encontrei «'+q+'». Escreve uma localidade, por exemplo Coimbra.'); return; }
      gravar('dc_agora_p',{lat:Math.round(P.lat*100)/100,lon:Math.round(P.lon*100)/100,n:q}); $('eagq').value=''; desenhar(); });
    desenhar(); setInterval(()=>{ if(!$('entrada').hidden) desenhar(); },5*6e4);
    // as épocas e as feiras chegam noutros ficheiros: redesenhar quando chegarem
    let n=0; const esperar=setInterval(()=>{ if((typeof MAIS!=='undefined'&&typeof PRODUTOS!=='undefined'&&typeof HORA!=='undefined')||++n>40){ clearInterval(esperar); desenhar(); } },500);
  }

  // ---------- abrir a partir de outra aplicação (share_target do manifest: ?pt=título&px=texto&pu=ligação) ----------
  function partilhado(){ const q=new URLSearchParams(location.search); if(!q.has('pt')&&!q.has('px')&&!q.has('pu')) return;
    const tudo=[q.get('pt')||'',q.get('px')||'',q.get('pu')||''].join('\n');
    try{ history.replaceState(null,'',location.pathname); }catch(e){}
    const r=resolver(tudo);
    if(r){ toast('📍 '+r.n+': eis o que há perto.'); location.hash=ponto(r.lat,r.lon,r.n); }
    else toast('Não consegui perceber que sítio é. O Google Maps às vezes só manda uma ligação curta: partilha um lugar com nome, ou escreve-o aqui.'); }
  function resolver(txt){
    // coordenadas: geo:, @lat,lon, ?q=lat,lon, ll=, ou «38.7, -9.1» no texto
    let r=txt.match(/(?:geo:|@|[?&](?:q|ll|query|destination)=)(-?\d{1,2}\.\d+)(?:,|%2C)\s*(-?\d{1,3}\.\d+)/)||txt.match(/(-?\d{1,2}\.\d{3,}),\s*(-?\d{1,3}\.\d{3,})/);
    if(r){ const lat=+r[1], lon=+r[2]; if(lat>32&&lat<43&&lon>-32&&lon<-6){ const n=txt.split('\n').map(s=>s.trim()).find(s=>s&&!/^https?:|^geo:/.test(s)&&!/\d+\.\d{3,}/.test(s)); return {lat,lon,n:(n||'Ponto partilhado').slice(0,60)}; } }
    const linhas=txt.split(/\n|(?<=\D),\s*/).map(s=>s.replace(/https?:\S+/g,'').trim()).filter(s=>s.length>2);
    // a localidade do código postal (2300-000 Tomar): o monumento tem de ficar perto dela
    let cp=txt.match(/\d{4}-\d{3}\s+([^\n,]+)/), CP=cp?findPlace(norm(cp[1].trim())):null;
    // um monumento com este nome
    for(const l of linhas.slice(0,3)){ const n=norm(l); if(n.length<5) continue; let best=null,bv=0;
      for(const m of M){ if(CP&&dist(CP.lat,CP.lon,m.lat,m.lon)>25) continue; const a=norm(nomeVis(m)), b=norm(m.nome); let v=0; if(a===n||b===n) v=3; else if(a.startsWith(n)||b.startsWith(n)) v=2; else if(n.length>8&&(a.includes(n)||b.includes(n)||n.includes(a))) v=1; if(v) { v+=scoreOf(m)/100; if(v>bv){bv=v;best=m;} } }
      if(best&&bv>=1) return {lat:best.lat,lon:best.lon,n:nomeVis(best)}; }
    // a localidade do código postal (2300-000 Tomar) ou qualquer parte do endereço
    if(CP) return {lat:CP.lat,lon:CP.lon,n:cp[1].trim()};
    for(const l of linhas.slice().reverse()){ if(/^portugal$/i.test(l)) continue; const P=findPlace(norm(l)); if(P) return {lat:P.lat,lon:P.lon,n:l}; }
    return null; }
  partilhado();

  // ---------- levar as paragens da ida para o GPS (Google Maps com paragens; Waze só aceita um destino) ----------
  function navIda(I,box){ if(!box) return; if(!box.hidden){ box.hidden=true; return; } const st=I.stops||[];
    const top=new Set(st.map((x,i)=>({i,v:scoreOf(x.m)})).sort((a,b)=>b.v-a.v).slice(0,Math.min(5,st.length)).map(x=>x.i));
    box.innerHTML=`<p><b>Escolhe as paragens</b> (até 9; o Google Maps mostra-as pela ordem do caminho):</p><div class="navl">${st.map((x,i)=>`<label><input type="checkbox" value="${i}" ${top.has(i)?'checked':''}> ${esc(nomeVis(x.m))}</label>`).join('')}</div>
      <div class="acts"><button type="button" class="pri" data-g>Abrir no Google Maps</button><button type="button" data-w>Waze: só a primeira</button></div><p class="meta" data-n></p>`;
    box.hidden=false;
    const esc1=()=>[...box.querySelectorAll('input:checked')].map(c=>st[+c.value]).sort((a,b)=>a.at-b.at);
    const nota=box.querySelector('[data-n]'), conta=()=>{ const n=esc1().length; nota.textContent=n>9?'São '+n+': o Google Maps só aceita 9. Tira algumas.':n?n+(n>1?' paragens escolhidas.':' paragem escolhida.'):'Sem paragens, vai direto.'; };
    box.addEventListener('change',conta); conta();
    const c=p=>p.lat.toFixed(5)+','+p.lon.toFixed(5);
    box.querySelector('[data-g]').onclick=()=>{ const l=esc1().slice(0,9); window.open('https://www.google.com/maps/dir/?api=1&travelmode=driving&origin='+c(I.A)+'&destination='+c(I.B)+(l.length?'&waypoints='+encodeURIComponent(l.map(x=>c(x.m)).join('|')):''),'_blank'); };
    box.querySelector('[data-w]').onclick=()=>{ const l=esc1(), p=l.length?l[0].m:I.B; window.open('https://waze.com/ul?ll='+c(p)+'&navigate=yes','_blank'); };
  }

  window.AGORA={lista,desenhar,resolver,navIda,quandoFeira};
})();
