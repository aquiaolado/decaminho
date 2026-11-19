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
  const de = m => typeof DESENHOS !== 'undefined' && m && m.qid && DESENHOS[m.qid] ? new Set(DESENHOS[m.qid].split('.')) : null;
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
.desmc .dmx{min-height:20px;font-size:14px}`;
  function estilo(){ if(typeof document === 'undefined' || document.getElementById('desmcss')) return; if(window.LER && LER.estilo) LER.estilo(); const s = document.createElement('style'); s.id = 'desmcss'; s.textContent = CSS; document.head.appendChild(s); }
  function card(m){ const f = de(m); if(!f) return ''; estilo(); const ks = pecas(f), est = Object.keys(ESTILO).filter(k => f.has(k)).map(k => ESTILO[k]);
    return `<details class="lenda desmc" data-nome="${esc(m.nome)}"><summary>O desenho deste monumento · aproximado</summary>${svg(f)}
      <p class="note">Desenhado por computador a partir do que as descrições dizem deste ${f.has('cap') ? 'templo' : 'monumento'}${est.length ? ' (fala-se de ' + est.join(', ') + ')' : ''}. Não é a fachada exata: quando chegares, compara. O que está igual? O que muda?</p>
      <div class="dmk">${ks.map(k => `<button type="button" data-dmk="${PECA[k === 'emp' ? 'emp' : k][0]}">${esc(PECA[k][1])}</button>`).join('')}<button type="button" data-dmcol>🖍 Para colorir</button></div><div class="dmx" aria-live="polite"></div></details>`; }
  // toca numa peça da legenda: acende no desenho e diz o que é
  if(typeof document !== 'undefined') document.addEventListener('click', ev => { const b = ev.target.closest && ev.target.closest('[data-dmk],[data-dmcol]'); if(!b) return; const c = b.closest('.desmc'); if(!c) return;
    const s = c.querySelector('.desm');
    if(b.dataset.dmcol != null){ colorir(s, c.dataset.nome); return; }
    const id = b.dataset.dmk, on = !b.classList.contains('on'); c.querySelectorAll('[data-dmk]').forEach(x => x.classList.toggle('on', on && x === b));
    s.classList.toggle('foco', on); s.querySelectorAll('.esqp').forEach(p => p.classList.toggle('on', on && p.dataset.el === id));
    const p = typeof PALAVRAS !== 'undefined' && PALAVRAS.p.find(x => x[0] === id); c.querySelector('.dmx').innerHTML = on && p ? `<b>${esc(p[1])}</b>: ${esc(p[2])}` : ''; });
  function colorir(s, nome){ const j = window.open('', '_blank'); if(!j) return; const t = s.outerHTML.replace(/url\(#[^)]+\)/g, '#fff');
    j.document.write(`<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><title>Para colorir · De Caminho</title><style>@page{size:A4;margin:14mm}body{margin:0;font:12pt Georgia,serif;text-align:center}
svg{width:100%;max-width:180mm;--ink:#000}svg *{fill:#fff!important;opacity:1!important}svg .ln,svg path,svg rect,svg circle,svg ellipse{stroke:#000!important;stroke-width:1!important}svg>rect{stroke:none!important}
.bar{padding:10px}@media print{.bar{display:none}}</style></head><body><div class="bar"><button onclick="print()">🖨 Imprimir ou guardar em PDF</button></div><h1>${esc(nome || 'A minha igreja')}</h1>${t}<p style="font-size:9pt;color:#555">Pinta a fachada como a vês. Desenho aproximado De Caminho · decaminho.pt · CC BY 4.0</p></body></html>`); j.document.close(); }
  if(typeof window !== 'undefined') window.Desenho = {svg, card, de, pecas};
})();
