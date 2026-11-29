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
  const NOMES={off:'Desligada',auto:'Conforme o andamento (a pé muito, de carro pouco)',sempre:'Sem parar (até carregares em Parar)',pouco:'Pouco (de 10 em 10 min)',vez:'De vez em quando (5 min)',muito:'Muito (2 min)'};
  const ler=(k,d)=>{ try{ return localStorage.getItem(k)||d; }catch(e){ return d; } };
  const gravar=(k,v)=>{ try{ localStorage.setItem(k,v); }catch(e){} };
  let modo=ler('dc_comp',window.DCApp?'auto':'off'), pausa=modo==='sempre'||modo==='auto', ultFala=0, ultOcup=0, ultTipo='', pend=null, ultChao='', ultPos=null, ultMov=0, emGps=false, ultT=0, conducao=0, avisoPausa=0;
  const usados={}, passou=[], ditos=new Set();
  try{ JSON.parse(sessionStorage.getItem('dc_comp_ditos')||'[]').forEach(k=>ditos.add(k)); }catch(e){}
  const guardarDitos=()=>{ try{ sessionStorage.setItem('dc_comp_ditos',JSON.stringify([...ditos].slice(-400))); }catch(e){} };
  const agora=()=>Date.now()/1000;
  const minus=t=>String(t||'').replace(/^[A-ZÀ-Ý](?=[a-zà-ÿ])/,c=>c.toLowerCase());

  // onde estamos: o GPS ou a viagem de ensaio; em casa, o centro do mapa
  // 28 nov 2026: a pé, sem «Começar viagem», a Companhia segue a posição com o seu próprio GPS (aqui); se outra coisa
  // estiver a mexer no pos (viagem de ensaio, viagem com GPS), manda o pos
  let aqui=null, aquiW=null, posVisto=null, posMudou=0, posN=0, emCasa=false, hdAqui=null, vAqui=0, aquiAnt=null;
  // o rumo e a velocidade: os da viagem (GPS ou viagem de ensaio) ou, a pé, os do GPS da Companhia
  const usaAqui=()=>!!aqui&&!(typeof watch!=='undefined'&&watch!=null)&&!(typeof pos!=='undefined'&&pos&&agora()-posMudou<90);
  const hdC=()=>usaAqui()?hdAqui:(typeof heading!=='undefined'?heading:null);
  const vC=()=>usaAqui()?vAqui:(typeof velKmh!=='undefined'&&velKmh!=null?velKmh:0);
  const alcC=()=>typeof alcanceKm==='function'?alcanceKm(vC()):0.25;
  const ladoC=(p,o)=>typeof aoLado==='function'?aoLado(p.lat,p.lon,o,hdC(),vC()):(dist(p.lat,p.lon,o.lat,o.lon)<=0.25?{d:dist(p.lat,p.lon,o.lat,o.lon)}:null);
  function ondeEstou(casa){ emCasa=false;
    const gP=typeof pos!=='undefined'?pos:null;
    if(gP&&gP!==posVisto){ posVisto=gP; posN=agora()-posMudou<90?posN+1:1; posMudou=agora(); }
    const viva=typeof watch!=='undefined'&&watch!=null||posN>=2&&agora()-posMudou<90;   // GPS ligado ou viagem de ensaio a andar
    if(gP&&(viva||!aqui)){ emCasa=!viva; return gP; }   // um ponto parado escolhido (procura, mapa): como em casa
    if(aqui) return aqui;
    if(comBarra()) casa=true; emCasa=true;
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
    f=f||1; const L=[];
    const add=(tipo,chave,txt,x)=>{ if(!ditos.has(chave)) L.push(Object.assign({tipo,chave,txt},x)); };
    if(typeof CHAO!=='undefined'&&typeof chaoDe==='function'){ const g=chaoDe(p.lat,p.lon);
      if(g&&g!==ultChao&&CHAO.g[g]) add('chao','chao:'+g+':'+Math.round(p.lat*10),()=>{ ultChao=g; const n=CHAO.g[g]; return 'O chão que pisas, por aqui, é '+minus(n[0])+'. '+frases(n[1],2)+' Repara: '+n[2]; }); }
    // 28 nov 2026 (Paulo, Loures → Malveira): de um sítio concreto só se fala se estiver MESMO AO LADO, à frente e a tempo
    // (aoLado, no index.html: o alcance vem da velocidade). Se não houver nada ao lado, enche-se com o que é da terra onde se está
    // (lendas, foral, produtos, a gente e a paisagem, o chão) e com os textos gerais («para que servia», palavras, perguntas),
    // nunca com um monumento longe. Em casa (o centro do mapa), continua a servir o que está até 3 km do ponto escolhido.
    const juntos=[];
    if(emCasa) for(const o of perto(p,3)) juntos.push(o);
    else for(const o of perto(p,alcC()+0.1,null,60)){ const a=ladoC(p,o.m); if(a) juntos.push({m:o.m,d:a.d,w:a.d,a}); }
    // as histórias curtas dos monumentos ao lado (com várias histórias no mesmo monumento, a primeira que ainda não contou)
    if(typeof contoDe==='function') for(const {m,d,w} of juntos){ const i=contoNovo(m); if(i<0) continue; const pa=!contoChave(m);
      // um só «Para perceber» por sítio sem história própria (senão o mesmo mercado ocupava meia hora)
      if(pa&&ditos.has('pm:'+key(m))) continue;
      add('conto',contoChaveDe(m,i),()=>{ m._ci=i; if(pa){ ditos.add('pm:'+key(m)); guardarDitos(); } return contoTexto(m); },{m,d,w,ao:true,audio:()=>{ m._ci=i; return typeof audioConto==='function'?audioConto(m):null; },ecra:()=>{ m._ci=i; const c=contoDe(m); return (c[4]?'Para perceber':c[2]?'Uma lenda':'Uma história')+' de '+nomeVis(m).replace('…','')+': '+c[0]; }}); }
    // os sítios geológicos da camada 2 também têm «Para perceber» (pedagX): só os que estão ao lado
    if(typeof pedagX==='function'&&typeof XT!=='undefined'){ if(typeof prepX==='function') prepX();
      for(const x of XT){ if(x.t!=='geossitio'&&x.t!=='geoparque') continue; if(Math.abs(x.lat-p.lat)>0.03||Math.abs(x.lon-p.lon)>0.04) continue;
        const a=emCasa?(dist(p.lat,p.lon,x.lat,x.lon)<=1.5?{d:dist(p.lat,p.lon,x.lat,x.lon)}:null):ladoC(p,x); if(!a||ditos.has('gx:'+x.nome)) continue;
        const L=pedagX(x), c=L.find(c=>!ditos.has('pa:'+c[3])); if(!c) continue; const d=a.d;
        add('conto','pa:'+c[3],()=>{ ditos.add('gx:'+x.nome); return 'Aqui ao lado fica '+x.nome+'. '+c[0]+'. '+c[1]; },{d,w:d,ao:true,ecra:()=>'Para perceber · '+x.nome+': '+c[0]}); } }
    // o que é de um sítio concreto ao lado: o esquema para o ler, uma palavra do seu texto, a sua lenda, «neste dia» ali
    for(const {m} of juntos){
      if(typeof esqDe==='function'&&window.LER&&LER.procurar){ const e=esqDe(m)[0], q=e&&LER.procurar(e), n=curto(m);
        if(q&&n!=='um dos sítios daqui') add('esquema','e:'+key(m),()=>{ botaoEsq(m,e); return 'Se parares em '+n+', procura '+q.n+'. '+q.f; },{m,ao:true,ecra:()=>'📐 '+nomeVis(m).replace('…','')+': procura '+q.n+'. '+q.f}); }
      if(typeof palavrasVoz==='function'&&typeof DCV!=='undefined') add('palavra','w:'+m.qid+m.nome,()=>palavrasVoz(m),{m,ao:true});
      const lp=typeof lendasDe==='function'?lendasDe(m).proprias[0]:null;
      if(lp) add('lenda','l:'+lp.t,()=>{ const n=curto(m); return (n==='um dos sítios daqui'?'Aqui ao lado há uma lenda. ':'Aqui ao lado, '+n+' tem uma lenda. ')+contaSe(lp.r); },{m,ao:true});
      if(typeof nesteDiaDe==='function'){ const nd=nesteDiaDe(m);
        if(nd&&!nd.terra) add('neste','nd:'+(m.qid||m.nome)+':'+new Date().toISOString().slice(0,10),()=>{ const anos=new Date().getFullYear()-nd.ano, n=curto(m);
          return nd.k==='c'?'Faz hoje '+anos+' anos que '+(n==='um dos sítios daqui'?'este sítio aqui ao lado':n)+' recebeu a '+nd.t.replace(/^Classificação: /,'classificação de ').replace(/\.$/,'')+'.'
            :'Neste dia, há '+anos+' anos, ali em '+n+': '+nd.t; },{m,ao:true,ecra:()=>'📅 Neste dia, em '+nd.ano+': '+nd.t}); }
    }
    // a terra onde se está (o concelho e a freguesia do sítio mais perto, até 3 km): lendas, foral, produtos, a gente, a paisagem
    const o0=perto(p,3).sort((a,b)=>a.d-b.d)[0]||{}, m0=o0.m, m0d=o0.d;
    if(m0&&m0.conc){ const conc=m0.conc;
      if(typeof CONTEXTO!=='undefined'&&CONTEXTO[conc]) add('terra','ctx:'+conc+':'+new Date().toISOString().slice(0,10),()=>CONTEXTO[conc].replace(/^Estás a entrar em ([^.]+)\./,'Estás em $1.'),{ecra:()=>'🗺️ '+conc});
      const rg=regiaoDe(conc,m0); if(rg!=null&&PAISAGEM.r[rg]) add('paisagem','pg:'+rg,()=>PAISAGEM.r[rg][2]+emFlor(m0),{ecra:()=>'🌿 '+PAISAGEM.r[rg][1]});
      // 29 nov 2026: só as lendas da freguesia onde se está (o sítio mais perto a menos de 600 m); nunca de outro bairro da cidade
      if(m0d<=0.6) for(const lt of (typeof lendasDe==='function'?lendasDe(m0).terra:[])) add('lenda','l:'+lt.t,()=>'Por estas terras de '+(m0.freg&&m0.freg.length<30?m0.freg.replace(/^União das freguesias de /,''):conc)+' há uma lenda. '+contaSe(lt.r));
      const n=typeof notaDe==='function'?notaDe(m0):null;
      if(n&&n[1]) add('nota','n:'+n[0],()=>'Sabias que '+n[0]+' recebeu foral de '+n[1]+' em '+n[2]+'?'+(n[3]?' No fim do século dezanove tinha '+n[3].toLocaleString('pt-PT')+' fogos, quer dizer, casas habitadas.':''));
      if(typeof prodVoz==='function') add('produto','pr:'+conc,()=>prodVoz(m0));
    }
    // 28 nov 2026: a estrada ou a zona com história por onde se vai. As Linhas de Torres: a menos de 2 km de uma das suas obras militares
    if(typeof linhasTorres==='function'&&!ditos.has('lt')){ const o=perto(p,2,linhasTorres,1)[0];
      if(o) add('estrada','lt',()=>'Estás a passar pelas Linhas de Torres. A partir de outubro de 1809, por ordem de Wellington, começou a erguer-se em segredo uma cadeia de fortes de mar a rio para defender Lisboa, com mais de 150 redutos. Entre 9 e 11 de outubro de 1810 as tropas recolheram-se às Linhas e o exército francês de Masséna parou diante delas; em fevereiro de 1811 começou a retirada. Nestes montes à volta ainda há fortes dessa altura.',{ecra:()=>'⚔️ As Linhas de Torres'}); }
    // «Aqui ainda é…» (epocas.js): a zona da cidade por onde se vai, com o texto todo (de carro, o aviso só diz o nome da zona)
    if(typeof epocaEm==='function'&&typeof EP!=='undefined'&&EP.length){ const z=epocaEm(p.lat,p.lon); if(z) add('epoca','ep:'+z.n+z.f,()=>epTexto(z),{ecra:()=>'🕰️ '+z.f}); }
    // «Histórias à volta» (historias.js: o que já não existe, quem viveu, aqui aconteceu…) a menos de 1 km, as que a viagem ainda não disse
    if(typeof HI!=='undefined'&&HI.length){ for(const h of HI){ if(Math.abs(h.lat-p.lat)>0.012||Math.abs(h.lon-p.lon)>0.016) continue; if(typeof hiDitas!=='undefined'&&hiDitas.has(h)) continue;
        const d=dist(p.lat,p.lon,h.lat,h.lon); if(d>Math.max(1,h.r/1000)) continue;
        add('historia-local','hi:'+h.t+h.lat,()=>{ if(typeof hiDitas!=='undefined') hiDitas.add(h); return h.t.replace(/[«»]/g,'')+'. '+(typeof hiTexto==='function'?hiTexto(h):h.x); },{ecra:()=>h.t}); } }
    else if(typeof prepHist==='function') prepHist();
    // perto das Linhas de Torres, a pergunta dos fortes (que fala dos da costa) não se faz
    let ltP; const ltPerto=()=>ltP!==undefined?ltP:(ltP=typeof linhasTorres==='function'&&perto(p,4,linhasTorres,1).length>0);
    // 29 nov 2026 (Paulo, Caparica → Av. João XXI): os textos gerais só ligados ao que se passa. Primeiro um aspeto do que acabou
    // de passar (era maneirista? fala-se do maneirismo; para que servia; o santo), depois o que vem a seguir. Nunca um tema solto.
    const rel=[]; const t0=agora();
    for(const r of recentes) if(t0-r.t<900) rel.push({m:r.m,quando:'passou'});
    if(!emCasa){ const v=vC(); for(const o of perto(p,Math.min(6,alcC()*3)+0.1,null,40)){ if(rel.some(r=>r.m===o.m)) continue;
        const a=typeof aoLado==='function'?aoLado(p.lat,p.lon,o.m,hdC(),Math.max(v,20)*3):null; if(a&&a.d>alcC()*0.8) rel.push({m:o.m,quando:'frente',d:a.d}); } }
    for(const {m,quando} of rel.slice(0,8)){
      const g=typeof genDe==='function'?(genDe(m)||{}):{}, n=curto(m);
      const pre=n==='um dos sítios daqui'?(quando==='passou'?'Ainda sobre o sítio por onde acabaste de passar: ':'Daqui a nada passas por um sítio destes. '):(quando==='passou'?'Ainda sobre '+n+', por onde passaste: ':'Daqui a nada passas por '+n+'. ');
      for(const fam of ['estilo','tipo','santo','historia','toponimo']) for(const x of (g[fam]||[]).slice(0,1)){
        if(fam==='tipo'&&(typeof linhasTorres==='function'&&linhasTorres(m))) continue;
        add(fam,'g:'+x.n[0],()=>pre+frases(x.n[3],3),{m,rel:true,ecra:()=>(quando==='passou'?'↩ ':'↪ ')+nomeVis(m).replace('…','')+' · '+x.n[2]}); }
      const gt=(g.tipo||[])[0];
      if(quando==='passou'&&gt&&!pend&&!(typeof linhasTorres==='function'&&linhasTorres(m))&&!/^(capela|igreja|ermida|casa|edif|solar|pal[aá]cio|quinta|museu|est[aá]tua|praia|jardim|miradouro|serra|lagoa|esta[cç][aã]o|apeadeiro)/i.test(gt.n[2])) add('pergunta','p:'+gt.n[0],()=>{ const t=gt.n[2], pl=/^(As|Os)\s/.test(gt.n[3])||/s$/.test(minus(t).split(/\s+/)[0]);
        pend={chave:'r:'+gt.n[0],at:agora()+Math.max(90,ritmo()*0.6),txt:'Lembras-te da pergunta? Aqui vai a resposta. '+gt.n[3]+(gt.n[4]?' '+frases(gt.n[4],1):'')};
        const sj=String(gt.n[3]).match(/^(Uma|Um|As|Os|A|O)\s+((?:primeir[oa]s?|antig[oa]s?|velh[oa]s?|grandes?|pequen[oa]s?)\s+)?([^\s,.;:()]+)/), suj=sj?({Uma:'uma',A:'uma',Um:'um',O:'um',As:'as',Os:'os'}[sj[1]]+' '+((sj[2]||'')+sj[3]).toLowerCase()):artigo(t,gt.n[3]);
        return 'Uma pergunta para ires pensando, a propósito de '+(n==='um dos sítios daqui'?'onde passaste':n)+': para que '+(sj?(/^(As|Os)$/.test(sj[1])?'serviam ':'servia '):(pl?'serviam ':'servia '))+suj+'? Daqui a pouco conto-te.'; },{m,rel:true});
    }
    return L;
  }
  // uma de cada vez, a variar: nunca o mesmo tipo duas vezes seguidas, e primeiro os tipos menos ouvidos
  function escolher(p,f){
    const L=candidatos(p,f); if(!L.length) return null;
    // as histórias dos monumentos vêm primeiro, uma sim, outra não: a mais perto (à frente) depois de outra coisa qualquer
    if(ultTipo!=='conto'){ const cs=L.filter(c=>c.tipo==='conto').sort((a,b)=>a.w-b.w); if(cs.length) return cs[0]; }
    // 28 nov 2026: o que é do sítio ao lado passa à frente do enchimento (vai ficar para trás daqui a nada)
    { const ao=L.filter(c=>c.ao&&c.tipo!==ultTipo); if(ao.length) return ao[0]; }
    // 29 nov 2026: depois, um aspeto do que acabou de passar ou do que vem a seguir (pela ordem: o mais recente primeiro)
    { const rl=L.filter(c=>c.rel&&c.tipo!==ultTipo); if(rl.length) return rl[0]; }
    // depois, o que é da terra onde se está (lendas, histórias à volta, a gente, os produtos, o foral, o chão, a paisagem); só no fim os textos gerais
    { const LOC=['estrada','epoca','historia-local','lenda','terra','produto','nota','chao','paisagem'], lc=L.filter(c=>LOC.includes(c.tipo)&&c.tipo!==ultTipo);
      if(lc.length){ const mn=Math.min(...lc.map(c=>usados[c.tipo]||0)); return lc.find(c=>(usados[c.tipo]||0)===mn); } }
    const pool=L.filter(c=>c.tipo!==ultTipo), base=pool.length?pool:L;
    const min=Math.min(...base.map(c=>usados[c.tipo]||0)), melhores=base.filter(c=>(usados[c.tipo]||0)===min);
    const tipos=[...new Set(melhores.map(c=>c.tipo))], t=tipos[Math.floor(Math.random()*tipos.length)];
    return melhores.find(c=>c.tipo===t);
  }
  function dizer(txt,depois,audio,ecra){ if(!txt||!window.Voz||(!Voz.disponivel&&!audio)) return false; Voz.falar(txt,{audio,aoAcabar:()=>{ ultOcup=agora(); if(depois) depois(); encadear(); }}); ultFala=agora(); ultOcup=agora(); mostrar(ecra||txt); return true; }
  const RAIOS=[1,2.5,6];   // só alarga os textos gerais, nunca os sítios (28 nov 2026)
  function falarUma(p,raios){
    for(const f of (raios||[1])) for(let i=0;i<6;i++){ const c=escolher(p,f); if(!c) break; ditos.add(c.chave); guardarDitos();
      const t=String(c.txt()||'').trim(); if(!t) continue; usados[c.tipo]=(usados[c.tipo]||0)+1; ultTipo=c.tipo; ultimo={tipo:c.tipo,m:c.m||null,ao:!!c.ao}; if(c.ao&&c.m) marcarPassou(c.m); return dizer(t,null,c.audio?c.audio():null,c.ecra?c.ecra():null); }
    return false;
  }
  // ---------- «Sem parar» (28 nov 2026) ----------
  // a seguir a cada fala, a próxima vem logo (3 s), sem esperar pelo relógio de 10 s, que o navegador atrasa com o ecrã desligado
  let prox=null, esgotou=false, ultimo=null; const recentes=[];
  // o que acabou de passar (avisos da estrada e histórias dos sítios ao lado), o mais recente primeiro
  function marcarPassou(m){ if(!m) return; const i=recentes.findIndex(r=>r.m===m); if(i>=0) recentes.splice(i,1); recentes.unshift({m,t:agora()}); recentes.length=Math.min(recentes.length,6); }
  // 29 nov 2026 (Paulo: «não ser tão abusivo… a pé quero muita intensidade, na estrada e na autoestrada não tanta»): o modo
  // «Conforme o andamento» é contínuo a pé (com 10 s de silêncio entre coisas, como a música entre peças de um audioguia) e, de carro,
  // fala de vez em quando: de 3 em 3 min na estrada, de 5 em 5 na autoestrada. O «Sem parar» continua a ser contínuo sempre.
  const comBarra=()=>modo==='sempre'||modo==='auto';
  const continuo=()=>modo==='sempre'||(modo==='auto'&&vC()<10);
  const folga=()=>modo==='sempre'?3:10;
  const ritmo=()=>modo==='auto'?(vC()>=80?300:180):(RIT[modo]||300);
  const semParar=()=>continuo()&&!pausa;
  function encadear(){ if(!semParar()) return; clearTimeout(prox); prox=setTimeout(seguinteJa,folga()*1000); }
  function seguinteJa(){ clearTimeout(prox); prox=null; if(!semParar()) return; if(window.RADIO&&RADIO.aTocar()) return; if(window.Voz&&Voz.aFalar()) return;
    const p=ondeEstou(true); if(!p){ mostrar('Liga a localização, escolhe um sítio no mapa ou começa uma viagem, e eu vou contando.'); return; }
    if(pend&&agora()>=pend.at){ const r=pend; pend=null; ditos.add(r.chave); dizer(r.txt); return; }
    if(falarUma(p,RAIOS)) return;
    if(!esgotou||agora()-esgotou>900){ esgotou=agora(); dizer('Por aqui já te contei tudo o que sei. Quando andares mais um bocado, continuo.'); } }
  // o próprio GPS, a pé (só se ninguém mais o tiver ligado)
  function gpsProprio(ligar){
    if(!ligar){ if(aquiW!=null&&navigator.geolocation) navigator.geolocation.clearWatch(aquiW); aquiW=null; return; }
    if(aquiW!=null||!navigator.geolocation||(typeof watch!=='undefined'&&watch!=null)) return;
    aquiW=navigator.geolocation.watchPosition(g=>posAqui(g.coords),()=>{ gpsProprio(false); if(window.DCApp&&modo!=='off') setTimeout(()=>{ if(modo!=='off') gpsProprio(true); },20000); },{enableHighAccuracy:true,maximumAge:10000,timeout:30000});
  }
  function posAqui(c){ const t=Date.now(); aqui={lat:c.latitude,lon:c.longitude};
      if(c.speed!=null&&!isNaN(c.speed)) vAqui=c.speed*3.6; else if(aquiAnt&&t>aquiAnt.t) vAqui=dist(aquiAnt.lat,aquiAnt.lon,aqui.lat,aqui.lon)/((t-aquiAnt.t)/3600000);
      if(c.heading!=null&&!isNaN(c.heading)&&c.speed>1) hdAqui=c.heading; else if(aquiAnt&&dist(aquiAnt.lat,aquiAnt.lon,aqui.lat,aqui.lon)>0.03) hdAqui=bearing(aquiAnt.lat,aquiAnt.lon,aqui.lat,aqui.lon);
      if(!aquiAnt||dist(aquiAnt.lat,aquiAnt.lon,aqui.lat,aqui.lon)>0.03||t-aquiAnt.t>60000) aquiAnt={lat:aqui.lat,lon:aqui.lon,t};
      arrancaSozinha(); }
  // na app Android (29 nov 2026): com o ecrã bloqueado o GPS da página pára, mas o serviço da app continua a mandar a posição;
  // o botão Parar do aviso desliga a Companhia
  const APP=window.DCApp||null;
  // 29 nov 2026 (Paulo: «na app devia estar ligada por defeito»): na app a Companhia vem em «Conforme o andamento» e começa a falar
  // sozinha quando se está em andamento (3 posições seguidas a 8 km/h ou mais); em casa, parado, fica calada. Se a pessoa a pausar,
  // não volta a arrancar sozinha até reabrir a app; se a desligar, fica desligada (a escolha fica guardada).
  let aMao=false, emAndamento=0;
  function arrancaSozinha(){ if(!APP||modo!=='auto'||!pausa||aMao) return; emAndamento=vAqui>=8?emAndamento+1:0;
    if(emAndamento>=3){ emAndamento=0; try{ bp.onclick(); }catch(e){} } }
  if(APP){ APP.aoPosicao(p=>{ if(p&&p.lat!=null) posAqui({latitude:p.lat,longitude:p.lon,speed:p.vel!=null?p.vel:null,heading:p.rumo!=null?p.rumo:null}); });
    APP.aoParar(()=>{ if(modo!=='off') desligar(); });
    if(modo==='auto') setTimeout(()=>gpsProprio(true),3000); }
  // manter a página acordada com o ecrã desligado: um som inaudível em ciclo (o navegador não adormece páginas que tocam som)
  // e os controlos de multimédia no ecrã bloqueado e nos auscultadores: pausa, seguinte e parar
  let acorda=null, acordaOn=false;
  function somMudo(){ const n=8000*2, b=new ArrayBuffer(44+n*2), v=new DataView(b), w=(o,t)=>{ for(let i=0;i<t.length;i++) v.setUint8(o+i,t.charCodeAt(i)); };
    w(0,'RIFF'); v.setUint32(4,36+n*2,true); w(8,'WAVEfmt '); v.setUint32(16,16,true); v.setUint16(20,1,true); v.setUint16(22,1,true); v.setUint32(24,8000,true); v.setUint32(28,16000,true); v.setUint16(32,2,true); v.setUint16(34,16,true); w(36,'data'); v.setUint32(40,n*2,true);
    for(let i=0;i<n;i++) v.setInt16(44+i*2,(Math.random()*3|0)-1,true);
    return URL.createObjectURL(new Blob([b],{type:'audio/wav'})); }
  const MS='mediaSession' in navigator;
  function maos(){ if(!MS) return; const A=(k,fn)=>{ try{ navigator.mediaSession.setActionHandler(k,fn); }catch(e){} };
    A('play',()=>{ if(pausa) bp.onclick(); }); A('pause',()=>{ if(!pausa) bp.onclick(); }); A('stop',()=>desligar());
    A('nexttrack',()=>outra()); A('previoustrack',null); A('seekbackward',null); A('seekforward',null);
    try{ navigator.mediaSession.metadata=new MediaMetadata({title:'Companhia de viagem',artist:'De Caminho',album:'Sem parar',artwork:[{src:'marca/icone-512.png',sizes:'512x512',type:'image/png'}]}); navigator.mediaSession.playbackState=pausa?'paused':'playing'; }catch(e){} }
  function acordado(ligar){ acordaOn=!!ligar;
    // na app: o serviço em primeiro plano mantém tudo acordado; o som inaudível pararia a música dos outros
    if(APP){ let t=''; try{ t=pipTxt; }catch(e){} APP.acompanhar(!!ligar||(modo!=='off'&&!pausa),t); return; }   // na app, de carro também (os avisos de 3 em 3 min precisam do ecrã bloqueado)
    if(ligar){ try{ if(!acorda){ acorda=new Audio(somMudo()); acorda.loop=true; acorda.volume=0.05; } const pr=acorda.play(); if(pr&&pr.catch) pr.catch(()=>{}); }catch(e){} maos(); }
    else{ if(acorda) try{ acorda.pause(); }catch(e){} if(MS) try{ navigator.mediaSession.playbackState=comBarra()?'paused':'none'; }catch(e){} }
  }
  function outra(){ if(!comBarra()) return; if(pausa){ pausa=false; estado(); acordado(true); } if(window.Voz) Voz.calar(); clearTimeout(prox); prox=setTimeout(seguinteJa,400); }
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
    const p=ondeEstou(comBarra()), t=agora();
    // no «Conforme o andamento», o som inaudível que mantém a página acordada só a pé (de carro deixa a música do telemóvel em paz)
    if(modo==='auto'&&!pausa&&continuo()!==acordaOn) acordado(continuo());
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
    if(t-ultOcup<(continuo()?folga():40)) return;  // silêncio depois de qualquer fala (também dos avisos); no «Sem parar», 3 s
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
    if(continuo()){ if(!prox) seguinteJa(); return; }  // «Sem parar»: nunca se cala por estar parado
    if(t-ultMov>600) return;                      // parado há mais de 10 min: fica calada
    if(pend&&t>=pend.at){ const r=pend; pend=null; ditos.add(r.chave); dizer(r.txt); return; }
    if(t-ultFala<ritmo()) return;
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
  function mostrar(txt){ if(ct) ct.textContent='🎧 '+txt; const b=document.getElementById('compe'); if(b) b.remove(); const r=document.getElementById('compbt'); if(r) r.textContent=txt; pipTxt=txt; if(typeof pipDesenha==='function') pipDesenha(); if(APP&&acordaOn) APP.mostrar(txt); }
  // 28 nov 2026: no «Sem parar», uma barra fixa em baixo, sempre à vista, com Pausar, Outra e Parar
  const bar=document.createElement('div'); bar.id='compbar'; bar.className='radio'; bar.hidden=true; bar.setAttribute('role','region'); bar.setAttribute('aria-label','Companhia de viagem');
  bar.innerHTML='<span class="rk" id="compbk">🎧 Companhia de viagem</span><span class="rt" id="compbt">A preparar a primeira coisa…</span>'+
    '<span class="rb"><button type="button" id="compbw" aria-label="Janela por cima do Google Maps" title="Janela pequena por cima de outras apps (Google Maps)" hidden>⧉</button><button type="button" id="compbp" aria-label="Pausar">❚❚</button><button type="button" id="compbn" aria-label="Outra coisa">⏭</button><button type="button" class="x" id="compbx">Parar</button></span>';
  document.body.appendChild(bar);
  document.getElementById('compbp').onclick=()=>bp.onclick();
  document.getElementById('compbn').onclick=()=>outra();
  document.getElementById('compbx').onclick=()=>desligar();
  // 29 nov 2026: janela flutuante (Picture-in-Picture). O navegador não deixa uma página ficar por cima de outras apps, mas deixa
  // um vídeo: desenha-se o que a Companhia está a dizer num canvas, passa-se a vídeo e abre-se em janela pequena, que fica por cima
  // do Google Maps. Os botões da janela (▶/❚❚) pausam e continuam a Companhia.
  const PIP=document.pictureInPictureEnabled&&!!HTMLCanvasElement.prototype.captureStream; let pipC=null, pipV=null, pipTxt='', pipTit='';
  function pipDesenha(){ if(!pipC) return; const g=pipC.getContext('2d'), W=pipC.width, H=pipC.height;
    g.fillStyle='#1f2a24'; g.fillRect(0,0,W,H); g.fillStyle='#e9b28f'; g.font='600 22px Inter, sans-serif'; g.fillText('🎧 De Caminho'+(pausa?' · em pausa':''),22,40);
    g.fillStyle='#f6f3ec'; g.font='500 27px Inter, sans-serif'; const pal=String(pipTxt||'A preparar a primeira coisa…').split(/\s+/); let l='', y=86, n=0;
    for(const w of pal){ const t=l?l+' '+w:w; if(g.measureText(t).width>W-44){ g.fillText(l,22,y); y+=36; l=w; if(++n>=5){ l+=' …'; break; } } else l=t; } if(l) g.fillText(l,22,y); }
  async function pipAbrir(){ try{
      if(document.pictureInPictureElement){ await document.exitPictureInPicture(); return; }
      if(!pipC){ pipC=document.createElement('canvas'); pipC.width=640; pipC.height=300; pipV=document.createElement('video'); pipV.muted=true; pipV.playsInline=true;
        pipDesenha(); pipV.srcObject=pipC.captureStream(2);
        pipV.addEventListener('pause',()=>{ if(document.pictureInPictureElement===pipV&&!pausa){ bp.onclick(); pipV.play().catch(()=>{}); } });
        pipV.addEventListener('leavepictureinpicture',()=>{});
        setInterval(()=>{ if(document.pictureInPictureElement===pipV) pipDesenha(); },1000); }
      pipDesenha(); await pipV.play(); await pipV.requestPictureInPicture();
    }catch(e){ if(typeof toast==='function') toast('Este telemóvel não deixa abrir a janela pequena por cima das outras apps.'); } }
  if(PIP){ const bw=document.getElementById('compbw'); bw.hidden=false; bw.onclick=pipAbrir; }
  // botão para abrir a ficha do sítio com o esquema já aberto (fica até à fala seguinte)
  function botaoEsq(m,e){ setTimeout(()=>{ if(!ct||document.getElementById('compe')) return; const b=document.createElement('button'); b.type='button'; b.id='compe'; b.textContent='📐 Abrir «'+e[1]+'»';
    b.onclick=()=>{ if(typeof esqVoz==='function') esqVoz(m); if(typeof showHero==='function'){ showHero({m,d:0,b:0}); const h=document.getElementById('hero'); if(h&&h.scrollIntoView) h.scrollIntoView({behavior:'smooth'}); } };
    ct.parentNode.insertBefore(b,ct); },0); }
  function botaoCE(md){ setTimeout(()=>{ if(!ct||document.getElementById('compe')) return; const a=document.createElement('a'); a.id='compe'; a.className='bt'; a.href='comoera/#'+md.id; a.textContent='🕰️ Abrir «'+md.titulo+'»';
    ct.parentNode.insertBefore(a,ct); },0); }
  // 27 nov 2026: desligada, a caixa fica numa linha, para não empurrar os resultados para baixo
  function estado(){ box.classList.toggle('off',modo==='off'); bp.hidden=modo==='off'; bp.textContent=pausa?'▶ Continuar':'⏸ Pausar'; bp.classList.toggle('on',pausa);
    bar.hidden=!comBarra(); const b=document.getElementById('compbp'); if(b){ b.textContent=pausa?'▶':'❚❚'; b.setAttribute('aria-label',pausa?'Continuar':'Pausar'); }
    if(comBarra()&&pausa){ const r=document.getElementById('compbt'); if(r) r.textContent='Em pausa. Toca em ▶ para eu continuar a contar.'; } }
  sel.onchange=()=>{ const era=modo; modo=sel.value; gravar('dc_comp',modo); pausa=false; if(window.Voz) Voz.acordar(); ultFala=agora()-ritmo()+20; estado(); if(typeof conta==='function') conta('companhia');
    if(comBarra()){ if(window.RADIO&&RADIO.aTocar()) RADIO.parar(); acordado(continuo()); gpsProprio(true); esgotou=false; clearTimeout(prox); prox=setTimeout(seguinteJa,800); }
    else if(era==='sempre'||era==='auto'){ clearTimeout(prox); prox=null; acordado(false); if(MS) try{ navigator.mediaSession.metadata=null; navigator.mediaSession.playbackState='none'; }catch(e){} } };
  bp.onclick=()=>{
    if(!pausa){ aMao=true; pausa=true; passou.length=0; clearTimeout(prox); prox=null; if(window.Voz) Voz.calar(); if(comBarra()) acordado(false); estado(); return; }
    pausa=false; estado(); ultFala=agora(); if(window.Voz) Voz.acordar();
    if(comBarra()){ acordado(continuo()); gpsProprio(true); }
    const nomes=passou.slice(0,3).map(curto).filter(n=>n!=='um dos sítios daqui'); passou.length=0;
    if(nomes.length) dizer('Enquanto estiveste em silêncio, passaste por '+(nomes.length>1?nomes.slice(0,-1).join(', ')+' e '+nomes[nomes.length-1]:nomes[0])+'. Vamos lá.');
    else if(pend&&agora()>=pend.at){ const r=pend; pend=null; dizer(r.txt); }
    else if(continuo()){ clearTimeout(prox); prox=setTimeout(seguinteJa,500); }
  };
  bj.onclick=()=>{ if(window.Voz) Voz.acordar(); const p=ondeEstou(true);
    if(!p){ mostrar('Escolhe um sítio no mapa, começa uma viagem ou joga uma viagem de ensaio, e eu conto-te coisas de lá.'); return; }
    if(pend){ const r=pend; pend=null; ditos.add(r.chave); dizer(r.txt); return; }
    if(!falarUma(p,modo==='sempre'?RAIOS:null)) mostrar('Por aqui já te contei tudo o que sei. Experimenta noutro sítio do mapa.'); };
  estado();
  window.Companhia={tick,dizer,escolher:(p,f)=>escolher(p||ondeEstou(true),f),candidatos:(p,f)=>candidatos(p||ondeEstou(true),f),parar:desligar,pausar:()=>{ if(!pausa) bp.onclick(); },aFalarSempre:semParar,ultimo:()=>ultimo,passou:marcarPassou};
})();
