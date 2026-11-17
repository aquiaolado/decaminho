// De Caminho: «Jogar em casa» (17 nov 2026). Corre dentro do index.html e usa as funções dele (M, abrirIda, genDe, esqDe,
// santoDe, PALAVRAS, historia…). Nada sai do aparelho: pontos, jogos feitos e listas «para ver lá» ficam no localStorage
// (dc_jogo, dc_paraver). Sem contas e sem dados de crianças.
// - Viagem de ensaio: a ida de A para B feita à secretária, paragem a paragem, com voz e uma pergunta rápida em cada paragem;
//   compara as maneiras de ir (alternativas do OSRM). Ligação: #ida=Lisboa;Porto;2;e
// - Papéis: professor («Prepara a minha visita»: monumento, ano e conceitos → jogo pronto, ligação, QR, ficha para imprimir),
//   aluno (faz o jogo), vou visitar (ensaia a visita a um monumento), só brincar (jogos curtos). Ligação de um jogo: #jogo=…
// - As missões não são escritas à mão: saem dos dados de cada local (para que servia, esquemas, palavras, santo, estilo).
(function(){
  const LS = {
    ler(k, d){ try{ const v = JSON.parse(localStorage.getItem(k) || 'null'); return v == null ? d : v; }catch(e){ return d; } },
    pôr(k, v){ try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){} }
  };
  const $j = id => document.getElementById(id);
  const ANOS = {1: ['1.º ciclo', 'Estudo do Meio'], 2: ['5.º e 6.º anos', 'História e Geografia de Portugal'], 3: ['7.º ao 9.º ano', 'História'], 4: ['Secundário', 'História da Cultura e das Artes']};
  const NIVEIS = [[0, 'Aprendiz'], [60, 'Explorador'], [200, 'Viajante'], [450, 'Mestre do caminho'], [900, 'Guardião do património']];

  // ---------- pontos (só no aparelho; sem rankings) ----------
  function estado(){ const e = LS.ler('dc_jogo', {}); e.pts = e.pts || 0; e.f = e.f || {}; e.la = e.la || {}; return e; }
  function ganhar(n, id){ const e = estado(); if(id && e.f[id]) return false; if(id) e.f[id] = 1; e.pts += n; LS.pôr('dc_jogo', e); pinta(); return true; }
  function nivel(p){ let n = NIVEIS[0], prox = null; for(const x of NIVEIS){ if(p >= x[0]) n = x; else { prox = x; break; } } return {nome: n[1], falta: prox ? prox[0] - p : 0, prox: prox && prox[1]}; }
  function pinta(){ const p = estado().pts, n = nivel(p); document.querySelectorAll('[data-jpts]').forEach(el => el.textContent = p + ' pontos · ' + n.nome); }

  // ---------- sorteio repetível (a mesma ligação dá o mesmo jogo) ----------
  function rnd(seed){ let h = 2166136261; for(const c of String(seed)){ h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return () => { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 100000) / 100000; }; }
  function baralha(a, r){ a = a.slice(); for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  const um = t => frases(t, 1);

  // ---------- o que se sabe de um local, como «conceitos» ----------
  function palavrasDoLocal(m){
    if(!prepPal()) return [];
    const t = normG([m.nome, m.tipo, porqueDe(m)].join(' | ')), ids = new Set();
    for(const e of esqDe(m)) e[5].forEach(id => ids.add(id));
    for(const {p, rx} of PRX){ if(rx.test(t)) ids.add(p[0]); }
    for(const x of ((genDe(m) || {}).glossario || [])) if(PID.has(x.n[0])) ids.add(x.n[0]);
    return [...ids].filter(id => PID.has(id) && !/^glossario-(mn|iip|iim|vias|zep)$/.test(id));
  }
  function conceitos(m){
    const g = genDe(m) || {}, out = [], t = (g.tipo || [])[0], st = (g.estilo || [])[0], s = santoDe(m);
    if(t) out.push({id: 'sv', nome: t.n[2]});
    for(const id of palavrasDoLocal(m)) out.push({id: 'pa:' + id, nome: PID.get(id)[1], nv: PID.get(id)[4]});
    if(s) out.push({id: 'sa', nome: s[1]});
    if(st) out.push({id: 'et', nome: st.n[2]});
    return out;
  }

  // ---------- missões geradas pelos dados ----------
  // em casa: perguntas de escolha (o = opções, c = certa); no esquema: tocar no número certo; lá: coisas para encontrar e contar
  const CONTA = [
    [/castelo|fortaleza|forte|muralha|torre/, 'Conta as torres que consegues ver. Qual parece a mais antiga?'],
    [/pelourinho/, 'Conta os degraus da base e descobre o que está no topo do pelourinho.'],
    [/ponte/, 'Conta os arcos da ponte. Há algum diferente dos outros?'],
    [/aqueduto/, 'Conta os arcos que consegues ver de um só sítio.'],
    [/chafariz|fonte/, 'Conta as bicas por onde corria a água.'],
    [/anta|dolmen|megalit/, 'Conta as pedras em pé à volta da câmara (os esteios).'],
    [/mosteiro|convento|claustro/, 'Conta os arcos de um dos lados do claustro.'],
    [/igreja|capela|ermida|se\b|basilica|santuario/, 'Conta os sinos da torre e os altares lá dentro.']
  ];
  function missoes(m, op){
    op = op || {}; const ano = op.ano || 2, nv = ano <= 2 ? 1 : 2, r = rnd(rkey(m) + '|' + ano + '|' + (op.c || []).join('~'));
    const quer = op.c && op.c.length ? new Set(op.c) : null, g = genDe(m) || {}, out = [];
    const pode = id => !quer || quer.has(id);
    // para que servia
    const t = (g.tipo || [])[0];
    if(t && pode('sv')){
      const outros = baralha(GENERICAS.n.filter(n => n[1] === 'tipo' && n[0] !== t.n[0] && n[3]), r).slice(0, 2).map(n => um(n[3]));
      const o = baralha([um(t.n[3]), ...outros], r);
      out.push({id: 'sv', tipo: 'Para que servia?', q: 'Para que servia ' + artigo(t.n[2]) + '?', o, c: o.indexOf(um(t.n[3])), x: t.n[4] ? 'Sabias que… ' + t.n[4] : um(t.n[3])});
    }
    // aponta no esquema
    const e = esqDe(m)[0];
    if(e){
      let els = e[5].filter(id => PID.has(id) && pode('pa:' + id));
      if(!quer) els = baralha(els, r).slice(0, nv === 1 ? 1 : 2);
      for(const id of els.slice(0, 3)) out.push({id: 'es:' + id, tipo: 'Aponta no desenho', q: 'No desenho, onde fica ' + artigo(PID.get(id)[1]) + '?', esq: e, el: id, x: PID.get(id)[2]});
    }
    // o que quer dizer
    const ja = new Set(out.filter(x => x.el).map(x => x.el));
    let pals = palavrasDoLocal(m).filter(id => !ja.has(id) && pode('pa:' + id) && (quer || PID.get(id)[4] <= nv));
    if(!quer) pals = baralha(pals, r).slice(0, nv === 1 ? 1 : 2);
    for(const id of pals.slice(0, 4)){
      const p = PID.get(id), mesmo = PALAVRAS.p.filter(q => q[0] !== id && q[3] === p[3]), outros = baralha(mesmo.length >= 2 ? mesmo : PALAVRAS.p.filter(q => q[0] !== id), r).slice(0, 2).map(q => um(q[2]));
      const o = baralha([um(p[2]), ...outros], r);
      out.push({id: 'pa:' + id, tipo: 'O que quer dizer?', q: 'O que é ' + artigo(p[1]) + '?', o, c: o.indexOf(um(p[2])), x: p[2]});
    }
    // quem é este santo
    const s = santoDe(m);
    if(s && pode('sa')){
      const o = baralha([s[1], ...baralha(PALAVRAS.s.filter(z => z[0] !== s[0]), r).slice(0, 2).map(z => z[1])], r);
      out.push({id: 'sa', tipo: 'Quem é este santo?', q: 'Aqui há uma imagem de: «' + s[2] + '». Quem é?', o, c: o.indexOf(s[1]), x: um(s[7]) + (s[4] ? ' É invocado ' + s[4] + '.' : '')});
    }
    // estilo e época
    const st = (g.estilo || [])[0];
    if(st && pode('et')){
      const o = baralha([st.n[2], ...baralha(GENERICAS.n.filter(n => n[1] === 'estilo' && n[2] !== st.n[2]), r).slice(0, 2).map(n => n[2])], r);
      out.push({id: 'et', tipo: 'De que estilo é?', q: 'Que estilo ou época se vê ' + noNa(nomeVis(m)) + '?', o, c: o.indexOf(st.n[2]), x: um(st.n[3])});
    }
    // lá: encontrar, contar, ouvir
    const procura = [...new Set([...(e ? e[5] : []), ...palavrasDoLocal(m)])].filter(id => PID.has(id) && (!quer || quer.has('pa:' + id) || (e && e[5].includes(id)))).slice(0, nv === 1 ? 3 : 5);
    if(procura.length) out.push({id: 'fo', la: 1, tipo: 'Encontra e fotografa', q: 'Encontra e fotografa: ' + procura.map(id => PID.get(id)[1].toLowerCase()).join(', ') + '.'});
    const tt = normG(m.tipo + ' ' + m.nome), ct = CONTA.find(([rx]) => rx.test(tt));
    out.push({id: 'co', la: 1, tipo: 'Conta e observa', q: ct ? ct[1] : 'Escolhe um pormenor em que mais ninguém reparou e fotografa-o.'});
    for(const [i, c] of (op.x || []).entries()) out.push({id: 'cx' + i, la: 1, tipo: 'Pedido do professor', q: 'Procura e explica aos colegas: ' + c + '.'});
    if(ano === 1) out.push({id: 'de', la: 1, tipo: 'Desenha', q: 'Desenha a fachada em dois minutos, só com as formas grandes.'});
    out.push({id: 'ou', la: 1, tipo: 'Ouve no sítio', q: 'Já lá, carrega em ▶ Ouvir na ficha e ouve a história de olhos no monumento.'});
    return out;
  }
  function artigo(n){ const w = normG(String(n).split(/\s/)[0]), f = /a$|^(se|ponte|fonte|torre|cruz|ermida|capela|igreja|nave|abside|cabeceira|porta|janela|rosacea|mísula|misula|ameia|ameias|gargula|abobada|pia|pedra|anta)$/.test(w) && !/^(dia|mapa|sistema|tema|problema|programa|clima|planeta)$/.test(w); return (/s$/.test(w) ? (f ? 'as ' : 'os ') : (f ? 'a ' : 'o ')) + String(n).charAt(0).toLowerCase() + String(n).slice(1); }

  // ---------- estilos ----------
  const css = document.createElement('style');
  css.textContent = `
#jogar{position:fixed;inset:0;z-index:3100;overflow:auto;background:var(--bg);color:var(--ink);-webkit-overflow-scrolling:touch}
#jogar .jw{max-width:760px;margin:0 auto;padding:calc(14px + env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) 60px max(16px,env(safe-area-inset-left))}
#jogar .jt{display:flex;align-items:center;gap:10px;margin-bottom:18px}
#jogar .jt b{font:600 20px 'Familjen Grotesk',Inter,sans-serif;color:var(--acc);flex:1}
#jogar .jp{font-size:12px;font-weight:600;background:var(--soft);border-radius:999px;padding:5px 11px;font-variant-numeric:tabular-nums}
#jogar h2,#jogar h3{text-transform:none;letter-spacing:normal;color:var(--ink)}
#jogar h2{font:600 clamp(24px,4vw,32px)/1.12 Fraunces,serif;margin:4px 0 8px;text-wrap:balance}
#jogar h3{font:600 18px/1.2 Fraunces,serif;margin:22px 0 8px}
#jogar .k{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2);font-weight:600}
#jogar .m{color:var(--mut);font-size:14px}
#jogar p{margin:0 0 12px;line-height:1.5}
#jogar button{font:inherit;color:inherit;cursor:pointer}
#jogar .x{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 12px}
#jogar .vt{border:0;background:none;color:var(--acc);font-weight:600;padding:0;margin-bottom:8px}
#jogar .hero{display:block;width:100%;text-align:left;background:var(--acc);color:var(--on);border:0;border-radius:18px;padding:18px;margin:6px 0 18px}
#jogar .hero b{display:block;font:600 22px/1.15 Fraunces,serif;margin-bottom:4px}
#jogar .hero span{opacity:.92;font-size:14px}
#jogar .ps{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
#jogar .big{text-align:left;border:1px solid var(--line);background:var(--card);border-radius:14px;padding:13px 14px}
#jogar .big b{display:block;font-size:15px}
#jogar .big span{color:var(--mut);font-size:13px}
#jogar .big:hover,#jogar .hero:hover{filter:brightness(1.03);border-color:var(--acc2)}
#jogar .cta{display:block;width:100%;background:var(--acc);color:var(--on);border:0;border-radius:12px;padding:12px;font-weight:600;margin-top:8px}
#jogar .cta.sec{background:transparent;color:var(--acc);border:2px solid var(--acc)}
#jogar .row{display:flex;gap:8px;flex-wrap:wrap}#jogar .row .cta{flex:1 1 180px}
#jogar .chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 14px}
#jogar .chip{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 12px;font-size:14px}
#jogar .chip[aria-pressed="true"]{background:var(--acc);border-color:var(--acc);color:var(--on);font-weight:600}
#jogar .fld{position:relative;display:flex;align-items:center;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:0 0 0 14px;margin-bottom:8px}
#jogar .fld span{width:44px;font-size:13px;font-weight:600;color:var(--mut)}
#jogar .fld input{flex:1;min-width:0;font:inherit;font-size:16px;padding:12px 12px 12px 0;border:0;background:transparent;color:var(--ink);outline:0}
#jogar .fld:focus-within{outline:2px solid var(--acc2)}
#jogar .fld .sug{top:calc(100% + 4px);left:0;right:0}
#jogar .err{color:var(--acc2);font-weight:600;font-size:14px}
#jogar .mis{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:12px 14px;margin-bottom:10px}
#jogar .mis .t{display:flex;gap:8px;align-items:center;font-size:12px;color:var(--mut);margin-bottom:4px}
#jogar .tag{font-size:11px;font-weight:600;border-radius:6px;padding:2px 7px;background:color-mix(in srgb,#2f6b2f 16%,transparent)}
#jogar .tag.la{background:color-mix(in srgb,#c9962e 28%,transparent)}
#jogar .opts{display:grid;gap:8px;margin-top:10px}
#jogar .opt{border:1px solid var(--line);background:var(--bg);border-radius:10px;padding:10px 12px;text-align:left;line-height:1.4}
#jogar .opt.ok{border-color:#2f6b2f;background:color-mix(in srgb,#2f6b2f 15%,var(--card))}
#jogar .opt.mal{opacity:.5}
#jogar .fb{font-size:14px;margin-top:8px}
#jogar .prog{height:7px;background:var(--soft);border-radius:9px;overflow:hidden;margin:6px 0 14px}
#jogar .prog i{display:block;height:100%;background:#c9962e;transition:width .3s}
#jogar .esqs{width:100%;max-width:420px;display:block;margin:8px auto 0;background:var(--soft);border-radius:12px}
#jogar .esqs .esqn{cursor:pointer}
#jogar .esqs .esqn circle{fill:var(--acc);stroke:var(--card);stroke-width:2}
#jogar .esqs .esqn text{fill:#fff;font:700 10px Inter,sans-serif}
#jogar .esqs .esqn.ok circle{fill:#2f6b2f}
#jogar .lst label{display:flex;gap:10px;align-items:flex-start;padding:4px 0}
#jogar .lst input{width:20px;height:20px;margin-top:2px;flex:none}
#jogar .qrb{display:flex;gap:14px;align-items:center;flex-wrap:wrap}
#jogar .qrb input{width:100%;font:inherit;font-size:13px;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
#jogar .qr{background:#fff;padding:8px;border-radius:8px;line-height:0}
#jogar .ae{font-size:12px;font-weight:600;background:var(--soft);border-radius:6px;padding:3px 8px;display:inline-block;margin-bottom:8px}
#jogar .card{border-top:1px solid var(--line);padding-top:12px;margin-top:12px}
#jogar .nota{font-size:13px;color:var(--mut);border-top:1px solid var(--line);padding-top:12px;margin-top:22px}
#ens{position:fixed;left:0;right:0;bottom:0;z-index:2600;background:var(--card);color:var(--ink);border-top:1px solid var(--line);box-shadow:0 -8px 30px rgba(40,25,10,.18);max-height:52vh;overflow:auto;padding:12px max(16px,env(safe-area-inset-right)) calc(12px + env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left))}
@media (min-width:761px){#ens{right:16px;left:auto;bottom:16px;width:420px;border:1px solid var(--line);border-radius:18px;max-height:calc(100vh - 120px)}}
#ens .eh{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--mut)}
#ens .eh b{flex:1;color:var(--acc2);letter-spacing:.06em;text-transform:uppercase;font-size:11px}
#ens .eh button{border:1px solid var(--line);background:var(--bg);border-radius:999px;padding:3px 10px;font:inherit;color:inherit;cursor:pointer}
#ens .trk{position:relative;height:26px;margin:8px 4px 6px}
#ens .trk:before{content:"";position:absolute;left:0;right:0;top:12px;border-top:3px dashed var(--line)}
#ens .trk i{position:absolute;top:8px;width:11px;height:11px;margin-left:-5px;border-radius:50%;background:var(--acc2);border:2px solid var(--card)}
#ens .trk i.v{background:var(--mut)}
#ens .trk .car{position:absolute;top:0;margin-left:-13px;width:26px;height:26px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;font-size:13px;transition:left .7s ease}
#ens h3{text-transform:none;letter-spacing:normal;color:var(--ink);font:600 20px/1.15 Fraunces,serif;margin:2px 0 4px}
#ens p{margin:0 0 8px;font-size:14px;line-height:1.45}
#ens .m{color:var(--mut);font-size:13px}
#ens .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
#ens .row button{flex:1 1 auto;font:600 14px Inter,sans-serif;border-radius:12px;padding:10px 12px;cursor:pointer;border:2px solid var(--acc);background:transparent;color:var(--acc)}
#ens .row button.pri{background:var(--acc);color:var(--on)}
#ens .row button[aria-pressed="true"]{background:var(--acc2);border-color:var(--acc2);color:var(--on)}
#ens .pq{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-top:8px;background:var(--bg)}
#ens .pq b{font-size:14px}
#ens .opts{display:grid;gap:6px;margin-top:8px}
#ens .opt{font:inherit;color:inherit;text-align:left;border:1px solid var(--line);background:var(--card);border-radius:10px;padding:8px 10px;cursor:pointer;font-size:14px}
#ens .opt.ok{border-color:#2f6b2f;background:color-mix(in srgb,#2f6b2f 15%,var(--card))}
#ens .opt.mal{opacity:.5}
.alts{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin:6px 0 14px}
.alts button{font:inherit;color:inherit;text-align:left;border:1px solid var(--line);background:var(--card);border-radius:12px;padding:10px;cursor:pointer}
.alts button[aria-pressed="true"]{border:2px solid var(--acc);padding:9px}
.alts b{display:block;font-size:14px}
.alts small{display:block;color:var(--mut);font-size:12px;line-height:1.4}
.ensbox{border:2px dashed #c9962e;border-radius:14px;padding:10px 12px;margin:10px 0}
.paraver{border:2px dashed #c9962e;border-radius:12px;padding:8px 12px;margin:10px 0;font-size:14px}
@media (prefers-reduced-motion:reduce){#ens .trk .car,#jogar .prog i{transition:none}}
@media print{body.jprint>*:not(#jogar){display:none!important}body.jprint #jogar{position:static;overflow:visible}body.jprint #jogar .jt,body.jprint #jogar .noprint{display:none!important}body.jprint #jogar .pb{break-before:page}}
`;
  document.head.appendChild(css);

  // ---------- o painel «Jogar» ----------
  let J = null, voltar = null;
  function painel(){
    if(J) return J;
    J = document.createElement('div'); J.id = 'jogar'; J.hidden = true; J.setAttribute('role', 'dialog'); J.setAttribute('aria-modal', 'true'); J.setAttribute('aria-label', 'Jogar em casa');
    J.innerHTML = '<div class="jw"><div class="jt"><b>De Caminho · Jogar</b><span class="jp" data-jpts></span><button type="button" class="x" id="jx">Fechar</button></div><div id="jv"></div></div>';
    document.body.appendChild(J);
    $j('jx').onclick = fechar;
    J.addEventListener('keydown', e => { if(e.key === 'Escape') fechar(); });
    return J;
  }
  function abrir(vista){
    painel(); J.hidden = false; document.documentElement.style.overflow = 'hidden'; pinta(); (vista || inicio)(); conta('jogar');
  }
  function fechar(){
    if(!J) return; J.hidden = true; document.documentElement.style.overflow = ''; try{ speechSynthesis.cancel(); }catch(e){}
    if(/^#(jogar|jogo=)/.test(location.hash)) try{ history.replaceState(null, '', location.pathname); }catch(e){}
    if(typeof map !== 'undefined' && map) setTimeout(() => map.invalidateSize(), 0);
  }
  function vista(html, atras){
    const v = $j('jv'); v.innerHTML = (atras ? '<button type="button" class="vt" id="jback">‹ Voltar</button>' : '') + html; J.scrollTop = 0;
    if(atras) $j('jback').onclick = atras; pinta(); return v;
  }

  function inicio(){
    vista(`<div class="k">Jogar em casa, sem GPS</div>
      <button type="button" class="hero" id="jvi"><b>Viagem de ensaio</b><span>Diz de onde partes e para onde vais, compara as maneiras de ir e faz a ida daqui: paragem a paragem, a ouvir cada sítio.</span></button>
      <h3>Ou escolhe um papel</h3>
      <div class="ps">
        <button type="button" class="big" id="jpr"><b>Sou professor</b><span>Preparo uma visita de estudo e recebo o jogo pronto, com ficha para imprimir</span></button>
        <button type="button" class="big" id="jal"><b>Sou aluno</b><span>Faço o jogo de um monumento antes de lá ir</span></button>
        <button type="button" class="big" id="jvs"><b>Vou visitar</b><span>Ensaio a visita a um monumento: o que não perder, horário, perguntas</span></button>
        <button type="button" class="big" id="jbr"><b>Só brincar</b><span>Jogos curtos: partes de um castelo, palavras, para que servia, santos</span></button>
      </div>
      <p class="nota">Tudo fica neste aparelho: pontos, jogos e listas. Não há contas, nem anúncios, nem rankings, e não guardamos nada sobre quem joga.</p>`);
    $j('jvi').onclick = viagem; $j('jpr').onclick = () => escolherLocal('professor'); $j('jal').onclick = () => escolherLocal('aluno');
    $j('jvs').onclick = () => escolherLocal('visitar'); $j('jbr').onclick = brincar;
  }

  // ---------- viagem de ensaio: escolher A e B ----------
  function viagem(){
    vista(`<div class="k">Viagem de ensaio</div><h2>Para onde vais?</h2>
      <form id="jab" autocomplete="off">
        <label class="fld"><span>De</span><input id="jea" placeholder="Ex.: Lisboa" aria-label="De onde partes"></label>
        <label class="fld"><span>Para</span><input id="jeb" placeholder="Ex.: Porto" aria-label="Para onde vais"></label>
        <p class="m" style="margin:10px 0 0">Quanto tempo tens a mais para paragens?</p>
        <div class="chips" id="jtm">${[[1, 'Pouco'], [2, 'Umas horas'], [3, 'O dia todo']].map(([v, t]) => `<button type="button" class="chip" data-f="${v}" aria-pressed="${v === 2}">${t}</button>`).join('')}</div>
        <p class="err" id="jerr" role="alert" hidden></p>
        <button class="cta">Ver as maneiras de ir</button>
      </form>
      <p class="m" style="margin-top:14px">Ou experimenta: <button type="button" class="x" data-ex="Lisboa|Porto">Lisboa → Porto</button> <button type="button" class="x" data-ex="Coimbra|Guimarães">Coimbra → Guimarães</button> <button type="button" class="x" data-ex="Évora|Faro">Évora → Faro</button></p>`, inicio);
    const pick = {a: null, b: null};
    attachSuggest($j('jea'), it => pick.a = it); attachSuggest($j('jeb'), it => pick.b = it);
    let f = 2; $j('jtm').onclick = e => { const b = e.target.closest('[data-f]'); if(!b) return; f = +b.dataset.f; $j('jtm').querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); };
    const ponto = (inp, k) => { const q = inp.value.trim(); if(pick[k] && pick[k].label === q) return pick[k].go(); return q.length >= 2 ? findPlace(norm(q)) : null; };
    const ir = (A, B, la, lb) => { fechar(); querEnsaio = true; abrirIda(A, B, la, lb, f); };
    $j('jab').onsubmit = e => { e.preventDefault(); const er = $j('jerr'); er.hidden = true;
      const la = $j('jea').value.trim(), lb = $j('jeb').value.trim(); if(!la) return $j('jea').focus(); if(!lb) return $j('jeb').focus();
      const A = ponto($j('jea'), 'a'), B = ponto($j('jeb'), 'b');
      if(!A || !B){ er.textContent = 'Não encontrei «' + (!A ? la : lb) + '». Escreve o nome de uma localidade, por exemplo Coimbra.'; er.hidden = false; return; }
      if(dist(A.lat, A.lon, B.lat, B.lon) < 3){ er.textContent = 'Os dois sítios ficam muito perto. Escolhe um destino mais longe.'; er.hidden = false; return; }
      ir(A, B, la, lb); };
    J.querySelectorAll('[data-ex]').forEach(b => b.onclick = () => { const [la, lb] = b.dataset.ex.split('|'), A = findPlace(norm(la)), B = findPlace(norm(lb)); if(A && B) ir(A, B, la, lb); });
  }

  // ---------- na ida: as maneiras de ir («se eu for assim ou assado») ----------
  let querEnsaio = false;
  function altInfo(I, R){ const c = corredor(R.line, I.f); return {R, c, top: c.stops.slice().sort((p, q) => q.r - p.r).slice(0, 3).sort((p, q) => p.at - q.at)}; }
  function altsHtml(I){
    const R = I.R; if(!R) return '';
    let h = '';
    if(querEnsaio) h += `<div class="ensbox"><b>Viagem de ensaio.</b> Escolhe a maneira de ir e o tempo para paragens, e carrega em «Ensaiar em casa». Depois avanças paragem a paragem, a ouvir cada sítio.</div>`;
    const A = (R.alts || []).filter(a => a.line.length > 1);
    if(A.length < 2) return h + (querEnsaio ? '<p class="note">Para esta ida só encontrámos um bom caminho. Muda o tempo para paragens para veres outra ida.</p>' : '');
    I._alts = I._alts || A.map(a => altInfo(I, a));
    const sel = I._alts.findIndex(x => x.R === R), maisVer = I._alts.reduce((b, x, i) => x.c.stops.reduce((s, y) => s + y.r, 0) > I._alts[b].c.stops.reduce((s, y) => s + y.r, 0) ? i : b, 0);
    const nome = i => i === 0 ? 'A mais rápida' : (i === maisVer ? 'Com mais para ver' : 'Outra maneira');
    return h + `<h2>Maneiras de ir</h2><div class="alts" role="radiogroup" aria-label="Maneiras de ir">${I._alts.map((x, i) => `<button type="button" role="radio" data-alt="${i}" aria-checked="${i === sel}" aria-pressed="${i === sel}">
      <b>${nome(i)}${i === maisVer && i === 0 ? ' e com mais para ver' : ''}</b><small>${x.R.via ? 'pela ' + esc(x.R.via) + '<br>' : ''}${km(x.R.km)} · ${x.R.min ? hmin(x.R.min) : ''} · ${x.c.stops.length} paragens</small>
      <small>${x.top.map(y => esc(nomeVis(y.m))).join(' · ')}</small></button>`).join('')}</div>`;
  }
  function ligarIda(I){
    document.querySelectorAll('#list [data-alt]').forEach(b => b.onclick = () => { const x = I._alts[+b.dataset.alt]; if(!x || x.R === I.R) return;
      const alts = I.R.alts; I.R = Object.assign({}, x.R, {alts}); I._alts = I._alts.map(y => y === x ? Object.assign(y, {R: I.R}) : y);
      I.stops = x.c.stops; I.nat = naturezaNoCaminho(I.R.line); I.ch = undefined; I.pc = undefined; I.cad = undefined; renderIda(); drawIda(); });
  }

  // ---------- viagem de ensaio: paragem a paragem ----------
  let E = null;
  function fala(t, depois){
    try{ calar(); const u = new SpeechSynthesisUtterance(t.replace(/(\d+),(\d+) km/g, '$1 vírgula $2 quilómetros').replace(/\bséc\.\s*/g, 'século ')); u.lang = 'pt-PT'; u.rate = .97;
      const v = speechSynthesis.getVoices().find(v => v.lang === 'pt-PT') || speechSynthesis.getVoices().find(v => /^pt/.test(v.lang)); if(v) u.voice = v;
      if(depois) u.onend = depois; speechSynthesis.speak(u); }catch(e){ if(depois) setTimeout(depois, 4000); }
  }
  function ensaio(){
    if(!ida || !ida.R) return;
    querEnsaio = false;
    E = {I: ida, i: -1, auto: false, certas: 0, ouvidas: new Set()};
    let el = $j('ens'); if(!el){ el = document.createElement('section'); el.id = 'ens'; el.setAttribute('aria-label', 'Viagem de ensaio'); document.body.appendChild(el); }
    el.hidden = false; passo(); conta('ensaio');
  }
  function sairEnsaio(){ if(E && E.t) clearTimeout(E.t); E = null; try{ speechSynthesis.cancel(); }catch(e){} const el = $j('ens'); if(el) el.hidden = true; }
  function pergunta(m, i){ const l = missoes(m, {ano: 3}).filter(x => !x.la && x.o && (x.id !== 'sv' || porqueDe(m))); return l.length ? l[i % l.length] : null; }
  function passo(){
    const el = $j('ens'); if(!E || !el) return;
    if(E.I !== ida){ sairEnsaio(); return; }
    const I = E.I, st = I.stops, n = st.length, tot = (I.R.real ? I.R.km : (st.length ? Math.max(...st.map(x => x.at)) * 1.1 : 1)) || 1;
    const pos = E.i < 0 ? 0 : E.i >= n ? 100 : Math.min(97, st[E.i].at / tot * 100);
    const trk = `<div class="trk" aria-hidden="true">${st.map((x, j) => `<i class="${j < E.i ? 'v' : ''}" style="left:${Math.min(97, x.at / tot * 100)}%"></i>`).join('')}<span class="car" style="left:${pos}%">▲</span></div>`;
    const cab = `<div class="eh"><b>Viagem de ensaio · ${esc(I.la)} → ${esc(I.lb)}</b><span data-jpts></span><button type="button" id="ensx" aria-label="Sair da viagem de ensaio">Sair</button></div>${trk}`;
    let h;
    if(E.i < 0){
      h = `<h3>Partida de ${esc(I.la)}</h3><p>${n ? `São ${n} paragens até ${esc(I.lb)}${I.R.real ? ', em ' + km(I.R.km) + ' de estrada' : ''}. Em cada uma ouves a história, respondes a uma pergunta rápida e decides se paras ou segues.` : 'Não há paragens classificadas neste caminho. Dá mais tempo para paragens.'}</p>
        <div class="row"><button type="button" class="pri" id="ensnx">Arrancar</button><button type="button" id="ensau" aria-pressed="false">Seguir sozinho, a ouvir</button></div>`;
    } else if(E.i >= n){
      const e = estado(), nv = nivel(e.pts);
      h = `<h3>Chegaste a ${esc(I.lb)}</h3><p>Ida ensaiada: ${E.ouvidas.size} de ${n} paragens ouvidas, ${E.certas} perguntas certas. Estás no nível <b>${nv.nome}</b>${nv.prox ? `; faltam ${nv.falta} pontos para ${nv.prox}` : ''}.</p>
        <div class="row"><button type="button" class="pri" id="enslv">Levar para a viagem a sério</button><button type="button" id="ensre">Ensaiar outra vez</button></div>
        <p class="m" style="margin-top:8px">Para comparar, escolhe outra maneira de ir ou outro tempo para paragens na lista e ensaia de novo.</p>`;
    } else {
      const x = st[E.i], m = x.m, q = pergunta(m, E.i), ja = estado().f['en:' + rkey(m)];
      h = `<div class="m">Paragem ${E.i + 1} de ${n}${I.R.real ? ' · ao km ' + Math.round(x.at) : ''} · desvio de cerca de ${km(x.road ? x.road.km : x.ds)}</div><h3>${esc(nomeVis(m))}</h3>
        <p>${esc(porqueDe(m) || frases(((genDe(m) || {}).tipo || [{n: []}])[0].n[3] || '', 2) || classifTxt(m))}</p>
        <div class="row"><button type="button" id="ensov">▶ Ouvir</button><button type="button" class="pri" id="ensnx">${E.i === n - 1 ? 'Chegar a ' + esc(I.lb) : 'Próxima paragem'}</button></div>
        <div class="row"><button type="button" id="enspv">‹ Anterior</button><button type="button" id="ensau" aria-pressed="${E.auto}">${E.auto ? '■ Parar o modo sozinho' : 'Seguir sozinho'}</button></div>
        ${q ? `<div class="pq"><div class="m">Pergunta rápida · +10</div><b>${esc(q.q)}</b><div class="opts">${q.o.map((t, j) => `<button type="button" class="opt" data-o="${j}">${esc(t)}</button>`).join('')}</div><div class="m" id="ensfb" aria-live="polite">${ja ? 'Já respondeste a esta noutra ida.' : ''}</div></div>` : ''}`;
    }
    el.innerHTML = cab + h; pinta();
    $j('ensx').onclick = sairEnsaio;
    const nx = $j('ensnx'); if(nx) nx.onclick = () => avança(1);
    const pv = $j('enspv'); if(pv) pv.onclick = () => avança(-1);
    const au = $j('ensau'); if(au) au.onclick = () => { E.auto = !E.auto; if(E.auto){ if(E.i < 0) avança(1); else ouvir(); } else { if(E.t) clearTimeout(E.t); try{ speechSynthesis.cancel(); }catch(e){} passo(); } };
    const ov = $j('ensov'); if(ov) ov.onclick = () => ouvir(true);
    const lv = $j('enslv'); if(lv) lv.onclick = () => { sairEnsaio(); const b = $j('idaqr'); if(b){ b.click(); b.scrollIntoView({block: 'center'}); } };
    const re = $j('ensre'); if(re) re.onclick = () => { E.i = -1; E.certas = 0; E.ouvidas.clear(); passo(); };
    el.querySelectorAll('.opt').forEach(b => b.onclick = () => { const x = st[E.i], q = pergunta(x.m, E.i), fb = $j('ensfb'); if(el.querySelector('.opt.ok')) return;
      el.querySelectorAll('.opt').forEach((z, j) => z.classList.add(j === q.c ? 'ok' : 'mal'));
      const ok = +b.dataset.o === q.c; if(ok){ E.certas++; ganhar(10, 'en:' + rkey(x.m)); }
      fb.textContent = (ok ? 'Certo! ' : 'Quase. ') + (q.x || ''); });
  }
  function avança(d){
    if(!E) return; if(E.t) clearTimeout(E.t); try{ speechSynthesis.cancel(); }catch(e){}
    const n = E.I.stops.length; E.i = Math.max(-1, Math.min(n, E.i + d));
    if(E.i >= 0 && E.i < n){ const x = E.I.stops[E.i]; showHero(x); if(map) map.setView([x.m.lat, x.m.lon], 13); }
    else if(E.i >= n){ $j('hero').innerHTML = ''; if(map && E.I.B) map.setView([E.I.B.lat, E.I.B.lon], 11); if(E.auto){ E.auto = false; fala('Chegaste a ' + E.I.lb + '. Boa viagem!'); } }
    passo();
    if(E.auto && E.i >= 0 && E.i < n){
      const x = E.I.stops[E.i], ant = E.i > 0 ? E.I.stops[E.i - 1] : null, d2 = ant && E.I.R.real ? Math.round(x.at - ant.at) : 0;
      fala((d2 ? 'Seguimos mais ' + d2 + ' quilómetros. ' : '') + 'Paragem ' + (E.i + 1) + '.', () => ouvir());
    }
  }
  async function ouvir(){
    if(!E || E.i < 0 || E.i >= E.I.stops.length) return; const x = E.I.stops[E.i], i = E.i;
    E.ouvidas.add(i); ganhar(2, 'ou:' + rkey(x.m));
    const t = await historia(x.m, true); if(!E || E.i !== i) return;
    fala(t, () => { if(E && E.auto && E.i === i) E.t = setTimeout(() => avança(1), 1500); });
  }

  // ---------- escolher um monumento (professor, aluno, visitante) ----------
  function escolherLocal(papel){
    const tit = {professor: ['Prepara a minha visita', 'Que monumento vais visitar com a turma?'], aluno: ['Sou aluno', 'Que monumento vais visitar?'], visitar: ['Ensaiar a visita', 'Que monumento queres visitar?']}[papel];
    const sug = ['Mosteiro da Batalha', 'Ruínas de Conímbriga', 'Castelo de Guimarães', 'Mosteiro dos Jerónimos', 'Castelo de Óbidos'];
    vista(`<div class="k">${tit[0]}</div><h2>${tit[1]}</h2>
      <form id="jlf" autocomplete="off"><label class="fld"><span>Sítio</span><input id="jlq" placeholder="Ex.: Castelo de Guimarães" aria-label="Monumento"></label><p class="err" id="jlerr" role="alert" hidden></p><button class="cta">Continuar</button></form>
      <p class="m" style="margin-top:14px">Os mais visitados pelas escolas:</p><div class="chips">${sug.map(s => `<button type="button" class="chip" data-s="${esc(s)}">${esc(s)}</button>`).join('')}</div>`, inicio);
    let pk = null; attachSuggest($j('jlq'), it => pk = it);
    const achar = q => { if(pk && pk.label === q){ const g = pk.go(); if(g.focus) return g.focus; }
      const n = norm(q), X = prepIX(); let best = null, br = -1; for(let i = 0; i < M.length; i++){ if(X[i].n.includes(' ' + n) || norm(nomeVis(M[i])) === n){ const r = scoreOf(M[i]) + (norm(nomeVis(M[i])).startsWith(n) ? 5 : 0); if(r > br){ br = r; best = M[i]; } } }
      if(best) return best; const P = findPlace(n); if(!P) return null;
      let bm = null, bs = -1; for(const m of M){ if(Math.abs(m.lat - P.lat) > .05 || Math.abs(m.lon - P.lon) > .06) continue; const s = scoreOf(m) / (1 + dist(P.lat, P.lon, m.lat, m.lon)); if(s > bs){ bs = s; bm = m; } } return bm; };
    const seguir = m => { if(!m){ const er = $j('jlerr'); er.textContent = 'Não encontrei esse sítio. Escreve o nome do monumento, por exemplo «Mosteiro da Batalha».'; er.hidden = false; return; }
      if(papel === 'professor') professor(m); else if(papel === 'aluno') jogar(m, {ano: 2}, () => escolherLocal('aluno')); else visitar(m); };
    $j('jlf').onsubmit = e => { e.preventDefault(); const q = $j('jlq').value.trim(); if(q.length < 3) return $j('jlq').focus(); seguir(achar(q)); };
    J.querySelectorAll('[data-s]').forEach(b => b.onclick = () => seguir(achar(b.dataset.s)));
  }

  // ---------- professor ----------
  function professor(m, op){
    op = op || {ano: 2}; const C = conceitos(m), nv = op.ano <= 2 ? 1 : 2;
    let sel = new Set(op.c || C.filter(c => !c.nv || c.nv <= nv).slice(0, 7).map(c => c.id)), extra = (op.x || []).slice();
    vista(`<div class="k">Prepara a minha visita</div><h2>${esc(nomeVis(m))}</h2><p class="m">${esc(classifTxt(m))} · ${esc(m.local.split(', ').pop())}</p>
      <h3>Ano</h3><div class="chips" id="jan">${Object.entries(ANOS).map(([k, a]) => `<button type="button" class="chip" data-a="${k}" aria-pressed="${+k === op.ano}">${a[0]}</button>`).join('')}</div>
      <h3>Conceitos que não podem faltar</h3><p class="m">Vêm do que sabemos deste sítio. Escolhe os que queres no jogo.</p>
      <div class="chips" id="jcc">${C.map(c => `<button type="button" class="chip" data-c="${c.id}" aria-pressed="${sel.has(c.id)}">${esc(c.nome)}</button>`).join('') || '<span class="m">Ainda sabemos pouco deste sítio: o jogo terá sobretudo missões para fazer lá.</span>'}</div>
      <form id="jcf" autocomplete="off"><label class="fld"><span>Outro</span><input id="jcq" placeholder="Outro conceito, por exemplo claustro" aria-label="Outro conceito"></label></form>
      <div id="jcm" class="m" aria-live="polite"></div><div class="chips" id="jcx"></div>
      <button type="button" class="cta" id="jgo">Fazer o jogo</button>`, () => escolherLocal('professor'));
    const pintaX = () => { $j('jcx').innerHTML = extra.map((x, i) => `<button type="button" class="chip" aria-pressed="true" data-xi="${i}" title="Tirar">${esc(x)} ✕</button>`).join(''); };
    pintaX();
    $j('jcx').onclick = e => { const b = e.target.closest('[data-xi]'); if(b){ extra.splice(+b.dataset.xi, 1); pintaX(); } };
    $j('jan').onclick = e => { const b = e.target.closest('[data-a]'); if(!b) return; op.ano = +b.dataset.a; $j('jan').querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); };
    $j('jcc').onclick = e => { const b = e.target.closest('[data-c]'); if(!b) return; const id = b.dataset.c; sel.has(id) ? sel.delete(id) : sel.add(id); b.setAttribute('aria-pressed', sel.has(id)); };
    $j('jcf').onsubmit = e => { e.preventDefault(); const q = $j('jcq').value.trim(), n = normG(q), out = $j('jcm'); if(q.length < 3) return;
      const c = C.find(c => normG(c.nome) === n || normG(c.nome).includes(n));
      if(c){ sel.add(c.id); const b = $j('jcc').querySelector(`[data-c="${c.id}"]`); if(b) b.setAttribute('aria-pressed', 'true'); out.textContent = '«' + c.nome + '» está no jogo.'; $j('jcq').value = ''; return; }
      const p = prepPal() && PALAVRAS.p.find(p => normG(p[1]) === n) || PALAVRAS.p.find(p => normG(p[1]).includes(n));
      let perto = null;
      if(p){ const cand = M.filter(x => x !== m && Math.abs(x.lat - m.lat) < .5 && Math.abs(x.lon - m.lon) < .6 && scoreOf(x) > 1).map(x => ({x, d: dist(m.lat, m.lon, x.lat, x.lon)})).sort((a, b) => a.d - b.d).slice(0, 400);
        perto = cand.find(o => palavrasDoLocal(o.x).includes(p[0])); }
      extra.push(q); pintaX(); $j('jcq').value = '';
      out.innerHTML = (p ? `Não encontrámos «${esc(p[1])}» neste sítio. Fica como pedido teu, para os alunos procurarem lá.` : `Ainda não temos «${esc(q)}» nas palavras do caminho. Fica como pedido teu, para os alunos procurarem lá.`) +
        (perto ? ` Há ${esc(p[1].toLowerCase())} ${noNa(esc(nomeVis(perto.x)))}, a ${km(perto.d)}. <button type="button" class="x" id="jcp">Usar esse sítio</button>` : '');
      if(perto) $j('jcp').onclick = () => professor(perto.x, {ano: op.ano});
    };
    $j('jgo').onclick = () => { const o = {ano: op.ano, c: [...sel], x: extra}; jogoPronto(m, o); };
  }
  const jogoHash = (m, o) => '#jogo=' + encodeURIComponent([m.lat + ',' + m.lon, o.ano, (o.c || []).join('~'), (o.x || []).join('~')].join('|'));
  function jogoPronto(m, o){
    const L = missoes(m, o), casa = L.filter(x => !x.la), la = L.filter(x => x.la), url = location.origin + location.pathname + jogoHash(m, o), a = ANOS[o.ano];
    vista(`<div class="k">Jogo pronto</div><h2>Visita: ${esc(nomeVis(m))}</h2>
      <span class="ae">${esc(a[0])} · ${esc(a[1])}</span>
      <p>${casa.length} missões para fazer na sala ou em casa antes de ir, e ${la.length} para fazer lá.</p>
      <div class="row noprint"><button type="button" class="cta" id="jen">Ensaiar como aluno</button><button type="button" class="cta sec" id="jpt">Fichas para imprimir</button></div>
      <h3>Ligação para os alunos</h3><div class="qrb noprint"><div class="qr" id="jqr"></div><div style="flex:1;min-width:200px"><p class="m">Os alunos abrem no telemóvel. O jogo vai todo dentro da ligação, sem contas: outro professor pode usá-lo ou mudá-lo.</p><input readonly id="jurl" value="${esc(url)}" aria-label="Ligação do jogo"></div></div>
      <h3>Em casa ou na sala</h3>${casa.map((x, i) => `<div class="mis"><div class="t"><span class="tag">casa</span>${esc(x.tipo)}</div><b>${i + 1}. ${esc(x.q)}</b>${x.esq ? svgEsq(x.esq) : ''}${x.o ? `<ol type="a" style="margin:6px 0 0">${x.o.map(t => `<li>${esc(t)}</li>`).join('')}</ol>` : ''}</div>`).join('')}
      <h3>Lá, no sítio</h3><div class="mis lst">${la.map(x => `<label><input type="checkbox" disabled> <span><b>${esc(x.tipo)}.</b> ${esc(x.q)}</span></label>`).join('')}</div>
      <div class="pb"><h3>Ficha do professor: respostas e palavras</h3>${casa.map((x, i) => `<p><b>${i + 1}.</b> ${x.o ? esc(x.o[x.c]) + '. ' : esc(PID.get(x.el) ? PID.get(x.el)[1] : '') + ': número ' + ((x.esq ? x.esq[5].indexOf(x.el) : 0) + 1) + ' do desenho. '}${esc(x.x || '')}</p>`).join('')}
      ${(genDe(m) || {}).tipo ? `<p><b>Para que servia.</b> ${esc(genDe(m).tipo[0].n[3])}</p>` : ''}${porqueDe(m) ? `<p><b>Porquê parar.</b> ${esc(porqueDe(m))}</p>` : ''}
      <p class="m">Textos do De Caminho (CC BY 4.0). Confirma sempre o horário e as condições de visita para grupos.</p></div>`, () => professor(m, o));
    qrEm($j('jqr'), url); $j('jurl').onfocus = e => e.target.select();
    $j('jen').onclick = () => jogar(m, o, () => jogoPronto(m, o));
    $j('jpt').onclick = () => { document.body.classList.add('jprint'); const f = () => { document.body.classList.remove('jprint'); removeEventListener('afterprint', f); }; addEventListener('afterprint', f); setTimeout(() => print(), 50); };
  }

  // ---------- jogar (aluno, ensaio do visitante, jogos curtos) ----------
  function jogar(m, o, atras, titulo){
    const L = m ? missoes(m, o) : o.lista, casa = L.filter(x => !x.la), la = L.filter(x => x.la), chave = m ? rkey(m) : 'brincar:' + (titulo || '');
    let i = 0, certas = 0;
    const mostra = () => {
      const v = vista(`<div class="k">${m ? 'Missões em casa · ' + esc(nomeVis(m)) : esc(titulo || 'Jogo')}</div><div class="prog"><i style="width:${Math.round(i / (casa.length || 1) * 100)}%"></i></div><div id="jms"></div>`, atras);
      const box = $j('jms');
      if(i >= casa.length) return fim(box);
      const x = casa[i], d = document.createElement('div'); d.className = 'mis';
      d.innerHTML = `<div class="t"><span class="tag">casa</span>${esc(x.tipo)} · ${i + 1} de ${casa.length}</div><b>${esc(x.q)}</b>${x.esq ? svgEsq(x.esq) : ''}<div class="opts"></div><div class="fb" aria-live="polite"></div>`;
      box.appendChild(d);
      const fb = d.querySelector('.fb'), seguinte = () => { if(d.querySelector('.cta')) return; const b = document.createElement('button'); b.className = 'cta'; b.textContent = i === casa.length - 1 ? 'Ver o resultado' : 'Seguinte'; b.onclick = () => { i++; mostra(); }; d.appendChild(b); b.focus(); };
      const id = 'jg:' + chave + ':' + x.id;
      if(x.esq){
        d.querySelectorAll('.esqn').forEach(g => { g.setAttribute('tabindex', '0'); g.setAttribute('role', 'button'); g.setAttribute('aria-label', 'Número ' + g.textContent);
          const f = () => { if(d.querySelector('.esqn.ok')) return; if(g.dataset.el === x.el){ g.classList.add('ok'); certas++; ganhar(10, id); fb.textContent = 'Isso! ' + x.x; DCV.aprende(x.el, m ? rkey(m) : '', m ? nomeVis(m) : ''); seguinte(); }
            else { const p = PID.get(g.dataset.el); fb.textContent = 'Esse é o número ' + g.textContent + (p ? ': ' + p[1].toLowerCase() : '') + '. Tenta outra vez.'; } };
          g.onclick = f; g.onkeydown = e => { if(e.key === 'Enter' || e.key === ' '){ e.preventDefault(); f(); } }; });
        const sk = document.createElement('button'); sk.className = 'x'; sk.style.marginTop = '8px'; sk.textContent = 'Não sei, mostra'; sk.onclick = () => { const g = d.querySelector(`.esqn[data-el="${x.el}"]`); if(g) g.classList.add('ok'); fb.textContent = 'É o número ' + (x.esq[5].indexOf(x.el) + 1) + '. ' + x.x; seguinte(); }; d.insertBefore(sk, fb);
      } else {
        const O = d.querySelector('.opts');
        x.o.forEach((t, j) => { const b = document.createElement('button'); b.className = 'opt'; b.textContent = t; b.onclick = () => { if(O.querySelector('.ok')) return;
          O.querySelectorAll('.opt').forEach((z, k) => z.classList.add(k === x.c ? 'ok' : 'mal')); const ok = j === x.c; if(ok){ certas++; ganhar(10, id); if(/^pa:/.test(x.id)) DCV.aprende(x.id.slice(3), m ? rkey(m) : '', m ? nomeVis(m) : ''); }
          fb.textContent = (ok ? 'Certo! +10. ' : 'Quase. A certa está a verde. ') + (x.x || ''); seguinte(); }; O.appendChild(b); });
      }
    };
    const fim = box => {
      if(casa.length) ganhar(20, 'jf:' + chave);
      const e = estado(), nv = nivel(e.pts), feitas = e.la[chave] || {};
      box.innerHTML = `<div class="mis"><div class="k">Resultado</div><h2>${certas} de ${casa.length} certas</h2><p>Estás no nível <b>${nv.nome}</b>${nv.prox ? `: faltam ${nv.falta} pontos para ${nv.prox}` : ''}.</p></div>
        ${la.length ? `<h3>Para fazer lá</h3><p class="m">Fica guardado neste aparelho. Marca quando fizeres, já no sítio.</p><div class="mis lst">${la.map(x => `<label><input type="checkbox" data-la="${x.id}" ${feitas[x.id] ? 'checked' : ''}> <span><b>${esc(x.tipo)}.</b> ${esc(x.q)}</span></label>`).join('')}</div>` : ''}
        <div class="row">${m ? '<button type="button" class="cta" id="jmp">Ver no mapa e abrir a ficha</button>' : ''}<button type="button" class="cta sec" id="jag">Jogar outra vez</button></div>`;
      box.querySelectorAll('[data-la]').forEach(c => c.onchange = () => { const e = estado(); e.la[chave] = e.la[chave] || {}; e.la[chave][c.dataset.la] = c.checked ? 1 : 0; LS.pôr('dc_jogo', e); if(c.checked) ganhar(5, 'jl:' + chave + ':' + c.dataset.la); });
      if(m && la.length) guardarParaVer(m, la.map(x => x.q));
      if(m) $j('jmp').onclick = () => irAoMapa(m);
      $j('jag').onclick = () => { i = 0; certas = 0; mostra(); };
    };
    mostra();
  }
  function irAoMapa(m){ fechar(); if(typeof goTo === 'function') goTo({lat: m.lat, lon: m.lon, focus: m}, nomeVis(m)); }

  // ---------- vou visitar ----------
  function guardarParaVer(m, l){ const p = LS.ler('dc_paraver', {}); p[rkey(m)] = {l, t: DCV.hoje ? DCV.hoje() : ''}; LS.pôr('dc_paraver', p); }
  function paraVer(m){ const p = LS.ler('dc_paraver', {})[rkey(m)]; if(!p || !p.l || !p.l.length) return '';
    return `<div class="paraver"><b>Para ver lá</b> (guardado no teu ensaio): <ul style="margin:4px 0 0;padding-left:18px">${p.l.map(t => `<li>${esc(t)}</li>`).join('')}</ul></div>`; }
  function visitar(m){
    const e = estadoHorario(m), g = genDe(m) || {}, es = esqDe(m)[0], pal = palavrasDoLocal(m);
    const naoPercas = [...new Set([...(es ? es[5] : []), ...pal])].filter(id => PID.has(id)).slice(0, 5).map(id => PID.get(id));
    vista(`<div class="k">Ensaiar a visita</div><h2>${esc(nomeVis(m))}</h2>
      <p class="m">${esc(classifTxt(m))} · ${esc(m.local.split(', ').pop())}${e ? ' · <b>' + esc(e.txt) + '</b>' : ''}${typeof visitMin === 'function' ? ' · cerca de ' + Math.round(visitMin(m)) + ' min' : ''}</p>
      ${porqueDe(m) ? `<p>${esc(porqueDe(m))}</p>` : ''}
      <div class="row"><button type="button" class="cta sec" id="jvo">▶ Ouvir a história</button><button type="button" class="cta" id="jv5">Responder às perguntas</button></div>
      ${naoPercas.length ? `<h3>Não percas</h3><div class="mis">${naoPercas.map(p => `<p><b>${esc(p[1])}</b>: ${esc(um(p[2]))}</p>`).join('')}</div>` : ''}
      ${(g.tipo || [])[0] ? `<h3>Para que servia</h3><p>${esc(g.tipo[0].n[3])}</p>` : ''}
      <div class="row"><button type="button" class="cta sec" id="jvg">Guardar a lista «para ver lá»</button><button type="button" class="cta sec" id="jvm">Ver no mapa</button></div><p class="m" id="jvgm" aria-live="polite"></p>`, () => escolherLocal('visitar'));
    $j('jvo').onclick = async () => fala(await historia(m, true));
    $j('jv5').onclick = () => jogar(m, {ano: 3}, () => visitar(m));
    $j('jvg').onclick = () => { guardarParaVer(m, naoPercas.map(p => p[1]).concat(missoes(m, {ano: 3}).filter(x => x.la && x.id === 'co').map(x => x.q))); $j('jvgm').textContent = 'Guardado. A lista aparece na ficha deste sítio quando lá estiveres.'; };
    $j('jvm').onclick = () => irAoMapa(m);
  }

  // ---------- só brincar ----------
  function brincar(){
    vista(`<div class="k">Só brincar</div><h2>Jogos curtos</h2><div class="ps">
      <button type="button" class="big" data-b="parte"><b>Que parte é esta?</b><span>Aponta no desenho de um castelo, uma igreja ou uma fachada</span></button>
      <button type="button" class="big" data-b="pal"><b>O que quer dizer?</b><span>Ameia, gárgula, púlpito, foral…</span></button>
      <button type="button" class="big" data-b="serv"><b>Para que servia?</b><span>Pelourinhos, chafarizes, antas, cruzeiros…</span></button>
      <button type="button" class="big" data-b="santo"><b>Quem é este santo?</b><span>Descobre-o pelos atributos</span></button>
      <a class="big" href="ler/#estilo" style="text-decoration:none;color:inherit"><b>Adivinha o estilo</b><span>Românico, gótico, manuelino ou barroco?</span></a>
      <a class="big" href="ler/#diferencas" style="text-decoration:none;color:inherit"><b>Encontra as diferenças</b><span>A mesma igreja em dois estilos</span></a>
      <a class="big" href="ler/#linha" style="text-decoration:none;color:inherit"><b>Linha do tempo</b><span>Põe por ordem a história de um monumento</span></a>
      <a class="big" href="ler/#pedra" style="text-decoration:none;color:inherit"><b>Ler uma pedra</b><span>Números romanos e lápides antigas</span></a>
      <a class="big" href="ler/" style="text-decoration:none;color:inherit"><b>Ler um monumento</b><span>${typeof PALAVRAS!=='undefined'?PALAVRAS.e.length:43} esquemas para tocar, ouvir e jogar</span></a>
      <a class="big" href="palavras/" style="text-decoration:none;color:inherit"><b>As minhas palavras e cartas</b><span>O teu álbum, as cartas dos santos e o jogo «Quantos santos há?»</span></a></div>`, inicio);
    J.querySelectorAll('[data-b]').forEach(b => b.onclick = () => curto(b.dataset.b));
  }
  function curto(t){
    if(!prepPal()) return; const r = rnd(Date.now()), L = [];
    if(t === 'parte'){ const e = baralha(PALAVRAS.e, r)[0]; for(const id of baralha(e[5].filter(id => PID.has(id)), r).slice(0, 4)) L.push({id: 'es:' + id, tipo: e[1], q: 'No desenho, onde fica ' + artigo(PID.get(id)[1]) + '?', esq: e, el: id, x: PID.get(id)[2]}); }
    if(t === 'pal'){ for(const p of baralha(PALAVRAS.p.filter(p => p[4] === 1 && !/^glossario-(mn|iip|iim|vias|zep)$/.test(p[0])), r).slice(0, 5)){ const o = baralha([um(p[2]), ...baralha(PALAVRAS.p.filter(q => q !== p && q[3] === p[3]), r).slice(0, 2).map(q => um(q[2]))], r); L.push({id: 'pa:' + p[0], tipo: 'O que quer dizer?', q: 'O que é ' + artigo(p[1]) + '?', o, c: o.indexOf(um(p[2])), x: p[2]}); } }
    if(t === 'serv'){ const T = GENERICAS.n.filter(n => n[1] === 'tipo' && n[3]); for(const n of baralha(T, r).slice(0, 5)){ const o = baralha([um(n[3]), ...baralha(T.filter(z => z !== n), r).slice(0, 2).map(z => um(z[3]))], r); L.push({id: 'sv:' + n[0], tipo: 'Para que servia?', q: 'Para que servia ' + artigo(n[2]) + '?', o, c: o.indexOf(um(n[3])), x: n[4] ? 'Sabias que… ' + n[4] : ''}); } }
    if(t === 'santo'){ for(const s of baralha(PALAVRAS.s, r).slice(0, 5)){ const o = baralha([s[1], ...baralha(PALAVRAS.s.filter(z => z !== s), r).slice(0, 2).map(z => z[1])], r); L.push({id: 'sa:' + s[0], tipo: 'Quem é este santo?', q: '«' + s[2] + '». Quem é?', o, c: o.indexOf(s[1]), x: um(s[7])}); } }
    jogar(null, {lista: L}, brincar, {parte: 'Que parte é esta?', pal: 'O que quer dizer?', serv: 'Para que servia?', santo: 'Quem é este santo?'}[t]);
  }

  // ---------- ligações: #jogar e #jogo=lat,lon|ano|conceitos|pedidos ----------
  function doEndereco(){
    if(location.hash === '#jogar'){ abrir(); return true; }
    const h = location.hash.match(/^#jogo=(.+)$/); if(!h) return false;
    let p; try{ p = decodeURIComponent(h[1]).split('|'); }catch(e){ return false; }
    const [la, lo] = (p[0] || '').split(',').map(Number), m = M.find(x => x.lat === la && x.lon === lo); if(!m) return false;
    const o = {ano: +p[1] || 2, c: (p[2] || '').split('~').filter(Boolean), x: (p[3] || '').split('~').filter(Boolean)};
    abrir(() => jogar(m, o, () => jogoPronto(m, o))); return true;
  }
  addEventListener('hashchange', () => { if(/^#(jogar$|jogo=)/.test(location.hash)) doEndereco(); });

  window.JOGO = {abrir, fechar, ensaio, sairEnsaio, altsHtml, ligarIda, paraVer, missoes, conceitos, doEndereco};
  // ligação aberta antes de o jogo.js chegar; e uma ida já aberta ganha as maneiras de ir
  const tenta = () => { if(typeof GENERICAS === 'undefined' || typeof PALAVRAS === 'undefined') return setTimeout(tenta, 300); doEndereco(); if(ida && ida.R && !E){ renderIda(); if(ida.ens) ensaio(); } };
  tenta();
})();
