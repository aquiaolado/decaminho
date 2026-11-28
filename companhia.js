// Companhia de viagem (17 nov 2026, «o espírito inicial do De Caminho», Paulo): ouvir coisas ao longo da viagem,
// uma de cada vez, com silêncios pelo meio, poder pausar e voltar quando apetece, e às vezes uma pergunta para ir
// pensando, respondida só mais tarde. Não repete os avisos dos monumentos (esses continuam no aviso da estrada):
// fala da terra, da paisagem, das lendas, das palavras, dos produtos, do chão que se pisa e do «para que servia».
// Também serve em casa: «Diz-me alguma coisa» fala do sítio escolhido no mapa ou da viagem de ensaio (Jogar).
// Tudo corre no aparelho, com textos que o site já tem; a posição não sai do telemóvel.
// 19 nov 2026: conta também as histórias curtas dos monumentos (contos.js) ao passar perto e, sobretudo, ao parar
// ao pé de um (a história acaba sempre com «olha para…»), com a voz Raquel gravada (audio/contos/) quando existe.
// 28 nov 2026 (Paulo, a pé ao pé do Panteão: «disse uma ou duas coisas e depois parou»): modo «Sem parar». Calava-se porque
// 1) sem «Começar viagem» a posição era tirada uma vez só, e ao fim de 10 min «parado» ficava calada; 2) mesmo no «Muito»
// havia 2 min de silêncio entre falas; 3) com o ecrã desligado o navegador adormece a página. Agora, no «Sem parar», conta
// uma coisa a seguir à outra até se carregar em Parar (barra fixa em baixo, ou o botão pausa dos auscultadores / ecrã bloqueado);
// quando acaba o que há perto, alarga o raio (3 → 8 → 20 → 45 km) e passa aos temas da terra, sem repetir; segue a posição
// a pé com o próprio GPS; e mantém a página acordada com um som inaudível e os controlos de multimédia (Media Session).
(function(){
  if(typeof M==='undefined') return;
  const RIT={pouco:600,vez:300,muito:120,sempre:0};        // segundos entre falas
  const NOMES={off:'Desligada',sempre:'Sem parar (até carregares em Parar)',pouco:'Pouco (de 10 em 10 min)',vez:'De vez em quando (5 min)',muito:'Muito (2 min)'};
  const ler=(k,d)=>{ try{ return localStorage.getItem(k)||d; }catch(e){ return d; } };
  const gravar=(k,v)=>{ try{ localStorage.setItem(k,v); }catch(e){} };
  let modo=ler('dc_comp','off'), pausa=modo==='sempre', ultFala=0, ultOcup=0, ultTipo='', pend=null, ultChao='', ultPos=null, ultMov=0, emGps=false, ultT=0, conducao=0, avisoPausa=0;
  const usados={}, passou=[], ditos=new Set();
  try{ JSON.parse(sessionStorage.getItem('dc_comp_ditos')||'[]').forEach(k=>ditos.add(k)); }catch(e){}
  const guardarDitos=()=>{ try{ sessionStorage.setItem('dc_comp_ditos',JSON.stringify([...ditos].slice(-400))); }catch(e){} };
  const agora=()=>Date.now()/1000;
  const minus=t=>String(t||'').replace(/^[A-ZÀ-Ý](?=[a-zà-ÿ])/,c=>c.toLowerCase());

  // onde estamos: o GPS ou a viagem de ensaio; em casa, o centro do mapa
  // 28 nov 2026: a pé, sem «Começar viagem», a Companhia segue a posição com o seu próprio GPS (aqui); se outra coisa
  // estiver a mexer no pos (viagem de ensaio, viagem com GPS), manda o pos
  let aqui=null, aquiW=null, posVisto=null, posMudou=0;
  function ondeEstou(casa){
    const gP=typeof pos!=='undefined'?pos:null;
    if(gP&&gP!==posVisto){ posVisto=gP; posMudou=agora(); }
    if(gP&&(typeof watch!=='undefined'&&watch!=null||!aqui||agora()-posMudou<90)) return gP;
    if(aqui) return aqui;
    if(gP) return gP;
    if(modo==='sempre') casa=true;
    if(casa&&typeof map!=='undefined'&&map&&map.getCenter){ const c=map.getCenter(); return {lat:c.lat,lng:c.lng,lon:c.lng}; }
    return null;
  }
  function perto(p,km,filtro,n){
    const out=[], hd=typeof heading!=='undefined'?heading:null;
    for(const m of M){ if(filtro&&!filtro(m)) continue;
      if(Math.abs(m.lat-p.lat)>km/90||Math.abs(m.lon-p.lon)>km/70) continue;
      const d=dist(p.lat,p.lon,m.lat,m.lon); if(d>km) continue;
      let w=d; if(hd!=null&&d>0.5){ const df=Math.abs(((bearing(p.lat,p.lon,m.lat,m.lon)-hd+540)%360)-180); if(df>90) w=d*2.5; }
      out.push({m,d,w});
    }
    return out.sort((a,b)=>a.w-b.w).slice(0,n||30);
  }
  // o artigo tira-se do próprio texto genérico («Uma fonte é…», «O pelourinho era…», «Os castros eram…»)
  function artigo(t,txt){ const a=(String(txt||'').match(/^(Uma|Um|As|Os|A|O)\s/)||[])[1]||'';
    const k={Uma:'uma ',A:'uma ',Um:'um ',O:'um ',As:'as ',Os:'os '}[a]; if(k) return k+minus(t);
    const w=minus(t).split(/\s+/)[0]; if(/s$/.test(w)) return (/as$/.test(w)?'as ':'os ')+minus(t);
    return (/(a|ção|dade|gem|fonte|ponte|torre)$/.test(w)?'uma ':'um ')+minus(t); }
  // índice da primeira história deste monumento ainda não contada (-1 se já contou todas)
  // 20 nov 2026: sem história própria, os textos «Para perceber» (pedagogicos.js) contam como histórias; a chave é a do tema
  // («pa:pel-foral»), para o mesmo tema não se repetir na viagem noutro monumento do mesmo tipo
  const contoChaveDe=(m,i)=>{ const k=typeof contoChave==='function'&&contoChave(m); if(k) return 'c:'+k+(i?'#'+i:'');
    const c=typeof contosDe==='function'&&contosDe(m)[i]; return c&&c[4]?'pa:'+c[4]:null; };
  const contoNovo=m=>{ const n=typeof contosDe==='function'?contosDe(m).length:0;
    for(let i=0;i<n;i++){ const ch=contoChaveDe(m,i); if(ch&&!ditos.has(ch)) return i; } return -1; };
  const curto=m=>{ const n=nomeVis(m).replace('…',''); return n.length>45?'um dos sítios daqui':n; };

  // tudo o que se pode dizer aqui, cada coisa com uma chave para não se repetir na viagem
  // f: fator do raio (1 = perto; no «Sem parar», quando se esgota o que há perto, 2.5, 6 e 15)
  function candidatos(p,f){
    f=f||1; const L=[], terras=new Set(), longe=d=>d>1.5?'Um pouco mais longe, a uns '+Math.round(d)+' quilómetros daqui: ':'';
    const add=(tipo,chave,txt,x)=>{ if(!ditos.has(chave)) L.push(Object.assign({tipo,chave,txt},x)); };
    if(typeof CHAO!=='undefined'&&typeof chaoDe==='function'){ const g=chaoDe(p.lat,p.lon);
      if(g&&g!==ultChao&&CHAO.g[g]) add('chao','chao:'+g+':'+Math.round(p.lat*10),()=>{ ultChao=g; const n=CHAO.g[g]; return 'O chão que pisas, por aqui, é '+minus(n[0])+'. '+frases(n[1],2)+' Repara: '+n[2]; }); }
    // as histórias curtas dos monumentos que estão perto (até 3 km, os que ficam à frente primeiro)
    // 20 nov 2026: com várias histórias no mesmo monumento, conta a primeira que ainda não contou nesta viagem
    if(typeof contoDe==='function') for(const {m,d,w} of perto(p,3*f,f>1?(m=>contoNovo(m)>=0):null)){ const i=contoNovo(m); if(i<0) continue; const pa=!contoChave(m); if(pa&&d>f) continue;
      // 28 nov 2026: um só «Para perceber» por sítio sem história própria (senão o mesmo mercado ocupava meia hora); os outros temas só quando se esgota o resto
      if(pa&&f<6&&ditos.has('pm:'+key(m))) continue;
      add('conto',contoChaveDe(m,i),()=>{ m._ci=i; if(pa){ ditos.add('pm:'+key(m)); guardarDitos(); } return longe(d)+contoTexto(m); },{m,d,w,audio:()=>{ m._ci=i; return typeof audioConto==='function'?audioConto(m):null; },ecra:()=>{ m._ci=i; const c=contoDe(m); return (d>1.5?'A '+Math.round(d)+' km · ':'')+(c[4]?'Para perceber':c[2]?'Uma lenda':'Uma história')+' de '+nomeVis(m).replace('…','')+': '+c[0]; }}); }
    // 20 nov 2026: os sítios geológicos da camada 2 também têm «Para perceber» (pedagX, no index.html): até 1,5 km,
    // contam como as histórias (um tema por sítio), com a chave do tema para não repetir o mesmo tema noutro sítio
    if(typeof pedagX==='function'&&typeof XT!=='undefined'){ if(typeof prepX==='function') prepX();
      for(const x of XT){ if(x.t!=='geossitio'&&x.t!=='geoparque') continue; if(Math.abs(x.lat-p.lat)>0.02*f||Math.abs(x.lon-p.lon)>0.03*f) continue;
        const d=dist(p.lat,p.lon,x.lat,x.lon); if(d>1.5*f||ditos.has('gx:'+x.nome)) continue; const L=pedagX(x), c=L.find(c=>!ditos.has('pa:'+c[3])); if(!c) continue;
        add('conto','pa:'+c[3],()=>{ ditos.add('gx:'+x.nome); return 'Aqui perto fica '+x.nome+'. '+c[0]+'. '+c[1]; },{d,w:d,ecra:()=>'Para perceber · '+x.nome+': '+c[0]}); } }
    for(const {m} of perto(p,8*f,null,30*Math.ceil(f))){
      const conc=m.conc||'', g=typeof genDe==='function'?(genDe(m)||{}):{};
      for(const fam of ['paisagem','historia','mesa','toponimo','estilo','santo']) for(const x of (g[fam]||[]))
        add(fam,'g:'+x.n[0],()=>(fam==='toponimo'||fam==='historia'?'Sabias que… ':'')+frases(x.n[3],3));
      const gt=(g.tipo||[])[0];
      if(gt&&!pend&&!/^(capela|igreja|ermida|casa|edif|solar|pal[aá]cio|quinta|museu|est[aá]tua|praia|jardim|miradouro|serra|lagoa)/i.test(gt.n[2])) add('pergunta','p:'+gt.n[0],()=>{ const t=gt.n[2], pl=/^(As|Os)\s/.test(gt.n[3])||/s$/.test(minus(t).split(/\s+/)[0]);
        pend={chave:'r:'+gt.n[0],at:agora()+Math.max(90,(RIT[modo]||300)*0.6),txt:'Lembras-te da pergunta? Aqui vai a resposta. '+gt.n[3]+(gt.n[4]?' '+frases(gt.n[4],1):'')};
        return 'Uma pergunta para ires pensando: para que '+(pl?'serviam ':'servia ')+artigo(t,gt.n[3])+'? Daqui a pouco conto-te.'; });
      // 26 nov 2026: «Neste dia»: o que aconteceu num dia como hoje neste monumento ou nesta terra (uma vez por dia)
      if(typeof nesteDiaDe==='function'){ const nd=nesteDiaDe(m);
        if(nd) add('neste','nd:'+(nd.terra||m.qid||m.nome)+':'+new Date().toISOString().slice(0,10),()=>{ const anos=new Date().getFullYear()-nd.ano, n=curto(m);
          const onde=nd.terra?'aqui em '+nd.terra:(n==='um dos sítios daqui'?'num dos sítios aqui perto':'ali, em '+n);
          return nd.k==='c'?'Faz hoje '+anos+' anos que '+(n==='um dos sítios daqui'?'um dos sítios aqui perto':n)+' recebeu a '+nd.t.replace(/^Classificação: /,'classificação de ').replace(/\.$/,'')+'.'
            :'Neste dia, há '+anos+' anos, '+onde+': '+nd.t; },{ecra:()=>'📅 Neste dia, em '+nd.ano+': '+nd.t}); }
      if(conc&&!terras.has(conc)){ terras.add(conc);
        // 28 nov 2026: no «Sem parar», também a terra: a gente e o chão do concelho (contexto.js) e a paisagem da região (paisagem.js)
        if(modo==='sempre'){
          if(typeof CONTEXTO!=='undefined'&&CONTEXTO[conc]) add('terra','ctx:'+conc+':'+new Date().toISOString().slice(0,10),()=>CONTEXTO[conc].replace(/^Estás a entrar em ([^.]+)\./,'Sobre $1.'),{ecra:()=>'🗺️ '+conc});
          const rg=regiaoDe(conc,m); if(rg!=null&&PAISAGEM.r[rg]) add('paisagem','pg:'+rg,()=>PAISAGEM.r[rg][2]+emFlor(m),{ecra:()=>'🌿 '+PAISAGEM.r[rg][1]});
        }
        const lt=typeof lendasDe==='function'?lendasDe(m).terra[0]:null;
        if(lt) add('lenda','l:'+lt.t,()=>'Por estas terras de '+conc+' há uma lenda. '+contaSe(lt.r));
        const n=typeof notaDe==='function'?notaDe(m):null;
        if(n&&n[1]) add('nota','n:'+n[0],()=>'Sabias que '+n[0]+' recebeu foral de '+n[1]+' em '+n[2]+'?'+(n[3]?' No fim do século dezanove tinha '+n[3].toLocaleString('pt-PT')+' fogos, quer dizer, casas habitadas.':''));
        if(typeof prodVoz==='function') add('produto','pr:'+conc,()=>prodVoz(m));
      }
      if(typeof esqDe==='function'&&window.LER&&LER.procurar){ const e=esqDe(m)[0], q=e&&LER.procurar(e), n=curto(m);
        if(q&&n!=='um dos sítios daqui') add('esquema','e:'+key(m),()=>{ botaoEsq(m,e); return 'Se parares em '+n+', procura '+q.n+'. '+q.f; },{ecra:()=>'📐 '+nomeVis(m).replace('…','')+': procura '+q.n+'. '+q.f}); }
      if(typeof palavrasVoz==='function'&&typeof DCV!=='undefined') add('palavra','w:'+m.qid+m.nome,()=>palavrasVoz(m));
      const lp=typeof lendasDe==='function'?lendasDe(m).proprias[0]:null;
      if(lp&&typeof announced!=='undefined'&&!announced.has(m.nome+m.lat)) add('lenda','l:'+lp.t,()=>{ const n=curto(m); return (n==='um dos sítios daqui'?'Num dos sítios aqui perto há uma lenda. ':'Ali perto, '+n+' tem uma lenda. ')+contaSe(lp.r); });
    }
    return L;
  }
  // uma de cada vez, a variar: nunca o mesmo tipo duas vezes seguidas, e primeiro os tipos menos ouvidos
  function escolher(p,f){
    const L=candidatos(p,f); if(!L.length) return null;
    // as histórias dos monumentos vêm primeiro, uma sim, outra não: a mais perto (à frente) depois de outra coisa qualquer
    if(ultTipo!=='conto'){ const cs=L.filter(c=>c.tipo==='conto').sort((a,b)=>a.w-b.w); if(cs.length) return cs[0]; }
    const pool=L.filter(c=>c.tipo!==ultTipo), base=pool.length?pool:L;
    const min=Math.min(...base.map(c=>usados[c.tipo]||0)), melhores=base.filter(c=>(usados[c.tipo]||0)===min);
    const tipos=[...new Set(melhores.map(c=>c.tipo))], t=tipos[Math.floor(Math.random()*tipos.length)];
    return melhores.find(c=>c.tipo===t);
  }
  function dizer(txt,depois,audio,ecra){ if(!txt||!window.Voz||(!Voz.disponivel&&!audio)) return false; Voz.falar(txt,{audio,aoAcabar:()=>{ ultOcup=agora(); if(depois) depois(); encadear(); }}); ultFala=agora(); ultOcup=agora(); mostrar(ecra||txt); return true; }
  const RAIOS=[1,2.5,6,15];
  function falarUma(p,raios){
    for(const f of (raios||[1])) for(let i=0;i<6;i++){ const c=escolher(p,f); if(!c) break; ditos.add(c.chave); guardarDitos();
      const t=String(c.txt()||'').trim(); if(!t) continue; usados[c.tipo]=(usados[c.tipo]||0)+1; ultTipo=c.tipo; return dizer(t,null,c.audio?c.audio():null,c.ecra?c.ecra():null); }
    return false;
  }
  // ---------- «Sem parar» (28 nov 2026) ----------
  // a seguir a cada fala, a próxima vem logo (3 s), sem esperar pelo relógio de 10 s, que o navegador atrasa com o ecrã desligado
  let prox=null, esgotou=false;
  const semParar=()=>modo==='sempre'&&!pausa;
  function encadear(){ if(!semParar()) return; clearTimeout(prox); prox=setTimeout(seguinteJa,3000); }
  function seguinteJa(){ clearTimeout(prox); prox=null; if(!semParar()) return; if(window.RADIO&&RADIO.aTocar()) return; if(window.Voz&&Voz.aFalar()) return;
    const p=ondeEstou(true); if(!p){ mostrar('Liga a localização, escolhe um sítio no mapa ou começa uma viagem, e eu vou contando.'); return; }
    if(pend&&agora()>=pend.at){ const r=pend; pend=null; ditos.add(r.chave); dizer(r.txt); return; }
    if(falarUma(p,RAIOS)){ esgotou=false; return; }
    if(!esgotou){ esgotou=true; dizer('Por aqui, até uns quarenta quilómetros, já te contei tudo o que sei. Quando andares mais um bocado, continuo.'); } }
  // o próprio GPS, a pé (só se ninguém mais o tiver ligado)
  function gpsProprio(ligar){
    if(!ligar){ if(aquiW!=null&&navigator.geolocation) navigator.geolocation.clearWatch(aquiW); aquiW=null; return; }
    if(aquiW!=null||!navigator.geolocation||(typeof watch!=='undefined'&&watch!=null)) return;
    aquiW=navigator.geolocation.watchPosition(g=>{ aqui={lat:g.coords.latitude,lon:g.coords.longitude}; },()=>{ gpsProprio(false); },{enableHighAccuracy:true,maximumAge:10000,timeout:30000});
  }
  // manter a página acordada com o ecrã desligado: um som inaudível em ciclo (o navegador não adormece páginas que tocam som)
  // e os controlos de multimédia no ecrã bloqueado e nos auscultadores: pausa, seguinte e parar
  let acorda=null;
  function somMudo(){ const n=8000*2, b=new ArrayBuffer(44+n*2), v=new DataView(b), w=(o,t)=>{ for(let i=0;i<t.length;i++) v.setUint8(o+i,t.charCodeAt(i)); };
    w(0,'RIFF'); v.setUint32(4,36+n*2,true); w(8,'WAVEfmt '); v.setUint32(16,16,true); v.setUint16(20,1,true); v.setUint16(22,1,true); v.setUint32(24,8000,true); v.setUint32(28,16000,true); v.setUint16(32,2,true); v.setUint16(34,16,true); w(36,'data'); v.setUint32(40,n*2,true);
    for(let i=0;i<n;i++) v.setInt16(44+i*2,(Math.random()*3|0)-1,true);
    return URL.createObjectURL(new Blob([b],{type:'audio/wav'})); }
  const MS='mediaSession' in navigator;
  function maos(){ if(!MS) return; const A=(k,fn)=>{ try{ navigator.mediaSession.setActionHandler(k,fn); }catch(e){} };
    A('play',()=>{ if(pausa) bp.onclick(); }); A('pause',()=>{ if(!pausa) bp.onclick(); }); A('stop',()=>desligar());
    A('nexttrack',()=>outra()); A('previoustrack',null); A('seekbackward',null); A('seekforward',null);
    try{ navigator.mediaSession.metadata=new MediaMetadata({title:'Companhia de viagem',artist:'De Caminho',album:'Sem parar',artwork:[{src:'marca/icone-512.png',sizes:'512x512',type:'image/png'}]}); navigator.mediaSession.playbackState=pausa?'paused':'playing'; }catch(e){} }
  function acordado(ligar){
    if(ligar){ try{ if(!acorda){ acorda=new Audio(somMudo()); acorda.loop=true; acorda.volume=0.05; } const pr=acorda.play(); if(pr&&pr.catch) pr.catch(()=>{}); }catch(e){} maos(); }
    else{ if(acorda) try{ acorda.pause(); }catch(e){} if(MS) try{ navigator.mediaSession.playbackState=modo==='sempre'?'paused':'none'; }catch(e){} }
  }
  function outra(){ if(modo!=='sempre') return; if(pausa){ pausa=false; estado(); acordado(true); } if(window.Voz) Voz.calar(); clearTimeout(prox); prox=setTimeout(seguinteJa,400); }
  function desligar(){ modo='off'; gravar('dc_comp','off'); if(sel) sel.value='off'; pausa=false; clearTimeout(prox); if(window.Voz) Voz.calar(); acordado(false); gpsProprio(false);
    if(MS) try{ navigator.mediaSession.metadata=null; navigator.mediaSession.playbackState='none'; }catch(e){} estado(); mostrar('Companhia desligada. Quando quiseres, escolhe outra vez «Sem parar».'); }
  // ao voltar a ver o ecrã: se o navegador cortou a voz enquanto estava desligado, continua logo
  document.addEventListener('visibilitychange',()=>{ if(!document.hidden&&semParar()&&!(window.Voz&&Voz.aFalar())) encadear(); });

  let concVisto=null, concDito=null, regDita, gpsPedido=false;
  // região de vegetação de um concelho (paisagem.js); Lagoa e Calheta existem em dois sítios: decide pela longitude
  // o que está em flor por estes dias (paisagem.js, iNaturalist): três nomes, para juntar à frase da paisagem
  const emFlor=p=>{ const F=typeof PAISAGEM!=='undefined'&&PAISAGEM.f; if(!F||!p) return '';
    const r=p.lon<-20?'acores':p.lat<34?'madeira':p.lat>=41?'norte':p.lat>=39.5?'centro':'sul', L=((F[r]||{})[new Date().getMonth()+1]||[]).slice(0,3);
    return L.length===3?' Por esta altura vê-se em flor: '+L[0]+', '+L[1]+' e '+L[2]+'.':''; };
  const regiaoDe=(c,p)=>{ if(typeof PAISAGEM==='undefined') return null; const C=PAISAGEM.c;
    if(C[c]!=null) return C[c]; const k=c+(p&&p.lon<-20?' (Açores)':c==='Lagoa'?' (Algarve)':' (Madeira)'); return C[k]!=null?C[k]:null; };
  function tick(){
    if(window.RADIO&&RADIO.aTocar()) return;   // com a Rádio do caminho a tocar, a companhia fica calada
    const p=ondeEstou(modo==='sempre'), t=agora();
    const gps=typeof watch!=='undefined'&&watch!=null;
    // fim da viagem: fecha o que ficou em aberto
    if(emGps&&!gps&&modo!=='off'&&pend){ const r=pend; pend=null; dizer('Antes de acabar: '+r.txt.replace(/^Lembras-te da pergunta\? /,'lembras-te da pergunta? ')); }
    emGps=gps;
    if(p){ if(!ultPos||dist(ultPos.lat,ultPos.lon,p.lat,p.lon)>0.05){
        // Pausa com sentido: conta só o tempo a conduzir (mais de 15 km/h) com o GPS ligado
        if(gps&&ultPos&&ultT){ const dt=t-ultT, v=dist(ultPos.lat,ultPos.lon,p.lat,p.lon)/(dt/3600); if(dt<120&&v>15) conducao+=dt; }
        ultPos={lat:p.lat,lon:p.lon}; ultMov=t; ultT=t; }
      else if(t-ultMov>600){ conducao=0; avisoPausa=0; } }
    if(gps&&p&&conducao>=110*60&&t-avisoPausa>1800&&typeof pausaPerto==='function'&&!(window.Voz&&Voz.aFalar())){
      avisoPausa=t; const b=pausaPerto(p,typeof heading!=='undefined'?heading:null,15);
      const vozOn=!document.getElementById('voz')||document.getElementById('voz').checked;
      const txt='Já vais há quase duas horas ao volante. Que tal uma pausa'+(b?' em '+(curto(b.m)==='um dos sítios daqui'?short(b.m.nome):curto(b.m))+', daqui a uns '+Math.round(b.d)+' quilómetros'+(typeof extraPausa==='function'&&extraPausa(b.m)?', com '+extraPausa(b.m).replace(/^\S+\s/,'')+' ao pé':''):'')+'? Quinze minutos chegam para esticar as pernas.';
      if(typeof toast==='function') toast('☕ '+txt); if(vozOn) dizer(txt); return; }
    if(modo!=='off'&&aquiW==null&&!(typeof watch!=='undefined'&&watch!=null)&&!gpsPedido){ gpsPedido=true;   // a pé: segue a posição, se já houver licença
      if(navigator.permissions) navigator.permissions.query({name:'geolocation'}).then(r=>{ if(r.state==='granted'&&modo!=='off') gpsProprio(true); }).catch(()=>{}); }
    if(modo==='off'||!p) return;
    // 23 nov 2026: «A terra por onde passas»: ao entrar num concelho (o do sítio mais perto, igual em dois toques seguidos), uma frase com a gente,
    // o chão e o que o distingue (contexto.js, INE e Copernicus). Uma vez por concelho e por dia; nunca a interromper outra fala.
    if(gps&&typeof CONTEXTO!=='undefined'){ const o=perto(p,3).sort((a,b)=>a.d-b.d)[0], c=o&&o.m.conc;
      if(c&&c===concVisto&&concDito===null) concDito=c;   // o concelho onde se começa não se anuncia
      if(c&&c===concVisto&&c!==concDito&&CONTEXTO[c]&&!(window.Voz&&Voz.aFalar())&&t-ultOcup>=15){
        concDito=c; const k='ctx:'+c+':'+new Date().toISOString().slice(0,10);
        if(!ditos.has(k)){ ditos.add(k); guardarDitos();
          // 28 nov 2026: «O que vês na paisagem» (paisagem.js): ao mudar de região de vegetação, junta uma frase sobre o que se vê
          const rg=regiaoDe(c,p), fr=(rg!=null&&rg!==regDita&&regDita!==undefined)?' '+PAISAGEM.r[rg][2]+emFlor(p):''; if(rg!=null) regDita=rg;
          dizer(CONTEXTO[c]+fr,null,null,'🗺️ '+CONTEXTO[c]+fr); return; } }
      if(c&&regDita===undefined) regDita=regiaoDe(c,p);   // a região onde se começa não se anuncia
      if(c) concVisto=c; }
    if(pausa){ // guarda por onde passou, para contar numa frase quando voltar
      for(const {m,d} of perto(p,0.8)) if(d<0.8&&scoreOf(m)>=3&&!passou.includes(m)) passou.push(m);
      return; }
    if(window.Voz&&Voz.aFalar()){ ultOcup=t; return; }
    if(t-ultOcup<(modo==='sempre'?3:40)) return;  // silêncio depois de qualquer fala (também dos avisos); no «Sem parar», 3 s
    // parou ao pé de um monumento com história (a menos de 250 m, sem andar há um minuto): conta-a logo, uma vez
    if(t-ultMov>=60&&t-ultMov<1800&&typeof contoDe==='function'){
      const o=perto(p,0.25).filter(o=>contoNovo(o.m)>=0).sort((a,b)=>a.d-b.d)[0];
      const c=o&&candidatos(p).find(c=>c.tipo==='conto'&&c.m===o.m);
      if(c){ ditos.add(c.chave); guardarDitos(); usados.conto=(usados.conto||0)+1; ultTipo='conto';
        dizer('Já que paraste aqui, conto-te uma coisa. '+c.txt(),null,c.audio(),c.ecra()); return; } }
    // 19 nov 2026: parado ao pé de um monumento com esquema «Ler um monumento»: propõe-no uma vez, com o «Já viste…?»
    // da parte que ainda não viste, e deixa no ecrã o botão para abrir a ficha com o esquema aberto
    if(t-ultMov>=60&&t-ultMov<1800&&typeof esqDe==='function'&&window.LER&&LER.jaViste){
      const o=perto(p,0.15).filter(o=>!ditos.has('e:'+key(o.m))&&esqDe(o.m).length).sort((a,b)=>a.d-b.d)[0];
      if(o){ const m=o.m, e=esqDe(m)[0], jv=LER.jaViste(e); ditos.add('e:'+key(m)); guardarDitos(); (window.ESQ_DITO=window.ESQ_DITO||new Set()).add(key(m)); if(typeof esqVoz==='function') esqVoz(m);
        dizer('Já que estás aqui, tens o esquema para '+e[1].replace(/^Ler /,'ler ')+'. '+jv,null,null,'📐 '+e[1]+(jv?'. '+jv:''));
        botaoEsq(m,e); return; } }
    // 22 nov 2026: «Como era» (comoera/): parado há 3 min ao pé de um sítio que pede um desses esquemas, lembra-o uma vez, com o botão para o abrir
    if(t-ultMov>=180&&t-ultMov<1800&&window.CE&&CE.frase){
      const o=perto(p,0.2).filter(o=>!ditos.has('ce:'+key(o.m))&&CE.paraLocal(o.m).length).sort((a,b)=>a.d-b.d)[0];
      if(o){ const m=o.m, f=CE.frase(m), md=CE.ultimo; ditos.add('ce:'+key(m)); guardarDitos();
        if(f&&md){ dizer(f,null,null,'🕰️ '+f); botaoCE(md); return; } } }
    if(modo==='sempre'){ if(!prox) seguinteJa(); return; }  // «Sem parar»: nunca se cala por estar parado
    if(t-ultMov>600) return;                      // parado há mais de 10 min: fica calada
    if(pend&&t>=pend.at){ const r=pend; pend=null; ditos.add(r.chave); dizer(r.txt); return; }
    if(t-ultFala<(RIT[modo]||300)) return;
    falarUma(p);
  }
  setInterval(tick,10000);

  // ---------- no ecrã ----------
  const css=document.createElement('style');
  css.textContent='.comp.off .ct,.comp.off #compj{display:none}.comp{margin:8px 0 10px;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--card);display:flex;flex-wrap:wrap;gap:8px;align-items:center}'+
    '.comp b{font-weight:600}.comp select,.comp button{font:inherit;padding:6px 10px;border-radius:9px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}'+
    '.comp button.on{background:var(--acc);color:var(--on);border-color:var(--acc)}.comp .ct{flex-basis:100%;font-size:13px;color:var(--mut);margin:0}'+
    '#compbar .rk{flex-basis:100%}#compbar .rt{cursor:default;white-space:normal;font-size:13.5px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}@media (max-width:760px){html:has(.dcbar) #compbar,html:has(.dcbar) #radio{bottom:calc(74px + env(safe-area-inset-bottom))}}#compbar .rb button.x{width:auto;border-radius:21px;padding:0 14px;font:600 15px Inter,sans-serif;background:#c0392b}';
  document.head.appendChild(css);
  const box=document.createElement('div'); box.className='comp'; box.id='comp';
  box.innerHTML='<b>🎧 Companhia de viagem</b> <label><span class="sr">Quanto falar</span><select id="compm" aria-label="Quanto deve falar a companhia de viagem">'+
    Object.entries(NOMES).map(([k,v])=>'<option value="'+k+'"'+(k===modo?' selected':'')+'>'+v+'</option>').join('')+'</select></label>'+
    '<button type="button" id="compp" hidden>⏸ Pausar</button><button type="button" id="compj">Diz-me alguma coisa</button><button type="button" id="compr" title="As histórias gravadas, como música: no carro, o botão «seguinte» do volante passa à próxima">📻 Rádio do caminho</button>'+
    '<p class="ct" id="compt">Vai contando as histórias dos monumentos por onde passas (e a do sítio onde paras), coisas da terra, das lendas e do chão que pisas. Em «Sem parar», conta uma coisa a seguir à outra até carregares em Parar (também com o botão pausa dos auscultadores ou do ecrã bloqueado). Em casa, fala do sítio que tens no mapa.</p>';
  // 27 nov 2026 (arrumação antes do teste): a pé («Estou aqui»), o que há perto vem primeiro e a Companhia vai para depois da lista;
  // de carro, fica antes, como sempre
  const ancora=document.getElementById('hero'), lista=document.getElementById('list'), perfS=document.getElementById('perf');
  const arrumar=()=>{ if(!ancora||!ancora.parentNode) return; if(perfS&&perfS.value==='pe'&&lista) lista.after(box); else ancora.parentNode.insertBefore(box,ancora); };
  arrumar(); if(perfS) perfS.addEventListener('change',arrumar);
  const sel=document.getElementById('compm'), bp=document.getElementById('compp'), bj=document.getElementById('compj'), ct=document.getElementById('compt');
  document.getElementById('compr').onclick=()=>{ if(window.RADIO) RADIO.tocar(); else if(typeof toast==='function') toast('Um momento, a rádio ainda está a carregar.'); };
  function mostrar(txt){ if(ct) ct.textContent='🎧 '+txt; const b=document.getElementById('compe'); if(b) b.remove(); const r=document.getElementById('compbt'); if(r) r.textContent=txt; }
  // 28 nov 2026: no «Sem parar», uma barra fixa em baixo, sempre à vista, com Pausar, Outra e Parar
  const bar=document.createElement('div'); bar.id='compbar'; bar.className='radio'; bar.hidden=true; bar.setAttribute('role','region'); bar.setAttribute('aria-label','Companhia de viagem');
  bar.innerHTML='<span class="rk">🎧 Companhia de viagem · sem parar</span><span class="rt" id="compbt">A preparar a primeira coisa…</span>'+
    '<span class="rb"><button type="button" id="compbp" aria-label="Pausar">❚❚</button><button type="button" id="compbn" aria-label="Outra coisa">⏭</button><button type="button" class="x" id="compbx">Parar</button></span>';
  document.body.appendChild(bar);
  document.getElementById('compbp').onclick=()=>bp.onclick();
  document.getElementById('compbn').onclick=()=>outra();
  document.getElementById('compbx').onclick=()=>desligar();
  // botão para abrir a ficha do sítio com o esquema já aberto (fica até à fala seguinte)
  function botaoEsq(m,e){ setTimeout(()=>{ if(!ct||document.getElementById('compe')) return; const b=document.createElement('button'); b.type='button'; b.id='compe'; b.textContent='📐 Abrir «'+e[1]+'»';
    b.onclick=()=>{ if(typeof esqVoz==='function') esqVoz(m); if(typeof showHero==='function'){ showHero({m,d:0,b:0}); const h=document.getElementById('hero'); if(h&&h.scrollIntoView) h.scrollIntoView({behavior:'smooth'}); } };
    ct.parentNode.insertBefore(b,ct); },0); }
  function botaoCE(md){ setTimeout(()=>{ if(!ct||document.getElementById('compe')) return; const a=document.createElement('a'); a.id='compe'; a.className='bt'; a.href='comoera/#'+md.id; a.textContent='🕰️ Abrir «'+md.titulo+'»';
    ct.parentNode.insertBefore(a,ct); },0); }
  // 27 nov 2026: desligada, a caixa fica numa linha, para não empurrar os resultados para baixo
  function estado(){ box.classList.toggle('off',modo==='off'); bp.hidden=modo==='off'; bp.textContent=pausa?'▶ Continuar':'⏸ Pausar'; bp.classList.toggle('on',pausa);
    bar.hidden=modo!=='sempre'; const b=document.getElementById('compbp'); if(b){ b.textContent=pausa?'▶':'❚❚'; b.setAttribute('aria-label',pausa?'Continuar':'Pausar'); }
    if(modo==='sempre'&&pausa){ const r=document.getElementById('compbt'); if(r) r.textContent='Em pausa. Toca em ▶ para eu continuar a contar.'; } }
  sel.onchange=()=>{ const era=modo; modo=sel.value; gravar('dc_comp',modo); pausa=false; if(window.Voz) Voz.acordar(); ultFala=agora()-(RIT[modo]||300)+20; estado(); if(typeof conta==='function') conta('companhia');
    if(modo==='sempre'){ if(window.RADIO&&RADIO.aTocar()) RADIO.parar(); acordado(true); gpsProprio(true); esgotou=false; clearTimeout(prox); prox=setTimeout(seguinteJa,800); }
    else if(era==='sempre'){ clearTimeout(prox); prox=null; acordado(false); if(MS) try{ navigator.mediaSession.metadata=null; navigator.mediaSession.playbackState='none'; }catch(e){} } };
  bp.onclick=()=>{
    if(!pausa){ pausa=true; passou.length=0; clearTimeout(prox); prox=null; if(window.Voz) Voz.calar(); if(modo==='sempre') acordado(false); estado(); return; }
    pausa=false; estado(); ultFala=agora(); if(window.Voz) Voz.acordar();
    if(modo==='sempre'){ acordado(true); gpsProprio(true); }
    const nomes=passou.slice(0,3).map(curto).filter(n=>n!=='um dos sítios daqui'); passou.length=0;
    if(nomes.length) dizer('Enquanto estiveste em silêncio, passaste por '+(nomes.length>1?nomes.slice(0,-1).join(', ')+' e '+nomes[nomes.length-1]:nomes[0])+'. Vamos lá.');
    else if(pend&&agora()>=pend.at){ const r=pend; pend=null; dizer(r.txt); }
    else if(modo==='sempre'){ clearTimeout(prox); prox=setTimeout(seguinteJa,500); }
  };
  bj.onclick=()=>{ if(window.Voz) Voz.acordar(); const p=ondeEstou(true);
    if(!p){ mostrar('Escolhe um sítio no mapa, começa uma viagem ou joga uma viagem de ensaio, e eu conto-te coisas de lá.'); return; }
    if(pend){ const r=pend; pend=null; ditos.add(r.chave); dizer(r.txt); return; }
    if(!falarUma(p,modo==='sempre'?RAIOS:null)) mostrar('Por aqui já te contei tudo o que sei. Experimenta noutro sítio do mapa.'); };
  estado();
  window.Companhia={tick,dizer,escolher:(p,f)=>escolher(p||ondeEstou(true),f),candidatos:(p,f)=>candidatos(p||ondeEstou(true),f),parar:desligar,pausar:()=>{ if(!pausa) bp.onclick(); },aFalarSempre:semParar};
})();
