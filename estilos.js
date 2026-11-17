// Chave para reconhecer estilos (17 nov 2026, ideia 3.1 do relatório «ideias de outros mundos»): «Que estilo é isto?»
// Três a cinco perguntas simples, cada uma com o desenho das opções lado a lado (e, havendo foto, o desenho por cima dela),
// até chegar ao estilo. Regras do Paulo para os jogos: sem esforço, nada que castigue, há sempre uma pista («olhe para a porta»)
// e, quando já sabemos o estilo do edifício (Wikidata e textos do site), a opção certa brilha um pouco se a pessoa hesitar.
// O fim é sempre uma recompensa: o que reparar agora e o selo «aprendi a ver o…» (localStorage dc_estilos, só no aparelho).
// Serve na viagem (em frente de qualquer igreja, sem rede, com a fotografia do próprio telemóvel) e em casa (estilos/: jogar
// com fotografias de monumentos de estilo conhecido). API: window.ESTILOS = {S, abrir, deTexto, ficha}.
(function(){
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const gravar=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };

// ---------- desenhos (traço simples, 100×100, cor do texto) ----------
const W=(p,extra)=>`<svg viewBox="0 0 100 100" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"${extra||''}>${p}</svg>`;
const D={
  redondo:W('<path d="M22 92V52a28 28 0 0 1 56 0v40"/><path d="M14 92h72"/>'),
  bicudo:W('<path d="M24 92V58Q24 26 50 10Q76 26 76 58V92"/><path d="M14 92h72"/>'),
  reto:W('<path d="M24 92V30h52v62"/><path d="M18 30h64"/><path d="M14 92h72"/>'),
  fortaleza:W('<path d="M12 92V34h76v58"/><path d="M12 34v-8h10v8m12 0v-8h10v8m12 0v-8h10v8m12 0v-8h10v8"/><path d="M48 48v12M30 50v8M68 50v8"/><path d="M40 92V74a10 10 0 0 1 20 0v18"/>'),
  frontao:W('<path d="M12 40L50 14l38 26z"/><path d="M18 46v46M38 46v46M62 46v46M82 46v46"/><path d="M10 92h80M14 46h72"/>'),
  medalhoes:W('<path d="M20 92V30h60v62"/><circle cx="35" cy="42" r="7"/><circle cx="65" cy="42" r="7"/><path d="M28 60v32M72 60v32"/><path d="M40 92V70a10 10 0 0 1 20 0v22"/><path d="M14 30h72"/>'),
  liso:W('<path d="M16 92V24h68v68"/><path d="M42 92V64h16v28"/><rect x="26" y="34" width="12" height="16"/><rect x="62" y="34" width="12" height="16"/><path d="M12 24h76"/>'),
  templo:W('<path d="M8 36L50 12l42 24z"/><path d="M16 42v50M30 42v50M44 42v50M56 42v50M70 42v50M84 42v50"/><path d="M6 92h88M10 42h80"/>'),
  volutas:W('<path d="M50 14c-14 0-18 12-30 12c-8 0-10 8-4 12c6 4 12-2 8-6"/><path d="M50 14c14 0 18 12 30 12c8 0 10 8 4 12c-6 4-12-2-8-6"/><path d="M18 92V52q32-14 64 0v40"/><path d="M38 92V72a12 12 0 0 1 24 0v20"/>'),
  corda:W('<path d="M24 92V58Q24 26 50 10Q76 26 76 58V92"/><path d="M20 86l8-6M20 74l8-6M20 62l8-7M23 48l9-4M31 34l8-1M42 22l8 1M58 22l-8 1M69 34l-8-1M77 48l-9-4M80 62l-8-7M80 74l-8-6M80 86l-8-6"/><circle cx="50" cy="44" r="8"/><path d="M42 44h16M50 36v16"/>'),
  ogivas:W('<path d="M22 90V44Q22 24 32 14Q42 24 42 44V90z"/><path d="M58 90V44Q58 24 68 14Q78 24 78 44V90z"/><path d="M32 30v60M68 30v60"/>'),
  rosacea:W('<circle cx="50" cy="38" r="22"/><circle cx="50" cy="38" r="6"/><path d="M50 16v16M50 44v16M28 38h16M56 38h16M35 23l11 11M54 42l11 11M65 23L54 34M46 42L35 53"/><path d="M30 92V72q20-12 40 0v20"/>'),
  torres:W('<path d="M14 92V40l8-26l8 26v52"/><path d="M70 92V40l8-26l8 26v52"/><path d="M30 92V52h40v40"/><path d="M42 92V76a8 8 0 0 1 16 0v16"/><path d="M38 60l12-10l12 10"/>'),
  antigo:W('<path d="M14 92V30h72v62"/><path d="M14 30l6-4l8 3l10-4l8 4l10-3l10 3l8-4l12 5"/><path d="M26 46l6 2M60 54l8-2M30 70l7 1M64 76l6 2M46 40l5 3"/><path d="M40 92V70a10 10 0 0 1 20 0v22"/>'),
  novo:W('<path d="M14 92V24h72v68"/><path d="M14 40h72M14 58h72M14 76h72M32 24v68M50 24v68M68 24v68"/>'),
  curvas:W('<path d="M10 92V60c0-20 16-20 16-36c0 0 10 8 24-8c14 16 24 8 24 8c0 16 16 16 16 36v32"/><path d="M38 92V72a12 12 0 0 1 24 0v20"/>'),
  fila:W('<path d="M6 92V30h88v62"/><path d="M6 30l6-8h76l6 8"/><path d="M14 40h8v12h-8zM32 40h8v12h-8zM50 40h8v12h-8zM68 40h8v12h-8zM14 62h8v12h-8zM32 62h8v12h-8zM50 62h8v12h-8zM68 62h8v12h-8z"/>'),
  artenova:W('<path d="M50 92V40"/><path d="M50 40c-20 0-30-24-12-28c10-2 12 12 4 14"/><path d="M50 40c20 0 30-24 12-28c-10-2-12 12-4 14"/><path d="M50 62c-14-4-22 6-30 0M50 62c14-4 22 6 30 0"/><path d="M20 92q30-16 60 0"/>'),
  betao:W('<rect x="12" y="30" width="76" height="40"/><path d="M12 50h76M31 30v40M50 30v40M69 30v40"/><path d="M22 70v22M78 70v22M8 92h84"/>'),
  pesado:W('<path d="M16 92V44q34-28 68 0v48"/><path d="M28 50q22-16 44 0"/><circle cx="50" cy="40" r="5"/><path d="M24 64h52M24 74h52"/><path d="M40 92V78a10 10 0 0 1 20 0v14"/>'),
  conchas:W('<path d="M50 60L22 40a32 32 0 0 1 56 0z"/><path d="M50 60L32 30M50 60L44 26M50 60l6-34M50 60l18-30"/><path d="M30 92c4-16 16-16 20-26c4 10 16 10 20 26"/>'),
  degraus:W('<path d="M14 92V56h12V40h12V24h24v16h12v16h12v36"/><path d="M44 92V70h12v22"/><path d="M38 32h24"/>'),
  beiral:W('<path d="M6 46L50 18l44 28"/><path d="M4 46q4 4 8 0M88 46q4 4 8 0"/><path d="M14 46v46h72V46"/><path d="M30 92V66h16v26"/><rect x="58" y="58" width="16" height="14"/><path d="M38 18V8h12v10"/>')
};

// ---------- estilos (os mesmos nomes das notas genéricas «Estilo e época») ----------
const S={
  romanico:{e:'românico',v:'o românico',n:'Românico',q:'séculos XI a XIII',r:/romanic/,ver:'Repare agora nas paredes grossas e nas janelas estreitas: a igreja era também refúgio, e a luz era pouca e preciosa. Procure bichos e figuras estranhas nos capitéis, por cima das colunas.'},
  gotico:{e:'gótico',v:'o gótico',n:'Gótico',q:'séculos XIII a XV',r:/\bgotic|ogiva|protogotic/,ver:'Repare agora nas janelas altas e nos arcos em bico: queriam subir para o céu e encher a igreja de luz. Se houver uma rosácea, o grande vitral redondo, olhe para ela ao fim da tarde.'},
  manuelino:{e:'manuelino',v:'o manuelino',n:'Manuelino',q:'cerca de 1490 a 1540, no tempo de D. Manuel I',r:/manuelin/,ver:'Repare agora nas cordas, nas esferas armilares e nas cruzes de Cristo: é o mar e as viagens dos Descobrimentos esculpidos em pedra. É um estilo só nosso.'},
  renascimento:{e:'do Renascimento',v:'o Renascimento',n:'Renascimento',q:'século XVI',r:/renascen/,ver:'Repare agora na ordem e na medida: colunas como as dos romanos, tudo simétrico, enfeites pequenos e delicados. Voltaram a olhar para a Antiguidade.'},
  maneirismo:{e:'estilo chão (maneirismo)',v:'o estilo chão',n:'Maneirismo e estilo chão',q:'fim do século XVI e século XVII',r:/maneiris|estilo chao/,ver:'Repare agora como é tudo simples: paredes lisas, pedra escura a desenhar portas e janelas contra a cal branca. Em Portugal chama-se «estilo chão», e foi feito para durar e não gastar.'},
  barroco:{e:'barroco',v:'o barroco',n:'Barroco',q:'séculos XVII e XVIII',r:/barroc/,ver:'Repare agora nas curvas e no movimento: a fachada parece mexer-se. Se puder entrar, procure a talha dourada, o ouro do Brasil a cobrir os altares.'},
  rococo:{e:'rococó',v:'o rococó',n:'Rococó',q:'meados do século XVIII',r:/rococ/,ver:'Repare agora nas conchas, nas flores e nas cores claras: é o barroco a ficar leve e alegre, quase um bolo de noiva em pedra.'},
  pombalino:{e:'pombalino',v:'o pombalino',n:'Pombalino',q:'depois do terramoto de 1755',r:/pombalin/,ver:'Repare agora nos prédios todos iguais e nas ruas direitas: foi a reconstrução de Lisboa depois do terramoto, com paredes por dentro feitas para aguentar o próximo (a «gaiola»).'},
  neoclassico:{e:'neoclássico',v:'o neoclássico',n:'Neoclássico',q:'fim do século XVIII e século XIX',r:/neoclassic|neo-classic|palladian|beaux-arts/,ver:'Repare agora nas colunas grandes e no frontão triangular: queriam parecer um templo grego, sério e solene, depois dos exageros do barroco.'},
  revivalismo:{e:'revivalista: imita um estilo antigo',v:'os revivalismos',n:'Revivalismos e romantismo',q:'século XIX e início do XX',r:/neo-?manuelin|neo-?gotic|neo-?romanic|neo-?arabe|neoislamic|neo-?barroc|neobizantin|historicis|romantis|eclet|neomaneiris|mourisc/,ver:'Repare agora como está tudo novo e certinho: é um edifício do século XIX a imitar o passado, como uma lembrança das glórias antigas. Muitas estações e palácios são assim.'},
  artenova:{e:'Arte Nova',v:'a Arte Nova',n:'Arte Nova',q:'cerca de 1900 a 1920',r:/arte nova|art nouveau/,ver:'Repare agora nas linhas que ondulam como plantas, no ferro e no vidro, nos azulejos de flores: queriam trazer a natureza para a cidade.'},
  artdeco:{e:'art déco',v:'o art déco',n:'Art déco',q:'anos 20 a 40 do século XX',r:/art deco/,ver:'Repare agora nas linhas geométricas, nos degraus e nas letras grandes: é o estilo dos cinemas e dos cafés, o tempo da velocidade e da eletricidade.'},
  suave:{e:'português suave',v:'o português suave',n:'Português suave',q:'anos 30 a 50 do século XX',r:/portugues suave/,ver:'Repare agora no telhado de beiral, nos torreões e no alpendre: é um edifício moderno vestido de «casa portuguesa», como o Estado Novo gostava.'},
  modernismo:{e:'modernista',v:'o modernismo',n:'Modernismo',q:'século XX',r:/modernis|brutalis|minimalis|pos-?modern/,ver:'Repare agora na forma pura: betão, vidro, linhas simples e nada a mais. A beleza está na luz e na maneira como o edifício se usa.'}
};
// ---------- perguntas: cada opção vai para outra pergunta (p) ou dá um estilo (s) ----------
const Q={
  inicio:{p:'Olhe para a porta principal, ou para as janelas. O arco de cima é…',d:'Olhe para a porta: é por onde quase todos os estilos se reconhecem.',
    o:[{t:'Redondo, como meio círculo',g:'redondo',p:'redondo'},{t:'Bicudo, em ponta',g:'bicudo',p:'bicudo'},{t:'Não há arco: linhas direitas ou curvas soltas',g:'reto',p:'semarco'}]},
  redondo:{p:'Afaste-se uns passos. Como é a fachada?',d:'Veja o edifício inteiro, de longe: é pesado como um castelo, arrumado ou cheio de enfeites?',
    o:[{t:'Pedra grossa, poucas janelas pequenas, ar de fortaleza',g:'fortaleza',s:'romanico'},{t:'Arrumada, com colunas e um triângulo em cima',g:'frontao',p:'arrumada'},{t:'Cheia de curvas e enfeites',g:'volutas',p:'curvas'}]},
  arrumada:{p:'E os enfeites, à volta da porta e das janelas?',d:'Olhe por cima das janelas e de cada lado da porta.',
    o:[{t:'Delicados: medalhões, colunas finas, folhas pequenas',g:'medalhoes',s:'renascimento'},{t:'Quase nenhuns: paredes lisas, pedra contra cal branca',g:'liso',s:'maneirismo'},{t:'Grandiosos: colunas enormes, como um templo grego',g:'templo',s:'neoclassico'}]},
  bicudo:{p:'À volta da porta e das janelas há cordas torcidas, esferas ou cruzes esculpidas?',d:'Olhe para a moldura da porta: parece uma corda de navio?',
    o:[{t:'Sim, cordas, esferas, folhas e conchas em pedra',g:'corda',p:'corda'},{t:'Não, as linhas sobem simples e altas',g:'ogivas',p:'alto'}]},
  corda:{p:'A pedra parece muito antiga, gasta pelo tempo?',d:'Veja os cantos e os degraus: estão gastos, ou parecem quase novos?',
    o:[{t:'Sim, tem séculos',g:'antigo',s:'manuelino'},{t:'Parece mais nova e certinha (estação, palácio, café)',g:'novo',s:'revivalismo'}]},
  alto:{p:'Que idade lhe parece ter?',d:'Repare na pedra e nas janelas: velhas e estreitas, ou novas e de conto de fadas?',
    o:[{t:'Muito antigo: janelas altas e estreitas, talvez uma rosácea',g:'rosacea',s:'gotico'},{t:'Mais novo: torres pontiagudas, ar de castelo de conto',g:'torres',s:'revivalismo'}]},
  semarco:{p:'Olhe para o desenho da fachada inteira. As linhas são…',d:'Pense na forma geral: mexe-se, está em fila, parece uma planta ou uma caixa?',
    o:[{t:'Curvas e contracurvas: a fachada parece mexer-se',g:'curvas',p:'curvas'},{t:'Retas e ritmadas, janelas todas iguais',g:'fila',p:'retas'},{t:'Ferro, vidro e flores, linhas que ondulam como plantas',g:'artenova',s:'artenova'},{t:'Formas simples, betão e vidro',g:'betao',p:'moderno'}]},
  curvas:{p:'Como são os enfeites?',d:'Olhe por cima da porta e para os cantos do telhado.',
    o:[{t:'Fortes e pesados, muita pedra (e talha dourada lá dentro)',g:'pesado',s:'barroco'},{t:'Leves: conchas e flores delicadas, cores claras',g:'conchas',s:'rococo'}]},
  retas:{p:'O que lhe parece mais?',d:'Pense onde está: numa rua de prédios iguais, numa praça solene, ou num edifício público dos anos 40?',
    o:[{t:'Uma rua inteira de prédios iguais, numa baixa reconstruída',g:'fila',s:'pombalino'},{t:'Um grande edifício com colunas e frontão, ar solene',g:'templo',s:'neoclassico'},{t:'Telhado de beiral, alpendre, torreão: «casa portuguesa»',g:'beiral',s:'suave'}]},
  moderno:{p:'E o desenho?',d:'Há enfeites geométricos, ou nada mesmo?',
    o:[{t:'Linhas geométricas, degraus, letras grandes',g:'degraus',s:'artdeco'},{t:'Caixas de betão e vidro, sem nada a mais',g:'betao',s:'modernismo'}]}
};
// que estilos se alcançam a partir de cada pergunta (para a pista brilhar na opção certa)
const ALC={}; (function alc(k){ if(ALC[k]) return ALC[k]; const s=new Set(); for(const o of Q[k].o){ if(o.s) s.add(o.s); else alc(o.p).forEach(x=>s.add(x)); } return ALC[k]=s; })('inicio');
Object.keys(Q).forEach(k=>{ if(!ALC[k]){ const s=new Set(); (function a(q){ for(const o of Q[q].o){ if(o.s) s.add(o.s); else a(o.p); } })(k); ALC[k]=s; } });
const leva=(o,s)=>o.s?o.s===s:ALC[o.p].has(s);

// estilo a partir de um texto (estilo da Wikidata, nome, «porquê parar»): o primeiro que aparecer; os revivalismos primeiro
function deTexto(t){ t=norm(t); if(!t) return null; if(S.revivalismo.r.test(t)) return 'revivalismo';
  for(const k of Object.keys(S)) if(k!=='revivalismo'&&S[k].r.test(t)) return k; return null; }

// ---------- o jogo, dentro de um elemento ----------
// op: {img (url da foto), nome, sabe (chave do estilo, se se sabe), aoFim(estilo), proximo (texto do botão para jogar outra), aoProximo}
function abrir(el,op){ op=op||{}; let k='inicio', passo=0, tmr=null; const caminho=[];
  const voz=t=>{ if(window.Voz&&window.Voz.disponivel&&el.querySelector('.ek-voz.on')) window.Voz.falar(t); };
  function foto(){ return op.img?`<div class="ek-foto"><img src="${esc(op.img)}" alt="${esc(op.nome||'Fotografia do edifício')}"><div class="ek-por" aria-hidden="true"></div></div>`:''; }
  function pergunta(){ clearTimeout(tmr); const q=Q[k]; passo++;
    el.innerHTML=`${foto()}<p class="ek-n">Pergunta ${passo} · ${op.nome?esc(op.nome):'Que estilo é isto?'} <button type="button" class="ek-voz${window.Voz&&window.Voz.disponivel?'':' hid'}" aria-pressed="false">🔈 Ler</button></p>
      <p class="ek-p">${esc(q.p)}</p><div class="ek-ops">${q.o.map((o,i)=>`<button type="button" class="ek-o" data-i="${i}">${D[o.g]}<span>${esc(o.t)}</span></button>`).join('')}</div>
      <p class="ek-dica" hidden>💡 ${esc(q.d)}</p><p class="note"><button type="button" class="ek-pista">Não sei, dá-me uma pista</button>${caminho.length?' · <button type="button" class="ek-volta">Voltar atrás</button>':''}</p>`;
    const por=el.querySelector('.ek-por');
    el.querySelectorAll('.ek-o').forEach(b=>{ const o=q.o[+b.dataset.i];
      if(por){ b.onmouseenter=b.onfocus=()=>{ por.innerHTML=D[o.g]; por.classList.add('on'); }; b.onmouseleave=b.onblur=()=>por.classList.remove('on'); }
      b.onclick=()=>{ caminho.push(k); if(o.s) fim(o.s); else { k=o.p; pergunta(); } }; });
    const pista=()=>{ el.querySelector('.ek-dica').hidden=false; voz(q.d);
      if(op.sabe) el.querySelectorAll('.ek-o').forEach(b=>{ if(leva(q.o[+b.dataset.i],op.sabe)) b.classList.add('brilha'); }); };
    el.querySelector('.ek-pista').onclick=pista; tmr=setTimeout(pista,12000);
    const vb=el.querySelector('.ek-voz'); vb.onclick=()=>{ vb.classList.toggle('on'); vb.setAttribute('aria-pressed',vb.classList.contains('on')); if(vb.classList.contains('on')) voz(q.p+' '+q.o.map(o=>o.t).join('; ')+'.'); else if(window.Voz) window.Voz.calar(); };
    if(caminho.length) el.querySelector('.ek-volta').onclick=()=>{ k=caminho.pop(); passo-=2; pergunta(); };
  }
  function fim(s){ clearTimeout(tmr); const ok=!op.sabe||op.sabe===s, ganho=op.sabe||s, E=S[ganho], SE=ler('dc_estilos',{}), novo=!SE[ganho];
    if(novo){ SE[ganho]=new Date().toISOString().slice(0,10); gravar('dc_estilos',SE); }
    const n=Object.keys(SE).length;
    el.innerHTML=`${foto()}<div class="ek-fim"><p class="ek-p">${ok?`É ${esc(E.e)}! 🎉`:`Pelas suas respostas parecia ${esc(S[s].e)}. As fontes dizem que é <b>${esc(E.e)}</b>: muitos edifícios misturam épocas, e as obras de depois escondem as de antes.`}</p>
      <p>${esc(E.ver)}</p><p class="note">${esc(E.n)}: ${esc(E.q)}.</p>
      <p class="ek-selo">🏅 ${novo?'Selo novo: ':''}aprendi a ver ${esc(E.v)} <span class="note">· ${n} de ${Object.keys(S).length} estilos</span></p>
      <p>${op.proximo?`<button type="button" class="btn ek-prox">${esc(op.proximo)}</button> `:''}<button type="button" class="btn sec ek-de-novo">Responder outra vez</button></p></div>`;
    voz((ok?'É '+E.e+'! ':'As fontes dizem que é '+E.e+'. ')+E.ver);
    el.querySelector('.ek-de-novo').onclick=()=>{ k='inicio'; passo=0; caminho.length=0; pergunta(); };
    if(op.proximo) el.querySelector('.ek-prox').onclick=()=>op.aoProximo&&op.aoProximo();
    if(op.aoFim) op.aoFim(ganho,ok);
  }
  pergunta();
}

// ---------- estilo das caixas do jogo (partilhado pelo mapa e pela página estilos/) ----------
(function(){ if(document.getElementById('ek-css')) return; const st=document.createElement('style'); st.id='ek-css';
  st.textContent='.ek-foto{position:relative;margin:0 0 10px}.ek-foto img{width:100%;max-height:300px;object-fit:cover;border-radius:12px;display:block;background:#ece4d4}'+
  '.ek-por{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .2s;pointer-events:none;color:#fff;filter:drop-shadow(0 0 3px #000)}.ek-por.on{opacity:.9}.ek-por svg{height:80%;width:auto}'+
  '.ek-n{font-size:13px;color:var(--mut,#665e52);display:flex;justify-content:space-between;gap:8px;align-items:center}.ek-p{font:500 19px/1.4 Fraunces,serif;margin:6px 0 10px}'+
  '.ek-ops{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}.ek-o{display:flex;flex-direction:column;align-items:center;gap:6px;border:1px solid var(--line,#e2d8c7);background:var(--card,#fffdf8);color:var(--ink,#23201b);border-radius:14px;padding:10px;font:inherit;font-size:14px;line-height:1.3;cursor:pointer;text-align:center}'+
  '.ek-o svg{width:72px;height:72px;color:var(--acc,#7a2e1f)}.ek-o:hover,.ek-o:focus-visible{border-color:var(--acc,#7a2e1f)}.ek-o.brilha{box-shadow:0 0 0 3px #e9b949,0 0 18px #e9b94999;animation:ekb 1.6s ease-in-out infinite}'+
  '@keyframes ekb{50%{box-shadow:0 0 0 3px #e9b949,0 0 4px #e9b94933}}.ek-dica{background:var(--soft,#ece4d4);border-radius:10px;padding:8px 12px;margin:8px 0}'+
  '.ek-pista,.ek-volta,.ek-voz{background:none;border:0;color:var(--acc,#7a2e1f);font:inherit;font-size:14px;cursor:pointer;text-decoration:underline;padding:0}.ek-voz{text-decoration:none;border:1px solid var(--line,#e2d8c7);border-radius:999px;padding:2px 10px}.ek-voz.on{background:var(--acc,#7a2e1f);color:#fff}.ek-voz.hid{display:none}'+
  '.ek-selo{background:var(--soft,#ece4d4);border-radius:12px;padding:10px 14px;font-weight:600}.ek-fim .btn{display:inline-block;border:0;cursor:pointer;font:inherit;font-weight:600;background:var(--acc,#7a2e1f);color:var(--on,#fff);border-radius:999px;padding:10px 18px;margin-top:6px}.ek-fim .btn.sec{background:var(--soft,#ece4d4);color:var(--acc,#7a2e1f)}'+
  '.ek-dlg{border:0;border-radius:18px;padding:0;max-width:min(560px,94vw);width:100%;background:var(--card,#fffdf8);color:var(--ink,#23201b)}.ek-dlg::backdrop{background:rgba(20,12,6,.55)}.ek-dlg>div{padding:16px 18px}.ek-fecha{float:right;border:0;background:none;font-size:22px;cursor:pointer;color:inherit;width:auto;height:auto;padding:0 4px;box-shadow:none}';
  document.head.appendChild(st); })();

// ---------- na ficha do mapa: botão «Que estilo é isto?» nos edifícios ----------
function ficha(m){ if(!/igreja|capela|ermida|convento|mosteiro|s[ée]\b|catedral|bas[ií]lica|pal[aá]cio|solar|casa|edif[ií]cio|pa[cç]o|teatro|esta[cç][aã]o|torre|chafariz|hospital|mercado|c[aâ]mara|tribunal|quinta|santu[aá]rio|misericórdia|pr[eé]dio|cine/i.test(m.tipo+' '+m.nome)) return '';
  if(/ru[ií]nas|vest[ií]gios|anta|castro|necr[oó]pole/i.test(m.nome)) return '';
  return `<p class="ek-ficha"><button type="button" class="estb" data-estilo="${typeof M!=='undefined'?M.indexOf(m):-1}">🔎 Que estilo é isto?</button> <span class="note">Quatro perguntas, com desenhos, e fica a saber ver.</span></p>`; }
function sabeDe(m){ let t=m.nome; try{ if(typeof GENERICAS!=='undefined') t=((GENERICAS.e||{})[m.qid]||'')+' | '+t; if(typeof porqueDe==='function') t+=' | '+porqueDe(m); }catch(e){} return deTexto(t); }
document.addEventListener('click',e=>{ const b=e.target.closest('[data-estilo]'); if(!b||typeof M==='undefined') return; const m=M[+b.dataset.estilo]; if(!m) return;
  let dlg=document.getElementById('ek-dlg'); if(!dlg){ dlg=document.createElement('dialog'); dlg.id='ek-dlg'; dlg.className='ek-dlg'; document.body.appendChild(dlg); }
  dlg.innerHTML='<div><button type="button" class="ek-fecha" aria-label="Fechar">×</button><div id="ek-in"></div></div>';
  dlg.querySelector('.ek-fecha').onclick=()=>{ if(window.Voz) window.Voz.calar(); dlg.close(); };
  const img=m.img?'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(m.img.replace(/ /g,'_'))+'?width=800':'';
  abrir(dlg.querySelector('#ek-in'),{img,nome:(typeof nomeVis==='function'?nomeVis(m):m.nome),sabe:sabeDe(m)});
  if(dlg.showModal) dlg.showModal(); else dlg.setAttribute('open',''); });

window.ESTILOS={S,Q,D,abrir,deTexto,ficha,sabeDe};
})();
