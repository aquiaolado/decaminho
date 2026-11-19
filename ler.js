// De Caminho: «Ler um monumento» (17 nov 2026). Esquemas interativos e jogos, sem servidor.
// - Esquema interativo (widget): tocar num número mostra a palavra, a explicação e ▶ Ouvir; «Onde está?» (diz a palavra,
//   tocas no número); «Na fotografia»: os mesmos números por cima de uma fotografia real; «Marcar na fotografia»: és tu
//   que pões os números na fotografia do monumento ou na tua (fica só neste aparelho, em visita.js).
// - Jogos: «Adivinha o estilo» (por um pormenor), «Encontra as diferenças» (a mesma fachada em dois estilos),
//   «Linha do tempo» (põe por ordem a história de um monumento), «Ler uma pedra» (números romanos, a Era de César,
//   abreviaturas das lápides) e «Desenha na tua fotografia».
// Dados: palavras.js (PALAVRAS.e esquemas com desenhos e fotos, .p palavras, .l linhas do tempo, .pd abreviaturas), gerado por
// ferramentas/palavras_site.py a partir de comum/esquemas.json e comum/notas_genericas.json. Usado pelo index.html, ler/ e palavras/.
(function(){
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const baralha = a => { a = a.slice(); for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const thumb = (f, w = 900) => 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(f) + '?width=' + w;
  let PID = null, EID = null;
  const prep = () => { if(PID || typeof PALAVRAS === 'undefined') return !!PID; PID = new Map(PALAVRAS.p.map(p => [p[0], p])); EID = new Map(PALAVRAS.e.map(e => [e[0], e])); return true; };
  const nome = id => (PID.get(id) || [, id])[1];
  const temVoz = typeof window !== 'undefined' && 'speechSynthesis' in window;
  let FB = null;
  const V = () => typeof window !== 'undefined' && window.Voz && window.Voz.disponivel ? window.Voz : null; // voz.js (romanos, abreviaturas, melhor voz pt-PT)
  function cala(){ if(V()) V().calar(); else if(temVoz) speechSynthesis.cancel(); if(FB){ FB.textContent = FB.dataset.t || '▶ Ouvir'; FB = null; } }
  function fala(t, b){
    if(!temVoz) return; if(b && FB === b){ cala(); return; } cala();
    if(V()){ if(b){ FB = b; b.dataset.t = b.dataset.t || b.textContent; b.textContent = '■ Parar'; } V().falar(t, {aoAcabar: () => { if(b && FB === b){ b.textContent = b.dataset.t; FB = null; } }}); return; }
    const u = new SpeechSynthesisUtterance(t.replace(/\bséc\.\s*/g, 'século ')); u.lang = 'pt-PT'; u.rate = .97;
    const v = speechSynthesis.getVoices().find(v => v.lang === 'pt-PT') || speechSynthesis.getVoices().find(v => /^pt/.test(v.lang)); if(v) u.voice = v;
    if(b){ FB = b; b.dataset.t = b.dataset.t || b.textContent; b.textContent = '■ Parar'; u.onend = u.onerror = () => { if(FB === b) cala(); }; }
    speechSynthesis.speak(u);
  }

  // ---------- estilo (uma vez por página) ----------
  const CSS = `.lerw{--ok:var(--okc,#2f6b2f)}.lerw .esqs{width:100%;max-width:420px;display:block;margin:6px auto;color:var(--ink)}
.lerw .esqn{cursor:pointer}.lerw .esqn circle{fill:var(--card);stroke:var(--acc);stroke-width:1.6}.lerw .esqn text{font:700 10px Inter,sans-serif;fill:var(--acc);pointer-events:none}
.lerw .esqn.on circle{fill:var(--acc)}.lerw .esqn.on text{fill:var(--card)}.lerw .esqn.feito circle{fill:var(--ok);stroke:var(--ok)}.lerw .esqn.feito text{fill:#fff}
.lerw .esqn.mal circle{fill:#a33;stroke:#a33}.lerw .esqn.mal text{fill:#fff}
.lerw .esqn:hover circle,.lerw .esqn:focus circle{stroke-width:3}
.lerb{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin:6px 0}
.lerb button,.lerj button,.lerx button{font:inherit;font-size:14px;border:1px solid var(--line);border-radius:999px;padding:6px 12px;background:var(--card);color:var(--ink);cursor:pointer}
.lerb button[aria-pressed=true],.lerj button.p{background:var(--acc);color:var(--card,#fff);border-color:var(--acc)}
.lerx{min-height:44px;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:8px 12px;margin:6px 0;font-size:15px}
.lerx b{color:var(--acc)}.lerx p{margin:4px 0}.lerx .note{color:var(--mut);font-size:14px}
.lerf{position:relative;max-width:520px;margin:6px auto;line-height:0;touch-action:manipulation}.lerf img{width:100%;border-radius:12px;display:block}
.lerf .lerp{position:absolute;transform:translate(-50%,-50%);width:24px;height:24px;border-radius:50%;background:var(--card);border:2px solid var(--acc);color:var(--acc);font:700 12px/20px Inter,sans-serif;text-align:center;box-shadow:0 1px 4px #0006}
.lerf .lerp.on{background:var(--acc);color:var(--card)}.lerf .lerp.feito{background:var(--ok);border-color:var(--ok);color:#fff}
.lerf.marca{cursor:crosshair;outline:3px dashed var(--acc);outline-offset:3px;border-radius:12px}.lerf .cred{position:absolute;right:6px;bottom:6px;font:11px/1.3 Inter,sans-serif;background:#000a;color:#fff;padding:2px 6px;border-radius:6px}
.lerf .cred a{color:#fff}
.lerl{columns:2 150px;padding-left:22px;font-size:15px;margin:6px 0}.lerl li{break-inside:avoid}.lerl button{background:none;border:0;padding:2px 0;font:inherit;color:var(--ink);cursor:pointer;text-align:left;text-decoration:underline dotted var(--mut)}
.lerl li.on button{color:var(--acc);font-weight:600}
.lerj{text-align:center}.lerj .q{font:600 19px/1.3 Fraunces,serif;margin:8px 0}.lerj .big{font:600 34px/1.2 Fraunces,serif;letter-spacing:.06em;color:var(--acc);margin:8px 0}
.lerj .ops{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.lerj .ops button{border-radius:14px;padding:10px}
.lerj .ops button.certo{background:var(--okc,#2f6b2f);color:#fff;border-color:var(--okc,#2f6b2f)}.lerj .ops button.errado{background:#a33;color:#fff;border-color:#a33}
.lerj .fb{min-height:22px;font-size:15px;margin:6px 0;text-align:left}.lerj .pt{font-size:13px;color:var(--mut)}
.lerj svg.fach{width:100%;max-width:220px;max-height:230px;color:var(--ink)}.lerj .par{display:grid;grid-template-columns:1fr 1fr;gap:10px}.lerj .par figure{margin:0}.lerj .par figcaption{font-weight:600}
.lerj .zona{fill:transparent;cursor:pointer}.lerj .achou{fill:none;stroke:var(--okc,#2f6b2f);stroke-width:3}
.lerj .tl{list-style:none;padding:0;text-align:left;margin:8px 0}.lerj .tl li{border-left:3px solid var(--acc);padding:4px 10px;margin:0 0 6px}.lerj .tl b{color:var(--acc)}
.lerj .cartas{display:grid;gap:6px}.lerj .cartas button{border-radius:12px;text-align:left;padding:8px 12px}.lerj .cartas button.mal{animation:lerabana .3s}
@keyframes lerabana{25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.lerj .sig{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;color:var(--acc)}.lerj .sig svg{width:42px;height:42px}
.esqs.cor{--m-ceu1:#e6edf0;--m-ceu2:#f6f2e9;--m-chao:#e2d8c6;--m-cal:#fdfbf6;--m-gra:#cfc4b1;--m-gra2:#a39680;--m-cpd:#e3d3a8;--m-telha:#b5553a;--m-bronze:#b08432;--m-ouro:#c9a13b;--m-mad:#7a4b2e;--m-vidro:#3d5560;--m-azul:#2f5d8a;--m-verde:#6f8f4e;--m-agua:#7fa7b8;--m-terra:#b89a74;--m-ferro:#3b3936;--m-poche:#2a2622;--m-piso:#f4efe4;--m-verm:#a8382f}
@media (prefers-color-scheme:dark){.esqs.cor{--m-ceu1:#1c2326;--m-ceu2:#201d19;--m-chao:#3a342b;--m-cal:#d9d2c4;--m-gra:#8f8573;--m-gra2:#6b6252;--m-cpd:#a8996f;--m-telha:#a2533c;--m-bronze:#c99a45;--m-ouro:#c9a13b;--m-mad:#5e3b25;--m-vidro:#22333a;--m-azul:#3f6f9e;--m-verde:#5d7a41;--m-agua:#4f7383;--m-terra:#8a7356;--m-ferro:#9a958c;--m-poche:#e9e2d4;--m-piso:#26231f;--m-verm:#c0564b}}
.esqs.cor .ln{stroke:var(--ink);stroke-width:1.1;stroke-linejoin:round;stroke-linecap:round}
.esqs.cor .esqp{transition:opacity .25s}.esqs.cor.foco .esqp:not(.on){opacity:.22}.esqs.cor.foco .esqp.on{filter:drop-shadow(0 0 3px var(--acc))}
.esqs.cor.foco .esqn:not(.on):not(.feito){opacity:.4}.esqs .chm{stroke:var(--acc);stroke-width:.8;opacity:.7}.esqs .chm circle{fill:var(--acc);stroke:none}
.lerw .esqs.cor{max-width:460px}
.lercam{position:relative;line-height:0;overflow:hidden;border-radius:12px;max-width:560px;margin:6px auto;touch-action:none;background:#000}.lercam video{width:100%;display:block}
.lerov{position:absolute;transform:translate(-50%,-50%);cursor:move}.lerov .esqs{max-width:none;margin:0;color:#fff;filter:drop-shadow(0 0 1.5px #000) drop-shadow(0 0 1px #000)}.lerw .lerov .esqs{max-width:none}
.lerrg label{display:inline-flex;gap:6px;align-items:center;margin-right:10px}.lerpc{list-style:none;padding:0;columns:2 170px;margin:6px 0}.lerpc li{break-inside:avoid;display:flex;align-items:center;gap:6px;justify-content:space-between}
.esqs.lerico,.lerw .esqs.lerico,.lerw .esqs.cor.lerico{display:inline-block;width:30px;height:30px;max-width:none;margin:0 4px;vertical-align:middle;background:var(--m-ceu2);border-radius:6px}
.esqs.lerico.g,.lerw .esqs.lerico.g{width:64px;height:64px}
@media print{.lerb,.lerx{display:none}}`;
  function estilo(){ if(typeof document === 'undefined' || document.getElementById('lercss')) return; const s = document.createElement('style'); s.id = 'lercss'; s.textContent = CSS; document.head.appendChild(s); }

  // ---------- desenho e fotografia ----------
  // ESQCOR (esqcor.js, ferramentas/esquemas_cor.py, 19 nov 2026): desenhos a cores, peça a peça.
  // ESQCOR[id] = {v: viewBox, c: altura do chão (céu por cima) ou null, b: fundo do desenho (SVG), f: por cima das peças (paredes da planta…), p: {palavra: SVG da peça}, n: [[x, y]] números, a: [[x, y]] pontas das linhas de chamada, h: [x, y do chão, px por metro] pessoa para a escala}
  const COR = id => typeof ESQCOR !== 'undefined' && ESQCOR[id] ? ESQCOR[id] : null;
  function pessoa(h){ const [x, y, m] = h, a = 1.7 * m, k = a / 27; return `<g aria-hidden="true" transform="translate(${x} ${y}) scale(${k.toFixed(3)})"><circle cx="0" cy="-23.4" r="3.6" fill="var(--ink)"/><path d="M0 -19.5v11M0 -8.5l-4 8.5M0 -8.5l4 8.5M0 -16l-5.5 6M0 -16l5.5 6" stroke="var(--ink)" stroke-width="2.4" stroke-linecap="round" fill="none"/></g>`; }
  function svg(e, feitos, traco){
    prep(); estilo(); feitos = feitos || {}; const C = traco ? null : COR(e[0]);
    const nums = (pos) => pos.map(([x, y], i) =>
      `<g class="esqn${feitos[e[5][i]] ? ' feito' : ''}" data-el="${e[5][i]}" tabindex="0" role="button" aria-label="${i + 1}: ${esc(nome(e[5][i]))}"><circle cx="${x}" cy="${y}" r="9"/><text x="${x}" y="${y + 3.6}" text-anchor="middle">${i + 1}</text></g>`).join('');
    if(!C) return `<svg class="esqs" viewBox="${e[6]}" role="img" aria-label="${esc(e[1])}">${e[7]}${nums(e[8])}</svg>`;
    const vb = C.v.split(' ').map(Number), g = 'cg' + e[0].replace(/\W/g, '');
    const fundo = C.c == null ? '' : `<defs><linearGradient id="${g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--m-ceu1)"/><stop offset="1" stop-color="var(--m-ceu2)"/></linearGradient></defs><rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${C.c - vb[1]}" fill="url(#${g})"/><rect x="${vb[0]}" y="${C.c}" width="${vb[2]}" height="${vb[1] + vb[3] - C.c}" fill="var(--m-chao)"/>`;
    const pecas = Object.keys(C.p).map(id => C.p[id] ? `<g class="esqp" data-el="${id}">${C.p[id]}</g>` : '').join('');
    const chm = C.a ? `<g class="chm" aria-hidden="true">${C.a.map((a, i) => a ? `<path d="M${C.n[i][0]} ${C.n[i][1]}L${a[0]} ${a[1]}"/><circle cx="${a[0]}" cy="${a[1]}" r="1.6"/>` : '').join('')}</g>` : '';
    return `<svg class="esqs cor" viewBox="${C.v}" role="img" aria-label="${esc(e[1])}">${fundo}${C.b || ''}${pecas}${C.f || ''}${C.h ? pessoa(C.h) : ''}${chm}${nums(C.n)}</svg>`;
  }
  // a fotografia a mostrar: a tua marcação (por chave) ou uma das fotografias do esquema (comum/esquemas.json, campo fotos)
  function fotoDe(e, o){
    if(o.img && o.chave && typeof DCV !== 'undefined'){ const m = o.chave.startsWith('foto:') ? o.m : (DCV.marcas ? DCV.marcas() : {})[o.chave]; if(m && m.e === e[0]) return {src: o.img, pts: m.pts, tua: true}; }
    const f = (e[9] || [])[0]; if(f) return {src: thumb(f.f), pts: f.pts, cred: f.f};
    return null;
  }
  function fotoHtml(e, F, marca){
    return `<div class="lerf${marca ? ' marca' : ''}"><img src="${esc(F.src)}" alt="${esc(e[1])}: fotografia" draggable="false">${(F.pts || []).map((p, i) => p ?
      `<span class="esqn lerp" data-el="${e[5][i]}" style="left:${p[0]}%;top:${p[1]}%" role="button" tabindex="0">${i + 1}</span>` : '').join('')}${F.cred ?
      `<span class="cred"><a target="_blank" rel="noopener" href="https://commons.wikimedia.org/wiki/File:${encodeURIComponent(F.cred)}">foto Wikimedia Commons</a></span>` : ''}</div>`;
  }

  // ---------- widget ----------
  const EST = new WeakMap();
  // o: {img: endereço de uma fotografia que se pode marcar, chave: onde guardar ('img:ficheiro' ou 'foto:id'), m: marcação já feita (fotos tuas),
  //     titulo: mostrar o título, lista: mostrar a lista das partes, frase: mostrar a frase}
  function widget(e, o){
    if(!prep()) return ''; o = o || {}; estilo();
    const F = fotoDe(e, o);
    const id = 'lw' + Math.random().toString(36).slice(2, 8);
    setTimeout(() => { const w = document.getElementById(id); if(!w) return; EST.set(w, {e, o, modo: o.modo === 'foto' && F ? 'foto' : 'desenho'}); if(o.modo === 'marcar') marcar(w); else if(o.modo === 'foto' && F) desenha(w); }, 0);
    return `<div class="lerw" id="${id}" data-esq="${e[0]}" data-img="${esc(o.img || '')}" data-chave="${esc(o.chave || '')}">${o.titulo ? `<h3>${esc(e[1])}</h3>` : ''}
      <div class="lerv">${svg(e)}</div>
      <div class="lerb">${F || o.img ? `<button type="button" data-lerm="desenho" aria-pressed="true">Desenho</button><button type="button" data-lerm="foto" aria-pressed="false"${F ? '' : ' hidden'}>Na fotografia</button>` : ''}<button type="button" data-lerq>Onde está?</button><button type="button" data-lert${COR(e[0]) ? '' : ' hidden'}>Só o traço</button>${o.img ? `<button type="button" data-lerk>${F && F.tua ? 'Marcar de novo' : 'Marcar na fotografia'}</button>` : ''}<button type="button" data-lerg>${temVoz ? '▶ Visita guiada' : '▶ Visita peça a peça'}</button><button type="button" data-lerc>🔎 O que procurar</button>${temCam() ? '<button type="button" data-lercam>📷 Na câmara</button>' : ''}<button type="button" data-lercol>🖍 Para colorir</button></div>
      <div class="lerx" aria-live="polite">${o.frase === false ? '' : `<p>${esc(e[3])}</p>`}<p class="note">Toca num número para saber o que é.</p></div>
      ${o.lista === false ? '' : `<ol class="lerl">${e[5].map(x => `<li data-el="${x}"><button type="button" data-lerli="${x}">${esc(nome(x))}</button></li>`).join('')}</ol>`}</div>`;
  }
  function desenha(w){
    const s = EST.get(w); if(!s) return; const v = w.querySelector('.lerv');
    fechaCam(w);
    if(s.modo === 'foto' || s.marca){ const F = s.marca ? {src: s.o.img, pts: s.marca.pts} : fotoDe(s.e, s.o); v.innerHTML = F ? fotoHtml(s.e, F, !!s.marca) : svg(s.e, null, s.traco); }
    else v.innerHTML = svg(s.e, null, s.traco);
    const tb = w.querySelector('[data-lert]'); if(tb){ tb.hidden = !COR(s.e[0]) || s.modo === 'foto' || !!s.marca; tb.textContent = s.traco ? 'A cores' : 'Só o traço'; }
    w.querySelectorAll('[data-lerm]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lerm === (s.marca ? 'foto' : s.modo))));
    const fb = w.querySelector('[data-lerm="foto"]'); if(fb) fb.hidden = !fotoDe(s.e, s.o);
  }
  // estado do widget (criado ao primeiro toque, se o HTML chegou à página mais tarde)
  function est(w){ let s = EST.get(w); if(!s){ const e = EID.get(w.dataset.esq); if(!e) return null; s = {e, o: {img: w.dataset.img || '', chave: w.dataset.chave || ''}, modo: 'desenho'}; EST.set(w, s); } return s; }
  const caixa = (w, h) => { const x = w.querySelector('.lerx'); if(x) x.innerHTML = h; };
  function acende(w, id){ w.querySelectorAll('.esqn,.esqp,.lerl li').forEach(g => g.classList.toggle('on', g.dataset.el === id)); const v = w.querySelector('.esqs.cor'); if(v) v.classList.toggle('foco', !!id); }
  function explica(w, id){
    const p = PID.get(id); if(!p) return; const s = EST.get(w), i = s ? s.e[5].indexOf(id) : -1;
    acende(w, id);
    caixa(w, `<p><b>${i >= 0 ? (i + 1) + '. ' : ''}${esc(p[1])}</b>${icone(id)}</p><p>${esc(p[2])}</p><p>${temVoz ? '<button type="button" data-lerv>▶ Ouvir</button> ' : ''}<a href="${base()}palavras/#p=${id}">Nas palavras</a></p>`);
    if(typeof DCV !== 'undefined') DCV.aprende(id, '', '');
  }
  function base(){ return /\/(ler|palavras|passaporte|terras|sobre)\//.test(location.pathname) ? '../' : ''; }
  // «Onde está?»
  function pergunta(w){ const s = EST.get(w), q = s.quiz; if(q.i >= q.fila.length){ fimQuiz(w); return; }
    caixa(w, `<p class="note">${q.i + 1} de ${q.fila.length} · ${q.certos} certas</p><p>Onde está <b>${esc(nome(q.fila[q.i]))}</b>? Toca no número.</p><p><button type="button" data-lerqx>Parar</button></p>`);
    if(temVoz && s.quiz.voz) fala('Onde está ' + nome(q.fila[q.i]) + '?'); }
  function responde(w, id, g){
    const s = EST.get(w), q = s.quiz, certo = q.fila[q.i];
    if(id === certo){ q.certos += q.erro ? 0 : 1; g.classList.add('feito'); q.i++; q.erro = false; setTimeout(() => pergunta(w), 450); }
    else { q.erro = true; g.classList.add('mal'); setTimeout(() => g.classList.remove('mal'), 600); w.querySelectorAll(`.esqn[data-el="${certo}"]`).forEach(x => { x.classList.add('on'); setTimeout(() => x.classList.remove('on'), 900); }); }
  }
  function fimQuiz(w){ const s = EST.get(w), q = s.quiz, n = q.fila.length, tudo = q.certos === n; s.quiz = null; w.classList.remove('quiz');
    let ganhou = false; if(tudo && typeof DCV !== 'undefined' && DCV.acertou) ganhou = DCV.acertou(s.e[0]);
    caixa(w, `<p><b>${q.certos} de ${n} à primeira.</b> ${tudo ? 'Sem um erro! ' + (ganhou ? '⭐ Ganhaste a estrela deste esquema.' : '⭐') : q.certos >= n * .7 ? 'Muito bem.' : 'Mais uma vez?'}</p><p><button type="button" data-lerq>Outra vez</button></p>`);
    setTimeout(() => desenha(w), 1200); document.dispatchEvent(new CustomEvent('ler:acertos')); }
  // marcar os números numa fotografia
  function marcar(w){ const s = EST.get(w); if(!s || !s.o.img) return; const F = fotoDe(s.e, s.o);
    s.marca = {pts: s.e[5].map((_, i) => F && F.tua && F.pts[i] || null), i: 0}; s.quiz = null; desenha(w); passoMarca(w); }
  function passoMarca(w){ const s = EST.get(w), k = s.marca; if(k.i >= s.e[5].length){ fimMarca(w); return; }
    caixa(w, `<p>Toca na fotografia onde está <b>${k.i + 1}. ${esc(nome(s.e[5][k.i]))}</b>.</p><p class="note">${esc((PID.get(s.e[5][k.i]) || [, , ''])[2])}</p><p><button type="button" data-lers>Não se vê, saltar</button> <button type="button" data-lerf>Acabar</button></p>`); }
  async function fimMarca(w){ const s = EST.get(w), pts = s.marca.pts.map(p => p && [Math.round(p[0] * 10) / 10, Math.round(p[1] * 10) / 10]); s.marca = null;
    if(typeof DCV !== 'undefined' && DCV.marca){ if(s.o.chave.startsWith('foto:')){ await DCV.marcaFoto(+s.o.chave.slice(5), s.e[0], pts); s.o.m = {e: s.e[0], pts}; } else DCV.marca(s.o.chave, s.e[0], pts); }
    s.modo = pts.some(Boolean) ? 'foto' : 'desenho'; desenha(w);
    caixa(w, pts.some(Boolean) ? `<p><b>Guardado neste aparelho.</b> Marcaste ${pts.filter(Boolean).length} de ${pts.length} partes. Toca num número para rever.</p>` : '<p>Não marcaste nenhuma parte.</p>');
    const k = w.querySelector('[data-lerk]'); if(k) k.textContent = 'Marcar de novo'; document.dispatchEvent(new CustomEvent('ler:marcou')); }

  if(typeof document !== 'undefined') document.addEventListener('click', ev => {
    const w = ev.target.closest('.lerw'); if(!w || !prep()) return; const s = est(w); if(!s) return; const t = ev.target;
    const st = () => { ev.stopPropagation(); ev.preventDefault(); };
    if(s.marca){ const f = t.closest('.lerf'); if(f && !t.closest('a')){ st(); const r = f.getBoundingClientRect(); s.marca.pts[s.marca.i] = [(ev.clientX - r.left) / r.width * 100, (ev.clientY - r.top) / r.height * 100]; s.marca.i++; desenha(w); passoMarca(w); return; }
      if(t.closest('[data-lers]')){ st(); s.marca.i++; passoMarca(w); return; } if(t.closest('[data-lerf]')){ st(); fimMarca(w); return; } }
    let b;
    if((b = t.closest('[data-lerm]'))){ st(); s.modo = b.dataset.lerm; s.marca = null; desenha(w); return; }
    if(t.closest('[data-lerq]')){ st(); s.marca = null; desenha(w); w.querySelectorAll('.esqn').forEach(g => g.classList.remove('feito', 'on'));
      s.quiz = {fila: baralha(s.e[5]).slice(0, Math.min(8, s.e[5].length)), i: 0, certos: 0}; w.classList.add('quiz'); pergunta(w); return; }
    if(t.closest('[data-lerqx]')){ st(); s.quiz = null; w.classList.remove('quiz'); desenha(w); caixa(w, '<p class="note">Toca num número para saber o que é.</p>'); return; }
    if(t.closest('[data-lerk]')){ st(); marcar(w); return; }
    if(t.closest('[data-lert]')){ st(); s.traco = !s.traco; desenha(w); return; }
    if(t.closest('[data-lerg]')){ st(); cala(); s.quiz = null; s.marca = null; w.classList.remove('quiz'); if(s.cam) desenha(w); s.guia = {tok: Math.random(), i: 0}; guia(w, 0); return; }
    if(t.closest('[data-lergn]')){ st(); if(s.guia){ const i = s.guia.i + 1; cala(); guia(w, i); } return; }
    if(t.closest('[data-lergp]')){ st(); if(s.guia){ const i = Math.max(0, s.guia.i - 1); cala(); guia(w, i); } return; }
    if(t.closest('[data-lergx]')){ st(); s.guia = null; cala(); acende(w, null); caixa(w, '<p class="note">Toca num número para saber o que é.</p>'); return; }
    if(t.closest('[data-lerc]')){ st(); s.guia = null; cala(); procura(w); return; }
    if((b = t.closest('[data-lerpc]'))){ ev.stopPropagation(); const id = b.dataset.lerpc; setTimeout(() => { marcaVisto(s.e[0], id, b.checked); acende(w, id); if(b.checked && typeof DCV !== 'undefined') DCV.aprende(id, '', ''); procura(w); }, 0); return; }
    if(t.closest('[data-lercam]')){ st(); camara(w); return; }
    if(t.closest('[data-lercg]')){ st(); guardaCam(w); return; }
    if(t.closest('[data-lercx]')){ st(); fechaCam(w); s.modo = 'desenho'; desenha(w); caixa(w, '<p class="note">Toca num número para saber o que é.</p>'); return; }
    if(t.closest('[data-lercol]')){ st(); colorir(s.e); return; }
    if((b = t.closest('[data-lero]'))){ st(); fala(s.e[1] + '. ' + s.e[3] + ' ' + s.e[5].map((x, i) => (i + 1) + ', ' + nome(x) + '. ' + (PID.get(x) || [, , ''])[2]).join(' '), b); return; }
    if((b = t.closest('[data-lerv]'))){ st(); const id = (w.querySelector('.esqn.on') || {}).dataset; if(id && PID.get(id.el)) fala(nome(id.el) + '. ' + PID.get(id.el)[2], b); return; }
    if((b = t.closest('[data-lerli]'))){ st(); if(s.quiz) return; explica(w, b.dataset.lerli); return; }
    const g = t.closest('.esqn'); if(g){ st(); if(s.guia){ s.guia = null; cala(); } if(s.quiz) responde(w, g.dataset.el, g); else explica(w, g.dataset.el); }
  }, true);
  if(typeof document !== 'undefined') document.addEventListener('keydown', ev => { if((ev.key === 'Enter' || ev.key === ' ') && ev.target.closest && ev.target.closest('.lerw .esqn')){ ev.preventDefault(); ev.target.dispatchEvent(new MouseEvent('click', {bubbles: true})); } });

  // ---------- 19 nov 2026 (2.ª parte): visita guiada, o que procurar, câmara, colorir, ícones ----------
  const ls = {get(k, d){ try{ return JSON.parse(localStorage.getItem(k)) || d; }catch(x){ return d; } }, set(k, v){ try{ localStorage.setItem(k, JSON.stringify(v)); }catch(x){} }};
  const expl = id => (PID.get(id) || [, , ''])[2];
  const frase1 = t => (String(t || '').match(/^.*?[.!?](?=\s|$)/) || [String(t || '')])[0].trim();
  const minus = t => String(t || '').replace(/^[A-ZÀ-Ý](?=[a-zà-ÿ])/, c => c.toLowerCase());
  // «a capela-mor», «o púlpito», «as ameias»: o artigo pela terminação da primeira palavra (chega para as palavras do glossário)
  function comArtigo(n){ const w = norm(n).split(/[\s-]+/)[0];
    const fem = /(a|cao|dade|gem|ie|ice|ade|ude)$/.test(w.replace(/s$/, '')) && !/^(mapa|sistema|tema|dia|clima|cinema|planeta|programa|guarda)$/.test(w.replace(/s$/, '')) || /^(torre|ponte|fonte|parede|sede|nave|abside|cruz|chave|base|grade|pele|imagem|mae|lapide|ogiva|rosacea|cabeceira|fachada)s?$/.test(w);
    return (/s$/.test(w) && !/(ais|eis|ois|uis|is|us|as)$/.test(w) || /oes$|aes$|ais$/.test(w) ? (fem ? 'as ' : 'os ') : (fem ? 'a ' : 'o ')) + minus(n); }
  // a próxima parte que ainda não marcaste como vista: para a Companhia, os passeios e o «Já viste…?»
  function procurar(e){ if(!prep() || !e) return null; const f = new Set(ls.get('dc_procura', {})[e[0]] || []);
    const id = e[5].find(x => !f.has(x) && !(typeof DCV !== 'undefined' && DCV.conhece && DCV.conhece(x))) || e[5].find(x => !f.has(x)); if(!id) return null;
    return {id, n: comArtigo(nome(id)), f: frase1(expl(id))}; }
  function jaViste(e){ const p = procurar(e); return p ? 'Já viste ' + p.n + '? ' + p.f : ''; }

  // fala e chama depois() no fim (com voz) ou passados uns segundos (sem voz, para ler)
  function falaE(t, depois){ let feito = false; const fim = () => { if(!feito){ feito = true; depois(); } };
    if(V()){ V().falar(t, {aoAcabar: fim}); return; }
    if(temVoz){ const u = new SpeechSynthesisUtterance(t.replace(/\bséc\.\s*/g, 'século ')); u.lang = 'pt-PT'; u.onend = u.onerror = fim; speechSynthesis.speak(u); return; }
    setTimeout(fim, Math.max(4500, t.length * 60)); }
  // Visita guiada desenhada: a voz lê o esquema peça a peça e cada parte acende no desenho
  function guia(w, i){ const s = EST.get(w); if(!s || !s.guia) return; const ids = s.e[5];
    if(i >= ids.length){ s.guia = null; acende(w, null); caixa(w, `<p><b>Fim da visita.</b> Já conheces as ${ids.length} partes. Agora experimenta encontrá-las.</p><p><button type="button" data-lerq>Onde está?</button> <button type="button" data-lerc>🔎 O que procurar</button></p>`); return; }
    const id = ids[i], tok = s.guia.tok; s.guia.i = i; explica(w, id);
    caixa(w, `<p class="note">Visita guiada · ${i + 1} de ${ids.length}</p><p><b>${i + 1}. ${esc(nome(id))}</b>${icone(id)}</p><p>${esc(expl(id))}</p><p><button type="button" data-lergx>■ Parar</button> ${i ? '<button type="button" data-lergp>‹ Anterior</button> ' : ''}<button type="button" data-lergn>Seguinte ›</button></p>`);
    const vivo = () => s.guia && s.guia.tok === tok && s.guia.i === i;
    falaE((i ? '' : s.e[1] + '. ' + s.e[3] + ' ') + (i + 1) + '. ' + nome(id) + '. ' + expl(id), () => { if(vivo()) setTimeout(() => { if(vivo()) guia(w, i + 1); }, 800); }); }
  // O que procurar: a lista das partes para ir marcando no local (fica neste aparelho, dc_procura)
  function procura(w){ const s = EST.get(w), f = new Set(ls.get('dc_procura', {})[s.e[0]] || []), n = s.e[5].length;
    caixa(w, `<p><b>O que procurar</b> · ${f.size} de ${n}</p><p class="note">Quando encontrares cada parte no monumento, marca-a. Fica guardado neste aparelho.</p><ul class="lerpc">${s.e[5].map((id, i) => `<li><label><input type="checkbox" data-lerpc="${id}"${f.has(id) ? ' checked' : ''}> ${i + 1}. ${esc(nome(id))}</label>${icone(id)}</li>`).join('')}</ul>${f.size === n ? '<p>🎉 Encontraste tudo! Já sabes ler este monumento.</p>' : `<p class="note">${esc(jaViste(s.e))}</p>`}`); }
  function marcaVisto(e, id, sim){ const o = ls.get('dc_procura', {}), f = new Set(o[e] || []); if(sim) f.add(id); else f.delete(id); o[e] = [...f]; ls.set('dc_procura', o); }

  // Números sobre a câmara: o desenho (só o traço) por cima da imagem da câmara, para encaixar no monumento verdadeiro
  const temCam = () => typeof navigator !== 'undefined' && navigator.mediaDevices && navigator.mediaDevices.getUserMedia;
  async function camara(w){ const s = EST.get(w); if(!temCam()) return; fechaCam(w); s.quiz = null; s.marca = null; s.guia = null;
    let st; try{ st = await navigator.mediaDevices.getUserMedia({video: {facingMode: 'environment'}, audio: false}); }
    catch(x){ caixa(w, '<p>Não consegui abrir a câmara. Dá licença ao navegador, ou usa «Marcar na fotografia».</p>'); return; }
    s.cam = {st, k: 75, x: 50, y: 50, op: .8}; CAMS.add(w); const v = w.querySelector('.lerv');
    v.innerHTML = `<div class="lercam"><video playsinline autoplay muted></video><div class="lerov">${svg(s.e, null, true)}</div></div>`;
    v.querySelector('video').srcObject = st; poeCam(w);
    caixa(w, `<p>Aponta para o monumento e encaixa o desenho por cima: arrasta-o com o dedo e acerta o tamanho. Toca num número para saber o que é.</p><p class="lerrg"><label>Tamanho <input type="range" min="25" max="160" value="75" data-lerck></label> <label>Desenho <input type="range" min="15" max="100" value="80" data-lerco></label></p><p><button type="button" data-lercg>📸 Guardar com os números</button> <button type="button" data-lercx>Fechar a câmara</button></p>`); }
  function poeCam(w){ const s = EST.get(w), c = s && s.cam, o = w.querySelector('.lerov'); if(!c || !o) return; Object.assign(o.style, {width: c.k + '%', left: c.x + '%', top: c.y + '%', opacity: c.op}); }
  // se o esquema sair da página (ficha fechada) com a câmara aberta, desliga-a
  const CAMS = new Set(); if(typeof setInterval !== 'undefined') setInterval(() => { CAMS.forEach(w => { if(!document.contains(w)){ fechaCam(w); CAMS.delete(w); } }); }, 2000);
  function fechaCam(w){ const s = EST.get(w); if(s && s.cam){ s.cam.st.getTracks().forEach(t => t.stop()); s.cam = null; } }
  async function guardaCam(w){ const s = EST.get(w), cam = w.querySelector('.lercam'), vid = cam && cam.querySelector('video'); if(!vid || !vid.videoWidth) return;
    const cv = document.createElement('canvas'); cv.width = vid.videoWidth; cv.height = vid.videoHeight; cv.getContext('2d').drawImage(vid, 0, 0);
    const r = vid.getBoundingClientRect(), pts = s.e[5].map(id => { const g = cam.querySelector(`.lerov .esqn[data-el="${id}"] circle`); if(!g) return null; const b = g.getBoundingClientRect();
      const x = (b.left + b.width / 2 - r.left) / r.width * 100, y = (b.top + b.height / 2 - r.top) / r.height * 100; return x >= 0 && x <= 100 && y >= 0 && y <= 100 ? [Math.round(x * 10) / 10, Math.round(y * 10) / 10] : null; });
    if(typeof DCV === 'undefined' || !DCV.junta){ caixa(w, '<p>Nesta página não consigo guardar fotografias.</p>'); return; }
    try{ const blob = await new Promise(ok => cv.toBlob(ok, 'image/jpeg', .88)); const id = await DCV.junta(blob, 'ler:' + s.e[0], s.e[1].replace(/^Ler (um|uma|uns|umas) /, ''), ''); await DCV.marcaFoto(id, s.e[0], pts);
      caixa(w, `<p><b>📸 Guardada no teu álbum, com ${pts.filter(Boolean).length} números.</b> Podes tirar outra ou fechar a câmara.</p><p><button type="button" data-lercg>📸 Outra</button> <button type="button" data-lercx>Fechar a câmara</button></p>`); document.dispatchEvent(new CustomEvent('ler:marcou')); }
    catch(x){ caixa(w, '<p>Não consegui guardar a fotografia neste aparelho.</p>'); } }
  if(typeof document !== 'undefined'){
    document.addEventListener('input', ev => { const t = ev.target, w = t.closest && t.closest('.lerw'), s = w && EST.get(w); if(!s || !s.cam) return;
      if(t.matches('[data-lerck]')) s.cam.k = +t.value; else if(t.matches('[data-lerco]')) s.cam.op = t.value / 100; poeCam(w); });
    let arr = null;
    document.addEventListener('pointerdown', ev => { const o = ev.target.closest && ev.target.closest('.lerov'); if(!o || ev.target.closest('.esqn')) return; const w = o.closest('.lerw'), s = EST.get(w); if(!s || !s.cam) return;
      const r = o.parentNode.getBoundingClientRect(); arr = {w, s, r, x0: ev.clientX, y0: ev.clientY, cx: s.cam.x, cy: s.cam.y}; ev.preventDefault(); });
    document.addEventListener('pointermove', ev => { if(!arr) return; arr.s.cam.x = arr.cx + (ev.clientX - arr.x0) / arr.r.width * 100; arr.s.cam.y = arr.cy + (ev.clientY - arr.y0) / arr.r.height * 100; poeCam(arr.w); });
    document.addEventListener('pointerup', () => { arr = null; });
  }

  // Páginas para colorir em A4: o traço do esquema, com a lista das partes por baixo (uma folha por esquema)
  function folhas(es){ prep(); return es.map(e => `<section><h1>${esc(e[1])}</h1><div class="d">${svg(e, null, true)}</div><ol>${e[5].map(id => `<li>${esc(nome(id))}</li>`).join('')}</ol><p class="pe">Pinta cada parte da cor que quiseres. Desenho De Caminho · decaminho.pt · CC BY 4.0</p></section>`).join(''); }
  function colorir(es){ es = [].concat(es).filter(Boolean); if(!es.length) return; const j = window.open('', '_blank'); if(!j) return;
    j.document.write(`<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Para colorir · ${esc(es.length === 1 ? es[0][1] : es.length + ' esquemas')}</title><style>
@page{size:A4;margin:12mm}body{font:12pt Georgia,serif;color:#000;background:#fff;margin:0}
section{break-after:page;height:268mm;display:flex;flex-direction:column}section:last-child{break-after:auto}h1{font-size:20pt;margin:0 0 4mm}
.d{flex:1;display:flex;align-items:center;justify-content:center;min-height:0}.d svg{width:100%;height:100%;max-height:200mm;color:#000}
.esqn circle{fill:#fff;stroke:#000;stroke-width:1}.esqn text{font:700 9px sans-serif;fill:#000}ol{columns:3;font-size:10pt;margin:3mm 0;padding-left:6mm}.pe{font-size:9pt;color:#555;margin:0}
@media screen{body{background:#e9e6df}section{background:#fff;max-width:186mm;margin:8mm auto;padding:10mm;box-shadow:0 1px 6px #0003;height:auto;min-height:240mm}.bar{text-align:center;padding:12px;font:15px sans-serif}.bar button{font:inherit;padding:8px 16px}}
@media print{.bar{display:none}}</style></head><body><div class="bar"><button onclick="print()">🖨 Imprimir ou guardar em PDF</button></div>${folhas(es)}</body></html>`); j.document.close(); }

  // Ícone por palavra do glossário: a peça desenhada no esquema a cores, recortada (icones.js: ICONES[palavra] = [esquema, x, y, largura, altura])
  function icone(id, cls){ if(typeof ICONES === 'undefined' || !ICONES[id]) return ''; const [q, x, y, wd, h] = ICONES[id], C = COR(q); if(!C || !C.p[id]) return '';
    const m = Math.max(wd, h) * .08, l = Math.max(wd, h) + 2 * m; estilo();
    return `<svg class="esqs cor lerico ${cls || ''}" viewBox="${(x + wd / 2 - l / 2).toFixed(1)} ${(y + h / 2 - l / 2).toFixed(1)} ${l.toFixed(1)} ${l.toFixed(1)}" aria-hidden="true">${C.p[id]}</svg>`; }

  // ---------- esquemas para um monumento e esquema do dia ----------
  function para(m){ if(!prep()) return []; const t = norm((m.nome || '') + ' | ' + (m.tipo || '')); return PALAVRAS.e.filter(e => new RegExp(e[4]).test(t)); }
  function doDia(d){ if(!prep()) return null; d = d || new Date(); const n = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5) + d.getFullYear() * 7; return PALAVRAS.e[n % PALAVRAS.e.length]; }
  function linhasDe(m){ if(!prep() || !PALAVRAS.l) return []; const t = norm(m.nome || ''); return PALAVRAS.l.filter(l => new RegExp(l[2]).test(t)); }

  // ---------- fachadas em cinco estilos (para «Adivinha o estilo» e «Encontra as diferenças») ----------
  const ESTILOS = [['romanico', 'Românico', 'séculos XII e XIII'], ['gotico', 'Gótico', 'séculos XIII a XV'], ['manuelino', 'Manuelino', 'cerca de 1490 a 1530'],
                   ['renascimento', 'Renascimento', 'século XVI'], ['barroco', 'Barroco', 'séculos XVII e XVIII']];
  const PARTES = {topo: ['O alto da fachada', [28, 18, 144, 90]], janela: ['A janela', [76, 96, 48, 46]], portal: ['O portal', [62, 142, 76, 92]], cantos: ['Os cantos', [24, 60, 34, 174]]};
  const cord = (d) => `<path d="${d}" stroke-dasharray="3 2" stroke-width="3.2"/>`;
  const FX = {
    romanico: {topo: '<path d="M36 95L100 52L164 95"/><path d="M100 52V38M94 44h12"/>' + [48, 64, 80, 120, 136, 152].map(x => `<path d="M${x} ${95 - (Math.abs(x - 100) < 60 ? (60 - Math.abs(x - 100)) * .72 : 0)}v6h5v-6"/>`).join(''),
      janela: '<path d="M96 134V110a4 4 0 0 1 8 0V134z"/>',
      portal: '<path d="M84 230V184a16 16 0 0 1 32 0V230"/><path d="M76 230V184a24 24 0 0 1 48 0V230"/><path d="M68 230V184a32 32 0 0 1 64 0V230"/><path d="M84 184H116" opacity=".6"/>',
      cantos: '<path d="M30 230V112h10M170 230V112h-10"/><path d="M30 112l10-8M170 112l-10-8"/>'},
    gotico: {topo: '<path d="M40 95L100 28L160 95"/><path d="M58 75l-4-4M76 55l-4-4M124 55l4-4M142 75l4-4"/><path d="M100 28V16M96 20h8"/>',
      janela: '<circle cx="100" cy="119" r="17"/><circle cx="100" cy="119" r="5"/>' + [0, 45, 90, 135, 180, 225, 270, 315].map(a => `<path d="M${(100 + 5 * Math.cos(a * Math.PI / 180)).toFixed(1)} ${(119 + 5 * Math.sin(a * Math.PI / 180)).toFixed(1)}L${(100 + 17 * Math.cos(a * Math.PI / 180)).toFixed(1)} ${(119 + 17 * Math.sin(a * Math.PI / 180)).toFixed(1)}"/>`).join(''),
      portal: '<path d="M84 230V188Q84 164 100 152Q116 164 116 188V230"/><path d="M76 230V188Q76 156 100 142Q124 156 124 188V230"/><path d="M68 230V188Q68 148 100 132Q132 148 132 188V230"/>',
      cantos: '<path d="M30 230V96h10V230M160 230V96h10V230"/><path d="M30 96l5-22 5 22M160 96l5-22 5 22"/>'},
    manuelino: {topo: '<path d="M40 95L100 52L160 95"/>' + cord('M46 92L100 58L154 92') + '<circle cx="100" cy="40" r="9"/><ellipse cx="100" cy="40" rx="9" ry="3.5"/><path d="M100 31v18"/>',
      janela: '<path d="M88 136V106H112V136z"/>' + cord('M83 140V101H117V140') + '<path d="M94 99c-4-6 6-10 6-3 0-7 10-3 6 3-3 3-9 3-12 0z"/>',
      portal: '<path d="M80 230V184c0-10 8-14 13-14 1-8 5-12 7-12s6 4 7 12c5 0 13 4 13 14V230"/>' + cord('M72 230V182c0-14 12-20 18-20 2-10 6-14 10-14s8 4 10 14c6 0 18 6 18 20V230') + '<path d="M96 140h8l-1 6h5v-4l5 2v6l-5 2v-4h-5l1 6h-8l1-6h-5v4l-5-2v-6l5-2v4h5z" stroke-width="1.4"/>',
      cantos: '<path d="M34 230c6-8-6-16 0-24s-6-16 0-24 -6-16 0-24-6-16 0-24-6-16 0-24 -6-16 0-24M166 230c-6-8 6-16 0-24s6-16 0-24 6-16 0-24 6-16 0-24 6-16 0-24 6-16 0-24"/><path d="M34 86l-4 6h8zM34 86V74M166 86l-4 6h8zM166 86V74"/>'},
    renascimento: {topo: '<path d="M32 95H168M32 90H168"/><path d="M40 90L100 62L160 90Z"/><circle cx="100" cy="80" r="5"/>',
      janela: '<path d="M88 136V110H112V136z"/><path d="M84 108L100 99L116 108Z"/>',
      portal: '<path d="M86 230V190a14 14 0 0 1 28 0V230"/><path d="M72 230V174h7V230M121 230V174h7V230"/><path d="M68 174H132V166H68z"/>',
      cantos: '<path d="M40 230V95h10V230M150 230V95h10V230"/><path d="M38 100h14M148 100h14M38 226h14M148 226h14"/>'},
    barroco: {topo: '<path d="M36 95c4-20 26-18 34-30 8-14 52-14 60 0 8 12 30 10 34 30"/><path d="M36 95c-6-2-6-10 0-10s6 6 2 8M164 95c6-2 6-10 0-10s-6 6-2 8"/><path d="M100 56V40M94 46h12"/><path d="M50 74v-6c-4-4 0-10 0-12 0 2 4 8 0 12M150 74v-6c-4-4 0-10 0-12 0 2 4 8 0 12"/>',
      janela: '<ellipse cx="100" cy="120" rx="11" ry="15"/><path d="M84 104c4-6 10-8 16-8s12 2 16 8M86 136c0 4 4 6 6 6M114 136c0 4-4 6-6 6"/>',
      portal: '<path d="M86 230V186H114V230"/><path d="M76 182c0-12 12-14 18-8M124 182c0-12-12-14-18-8"/><path d="M94 172v-14a6 6 0 0 1 12 0v14z"/><path d="M80 186H120"/>',
      cantos: '<path d="M40 230V95h8V230M152 230V95h8V230"/><path d="M44 95v-8c-4-4 0-10 0-12 0 2 4 8 0 12M156 95v-8c-4-4 0-10 0-12 0 2 4 8 0 12"/>'}
  };
  const EXP = {
    romanico: {topo: 'empena simples, com cachorros por baixo do beiral e uma cruz', janela: 'uma fresta estreita de arco redondo: paredes grossas, pouca luz', portal: 'arcos redondos uns dentro dos outros (arquivoltas)', cantos: 'contrafortes baixos e lisos'},
    gotico: {topo: 'empena alta e pontiaguda, a puxar para o céu', janela: 'uma rosácea redonda, com raios de pedra e vitrais', portal: 'arcos em bico (ogivais) uns dentro dos outros', cantos: 'botaréus altos acabados em pináculos'},
    manuelino: {topo: 'cordas de pedra e a esfera armilar de D. Manuel no alto', janela: 'moldura de corda torcida com um nó por cima', portal: 'arco recortado e cheio de curvas, rodeado de cordas, com a cruz de Cristo', cantos: 'colunas torcidas como cordas, com pináculos'},
    renascimento: {topo: 'frontão triangular baixo, à maneira dos templos antigos, com cornija', janela: 'janela direita com um pequeno frontão por cima', portal: 'arco redondo entre pilastras, com entablamento clássico', cantos: 'pilastras lisas com base e capitel'},
    barroco: {topo: 'frontão em curvas e contracurvas, com volutas e fogaréus', janela: 'óculo oval com moldura recortada', portal: 'frontão curvo e partido, com um nicho no meio', cantos: 'pilastras acabadas em fogaréus de pedra'}
  };
  function fach(est, cls, vb){ const f = FX[est]; return `<svg class="fach ${cls || ''}" viewBox="${vb || '0 0 200 240'}" role="img" aria-label="Fachada"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="M40 230V95H160V230M20 232H180" opacity=".9"/>${f.topo}${f.janela}${f.portal}${f.cantos}</g></svg>`; }
  const nomeE = id => (ESTILOS.find(x => x[0] === id) || [, id])[1];

  // ---------- jogos ----------
  const J = {};
  function placar(el, txt){ const p = el.querySelector('.pt'); if(p) p.textContent = txt; }
  // Adivinha o estilo
  J.estilo = el => { let n = 0, certos = 0;
    const ronda = () => { if(n >= 8){ el.innerHTML = `<div class="lerj"><p class="q">${certos} de 8 certas.</p><p>${certos >= 7 ? 'Olho de especialista!' : certos >= 4 ? 'Bom olho.' : 'Os estilos aprendem-se a ver: tenta outra vez.'}</p><div class="par">${ESTILOS.map(s => `<figure>${fach(s[0])}<figcaption>${s[1]}</figcaption><small>${s[2]}</small></figure>`).join('')}</div><p><button type="button" class="p" data-de>Jogar outra vez</button></p></div>`; el.querySelector('[data-de]').onclick = () => J.estilo(el); return; }
      const s = ESTILOS[Math.floor(Math.random() * 5)], pk = baralha(Object.keys(PARTES))[0], [px, py, pw, ph] = PARTES[pk][1];
      const ops = baralha([s, ...baralha(ESTILOS.filter(x => x !== s)).slice(0, 3)]);
      el.innerHTML = `<div class="lerj"><p class="pt">${n + 1} de 8 · ${certos} certas</p><p class="q">${PARTES[pk][0]} de uma igreja. De que estilo é?</p>${fach(s[0], '', `${px} ${py} ${pw} ${ph}`)}<div class="ops">${ops.map(o => `<button type="button" data-o="${o[0]}">${o[1]}</button>`).join('')}</div><div class="fb" aria-live="polite"></div></div>`;
      el.querySelectorAll('[data-o]').forEach(b => b.onclick = () => { if(el.querySelector('.ops').dataset.r) return; el.querySelector('.ops').dataset.r = 1; const ok = b.dataset.o === s[0]; if(ok) certos++;
        b.classList.add(ok ? 'certo' : 'errado'); el.querySelector(`[data-o="${s[0]}"]`).classList.add('certo');
        el.querySelector('.fb').innerHTML = `${ok ? '✓ Certo!' : '✗ Era ' + s[1] + '.'} No ${s[1].toLowerCase()} (${s[2]}): ${EXP[s[0]][pk]}.<br><button type="button" class="p" data-s>Seguinte</button>`;
        el.querySelector('[data-s]').onclick = () => { n++; ronda(); }; }); };
    ronda(); };
  // Encontra as diferenças
  J.diferencas = el => { const i = Math.floor(Math.random() * 4), a = ESTILOS[i], b = ESTILOS[i + 1], achou = new Set();
    const zonas = Object.entries(PARTES).map(([k, v]) => `<rect class="zona" data-z="${k}" x="${v[1][0]}" y="${v[1][1]}" width="${v[1][2]}" height="${v[1][3]}"/>`).join('');
    el.innerHTML = `<div class="lerj"><p class="q">A mesma igreja, em ${a[1].toLowerCase()} e em ${b[1].toLowerCase()}. Toca nas 4 diferenças do lado direito.</p>
      <div class="par"><figure>${fach(a[0])}<figcaption>${a[1]}</figcaption><small>${a[2]}</small></figure><figure class="dir">${fach(b[0]).replace('</g></svg>', `</g><g class="ach"></g>${zonas}</svg>`)}<figcaption>${b[1]}</figcaption><small>${b[2]}</small></figure></div>
      <p class="pt">Encontraste 0 de 4.</p><div class="fb" aria-live="polite"></div><p><button type="button" data-de>Outro par de estilos</button></p></div>`;
    el.querySelector('[data-de]').onclick = () => J.diferencas(el);
    el.querySelectorAll('.zona').forEach(z => z.onclick = () => { const k = z.dataset.z; if(achou.has(k)) return; achou.add(k); const [x, y, w, h] = PARTES[k][1];
      el.querySelector('.ach').insertAdjacentHTML('beforeend', `<ellipse class="achou" cx="${x + w / 2}" cy="${y + h / 2}" rx="${w / 2 + 2}" ry="${h / 2 + 2}"/>`);
      placar(el, `Encontraste ${achou.size} de 4.`);
      el.querySelector('.fb').innerHTML = `<b>${PARTES[k][0]}.</b> No ${a[1].toLowerCase()}: ${EXP[a[0]][k]}. No ${b[1].toLowerCase()}: ${EXP[b[0]][k]}.${achou.size === 4 ? '<br>🎉 Encontraste todas!' : ''}`; });
    el.querySelector('.dir svg').addEventListener('click', ev => { if(!ev.target.classList.contains('zona')) el.querySelector('.fb').textContent = 'Aí as duas são iguais. Procura no alto, na janela, no portal e nos cantos.'; }); };
  // Linha do tempo
  J.linha = (el, id) => { if(!prep() || !PALAVRAS.l) return; const L = PALAVRAS.l, l = L.find(x => x[0] === id) || L[Math.floor(Math.random() * L.length)];
    const ano = a => a < 0 ? (-a) + ' a.C.' : a < 1000 && a > 1 ? 'ano ' + a : a === 1 ? 'século I' : String(a);
    const fs = l[3].slice().sort((x, y) => x[0] - y[0]); let feitos = 0, erros = 0;
    el.innerHTML = `<div class="lerj"><p class="q">${esc(l[1])}: põe a história por ordem, do mais antigo para o mais recente.</p>${id ? '' : `<p><select aria-label="Outro monumento">${L.map(x => `<option value="${x[0]}"${x === l ? ' selected' : ''}>${esc(x[1])}</option>`).join('')}</select></p>`}
      <ol class="tl"></ol><div class="cartas">${baralha(fs).map(f => `<button type="button" data-a="${f[0]}">${esc(f[1])}</button>`).join('')}</div><div class="fb" aria-live="polite"></div></div>`;
    const sel = el.querySelector('select'); if(sel) sel.onchange = () => J.linha(el, sel.value) || (el.dataset.livre = 1);
    el.querySelectorAll('[data-a]').forEach(b => b.onclick = () => { const a = +b.dataset.a;
      if(a === fs[feitos][0]){ el.querySelector('.tl').insertAdjacentHTML('beforeend', `<li><b>${ano(a)}</b> · ${esc(b.textContent)}</li>`); b.remove(); feitos++;
        if(feitos === fs.length) el.querySelector('.fb').innerHTML = `🎉 ${erros ? 'Conseguiste, com ' + erros + (erros === 1 ? ' engano.' : ' enganos.') : 'Tudo à primeira!'} <button type="button" data-de>Outro monumento</button>`;
        const d = el.querySelector('[data-de]'); if(d) d.onclick = () => J.linha(el, id && !sel ? id : undefined); }
      else { erros++; b.classList.remove('mal'); void b.offsetWidth; b.classList.add('mal'); el.querySelector('.fb').textContent = 'Ainda não: há outra coisa que aconteceu antes.'; } }); };
  // Ler uma pedra
  const ROM = [[1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'], [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'], [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']];
  const romano = n => ROM.reduce((s, [v, l]) => { while(n >= v){ s += l; n -= v; } return s; }, '');
  const parte = n => ROM.reduce((s, [v, l]) => { let c = 0; while(n >= v){ c++; n -= v; } return c ? s.concat(l.repeat(c) + ' = ' + v * c) : s; }, []).join(', ');
  const SIGLAS = ['M8 34L20 6l12 28M12 24h16', 'M20 4v32M8 16h24M8 16l-4 6M32 16l4 6', 'M6 34L34 6M6 6l28 28', 'M8 32h24L20 8z', 'M20 4v24M12 28h16M14 10l6-6 6 6', 'M8 8h24v24H8zM8 8l24 24'];
  J.pedra = el => { if(!prep()) return; let n = 0, certos = 0; const PD = PALAVRAS.pd || [];
    const q = () => { const t = n % 3, r = Math.random;
      if(t === 0){ const y = 1100 + Math.floor(r() * 800); const ops = baralha([y, y + 10, y - 50, y + 100].map(String)); return {big: romano(y), q: 'Que ano está gravado nesta pedra?', ops, c: String(y), x: `${romano(y)}: ${parte(y)}. Somam ${y}. Um número pequeno antes de um grande tira-se (IV = 4, XC = 90).`}; }
      if(t === 1){ const era = 1180 + Math.floor(r() * 250); const ops = baralha([era - 38, era, era + 38, era - 28].map(String)); return {big: 'ERA DE ' + romano(era), q: 'Numa lápide medieval está isto. Em que ano foi?', ops, c: String(era - 38), x: `${romano(era)} é ${era}, mas na Era de César, que se usou em Portugal até 1422. Tira-se 38: foi em ${era - 38}.`}; }
      const s = PD[Math.floor(r() * PD.length)], um = x => x[2].split(/[.:] /)[0].replace(/\.$/, ''); const ops = baralha([s, ...baralha(PD.filter(x => x !== s)).slice(0, 3)]).map(um);
      return {big: s[0], q: 'O que quer dizer?', ops, c: um(s), x: `${s[0]}: «${s[1]}». ${s[2]}`}; };
    const ronda = () => { if(n >= 9){ el.innerHTML = `<div class="lerj"><p class="q">${certos} de 9 certas.</p><p>${certos >= 8 ? 'Já lês pedras como um arqueólogo.' : 'Da próxima vez que vires uma lápide, para e tenta ler.'}</p>
        <p class="q" style="font-size:16px">Procura também as siglas de canteiro</p><div class="sig">${SIGLAS.map(d => `<svg viewBox="0 0 40 40" aria-hidden="true"><path d="${d}" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>`).join('')}</div>
        <p style="text-align:left">Os canteiros gravavam o seu sinal em cada pedra que talhavam, para receberem o pagamento. Estão nas paredes de castelos, igrejas, mosteiros e pontes, quase sempre à altura dos olhos.</p><p><button type="button" class="p" data-de>Jogar outra vez</button></p></div>`; el.querySelector('[data-de]').onclick = () => J.pedra(el); return; }
      const Q = q(); el.innerHTML = `<div class="lerj"><p class="pt">${n + 1} de 9 · ${certos} certas</p><p class="q">${esc(Q.q)}</p><div class="big">${esc(Q.big)}</div><div class="ops">${Q.ops.map(o => `<button type="button">${esc(o)}</button>`).join('')}</div><div class="fb" aria-live="polite"></div></div>`;
      el.querySelectorAll('.ops button').forEach(b => b.onclick = () => { const o = el.querySelector('.ops'); if(o.dataset.r) return; o.dataset.r = 1; const ok = b.textContent === Q.c; if(ok) certos++;
        b.classList.add(ok ? 'certo' : 'errado'); o.querySelectorAll('button').forEach(x => { if(x.textContent === Q.c) x.classList.add('certo'); });
        el.querySelector('.fb').innerHTML = `${ok ? '✓ Certo!' : '✗ Não era.'} ${esc(Q.x)}<br><button type="button" class="p" data-s>Seguinte</button>`; el.querySelector('[data-s]').onclick = () => { n++; ronda(); }; }); };
    ronda(); };
  // Desenha na tua fotografia
  J.foto = async el => { if(!prep() || typeof DCV === 'undefined') return; estilo();
    const ord = PALAVRAS.e.slice().sort((a, b) => a[1].localeCompare(b[1], 'pt'));
    el.innerHTML = `<div class="lerj">
      <p><select aria-label="Que esquema"><option value="">Que monumento é?</option>${ord.map(e => `<option value="${e[0]}">${esc(e[1].replace(/^Ler (um|uma|uns|umas) /, ''))}</option>`).join('')}</select>
      <label class="bt" style="display:inline-block;border:1px solid var(--line);border-radius:999px;padding:6px 12px;cursor:pointer">📷 Fotografia<input type="file" accept="image/*" capture="environment" style="position:absolute;width:1px;height:1px;opacity:0"></label></p>
      <div class="novo"></div><h4 style="margin:14px 0 4px">As tuas fotografias com números</h4><div class="minhas"><p class="note">Ainda não marcaste nenhuma.</p></div></div>`;
    const sel = el.querySelector('select'), inp = el.querySelector('input[type=file]'), novo = el.querySelector('.novo');
    inp.onchange = async () => { const f = inp.files && inp.files[0]; if(!f) return; const e = EID.get(sel.value); if(!e){ novo.innerHTML = '<p class="fb">Escolhe primeiro que monumento é, na lista.</p>'; inp.value = ''; return; }
      let id; try{ id = await DCV.junta(f, 'ler:' + e[0], e[1].replace(/^Ler (um|uma|uns|umas) /, ''), ''); }catch(err){ novo.innerHTML = '<p class="fb">Não consegui guardar a fotografia neste aparelho.</p>'; return; }
      inp.value = ''; const fo = (await DCV.fotos(x => x.id === id))[0]; novo.innerHTML = widget(e, {img: DCV.url(fo), chave: 'foto:' + id, modo: 'marcar', frase: false}); };
    const minhas = async () => { const fs = (await DCV.fotos(f => f.m && f.m.e && EID.has(f.m.e))).slice(-12).reverse(); if(!fs.length) return;
      el.querySelector('.minhas').innerHTML = fs.map(f => widget(EID.get(f.m.e), {img: DCV.url(f), chave: 'foto:' + f.id, m: f.m, modo: 'foto', titulo: true, frase: false, lista: false})).join(''); };
    document.addEventListener('ler:marcou', minhas); minhas(); };
  function montar(el){ const j = el.dataset.jogo; if(J[j]) J[j](el, el.dataset.id); }

  // na ficha do monumento: a linha do tempo abre-se dentro de um <details class="lerlt">
  function linhaCard(m){ const l = linhasDe(m)[0]; if(!l) return '';
    return `<details class="lenda lerlt"><summary>Linha do tempo: põe a história por ordem</summary><div class="lerj0" data-jogo="linha" data-id="${l[0]}"></div></details>`; }
  if(typeof document !== 'undefined') document.addEventListener('toggle', ev => { const d = ev.target; if(d.open && d.classList && d.classList.contains('lerlt')){ estilo(); const j = d.querySelector('[data-jogo]'); if(j && !j.dataset.ok){ j.dataset.ok = 1; montar(j); } } }, true);

  // esqcor.js (desenhos a cores): se a página não o trouxe, vem a seguir ao ler.js e redesenha os esquemas já abertos
  if(typeof document !== 'undefined' && typeof ESQCOR === 'undefined' && document.currentScript && document.currentScript.src){
    const sc = document.createElement('script'); sc.src = document.currentScript.src.replace(/ler\.js(\?[^#]*)?$/, 'esqcor.js?v=de95a6277f');
    sc.onload = () => { document.querySelectorAll('.lerw').forEach(w => { const s = est(w); if(s && !s.quiz && !s.marca) desenha(w); }); document.dispatchEvent(new CustomEvent('ler:cor')); };
    document.head.appendChild(sc);
  }
  // icones.js (ferramentas/icones_site.js): os ícones das palavras; vem a seguir ao ler.js em qualquer página
  if(typeof document !== 'undefined' && typeof ICONES === 'undefined' && document.currentScript && document.currentScript.src){
    const si = document.createElement('script'); si.src = document.currentScript.src.replace(/ler\.js(\?[^#]*)?$/, 'icones.js?v=0535f4481c'); si.onload = () => document.dispatchEvent(new CustomEvent('ler:icones')); document.head.appendChild(si);
  }
  const API = {procurar, jaViste, colorir, folhas, icone, svg, widget, para, doDia, linhasDe, linhaCard, montar, fach, ESTILOS, jogos: J, estilo, romano, thumb};
  if(typeof window !== 'undefined') window.LER = API;
  if(typeof module !== 'undefined') module.exports = API;
})();
