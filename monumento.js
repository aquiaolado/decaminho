// De Caminho: o desenho do próprio monumento (19 nov 2026). A fachada de cada igreja ou capela desenhada por script a partir
// das peças que as descrições referem (desenhos.js, gerado por ferramentas/desenhos_monumentos.py: torres, sineira, frontão,
// portal, óculo ou rosácea, galilé, naves, pináculos, azulejo, material e estilo). É um desenho aproximado: serve para saber
// o que procurar e comparar quando se chega. Usa as cores dos esquemas (ler.js, tokens --m-*). Sem servidor, CC BY 4.0.
(function(){
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const W0 = 320, G = 232;
  // o que cada peça é no glossário (palavras.js) e como se diz na legenda
  const PECA = {t2: ['glossario-torre-sineira', 'Duas torres sineiras'], t1: ['glossario-torre-sineira', 'Torre sineira'], sin: ['glossario-sineira', 'Sineira'],
    ftri: ['glossario-frontao', 'Frontão triangular'], fcur: ['glossario-frontao', 'Frontão de curvas'], emp: ['glossario-empena', 'Empena'], ros: ['glossario-rosacea', 'Rosácea'],
    ocu: ['glossario-oculo', 'Óculo'], aogi: ['glossario-ogiva', 'Portal de arco quebrado'], apl: ['glossario-portal', 'Portal de arco redondo'], arq: ['glossario-arquivolta', 'Arquivoltas'],
    gal: ['glossario-galile', 'Galilé ou alpendre'], n3: ['glossario-naves-laterais', 'Três naves'], pin: ['glossario-pinaculo', 'Pináculos'], azu: ['glossario-azulejo', 'Azulejo na fachada'],
    pil: ['glossario-pilastra', 'Pilastras e cunhais'], nic: ['glossario-nicho', 'Nicho'], jan: ['glossario-janelas-altas', 'Janelas']};
  const ESTILO = {rom: 'românico', got: 'gótico', man: 'manuelino', ren: 'renascimento ou maneirismo', bar: 'barroco'};
  // a correção feita neste telemóvel («Está diferente?») vale mais do que a das descrições
  const LS = 'dc_desenho', meus = () => { try { return JSON.parse(localStorage.getItem(LS) || '{}'); } catch(e){ return {}; } };
  const guarda = (q, c) => { try { const o = meus(); if(c) o[q] = c; else delete o[q]; localStorage.setItem(LS, JSON.stringify(o)); } catch(e){} };
  const original = m => typeof DESENHOS !== 'undefined' && m && m.qid && DESENHOS[m.qid] ? DESENHOS[m.qid] : null;
  const de = m => { const c = m && m.qid && (meus()[m.qid] || original(m)); return c ? new Set(c.split('.')) : null; };
  // igrejas e capelas sem desenho: quem lá está pode desenhá-las
  const TEMPLO = /igreja|capela|ermida|mosteiro|convento|santu[aá]rio|\bs[ée]\b|basílica|matriz/i;
  const base = m => (/capela|ermida/i.test((m.nome || '') + ' ' + (m.tipo || '')) ? 'cap.sin.apl' : 'igr.t1.ftri.apl.jan');
  const g = (el, h) => `<g class="esqp" data-el="${el}">${h}</g>`;
  const ln = 'class="ln"';

  function svg(f, uid){
    uid = uid || 'dm' + Math.random().toString(36).slice(2, 7);
    const cap = f.has('cap'), cx = W0 / 2, W = cap ? 100 : (f.has('n3') && !f.has('t2') ? 112 : 140), T = cap ? 138 : 108, L = cx - W / 2, R = cx + W / 2;
    const pedra = f.has('gra') && !f.has('cal'), parede = pedra ? 'var(--m-gra)' : 'var(--m-cal)', moldura = pedra ? 'var(--m-gra2)' : 'var(--m-gra)';
    const got = f.has('aogi') || (f.has('got') && !f.has('apl')), redondo = !got && (f.has('apl') || f.has('rom') || f.has('ren')), barroco = f.has('bar') || f.has('fcur');
    const lado = f.has('n3') && !f.has('t2') ? 46 : 0, torreE = f.has('te');
    let fundo = `<defs><linearGradient id="${uid}c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--m-ceu1)"/><stop offset="1" stop-color="var(--m-ceu2)"/></linearGradient>${f.has('azu') ? `<pattern id="${uid}a" width="9" height="9" patternUnits="userSpaceOnUse"><rect width="9" height="9" fill="var(--m-cal)"/><path d="M0 4.5h9M4.5 0v9" stroke="var(--m-azul)" stroke-width=".8"/><circle cx="4.5" cy="4.5" r="1.8" fill="none" stroke="var(--m-azul)" stroke-width=".8"/></pattern>` : ''}</defs>
      <rect x="0" y="0" width="${W0}" height="${G}" fill="url(#${uid}c)"/><rect x="0" y="${G}" width="${W0}" height="${260 - G}" fill="var(--m-chao)"/>`;
    const P = [];
    // naves laterais, mais baixas, com o telhado de uma água
    if(lado) P.push(g(PECA.n3[0], [[L - lado, L, L], [R, R + lado, R]].map(([a, b, enc]) => { const alto = enc === L ? [a, T + 44, b, T + 24] : [a, T + 24, b, T + 44];
      return `<path d="M${a} ${G}V${alto[1]}L${b} ${alto[3]}V${G}Z" fill="${parede}" ${ln}/><path d="M${a - 3} ${alto[1] + 1}L${b + (enc === L ? 2 : 3)} ${alto[3] - 1}" stroke="var(--m-telha)" stroke-width="4"/>${f.has('jan') ? `<rect x="${(a + b) / 2 - 5}" y="${T + 58}" width="10" height="16" rx="5" fill="var(--m-vidro)" ${ln}/>` : ''}`; }).join('')));
    // a parede da fachada, com azulejo se houver
    P.push(`<rect x="${L}" y="${T}" width="${W}" height="${G - T}" fill="${f.has('azu') ? `url(#${uid}a)` : parede}" ${ln}/>`);
    if(f.has('azu')) P.push(g(PECA.azu[0], `<rect x="${L + 2}" y="${T + 2}" width="${W - 4}" height="${G - T - 4}" fill="none" stroke="var(--m-azul)" stroke-width="1.4" opacity=".7"/>`));
    // o remate: frontão triangular, frontão de curvas ou empena simples
    let topo, cima;
    if(f.has('ftri')){ cima = T - W * .3; topo = g(PECA.ftri[0], `<path d="M${L - 5} ${T}H${R + 5}V${T - 6}H${L - 5}Z" fill="${moldura}" ${ln}/><path d="M${L - 2} ${T - 6}L${cx} ${cima}L${R + 2} ${T - 6}Z" fill="${parede}" ${ln}/><path d="M${L + 12} ${T - 10}L${cx} ${cima + 9}L${R - 12} ${T - 10}Z" fill="none" ${ln}/>`); }
    else if(f.has('fcur')){ cima = T - 58; topo = g(PECA.fcur[0], `<path d="M${L - 5} ${T}H${R + 5}V${T - 6}H${L - 5}Z" fill="${moldura}" ${ln}/><path d="M${L} ${T - 6}C${L + 8} ${T - 30} ${cx - W * .32} ${T - 22} ${cx - W * .2} ${T - 34}C${cx - 12} ${T - 46} ${cx - 10} ${cima} ${cx} ${cima}C${cx + 10} ${cima} ${cx + 12} ${T - 46} ${cx + W * .2} ${T - 34}C${cx + W * .32} ${T - 22} ${R - 8} ${T - 30} ${R} ${T - 6}Z" fill="${parede}" ${ln}/><circle cx="${L + 9}" cy="${T - 14}" r="4" fill="none" ${ln}/><circle cx="${R - 9}" cy="${T - 14}" r="4" fill="none" ${ln}/>`); }
    else { cima = T - W * .32; topo = g('glossario-empena', `<path d="M${L - 4} ${T + 1}L${cx} ${cima}L${R + 4} ${T + 1}" fill="${parede}" ${ln}/><path d="M${L - 6} ${T + 2}L${cx} ${cima - 2}L${R + 6} ${T + 2}" fill="none" stroke="var(--m-telha)" stroke-width="3"/>`); }
    P.push(topo);
    // pilastras e cunhais
    if(f.has('pil')) P.push(g(PECA.pil[0], `<rect x="${L}" y="${T}" width="9" height="${G - T}" fill="${moldura}" ${ln}/><rect x="${R - 9}" y="${T}" width="9" height="${G - T}" fill="${moldura}" ${ln}/>`));
    // portal
    const dw = cap ? 26 : 34, dh = cap ? 44 : 58, x0 = cx - dw / 2, x1 = cx + dw / 2, yt = G - dh;
    const arco = (a, b, o) => got ? `M${a} ${G}V${yt + 14 - o}Q${a} ${yt - o - 4} ${cx} ${yt - o - 14}Q${b} ${yt - o - 4} ${b} ${yt + 14 - o}V${G}Z` : redondo ? `M${a} ${G}V${yt + (b - a) / 2 - o}A${(b - a) / 2} ${(b - a) / 2} 0 0 1 ${b} ${yt + (b - a) / 2 - o}V${G}Z` : `M${a} ${G}V${yt - o}H${b}V${G}Z`;
    const voltas = f.has('arq') || (f.has('rom') && (got || redondo)) ? 3 : 1;
    let portal = '';
    for(let k = voltas; k >= 1; k--){ const o = (k - 1) * 6 + 5; portal += `<path d="${arco(x0 - o, x1 + o, o)}" fill="${moldura}" ${ln}/>`; }
    portal += `<path d="${arco(x0, x1, 0)}" fill="var(--m-mad)" ${ln}/><path d="M${cx} ${G}V${yt + 10}" ${ln}/>`;
    if(f.has('man')) portal += `<path d="${arco(x0 - 8, x1 + 8, 8)}" fill="none" stroke="var(--m-ouro)" stroke-width="2.6" stroke-dasharray="3 2"/>`;
    if(barroco && !got && !redondo) portal += `<path d="M${x0 - 8} ${yt - 8}Q${cx} ${yt - 26} ${x1 + 8} ${yt - 8}" fill="none" stroke="${moldura}" stroke-width="4"/><path d="M${x0 - 8} ${yt - 8}Q${cx} ${yt - 26} ${x1 + 8} ${yt - 8}" fill="none" ${ln}/>`;
    P.push(g(got ? PECA.aogi[0] : f.has('arq') ? PECA.arq[0] : 'glossario-portal', portal));
    // por cima do portal: nicho, rosácea, óculo ou janela do coro
    let y = yt - (voltas > 1 ? 30 : 22) - (barroco ? 10 : 0);
    if(f.has('nic')){ P.push(g(PECA.nic[0], `<path d="M${cx - 8} ${y + 6}V${y - 12}A8 8 0 0 1 ${cx + 8} ${y - 12}V${y + 6}Z" fill="var(--m-poche)" opacity=".75" ${ln}/><circle cx="${cx}" cy="${y - 10}" r="2.6" fill="var(--m-cal)"/><path d="M${cx - 3.5} ${y + 5}L${cx - 2.5} ${y - 6}H${cx + 2.5}L${cx + 3.5} ${y + 5}Z" fill="var(--m-cal)"/>`)); y -= 34; }
    const yo = Math.max(T + (cap ? 14 : 20), Math.min(y, T + 36));
    if(f.has('ros')){ const r = cap ? 12 : 17; P.push(g(PECA.ros[0], `<circle cx="${cx}" cy="${yo}" r="${r + 3}" fill="${moldura}" ${ln}/><circle cx="${cx}" cy="${yo}" r="${r}" fill="var(--m-vidro)" ${ln}/>${[0, 30, 60, 90, 120, 150].map(a => { const c = Math.cos(a * Math.PI / 180) * r, s = Math.sin(a * Math.PI / 180) * r; return `<path d="M${(cx - c).toFixed(1)} ${(yo - s).toFixed(1)}L${(cx + c).toFixed(1)} ${(yo + s).toFixed(1)}" stroke="var(--m-gra)" stroke-width="1.2"/>`; }).join('')}<circle cx="${cx}" cy="${yo}" r="3" fill="var(--m-gra)"/>`)); }
    else if(f.has('ocu')) P.push(g(PECA.ocu[0], barroco ? `<ellipse cx="${cx}" cy="${yo}" rx="11" ry="14" fill="${moldura}" ${ln}/><ellipse cx="${cx}" cy="${yo}" rx="7" ry="10" fill="var(--m-vidro)" ${ln}/>` : `<circle cx="${cx}" cy="${yo}" r="12" fill="${moldura}" ${ln}/><circle cx="${cx}" cy="${yo}" r="8" fill="var(--m-vidro)" ${ln}/>`));
    else if(!f.has('nic') || f.has('jan')) P.push(g(PECA.jan[0], got ? `<path d="M${cx - 7} ${yo + 14}V${yo - 2}Q${cx - 7} ${yo - 12} ${cx} ${yo - 16}Q${cx + 7} ${yo - 12} ${cx + 7} ${yo - 2}V${yo + 14}Z" fill="var(--m-vidro)" ${ln}/>` : redondo ? `<path d="M${cx - 7} ${yo + 14}V${yo - 4}A7 7 0 0 1 ${cx + 7} ${yo - 4}V${yo + 14}Z" fill="var(--m-vidro)" ${ln}/>` : `<rect x="${cx - 9}" y="${yo - 12}" width="18" height="26" fill="${moldura}" ${ln}/><rect x="${cx - 6}" y="${yo - 9}" width="12" height="20" fill="var(--m-vidro)" ${ln}/>`));
    if(f.has('jan') && !cap && !lado) P.push(g(PECA.jan[0], [L + 24, R - 24].map(x => `<rect x="${x - 6}" y="${T + 42}" width="12" height="20" fill="var(--m-vidro)" ${ln}/>`).join('')));
    // torres sineiras: uma (à direita, ou à esquerda se a descrição o diz) ou duas
    const torre = x => { const tw = 38, tt = T - 58, cupula = f.has('bar') && !f.has('got');
      return `<rect x="${x}" y="${tt}" width="${tw}" height="${G - tt}" fill="${parede}" ${ln}/>${f.has('pil') ? `<rect x="${x}" y="${tt}" width="6" height="${G - tt}" fill="${moldura}" ${ln}/><rect x="${x + tw - 6}" y="${tt}" width="6" height="${G - tt}" fill="${moldura}" ${ln}/>` : ''}
        <path d="M${x - 3} ${tt}H${x + tw + 3}V${tt - 5}H${x - 3}Z" fill="${moldura}" ${ln}/><path d="M${x + 10} ${tt + 34}V${tt + 16}${got ? `Q${x + 10} ${tt + 6} ${x + 19} ${tt + 2}Q${x + 28} ${tt + 6} ${x + 28} ${tt + 16}` : `A9 9 0 0 1 ${x + 28} ${tt + 16}`}V${tt + 34}Z" fill="var(--m-poche)" opacity=".8" ${ln}/>
        <path d="M${x + 14} ${tt + 30}Q${x + 14} ${tt + 16} ${x + 19} ${tt + 16}Q${x + 24} ${tt + 16} ${x + 24} ${tt + 30}Z" fill="var(--m-bronze)" ${ln}/><rect x="${x + 12}" y="${tt + 50}" width="14" height="4" fill="${moldura}"/>
        ${cupula ? `<path d="M${x + 2} ${tt - 5}Q${x + 2} ${tt - 34} ${x + 19} ${tt - 36}Q${x + 36} ${tt - 34} ${x + 36} ${tt - 5}Z" fill="${moldura}" ${ln}/><rect x="${x + 15}" y="${tt - 46}" width="8" height="10" fill="${moldura}" ${ln}/><path d="M${x + 19} ${tt - 46}V${tt - 56}M${x + 15} ${tt - 52}H${x + 23}" ${ln} stroke-width="1.6"/>`
          : `<path d="M${x - 1} ${tt - 5}L${x + 19} ${tt - 40}L${x + 39} ${tt - 5}Z" fill="var(--m-gra2)" ${ln}/>`}
        ${f.has('pin') ? [x + 1, x + tw - 1].map(px => `<path d="M${px - 3} ${tt - 5}h6l-1 -4h-4zM${px} ${tt - 9}c-3 -3 -1 -8 0 -10c1 2 3 7 0 10z" fill="${moldura}" ${ln}/>`).join('') : ''}`; };
    if(f.has('t2')) P.push(g(PECA.t2[0], torre(L - 38) + torre(R)));
    else if(f.has('t1')) P.push(g(PECA.t1[0], torreE ? torre(L - lado - 38) : torre(R + lado)));
    // sineira na empena (sem torre)
    let cruzY = cima, cruzX = cx;
    if(f.has('sin') && !f.has('t1') && !f.has('t2')){ const sx = cap ? cx : R - 22, sy = cap ? cima : T - 6, sw = 28;
      P.push(g(PECA.sin[0], `<path d="M${sx - sw / 2} ${sy + 4}V${sy - 26}L${sx} ${sy - 36}L${sx + sw / 2} ${sy - 26}V${sy + 4}Z" fill="${parede}" ${ln}/><path d="M${sx - 7} ${sy - 4}V${sy - 18}A7 7 0 0 1 ${sx + 7} ${sy - 18}V${sy - 4}Z" fill="var(--m-poche)" opacity=".8" ${ln}/><path d="M${sx - 4} ${sy - 6}Q${sx - 4} ${sy - 16} ${sx} ${sy - 16}Q${sx + 4} ${sy - 16} ${sx + 4} ${sy - 6}Z" fill="var(--m-bronze)" ${ln}/>`));
      if(cap){ cruzY = cima - 36; } }
    // pináculos nos cantos da fachada
    if(f.has('pin')) P.push(g(PECA.pin[0], [L + 3, R - 3].map(px => `<path d="M${px - 4} ${T - 6}h8l-1.5 -5h-5zM${px} ${T - 11}c-4 -4 -1.5 -10 0 -13c1.5 3 4 9 0 13z" fill="${moldura}" ${ln}/>`).join('')));
    // a cruz no alto
    P.push(`<path d="M${cruzX} ${cruzY}V${cruzY - 16}M${cruzX - 5} ${cruzY - 11}H${cruzX + 5}" ${ln} stroke-width="2.2"/>`);
    // galilé ou alpendre à frente da porta
    if(f.has('gal')){ const a = cx - (cap ? 36 : 48), b = cx + (cap ? 36 : 48), n = 3, lw = (b - a) / n;
      P.push(g(PECA.gal[0], `<path d="M${a - 6} ${G - 52}L${cx} ${G - 66}L${b + 6} ${G - 52}Z" fill="var(--m-telha)" ${ln}/><rect x="${a}" y="${G - 52}" width="${b - a}" height="52" fill="${moldura}" ${ln}/>${Array.from({length: n}, (_, i) => { const p = a + i * lw + 5, q = a + (i + 1) * lw - 5;
        return got ? `<path d="M${p} ${G}V${G - 26}Q${p} ${G - 38} ${(p + q) / 2} ${G - 44}Q${q} ${G - 38} ${q} ${G - 26}V${G}Z" fill="var(--m-poche)" opacity=".6" ${ln}/>` : `<path d="M${p} ${G}V${G - 30}A${(q - p) / 2} ${(q - p) / 2} 0 0 1 ${q} ${G - 30}V${G}Z" fill="var(--m-poche)" opacity=".6" ${ln}/>`; }).join('')}`)); }
    return `<svg class="esqs cor desm" viewBox="0 0 ${W0} 260" role="img" aria-label="Desenho aproximado da fachada">${fundo}${P.join('')}<path d="M0 ${G}H${W0}" ${ln}/></svg>`;
  }

  // a legenda: as peças que o desenho tem, cada uma com a palavra do glossário
  function pecas(f){ const out = []; for(const k of Object.keys(PECA)) if(f.has(k)) out.push(k); if(!f.has('ftri') && !f.has('fcur')) out.unshift('emp'); return out; }
  const CSS = `.desmc .desm{max-width:420px;width:100%;display:block;margin:6px auto}.desmc .dmk{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.desmc .dmk button{font:inherit;font-size:13px;border:1px solid var(--line);border-radius:999px;padding:4px 10px;background:var(--card);color:var(--ink);cursor:pointer}.desmc .dmk button.on{background:var(--acc);color:var(--card,#fff);border-color:var(--acc)}
.desmc .dmx{min-height:20px;font-size:14px}.desmc .desp{max-width:420px;width:100%;display:block;margin:6px auto;border-radius:8px}
.desmc .dme fieldset{border:1px solid var(--line);border-radius:10px;margin:6px 0;padding:4px 10px}.desmc .dme legend{font-size:13px;color:var(--mut)}.desmc .dme label{display:inline-flex;gap:4px;align-items:center;margin:3px 10px 3px 0;font-size:14px}`;
  function estilo(){ if(typeof document === 'undefined' || document.getElementById('desmcss')) return; if(window.LER && LER.estilo) LER.estilo(); const s = document.createElement('style'); s.id = 'desmcss'; s.textContent = CSS; document.head.appendChild(s); }
  function legenda(f){ return pecas(f).map(k => `<button type="button" data-dmk="${PECA[k === 'emp' ? 'emp' : k][0]}">${esc(PECA[k][1])}</button>`).join(''); }
  function card(m){ let f = de(m); const sem = !f; if(sem){ if(!m || !m.qid || !TEMPLO.test((m.nome || '') + ' ' + (m.tipo || ''))) return ''; f = new Set(base(m).split('.')); }
    estilo(); const est = Object.keys(ESTILO).filter(k => f.has(k)).map(k => ESTILO[k]), meu = !!meus()[m.qid];
    return `<details class="lenda desmc" data-nome="${esc(m.nome)}" data-q="${esc(m.qid)}" data-sem="${sem ? 1 : ''}"><summary>${sem ? 'Desenha esta igreja' : 'O desenho deste monumento · ' + (meu ? 'corrigido por ti' : f.has('foto') ? 'acertado com fotografias' : 'aproximado')}</summary>${svg(f)}
      <p class="note">${sem ? 'Ainda não temos o desenho desta fachada. Este é um modelo: quando lá estiveres, toca em «Está diferente?» e põe-no igual ao que vês.'
        : f.has('foto') ? 'Desenhado por computador e acertado por quem lá esteve, a partir de fotografias da fachada. Ainda assim é um desenho simples: compara com o que vês.'
        : `Desenhado por computador a partir do que as descrições dizem deste ${f.has('cap') ? 'templo' : 'monumento'}${est.length ? ' (fala-se de ' + est.join(', ') + ')' : ''}. Não é a fachada exata: quando chegares, compara. O que está igual? O que muda?`}</p>
      <div class="dmk">${sem ? '' : legenda(f)}<button type="button" data-dmed>✏️ Está diferente?</button><button type="button" data-dmcol>🖍 Para colorir</button></div><div class="dmx" aria-live="polite"></div><div class="dme" hidden></div></details>`; }

  // «Está diferente?»: escolher as peças como se veem; o desenho muda logo, fica neste telemóvel e pode ir para o De Caminho
  const GRUPOS = [['Tipo', [['igr', 'Igreja'], ['cap', 'Capela']]], ['Torres', [['', 'Nenhuma'], ['sin', 'Sineira na parede'], ['t1', 'Uma torre'], ['t2', 'Duas torres']]],
    ['Em cima', [['', 'Empena simples'], ['ftri', 'Frontão triangular'], ['fcur', 'Frontão de curvas']]], ['Porta', [['apl', 'Arco redondo'], ['aogi', 'Arco em bico']]],
    ['Janela redonda', [['', 'Nenhuma'], ['ocu', 'Óculo'], ['ros', 'Rosácea']]], ['Paredes', [['cal', 'Caiadas'], ['gra', 'Pedra à vista']]]];
  const SOLTAS = ['arq', 'gal', 'n3', 'pin', 'pil', 'nic', 'jan', 'azu'];
  const LIVRES = new Set(['te', 'rom', 'got', 'man', 'ren', 'bar', 'foto']); // posição da torre e estilo: ficam como as descrições dizem
  const VALIDOS = new Set([...GRUPOS.flatMap(g => g[1].map(o => o[0])), ...SOLTAS, ...LIVRES].filter(Boolean));
  function codigo(f){ const ord = ['igr', 'cap', 't2', 't1', 'sin', 'ftri', 'fcur', 'ros', 'ocu', 'aogi', 'apl', ...SOLTAS, 'te', 'rom', 'got', 'man', 'ren', 'bar', 'gra', 'cal', 'foto']; return ord.filter(k => f.has(k)).join('.'); }
  function editor(c){ const q = c.dataset.q, f = de({qid: q}) || new Set(base({nome: c.dataset.nome}).split('.')), e = c.querySelector('.dme');
    const pedra = f.has('gra') && !f.has('cal');
    const val = (g, o) => o.map(x => x[0]).find(k => k && (k === 'gra' ? pedra : k === 'cal' ? !pedra : f.has(k))) || '';
    e.innerHTML = `<p class="note">Põe o desenho igual ao que vês. Fica guardado neste telemóvel.</p>${GRUPOS.map(([t, o], i) => `<fieldset><legend>${t}</legend>${o.map(([k, n]) => `<label><input type="radio" name="dme${q}${i}" value="${k}"${val(t, o) === k ? ' checked' : ''}> ${n}</label>`).join('')}</fieldset>`).join('')}
      <fieldset><legend>Também tem</legend>${SOLTAS.map(k => `<label><input type="checkbox" value="${k}"${f.has(k) ? ' checked' : ''}> ${esc(PECA[k][1])}</label>`).join('')}</fieldset>
      <div class="dmk"><button type="button" data-dmenv>✉️ Enviar ao De Caminho</button><button type="button" data-dmrep>Repor o original</button></div>
      <p class="note">Ao enviar abre-se um email já escrito. Se puderes, junta uma fotografia da fachada: ajuda a acertar o desenho para toda a gente.</p>`;
    e.hidden = false; }
  function lerEditor(c){ const q = c.dataset.q, e = c.querySelector('.dme'), velho = de({qid: q}) || new Set(), f = new Set([...velho].filter(k => LIVRES.has(k)));
    e.querySelectorAll('input:checked').forEach(i => { if(i.value) f.add(i.value); }); return f; }
  function redesenha(c, f){ c.querySelector('.desm').outerHTML = svg(f); const k = c.querySelector('.dmk'); k.querySelectorAll('[data-dmk]').forEach(b => b.remove()); k.insertAdjacentHTML('afterbegin', legenda(f));
    const s = c.querySelector('summary'); if(s && !c.dataset.sem) s.textContent = 'O desenho deste monumento · corrigido por ti'; }
  if(typeof document !== 'undefined'){
    document.addEventListener('click', ev => { const b = ev.target.closest && ev.target.closest('[data-dmed],[data-dmenv],[data-dmrep]'); if(!b) return; const c = b.closest('.desmc'); if(!c) return;
      if(b.dataset.dmed != null){ const e = c.querySelector('.dme'); if(e.hidden) editor(c); else e.hidden = true; return; }
      if(b.dataset.dmrep != null){ guarda(c.dataset.q, null); const o = original({qid: c.dataset.q}), f = new Set((o || base({nome: c.dataset.nome})).split('.')); redesenha(c, f);
        const s = c.querySelector('summary'); if(s && !c.dataset.sem) s.textContent = 'O desenho deste monumento · aproximado'; editor(c); return; }
      if(b.dataset.dmenv != null){ const f = lerEditor(c), cod = codigo(f), q = c.dataset.q;
        const corpo = `Olá! Estive na ${c.dataset.nome} e o desenho da fachada estava diferente. Assim fica como a vi:\n\n${[...f].filter(k => PECA[k]).map(k => '- ' + PECA[k][1]).join('\n') || '- (só a parede)'}\n\n(Se puderes, junta uma fotografia da fachada a este email. Ao enviá-la, autorizas o De Caminho a usá-la para acertar os desenhos, com licença CC BY 4.0 e o teu nome se quiseres.)\n\nNão apagues a linha seguinte, é para o computador:\nDESENHO ${q} ${cod}\n`;
        location.href = 'mailto:estamos@decaminho.pt?subject=' + encodeURIComponent('Desenho: ' + c.dataset.nome) + '&body=' + encodeURIComponent(corpo); } });
    document.addEventListener('change', ev => { const c = ev.target.closest && ev.target.closest('.desmc'); if(!c || !ev.target.closest('.dme')) return; const f = lerEditor(c); guarda(c.dataset.q, codigo(f)); redesenha(c, f); });
  }

  // planta vista de cima: o contorno do edifício no OpenStreetMap (plantas/N.json, ferramentas/plantas_site.py); só se carrega ao abrir
  const EDIF = /igreja|capela|ermida|mosteiro|convento|castelo|pal[aá]cio|forte|fortaleza|\btorre|solar|pa[cç]o|santu[aá]rio|bas[ií]lica|matriz|\bs[ée]\b|teatro|mercado|esta[cç][aã]o|farol|c[aâ]mara|museu|hospital|quartel|cadeia|casa|edif[ií]cio|biblioteca|escola|moinho|aqueduto|templo|termas/i;
  const PCACHE = {};
  const parte = q => { const i = +q.slice(1) % 16; return PCACHE[i] || (PCACHE[i] = fetch((window.DC_RAIZ || (location.pathname.split('/').length > 2 ? '../' : '')) + 'plantas/' + i + '.json').then(r => r.ok ? r.json() : {}).catch(() => ({}))); };
  function plantaSvg(pl){ const ps = pl.p; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; ps.forEach(p => p.forEach(([x, y]) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }));
    const W = 320, H = 240, pad = 26, k = Math.min((W - 2 * pad) / Math.max(x1 - x0, 1), (H - 2 * pad - 10) / Math.max(y1 - y0, 1)), ox = W / 2 - (x0 + x1) / 2 * k, oy = (H - 10) / 2 + (y0 + y1) / 2 * k;
    const d = p => 'M' + p.map(([x, y]) => (ox + x * k).toFixed(1) + ' ' + (oy - y * k).toFixed(1)).join('L') + 'Z';
    const larg = (x1 - x0), alvo = larg / 4, nice = [2, 5, 10, 20, 25, 50, 100, 200, 500].find(n => n >= alvo) || 500, bl = nice * k;
    return `<svg class="esqs cor desp" viewBox="0 0 ${W} ${H}" role="img" aria-label="Planta do edifício vista de cima"><rect width="${W}" height="${H}" fill="var(--m-chao)"/>
      ${ps.slice(1).map(p => `<path d="${d(p)}" fill="var(--m-piso)" stroke="var(--m-gra2)" stroke-width="1"/>`).join('')}<path d="${d(ps[0])}" fill="var(--m-cal)" stroke="var(--m-poche)" stroke-width="2.4" stroke-linejoin="round"/>
      <g transform="translate(${W - 22} 26)"><path d="M0 -14L6 6L0 2L-6 6Z" fill="var(--m-poche)"/><text y="-17" font-size="10" text-anchor="middle" fill="var(--m-poche)" font-family="Inter,sans-serif">N</text></g>
      <g transform="translate(14 ${H - 14})"><rect width="${(bl / 2).toFixed(1)}" height="4" fill="var(--m-poche)"/><rect x="${(bl / 2).toFixed(1)}" width="${(bl / 2).toFixed(1)}" height="4" fill="var(--m-cal)" stroke="var(--m-poche)" stroke-width=".8"/><text x="${bl.toFixed(1)}" y="-3" font-size="9" text-anchor="end" fill="var(--m-poche)" font-family="Inter,sans-serif">${nice} m</text></g></svg>`; }
  function plantaCard(m){ if(!m || !m.qid || !EDIF.test((m.nome || '') + ' ' + (m.tipo || ''))) return ''; estilo();
    return `<details class="lenda desmc despc" data-q="${esc(m.qid)}"><summary>Planta vista de cima</summary><div class="dpl"><p class="note">A carregar…</p></div></details>`; }
  if(typeof document !== 'undefined') document.addEventListener('toggle', ev => { const c = ev.target; if(!c.classList || !c.classList.contains('despc') || !c.open || c.dataset.ok) return; c.dataset.ok = 1;
    parte(c.dataset.q).then(o => { const pl = o[c.dataset.q], el = c.querySelector('.dpl');
      el.innerHTML = pl ? plantaSvg(pl) + `<p class="note">O contorno de fora do edifício, visto de cima, com cerca de ${Math.round(pl.m)} m de ponta a ponta${pl.p.length > 1 ? '; a cinzento, os edifícios colados a ele' : ''}. As paredes de dentro não aparecem. Contorno © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">contribuidores OpenStreetMap</a> (ODbL).</p>`
        : '<p class="note">Ainda não temos a planta deste edifício: o OpenStreetMap ainda não tem o contorno.</p>'; }); }, true);
  function colorir(s, nome){ const j = window.open('', '_blank'); if(!j) return; const t = s.outerHTML.replace(/url\(#[^)]+\)/g, '#fff');
    j.document.write(`<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><title>Para colorir · De Caminho</title><style>@page{size:A4;margin:14mm}body{margin:0;font:12pt Georgia,serif;text-align:center}
svg{width:100%;max-width:180mm;--ink:#000}svg *{fill:#fff!important;opacity:1!important}svg .ln,svg path,svg rect,svg circle,svg ellipse{stroke:#000!important;stroke-width:1!important}svg>rect{stroke:none!important}
.bar{padding:10px}@media print{.bar{display:none}}</style></head><body><div class="bar"><button onclick="print()">🖨 Imprimir ou guardar em PDF</button></div><h1>${esc(nome || 'A minha igreja')}</h1>${t}<p style="font-size:9pt;color:#555">Pinta a fachada como a vês. Desenho aproximado De Caminho · decaminho.pt · CC BY 4.0</p></body></html>`); j.document.close(); }
  if(typeof window !== 'undefined') window.Desenho = {svg, card, de, pecas, codigo, VALIDOS, plantaCard};
})();
