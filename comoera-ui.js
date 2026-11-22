// «Como era»: 14 esquemas sobre como se vivia (22 nov 2026). Motor da página comoera/ e dos cartões nas fichas.
// Os dados vêm de comoera.js (COMOERA), gerado por ferramentas/comoera_site.py a partir de comum/comoera.json (asfeiras).
// Textos e desenhos próprios do De Caminho (CC BY 4.0), escritos a partir de factos da História da Vida Privada em Portugal
// e da História de Portugal (dir. José Mattoso). Tudo corre no aparelho: nada é enviado para servidor nenhum.
(function(){
  'use strict';
  const D = () => (typeof COMOERA !== 'undefined' ? COMOERA : null);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const sem = s => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  const mod = id => { const d = D(); return d && d.m.find(m => m.id === id); };
  const $ = (r, s) => r.querySelector(s), $$ = (r, s) => [...r.querySelectorAll(s)];
  let UID = 0;

  // ------------------------------------------------------------ voz
  let FALA = null;
  function calar(){ if(window.Voz) Voz.calar(); else if(window.speechSynthesis) speechSynthesis.cancel(); if(FALA){ FALA.classList.remove('on'); FALA.textContent = '▶ Ouvir'; } FALA = null; }
  function falar(txt, bt){
    if(bt && FALA === bt){ calar(); return; }
    calar(); if(!txt) return;
    const fim = () => { if(bt && FALA === bt){ bt.classList.remove('on'); bt.textContent = '▶ Ouvir'; FALA = null; } };
    if(bt){ FALA = bt; bt.classList.add('on'); bt.textContent = '■ Parar'; }
    if(window.Voz){ if(Voz.falar(txt, {aoAcabar: fim}) === false) fim(); return; }
    if(window.speechSynthesis){ const u = new SpeechSynthesisUtterance(txt); u.lang = 'pt-PT'; u.onend = fim; speechSynthesis.speak(u); } else fim();
  }
  const ouvir = (txt, cls) => ('speechSynthesis' in window || window.Voz) ? `<button type="button" class="ce-ouv ${cls || ''}" data-fala="${esc(txt)}">▶ Ouvir</button>` : '';

  // ------------------------------------------------------------ estilo
  function estilo(){
    if(document.getElementById('ce-estilo')) return;
    const s = document.createElement('style'); s.id = 'ce-estilo';
    s.textContent = `
.ce{--ce-a:var(--acc,#7a2e1f);color:var(--ink)}
.ce-svg{--m-ceu1:#e6edf0;--m-ceu2:#f6f2e9;--m-chao:#e2d8c6;--m-cal:#fdfbf6;--m-gra:#cfc4b1;--m-gra2:#a39680;--m-cpd:#e3d3a8;--m-telha:#b5553a;--m-bronze:#b08432;--m-ouro:#c9a13b;--m-mad:#7a4b2e;--m-vidro:#3d5560;--m-azul:#2f5d8a;--m-verde:#6f8f4e;--m-agua:#7fa7b8;--m-terra:#b89a74;--m-ferro:#3b3936;--m-poche:#2a2622;--m-piso:#f4efe4;--m-verm:#a8382f;--m-pele:#e3b48f;--m-pano:#8a6d9e;--m-palha:#d9bf6a;--m-fogo:#e8892b;--m-lan:#c7b9a0;--m-noite:#2c3550;
 width:100%;height:auto;display:block;max-height:62vh;touch-action:manipulation}
@media (prefers-color-scheme:dark){.ce-svg{--m-ceu1:#1c2326;--m-ceu2:#201d19;--m-chao:#3a342b;--m-cal:#d9d2c4;--m-gra:#8f8573;--m-gra2:#6b6252;--m-cpd:#a8996f;--m-telha:#a2533c;--m-bronze:#c99a45;--m-ouro:#c9a13b;--m-mad:#5e3b25;--m-vidro:#22333a;--m-azul:#3f6f9e;--m-verde:#5d7a41;--m-agua:#4f7383;--m-terra:#8a7356;--m-ferro:#9a958c;--m-poche:#e9e2d4;--m-piso:#26231f;--m-verm:#c0564b;--m-pele:#b88a68;--m-pano:#6e5880;--m-palha:#a8924f;--m-fogo:#d97a20;--m-lan:#7d725f;--m-noite:#151a29}}
.ce-svg .ln{stroke:var(--m-poche);stroke-width:1;stroke-linejoin:round}
.ce-svg .cep{transition:opacity .25s,filter .25s;cursor:pointer}
.ce-svg.foco .cep{opacity:.28}.ce-svg.foco .cep.on{opacity:1;filter:drop-shadow(0 0 3px var(--ce-a))}
.ce-svg .cen{cursor:pointer}.ce-svg .cen circle{fill:var(--card,#fff);stroke:var(--ce-a);stroke-width:1.6}.ce-svg .cen text{font:700 10px Inter,sans-serif;fill:var(--ce-a);text-anchor:middle;dominant-baseline:central;pointer-events:none}
.ce-svg .cen.on circle{fill:var(--ce-a)}.ce-svg .cen.on text{fill:#fff}
.ce-svg .cen.mud circle{stroke-dasharray:3 2}
.ce-svg.traco *{fill:none!important;stroke:#222!important;stroke-width:.8!important;filter:none!important;opacity:1!important}.ce-svg.traco text{fill:#222!important;stroke:none!important}.ce-svg.traco .cen circle{fill:#fff!important}
.ce-tabs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;margin:8px 0 10px;padding-bottom:2px}
.ce-tabs button,.ce-chip{flex:none;font:inherit;font-size:14px;border:1px solid var(--line);border-radius:999px;padding:5px 12px;background:var(--card);color:var(--ink);cursor:pointer}
.ce-tabs button[aria-pressed=true],.ce-chip[aria-pressed=true]{background:var(--ce-a);color:var(--on,#fff);border-color:var(--ce-a)}
.ce-tabs small{opacity:.75;margin-left:4px}
.ce-g{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:16px;align-items:start}
@media (max-width:760px){.ce-g{grid-template-columns:1fr}}
.ce-box{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px}
.ce-txt h4{font:600 20px/1.25 Fraunces,serif;margin:0 0 6px;color:var(--ce-a)}
.ce-txt p{margin:0 0 8px;font-size:16px;line-height:1.5}
.ce-lista{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:4px}
.ce-lista button{width:100%;text-align:left;font:inherit;font-size:15px;background:none;border:0;border-radius:10px;padding:5px 8px;color:var(--ink);cursor:pointer;display:flex;gap:8px;align-items:baseline}
.ce-lista button:hover,.ce-lista button.on{background:color-mix(in srgb,var(--ce-a) 12%,transparent)}
.ce-lista b{flex:none;display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;border:1.5px solid var(--ce-a);color:var(--ce-a);font-size:12px}
.ce-lista .mud{font-size:12px;color:var(--mut)}
.ce-ouv{font:inherit;font-size:14px;border:1px solid var(--ce-a);color:var(--ce-a);background:none;border-radius:999px;padding:4px 12px;cursor:pointer;margin:2px 6px 2px 0}
.ce-ouv.on{background:var(--ce-a);color:#fff}
.ce-bt{font:inherit;font-size:14px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:5px 12px;cursor:pointer;margin:4px 6px 0 0}
.ce-nota{font-size:14px;color:var(--mut)}
.ce-mud{margin:12px 0 0;padding-left:18px}.ce-mud li{margin:3px 0;font-size:15px}
.ce-rel{max-width:420px;margin:0 auto}.ce-rel text{font:600 9px Inter,sans-serif;fill:var(--mut);text-anchor:middle;dominant-baseline:central}
.ce-rel .arc{cursor:pointer;stroke:var(--card,#fff);stroke-width:1.5;transition:opacity .2s}.ce-rel.foco .arc{opacity:.35}.ce-rel .arc.on{opacity:1}
.ce-rel .agora{stroke:var(--ce-a);stroke-width:2.5;stroke-linecap:round}
.ce-pir .deg{cursor:pointer;transition:opacity .2s}.ce-pir.foco .deg{opacity:.35}.ce-pir .deg.on{opacity:1}
.ce-pir text{font:600 11px Inter,sans-serif;fill:#fff;text-anchor:middle;dominant-baseline:central;pointer-events:none}
.ce-tabela{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;font-size:15px;margin:6px 0}.ce-tabela dt{font-weight:700;color:var(--mut)}.ce-tabela dd{margin:0}
.ce-fluxo .no{cursor:pointer}.ce-fluxo .no rect{fill:var(--card);stroke:var(--ce-a);stroke-width:1.4}.ce-fluxo .no text{font:600 10px Inter,sans-serif;fill:var(--ink);text-anchor:middle;dominant-baseline:central;pointer-events:none}
.ce-fluxo .no.on rect{fill:var(--ce-a)}.ce-fluxo .no.on text{fill:#fff}.ce-fluxo .seta{stroke:var(--mut);stroke-width:1.1;fill:none}.ce-fluxo .seta.on{stroke:var(--ce-a);stroke-width:2}
.ce-fluxo .rot{font:500 9px Inter,sans-serif;fill:var(--mut);text-anchor:middle;paint-order:stroke;stroke:var(--card,#fff);stroke-width:3px}.ce-fluxo .rot.on{fill:var(--ce-a);font-weight:700}
.ce-fila{display:flex;gap:6px;overflow-x:auto;padding:6px 0 10px;scrollbar-width:thin}
.ce-fila button{flex:none;width:92px;font:inherit;font-size:13px;line-height:1.2;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:14px;padding:8px 6px;cursor:pointer;text-align:center;position:relative}
.ce-fila button span{display:block;font-size:26px;margin-bottom:4px}.ce-fila button[aria-pressed=true]{border-color:var(--ce-a);box-shadow:0 0 0 2px var(--ce-a) inset}
.ce-fila button:not(:last-child)::after{content:'›';position:absolute;right:-8px;top:40%;color:var(--mut)}
.ce-roda .mes{cursor:pointer;stroke:var(--card,#fff);stroke-width:1.5}.ce-roda.foco .mes{opacity:.45}.ce-roda .mes.on{opacity:1}
.ce-roda text{font:600 9px Inter,sans-serif;fill:var(--ink);text-anchor:middle;dominant-baseline:central;pointer-events:none}
.ce-roda .cic{font-size:7.5px;fill:var(--mut)}
.ce-vit{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px}
.ce-vit button{font:inherit;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:8px;color:var(--ink);cursor:pointer;text-align:center}
.ce-vit button svg{height:86px}.ce-vit b{display:block;font-size:14px}.ce-vit small{color:var(--mut);font-size:12px}
.ce-vit button[aria-pressed=true]{border-color:var(--ce-a);box-shadow:0 0 0 2px var(--ce-a) inset}
.ce-barras{display:grid;gap:6px;margin:10px 0}.ce-barra{display:grid;grid-template-columns:150px 1fr;gap:8px;align-items:center;font-size:14px}
.ce-barra i{display:block;height:18px;border-radius:9px;background:var(--ce-a);min-width:4px}.ce-barra em{font-style:normal;font-size:13px;color:var(--mut)}
@media (max-width:520px){.ce-barra{grid-template-columns:1fr}}
.ce-km{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.ce-km input[type=range]{flex:1;min-width:160px}
.ce-mapa{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:8px}
.ce-mapa svg{width:100%;height:auto;max-height:70vh;display:block}
.ce-mapa .conc{fill:color-mix(in srgb,var(--ink) 6%,transparent);stroke:color-mix(in srgb,var(--ink) 18%,transparent);stroke-width:.35}
.ce-mapa .pt{cursor:pointer}.ce-mapa .pt circle{stroke:var(--card,#fff);stroke-width:.9}.ce-mapa .pt.on circle{stroke:var(--ink);stroke-width:1.6}
.ce-mapa .ano{font:700 26px Fraunces,serif;fill:var(--ce-a)}
.ce-mapa .fer{stroke:var(--ink);stroke-width:1.6;stroke-dasharray:4 2;fill:none}
.ce-leg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13px;color:var(--mut);margin:6px 0}.ce-leg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.ce-linha{position:relative;margin:10px 0 0 0;border-left:3px solid var(--line);padding-left:0}
.ce-era{position:relative;padding:8px 0 8px 18px;border-left:6px solid var(--c,var(--ce-a));margin-left:-4.5px}
.ce-era h4{font:600 19px/1.2 Fraunces,serif;margin:0;color:var(--c,var(--ce-a))}.ce-era .anos{font-size:13px;color:var(--mut)}
.ce-sec{position:relative;padding:2px 0 2px 18px;font-size:14px}.ce-sec .s{font-weight:700;color:var(--mut);font-size:12px;letter-spacing:.04em}
.ce-sec .n{display:inline-block;height:8px;border-radius:4px;background:var(--c,var(--ce-a));opacity:.55;vertical-align:middle;margin:0 6px}
.ce-sec a{color:var(--ink)}
.ce-marco{padding:3px 0 3px 18px;font-size:14px}.ce-marco b{color:var(--ce-a)}
.ce-jogo .op{display:block;width:100%;text-align:left;font:inherit;font-size:15px;margin:5px 0;padding:8px 12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.ce-jogo .op.cert{border-color:#2f6b2f;background:color-mix(in srgb,#2f6b2f 14%,transparent)}.ce-jogo .op.err{opacity:.55}
.ce-cart{display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 12px;margin:8px 0}
.ce-cart b{color:var(--ce-a)}.ce-cart small{display:block;color:var(--mut)}
@media print{.ce-tabs,.ce-ouv,.ce-bt{display:none!important}.ce-g{display:block}body.ce-imp header,body.ce-imp footer,body.ce-imp nav,body.ce-imp main>*:not(.ce-imp-sec),body.ce-imp .ce-imp-sec>*:not(.caixa):not(h3),body.ce-imp .ce-imp-sec .ce-corpo>*:not(.ce-imp-on){display:none!important}body.ce-imp .ce-svg{max-height:none;max-width:17cm;margin:0 auto}body.ce-imp .ce-lista button{padding:1px 0}}`;
    document.head.appendChild(s);
  }

  // ------------------------------------------------------------ desenhos com peças (régua, mosteiro, objetos, antes/depois)
  function svgDes(k, op){
    op = op || {}; const d = D(), x = d && d.d[k]; if(!x) return '';
    const vb = x.v.split(' ').map(Number), g = 'ceg' + (++UID);
    const fundo = x.c == null ? '' : `<defs><linearGradient id="${g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--m-ceu1)"/><stop offset="1" stop-color="var(--m-ceu2)"/></linearGradient></defs><rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${x.c - vb[1]}" fill="url(#${g})"/><rect x="${vb[0]}" y="${x.c}" width="${vb[2]}" height="${vb[1] + vb[3] - x.c}" fill="var(--m-chao)"/>`;
    const ordem = op.ordem || Object.keys(x.p);
    const pecas = Object.keys(x.p).map(id => `<g class="cep" data-p="${id}">${x.p[id]}</g>`).join('');
    const nums = op.semNum ? '' : ordem.map((id, i) => x.n[id] ? `<g class="cen${op.mud && op.mud.has(id) ? ' mud' : ''}" data-p="${id}"><circle cx="${x.n[id][0]}" cy="${x.n[id][1]}" r="8.5"/><text x="${x.n[id][0]}" y="${x.n[id][1]}">${i + 1}</text></g>` : '').join('');
    return `<svg class="ce-svg${op.traco ? ' traco' : ''}" viewBox="${x.v}" role="img" aria-label="${esc(op.rotulo || '')}">${fundo}${x.b || ''}${pecas}${x.f || ''}${nums}</svg>`;
  }
  // liga números, peças e lista; ao tocar mostra o texto da peça
  function ligaPecas(caixa, pecas, txtEl, extra){
    const svg = $(caixa, '.ce-svg'); const P = new Map(pecas.map(p => [p.id, p]));
    function acende(id){
      if(svg){ svg.classList.toggle('foco', !!id); $$(svg, '.cep,.cen').forEach(e => e.classList.toggle('on', e.dataset.p === id)); }
      $$(caixa, '.ce-lista button').forEach(b => b.classList.toggle('on', b.dataset.p === id));
      const p = P.get(id); if(!p || !txtEl) return;
      const i = pecas.indexOf(p);
      txtEl.innerHTML = `<h4>${i + 1}. ${esc(p.nome)}</h4><p>${esc(p.texto)}</p>${extra ? extra(p) : ''}${ouvir(p.nome + '. ' + p.texto)}`;
    }
    caixa.addEventListener('click', e => { const t = e.target.closest('[data-p]'); if(t && caixa.contains(t)) acende(t.dataset.p); });
    return acende;
  }
  function listaPecas(pecas, mud, rot){
    return `<ol class="ce-lista">${pecas.map((p, i) => `<li><button type="button" data-p="${p.id}"><b>${i + 1}</b><span>${esc(p.nome)}${mud && mud.has(p.id) ? ' <span class="mud">· ' + (rot || 'mudou') + '</span>' : ''}</span></button></li>`).join('')}</ol>`;
  }

  // ------------------------------------------------------------ 1. régua de épocas (casa, mesa, século XX)
  function regua(el, m){
    let ep = 0; const E = m.epocas;
    function draw(){
      const e = E[ep], ant = E[ep - 1], ids = new Set(ant ? ant.pecas.map(p => p.id) : []);
      const mud = new Set(e.pecas.filter(p => ids.has(p.id)).map(p => p.id));
      const ch = (m.mudancas || []).filter(x => e.pecas.some(p => p.id === x.id_peca));
      el.innerHTML = `<div class="ce-tabs" role="group" aria-label="Época">${E.map((x, i) => `<button type="button" data-ep="${i}" aria-pressed="${i === ep}">${esc(x.nome)}${x.anos ? `<small>${esc(x.anos)}</small>` : ''}</button>`).join('')}</div>
      <div class="ce-g"><div>${svgDes(m.id + '/' + e.id, {ordem: e.pecas.map(p => p.id), mud, rotulo: m.titulo + ', ' + e.nome})}
      <p><button type="button" class="ce-bt" data-ant>‹ Antes</button><button type="button" class="ce-bt" data-dep>Depois ›</button><button type="button" class="ce-bt" data-traco>🖍 Só o traço</button><button type="button" class="ce-bt" data-imprime>🖨 Imprimir para colorir</button></p></div>
      <div class="ce-box ce-txt"><div class="ce-t"><h4>${esc(e.nome)}</h4><p>${esc(e.resumo)}</p>${ouvir(e.nome + '. ' + e.resumo)}</div>${listaPecas(e.pecas, mud)}
      ${ch.length && ep ? `<ul class="ce-mud">${ch.map(x => `<li>${esc(x.frase)}</li>`).join('')}</ul>` : ''}</div></div>`;
      ligaPecas(el, e.pecas, $(el, '.ce-t'));
    }
    el.addEventListener('click', e => {
      const b = e.target.closest('[data-ep]'); if(b){ ep = +b.dataset.ep; draw(); return; }
      if(e.target.closest('[data-ant]')){ ep = Math.max(0, ep - 1); draw(); }
      if(e.target.closest('[data-dep]')){ ep = Math.min(E.length - 1, ep + 1); draw(); }
      if(e.target.closest('[data-traco]')){ const s = $(el, '.ce-svg'); if(s) s.classList.toggle('traco'); }
    });
    draw();
  }

  // ------------------------------------------------------------ 2. relógio de 24 horas (um dia na vida)
  const CORES = ['#7a2e1f', '#2f5d8a', '#6f8f4e', '#b08432', '#8a6d9e', '#3d7f7a', '#a8382f', '#5b6b7a', '#c27c3a', '#4f6f3e'];
  function arco(cx, cy, r0, r1, a0, a1){
    const p = (r, a) => [cx + r * Math.sin(a), cy - r * Math.cos(a)], g = a1 - a0 > Math.PI ? 1 : 0;
    const [x0, y0] = p(r1, a0), [x1, y1] = p(r1, a1), [x2, y2] = p(r0, a1), [x3, y3] = p(r0, a0);
    return `M${x0.toFixed(1)} ${y0.toFixed(1)}A${r1} ${r1} 0 ${g} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}L${x2.toFixed(1)} ${y2.toFixed(1)}A${r0} ${r0} 0 ${g} 0 ${x3.toFixed(1)} ${y3.toFixed(1)}Z`;
  }
  function relogio(el, m){
    let pi = 0, comp = -1;
    const P = m.pessoas, hAgora = new Date().getHours();
    const blocoDe = (p, h) => p.horas.find(b => h >= b.de && h < b.ate) || p.horas[0];
    function aneis(p, r0, r1, op){
      return p.horas.map((b, i) => `<path class="arc" data-h="${b.de}" data-pp="${op}" d="${arco(150, 150, r0, r1, b.de / 24 * 2 * Math.PI, b.ate / 24 * 2 * Math.PI)}" fill="${CORES[i % CORES.length]}"/>`).join('');
    }
    function draw(hSel){
      const p = P[pi], q = comp >= 0 ? P[comp] : null, h = hSel == null ? hAgora : hSel, b = blocoDe(p, h), bq = q && blocoDe(q, h);
      const a = (h + .5) / 24 * 2 * Math.PI;
      const horas = [0, 3, 6, 9, 12, 15, 18, 21].map(x => { const aa = x / 24 * 2 * Math.PI; return `<text x="${150 + 140 * Math.sin(aa)}" y="${150 - 140 * Math.cos(aa)}">${x}h</text>`; }).join('');
      const rot = p.horas.map((bb, i) => { const aa = (bb.de + bb.ate) / 48 * 2 * Math.PI; return (bb.ate - bb.de) >= 2 ? `<text x="${150 + (q ? 112 : 98) * Math.sin(aa)}" y="${150 - (q ? 112 : 98) * Math.cos(aa)}" style="fill:#fff;font-size:8px">${esc(bb.fazer.split(' ')[0])}</text>` : ''; }).join('');
      el.innerHTML = `<div class="ce-tabs" role="group" aria-label="Pessoa">${P.map((x, i) => `<button type="button" data-pi="${i}" aria-pressed="${i === pi}">${esc(x.nome)}<small>${esc(x.epoca)}</small></button>`).join('')}</div>
      <div class="ce-g"><div><svg class="ce-rel foco" viewBox="0 0 300 300" role="img" aria-label="Relógio de 24 horas de ${esc(p.nome)}">
        <circle cx="150" cy="150" r="128" fill="var(--card)" stroke="var(--line)"/>${aneis(p, q ? 92 : 56, 128, 'p')}${q ? aneis(q, 48, 88, 'q') : ''}${rot}${horas}
        <line class="agora" x1="150" y1="150" x2="${150 + 132 * Math.sin(a)}" y2="${150 - 132 * Math.cos(a)}"/><circle cx="150" cy="150" r="${q ? 44 : 52}" fill="var(--card)"/>
        <text x="150" y="142" style="font:700 22px Fraunces,serif;fill:var(--ink)">${h}h</text><text x="150" y="162">${hSel == null ? 'agora' : 'toca nas horas'}</text></svg>
        <p class="ce-km"><input type="range" min="0" max="23" value="${h}" aria-label="Hora do dia" data-hora> </p>
        <p><label class="ce-nota">Comparar com <select data-comp><option value="-1">ninguém</option>${P.map((x, i) => i === pi ? '' : `<option value="${i}"${i === comp ? ' selected' : ''}>${esc(x.nome)}</option>`).join('')}</select></label></p></div>
      <div class="ce-box ce-txt"><h4>${esc(p.nome)}, ${esc(p.epoca)}</h4><p class="ce-nota">${esc(p.lugar || '')}</p>
        <p><b>${b.de}h às ${b.ate}h · ${esc(b.fazer)}.</b> ${esc(b.texto)}</p>${ouvir(`Às ${h} horas, ${p.nome}: ${b.fazer}. ${b.texto}`)}
        ${q ? `<hr><p><b>${esc(q.nome)}, ${esc(q.epoca)} · ${esc(bq.fazer)}.</b> ${esc(bq.texto)}</p>` : `<details><summary>Sobre esta pessoa</summary><p>${esc(p.resumo)}</p></details>`}
        <ol class="ce-lista">${p.horas.map(x => `<li><button type="button" data-hh="${x.de}"${x === b ? ' class="on"' : ''}><b style="width:auto;border-radius:8px;padding:0 4px">${x.de}h</b><span>${esc(x.fazer)}</span></button></li>`).join('')}</ol></div></div>`;
      $$(el, '.arc').forEach(x => x.classList.toggle('on', (x.dataset.pp === 'p' && b.de === +x.dataset.h) || (q && x.dataset.pp === 'q' && bq.de === +x.dataset.h)));
    }
    el.addEventListener('click', e => {
      const b = e.target.closest('[data-pi]'); if(b){ pi = +b.dataset.pi; if(comp === pi) comp = -1; draw(); return; }
      const a = e.target.closest('[data-h]'); if(a){ draw(+a.dataset.h); return; }
      const hh = e.target.closest('[data-hh]'); if(hh) draw(+hh.dataset.hh);
    });
    el.addEventListener('input', e => { if(e.target.matches('[data-hora]')) draw(+e.target.value); });
    el.addEventListener('change', e => { if(e.target.matches('[data-comp]')){ comp = +e.target.value; draw(+$(el, '[data-hora]').value); } });
    draw();
  }

  // ------------------------------------------------------------ 3. mosteiro: planta viva, horário e percursos
  function mosteiro(el, m){
    const E = m.espacos, H = m.horario || [];
    let modo = 'espacos', hi = 0, pc = 0, pp = 0;
    const deEspaco = id => E.find(x => x.id === id);
    function draw(){
      let lado = '', foco = null;
      if(modo === 'horas'){ const h = H[hi]; foco = h && h.espaco;
        lado = `<p class="ce-km"><input type="range" min="0" max="${H.length - 1}" value="${hi}" data-hor aria-label="Hora do dia no mosteiro"></p>
        <div class="ce-t"><h4>${esc(h.hora)} · ${esc(h.nome)}</h4><p>${esc(h.o_que)}</p>${foco && deEspaco(foco) ? `<p class="ce-nota">Onde: ${esc(deEspaco(foco).nome)}</p>` : ''}${ouvir(h.hora + ', ' + h.nome + '. ' + h.o_que)}</div>
        <ol class="ce-lista">${H.map((x, i) => `<li><button type="button" data-hi="${i}"${i === hi ? ' class="on"' : ''}><b style="width:auto;border-radius:8px;padding:0 4px">${esc(x.hora)}</b><span>${esc(x.nome)}</span></button></li>`).join('')}</ol>`;
      } else if(modo === 'percursos'){ const P = m.percursos[pc], s = P.passos[pp]; foco = s.espaco;
        lado = `<div class="ce-tabs">${m.percursos.map((x, i) => `<button type="button" data-pc="${i}" aria-pressed="${i === pc}">${esc(x.nome)}</button>`).join('')}</div>
        <div class="ce-t"><h4>${pp + 1}/${P.passos.length} · ${esc(s.hora || '')} ${deEspaco(s.espaco) ? esc(deEspaco(s.espaco).nome) : ''}</h4><p>${esc(s.texto)}</p>${ouvir(s.texto)}
        <p><button type="button" class="ce-bt" data-pp="-1">‹ Antes</button><button type="button" class="ce-bt" data-pp="1">Seguinte ›</button></p></div>`;
      } else if(modo === 'ordens'){
        lado = `${(m.ordens || []).map(o => `<details class="ce-box" style="margin:0 0 8px"><summary><b>${esc(o.nome)}</b> <span class="ce-nota">${esc(o.chegada || '')}</span></summary><p>${esc(o.diferenca)}</p>${o.exemplos ? `<p class="ce-nota">Exemplos: ${esc([].concat(o.exemplos).join(', '))}</p>` : ''}</details>`).join('')}`;
      } else {
        lado = `<div class="ce-t"><h4>${esc(m.titulo)}</h4><p>Toca num número ou num espaço da planta.</p></div>${listaPecas(E)}`;
      }
      el.innerHTML = `<div class="ce-tabs" role="group">${[['espacos', 'Os espaços'], ['horas', 'As horas do dia'], ['percursos', 'Seguir alguém'], ['ordens', 'As ordens']].map(x => `<button type="button" data-modo="${x[0]}" aria-pressed="${x[0] === modo}">${x[1]}</button>`).join('')}</div>
      <div class="ce-g"><div>${svgDes('mosteiro/planta', {ordem: E.map(x => x.id), rotulo: 'Planta de um mosteiro'})}<p><button type="button" class="ce-bt" data-traco>🖍 Só o traço</button><button type="button" class="ce-bt" data-imprime>🖨 Imprimir para colorir</button></p></div><div class="ce-box ce-txt">${lado}</div></div>`;
      const acende = ligaPecas(el, E.map(x => ({id: x.id, nome: x.nome, texto: x.texto + (x.quem ? ' Quem lá estava: ' + x.quem : '')})), modo === 'espacos' ? $(el, '.ce-t') : null);
      if(foco) acende(foco);
    }
    el.addEventListener('click', e => {
      const b = e.target.closest('[data-modo]'); if(b){ modo = b.dataset.modo; draw(); return; }
      const h = e.target.closest('[data-hi]'); if(h){ hi = +h.dataset.hi; draw(); return; }
      const c = e.target.closest('[data-pc]'); if(c){ pc = +c.dataset.pc; pp = 0; draw(); return; }
      const s = e.target.closest('[data-pp]'); if(s){ pp = Math.max(0, Math.min(m.percursos[pc].passos.length - 1, pp + (+s.dataset.pp))); draw(); return; }
      if(e.target.closest('[data-traco]')){ const sv = $(el, '.ce-svg'); if(sv) sv.classList.toggle('traco'); }
    });
    el.addEventListener('input', e => { if(e.target.matches('[data-hor]')){ hi = +e.target.value; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ 4. viagem: quanto tempo demorava este caminho
  function tempoTxt(h){
    if(h < 1) return Math.max(1, Math.round(h * 60)) + ' min';
    if(h < 10) return (Math.round(h * 10) / 10).toString().replace('.', ',') + ' h';
    return Math.round(h) + ' h';
  }
  function tempos(km){
    const m = mod('viagem'); if(!m) return [];
    return m.meios.map(x => { const dias = km / x.km_dia, h = x.km_h ? km / x.km_h : null;
      return {id: x.id, nome: x.nome, epoca: x.epoca, dias, h, txt: (h != null && (dias < 1 || x.km_h >= 30)) ? tempoTxt(h) : (dias < 1 ? 'menos de um dia' : (dias < 1.5 ? 'um dia' : Math.round(dias) + ' dias'))}; });
  }
  function fraseViagem(km){
    const t = tempos(km); if(!t.length) return '';
    const pe = t.find(x => /pe|peao|pé/.test(sem(x.id + x.nome))), mula = t.find(x => /mula|almocreve/.test(sem(x.id + x.nome)));
    const a = [pe, mula].filter(Boolean)[0]; if(!a) return '';
    return `Este caminho de ${Math.round(km)} quilómetros levava ${a.txt} ${/pe/.test(sem(a.id)) ? 'a pé' : 'de mula'}, há uns séculos.`;
  }
  function viagem(el, m){
    const ex = [['Porto → Braga', 55], ['Lisboa → Santarém', 80], ['Coimbra → Porto', 120], ['Lisboa → Évora', 135], ['Lisboa → Porto', 315], ['Faro → Bragança', 610]];
    let km = 0; try{ km = +(new URLSearchParams(location.hash.replace(/^#[^?]*\??/, ''))).get('km') || 0; }catch(x){}
    if(!km){ try{ km = +(localStorage.getItem('dc_ce_km') || 0); }catch(x){} }
    if(!km) km = 55;
    let pi = -1;
    function draw(){
      const t = tempos(km), mx = Math.max(...t.map(x => x.dias));
      el.innerHTML = `<div class="ce-box"><p class="ce-km"><b style="min-width:80px">${Math.round(km)} km</b><input type="range" min="5" max="700" step="5" value="${km}" data-km aria-label="Distância em quilómetros"></p>
        <div class="ce-tabs">${ex.map(x => `<button type="button" class="ce-chip" data-ex="${x[1]}" aria-pressed="${x[1] === km}">${x[0]}</button>`).join('')}</div>
        <div class="ce-barras">${t.map(x => `<div class="ce-barra"><span>${esc(x.nome)} <em>${esc(x.epoca)}</em></span><span><i style="width:${Math.max(1, Math.sqrt(x.dias / mx) * 100).toFixed(1)}%"></i><em>${esc(x.txt)}</em></span></div>`).join('')}</div>
        <p class="ce-nota">Médias de um dia de viagem (com descanso e mau tempo à parte). A barra cresce com a raiz do tempo, para caberem todas.</p>${ouvir(fraseViagem(km))}</div>
      <h4 style="font:600 20px Fraunces,serif;margin:16px 0 6px">Quem fazia este caminho</h4>
      <div class="ce-tabs">${m.personagens.map((p, i) => `<button type="button" data-pi="${i}" aria-pressed="${i === pi}">${esc(p.nome)}<small>${esc(p.epoca)}</small></button>`).join('')}</div>
      ${pi >= 0 ? (p => { const mm = m.meios.find(x => x.id === p.meio), tt = mm && t.find(x => x.id === mm.id);
        return `<div class="ce-box ce-txt"><h4>${esc(p.nome)}</h4><p>${esc(p.texto)}</p>${tt ? `<p><b>Para estes ${Math.round(km)} km: ${esc(tt.txt)}.</b></p>` : ''}${ouvir(p.nome + '. ' + p.texto)}</div>`; })(m.personagens[pi]) : ''}
      <h4 style="font:600 20px Fraunces,serif;margin:16px 0 6px">Onde se parava</h4>
      <div class="ce-g" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">${m.paragens.map(p => `<div class="ce-box ce-txt"><h4 style="font-size:17px">${esc(p.nome)}</h4><p style="font-size:15px">${esc(p.texto)}</p></div>`).join('')}</div>
      ${m.curiosidades ? `<ul class="ce-mud">${m.curiosidades.map(c => `<li>${esc(c)}</li>`).join('')}</ul>` : ''}`;
    }
    el.addEventListener('input', e => { if(e.target.matches('[data-km]')){ km = +e.target.value; try{ localStorage.setItem('dc_ce_km', km); }catch(x){} draw(); $(el, '[data-km]').focus(); } });
    el.addEventListener('click', e => { const b = e.target.closest('[data-ex]'); if(b){ km = +b.dataset.ex; draw(); return; } const p = e.target.closest('[data-pi]'); if(p){ pi = +p.dataset.pi === pi ? -1 : +p.dataset.pi; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ 5. mapa que muda no tempo
  function decPoly(t){ const out = []; let i = 0, la = 0, lo = 0; while(i < t.length){ for(const w of [0, 1]){ let r = 0, sh = 0, b; do{ b = t.charCodeAt(i++) - 63; r |= (b & 31) << sh; sh += 5; }while(b >= 32); const v = (r & 1) ? ~(r >> 1) : (r >> 1); if(w) lo += v; else la += v; } out.push([la / 1e4, lo / 1e4]); } return out; }
  const PX = lo => ((lo + 9.6) / 3.45 * 300), PY = la => ((42.2 - la) / 5.25 * 520);
  function carregaConcelhos(fn){
    if(typeof CONCELHOS !== 'undefined') return fn();
    const s = document.createElement('script'); s.src = (document.querySelector('script[src*="comoera-ui.js"]')?.src || '').replace(/comoera-ui\.js.*$/, 'concelhos.js'); s.onload = fn; s.onerror = fn; document.head.appendChild(s);
  }
  function mapa(el, m){
    const pts = [];
    (m.conquistas || []).forEach(c => c.lat && pts.push({ano: +c.ano, lat: c.lat, lon: c.lon, t: c.lugar, x: c.texto + (c.rei ? ' (' + c.rei + ')' : ''), k: 'conquista'}));
    (m.marcos || []).forEach(c => c.lat && pts.push({ano: +c.ano, lat: c.lat, lon: c.lon, t: c.lugar, x: c.texto, k: 'marco'}));
    (m.comboio || []).forEach(c => { const a = c.de || {}, b = c.ate || {}; if(a.lat && b.lat){ pts.push({ano: +c.ano, lat: a.lat, lon: a.lon, lat2: b.lat, lon2: b.lon, t: c.linha, x: (c.troco || '') + ', ' + c.ano, k: 'comboio'}); pts.push({ano: +c.ano, lat: b.lat, lon: b.lon, t: c.linha, x: (c.troco || '') + ', ' + c.ano, k: 'comboio'}); } });
    (m.camadas || []).forEach(c => (c.pontos || []).forEach(q => q.lat && pts.push({ano: +(q.ano || c.de), lat: q.lat, lon: q.lon, t: q.lugar || q.nome, x: (q.texto || c.nome) + (q.ano ? ', ' + q.ano : ''), k: 'camada', cam: c.id, ate: c.ate})));
    const anos = [...new Set(pts.map(p => p.ano))].sort((a, b) => a - b);
    const COR = {conquista: '#a8382f', marco: '#2f5d8a', comboio: '#3b3936', camada: '#b08432'};
    let ano = anos.length ? anos[Math.min(anos.length - 1, 12)] : 1300, sel = -1, fundo = '';
    const CAM = [['conquista', 'Conquistas'], ['marco', 'Acontecimentos'], ['comboio', 'Comboio']].concat((m.camadas || []).filter(c => c.pontos && c.pontos.length).map(c => ['cam:' + c.id, c.nome])), off = new Set();
    const chave = p => p.k === 'camada' ? 'cam:' + p.cam : p.k;
    function camadaDe(a){ return (m.camadas || []).filter(c => (c.de == null || a >= c.de) && (c.ate == null || a <= c.ate)); }
    function draw(){
      const vis = pts.map((p, i) => [p, i]).filter(([p]) => p.ano <= ano && !off.has(chave(p)) && (p.k !== 'camada' || p.ate == null || ano <= p.ate));
      const svg = `<svg viewBox="0 0 300 540" role="img" aria-label="Mapa de Portugal em ${ano}">${fundo}
        ${vis.filter(([p]) => p.lat2).map(([p]) => `<line class="fer" x1="${PX(p.lon).toFixed(1)}" y1="${PY(p.lat).toFixed(1)}" x2="${PX(p.lon2).toFixed(1)}" y2="${PY(p.lat2).toFixed(1)}"/>`).join('')}
        ${vis.map(([p, i]) => `<g class="pt${i === sel ? ' on' : ''}" data-i="${i}"><circle cx="${PX(p.lon).toFixed(1)}" cy="${PY(p.lat).toFixed(1)}" r="${p.ano === ano ? 6 : 4}" fill="${COR[p.k]}" opacity="${p.ano === ano ? 1 : .7}"/></g>`).join('')}
        <text class="ano" x="290" y="530" text-anchor="end">${ano}</text></svg>`;
      const cam = camadaDe(ano), novos = vis.filter(([p]) => p.ano === ano).map(([p]) => p);
      const s = sel >= 0 ? pts[sel] : null;
      el.innerHTML = `<div class="ce-g"><div class="ce-mapa">${svg}</div><div>
        <div class="ce-box"><p class="ce-km"><input type="range" min="0" max="${anos.length - 1}" value="${Math.max(0, anos.indexOf(ano))}" data-ano aria-label="Ano"></p>
        <p><button type="button" class="ce-bt" data-pa="-1">‹ Antes</button><button type="button" class="ce-bt" data-pa="1">Depois ›</button><button type="button" class="ce-bt" data-play>▶ Animar</button></p>
        <div class="ce-leg"><span><i style="background:${COR.conquista}"></i>conquistas</span><span><i style="background:${COR.marco}"></i>acontecimentos</span><span><i style="background:${COR.comboio}"></i>comboio</span><span><i style="background:${COR.camada}"></i>forais, sés, comarcas, distritos</span></div>
        <div class="ce-tabs" style="flex-wrap:wrap">${CAM.map(c => `<button type="button" class="ce-chip" data-cam="${c[0]}" aria-pressed="${!off.has(c[0])}">${esc(c[1])}</button>`).join('')}</div></div>
        <div class="ce-box ce-txt" style="margin-top:10px">${s ? `<h4>${esc(s.t)}, ${s.ano}</h4><p>${esc(s.x)}</p>${ouvir(s.t + ', ' + s.ano + '. ' + s.x)}` : novos.length ? `<h4>${ano}</h4>${novos.map(p => `<p><b>${esc(p.t)}.</b> ${esc(p.x)}</p>`).join('')}${ouvir(ano + '. ' + novos.map(p => p.t + '. ' + p.x).join(' '))}` : `<p>Toca num ponto do mapa.</p>`}</div>
        ${cam.map(c => `<details class="ce-box" style="margin-top:8px"><summary><b>${esc(c.nome)}</b> <span class="ce-nota">${c.de || ''}${c.ate ? '–' + c.ate : ''}</span></summary><p>${esc(c.texto)}</p></details>`).join('')}
      </div></div>`;
    }
    let tm = null;
    el.addEventListener('input', e => { if(e.target.matches('[data-ano]')){ ano = anos[+e.target.value]; sel = -1; draw(); $(el, '[data-ano]').focus(); } });
    el.addEventListener('click', e => {
      const p = e.target.closest('[data-i]'); if(p){ sel = +p.dataset.i; draw(); return; }
      const k = e.target.closest('[data-cam]'); if(k){ const c = k.dataset.cam; off.has(c) ? off.delete(c) : off.add(c); sel = -1; draw(); return; }
      const a = e.target.closest('[data-pa]'); if(a){ const i = Math.max(0, Math.min(anos.length - 1, anos.indexOf(ano) + (+a.dataset.pa))); ano = anos[i]; sel = -1; draw(); return; }
      if(e.target.closest('[data-play]')){ if(tm){ clearInterval(tm); tm = null; return; } let i = 0; tm = setInterval(() => { ano = anos[i++]; sel = -1; draw(); if(i >= anos.length){ clearInterval(tm); tm = null; } }, 900); }
    });
    draw();
    carregaConcelhos(() => { if(typeof CONCELHOS === 'undefined') return;
      fundo = CONCELHOS.c.map(c => (c[5] || []).map(r => { const q = decPoly(r); return `<path class="conc" d="M${q.map(([la, lo]) => PX(lo).toFixed(1) + ' ' + PY(la).toFixed(1)).join('L')}Z"/>`; }).join('')).join('');
      draw(); });
  }

  // ------------------------------------------------------------ 6. pirâmide da sociedade
  function piramide(el, m){
    let ep = 0, dg = -1;
    function draw(){
      const e = m.epocas[ep], G = e.degraus, n = G.length, H = 300, h = H / n;
      const svg = `<svg class="ce-pir${dg >= 0 ? ' foco' : ''}" viewBox="0 0 320 ${H + 10}" role="img" aria-label="Pirâmide da sociedade, ${esc(e.nome)}">${G.map((g, i) => {
        const y = 5 + i * h, w0 = 40 + (i / n) * 260, w1 = 40 + ((i + 1) / n) * 260;
        return `<g class="deg${i === dg ? ' on' : ''}" data-dg="${i}"><path d="M${160 - w0 / 2} ${y}L${160 + w0 / 2} ${y}L${160 + w1 / 2} ${y + h - 2}L${160 - w1 / 2} ${y + h - 2}Z" fill="${CORES[i % CORES.length]}"/><text x="160" y="${y + h / 2 - (g.parte != null ? 6 : 0)}">${esc(g.nome)}</text>${g.parte != null ? `<text x="160" y="${y + h / 2 + 8}" style="font-size:9px;opacity:.9">cerca de ${esc(g.parte)}%</text>` : ''}</g>`; }).join('')}</svg>`;
      const g = G[dg];
      el.innerHTML = `<div class="ce-tabs" role="group">${m.epocas.map((x, i) => `<button type="button" data-ep="${i}" aria-pressed="${i === ep}">${esc(x.nome)}<small>${esc(x.anos || '')}</small></button>`).join('')}</div>
      <div class="ce-g"><div>${svg}<p class="ce-nota">A largura de cada degrau é só a ordem de cima para baixo; a percentagem, quando se sabe, é aproximada.</p></div>
      <div class="ce-box ce-txt">${g ? `<h4>${esc(g.nome)}</h4><p>${esc(g.texto)}</p><dl class="ce-tabela">${g.tinha ? `<dt>Tinha</dt><dd>${esc(g.tinha)}</dd>` : ''}${g.pagava ? `<dt>Pagava</dt><dd>${esc(g.pagava)}</dd>` : ''}${g.podia ? `<dt>Podia</dt><dd>${esc(g.podia)}</dd>` : ''}</dl>${ouvir(g.nome + '. ' + g.texto + (g.tinha ? ' Tinha: ' + g.tinha + '.' : '') + (g.pagava ? ' Pagava: ' + g.pagava + '.' : '') + (g.podia ? ' Podia: ' + g.podia + '.' : ''))}`
        : `<h4>${esc(e.nome)}</h4><p>${esc(e.resumo)}</p>${ouvir(e.nome + '. ' + e.resumo)}<p class="ce-nota">Toca num degrau.</p>`}
      ${ep && m.mudancas ? `<details><summary>O que mudou ao longo do tempo</summary><ul class="ce-mud">${m.mudancas.map(x => `<li>${esc(typeof x === 'string' ? x : x.frase)}</li>`).join('')}</ul></details>` : ''}</div></div>`;
    }
    el.addEventListener('click', e => { const b = e.target.closest('[data-ep]'); if(b){ ep = +b.dataset.ep; dg = -1; draw(); return; } const d = e.target.closest('[data-dg]'); if(d){ dg = +d.dataset.dg; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ 7. como funcionava (esquema de ligações)
  function fluxo(el, m){
    let ii = 0, no = null;
    function draw(){
      const I = m.instituicoes[ii], P = I.pecas, W = 440, Hh = 330, cx = W / 2, cy = Hh / 2;
      const grau = new Map(P.map(p => [p.id, 0])); (I.ligacoes || []).forEach(l => { if(grau.has(l[0])) grau.set(l[0], grau.get(l[0]) + 1); if(grau.has(l[1])) grau.set(l[1], grau.get(l[1]) + 1); });
      const hub = P.slice().sort((a, b) => grau.get(b.id) - grau.get(a.id))[0], roda = P.filter(p => p !== hub), n = roda.length;
      const larg = p => Math.max(56, p.nome.length * 6 + 16);
      const pos = new Map([[hub.id, [cx, cy]]].concat(roda.map((p, i) => { const a = i / n * 2 * Math.PI - Math.PI / 2, w = larg(p);
        return [p.id, [Math.min(W - w / 2 - 4, Math.max(w / 2 + 4, cx + 165 * Math.cos(a))), cy + 132 * Math.sin(a)]]; })));
      const lig = (I.ligacoes || []).filter(l => pos.has(l[0]) && pos.has(l[1]));
      const id = 'cesm' + (++UID);
      const setas = lig.map(l => { const [x0, y0] = pos.get(l[0]), [x1, y1] = pos.get(l[1]), dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d;
        const ax = x0 + ux * 26, ay = y0 + uy * 14, bx = x1 - ux * 28, by = y1 - uy * 15, mx = (ax + bx) / 2 - uy * 14, my = (ay + by) / 2 + ux * 14, on = no && (l[0] === no || l[1] === no) ? ' on' : '';
        return `<path class="seta${on}" d="M${ax.toFixed(1)} ${ay.toFixed(1)}Q${mx.toFixed(1)} ${my.toFixed(1)} ${bx.toFixed(1)} ${by.toFixed(1)}" marker-end="url(#${id})"/>` + (no && !on ? '' : `<text class="rot${on}" x="${mx.toFixed(1)}" y="${(my + 3).toFixed(1)}">${esc(l[2])}</text>`); }).join('');
      const nos = P.map(p => { const [x, y] = pos.get(p.id), w = larg(p); return `<g class="no${p.id === no ? ' on' : ''}" data-p="${p.id}"><rect x="${(x - w / 2).toFixed(1)}" y="${(y - 13).toFixed(1)}" width="${w.toFixed(1)}" height="26" rx="13"/><text x="${x.toFixed(1)}" y="${y.toFixed(1)}">${esc(p.nome)}</text></g>`; }).join('');
      const p = P.find(x => x.id === no);
      el.innerHTML = `<div class="ce-tabs" role="group">${m.instituicoes.map((x, i) => `<button type="button" data-ii="${i}" aria-pressed="${i === ii}">${esc(x.nome)}</button>`).join('')}</div>
      <div class="ce-g"><div class="ce-box"><svg class="ce-fluxo" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Como funcionava: ${esc(I.nome)}"><defs><marker id="${id}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8Z" fill="var(--mut)"/></marker></defs>${setas}${nos}</svg></div>
      <div class="ce-box ce-txt">${p ? `<h4>${esc(p.nome)}</h4><p>${esc(p.texto)}</p>${lig.filter(l => l[0] === no || l[1] === no).map(l => `<p class="ce-nota">${esc((P.find(x => x.id === l[0]) || {}).nome)} → ${esc(l[2])} → ${esc((P.find(x => x.id === l[1]) || {}).nome)}</p>`).join('')}${ouvir(p.nome + '. ' + p.texto)}`
        : `<h4>${esc(I.nome)}</h4><p>${esc(I.resumo)}</p>${ouvir(I.nome + '. ' + I.resumo)}<p class="ce-nota">Toca numa caixa para ver quem fazia o quê.</p>`}</div></div>`;
    }
    el.addEventListener('click', e => { const b = e.target.closest('[data-ii]'); if(b){ ii = +b.dataset.ii; no = null; draw(); return; } const n = e.target.closest('[data-p]'); if(n){ no = n.dataset.p; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ 8. nascer, casar, morrer (fila de etapas)
  const ICO = {nascer: '👶', batismo: '💧', crescer: '🧒', casar: '💍', trabalhar: '🌾', envelhecer: '🧓', morrer: '🕯️', lembrar: '🌼'};
  function fila(el, m){
    const EP = [['medieval', 'Idade Média'], ['moderna', 'Séculos XVI a XVIII'], ['oitocentos', 'Século XIX'], ['seculo20', 'Século XX']];
    let et = 0, ep = 0;
    function draw(){
      const e = m.etapas[et], k = EP[ep][0], t = (e.epocas || {})[k] || '';
      el.innerHTML = `<div class="ce-fila" role="group">${m.etapas.map((x, i) => `<button type="button" data-et="${i}" aria-pressed="${i === et}"><span aria-hidden="true">${ICO[x.id] || '•'}</span>${esc(x.nome)}</button>`).join('')}</div>
      <div class="ce-tabs" role="group">${EP.map((x, i) => `<button type="button" data-ep="${i}" aria-pressed="${i === ep}">${x[1]}</button>`).join('')}</div>
      <div class="ce-g"><div class="ce-box ce-txt"><h4>${ICO[e.id] || ''} ${esc(e.nome)} · ${EP[ep][1]}</h4><p>${esc(t)}</p>${ouvir(e.nome + ', ' + EP[ep][1] + '. ' + t)}
        ${e.procura ? `<p><b>Procura:</b> ${esc(e.procura)}</p>` : ''}</div>
      <div class="ce-box ce-txt"><h4>Em números</h4><ul class="ce-mud">${(m.numeros || []).map(x => `<li>${esc(typeof x === 'string' ? x : (x.texto || x.facto || '') + (x.epoca ? ' (' + x.epoca + ')' : ''))}</li>`).join('')}</ul></div></div>`;
    }
    el.addEventListener('click', e => { const b = e.target.closest('[data-et]'); if(b){ et = +b.dataset.et; draw(); return; } const c = e.target.closest('[data-ep]'); if(c){ ep = +c.dataset.ep; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ 9. o ano em roda
  const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
  const MCOR = ['#5b6b7a', '#5b6b7a', '#6f8f4e', '#6f8f4e', '#6f8f4e', '#b08432', '#b08432', '#b08432', '#a8382f', '#a8382f', '#a8382f', '#5b6b7a'];
  function roda(el, m){
    let mi = new Date().getMonth();
    function draw(){
      const M = m.meses, x = M[mi], C = m.ciclos || [];
      const sect = M.map((mm, i) => { const a0 = i / 12 * 2 * Math.PI, a1 = (i + 1) / 12 * 2 * Math.PI, am = (a0 + a1) / 2;
        return `<path class="mes${i === mi ? ' on' : ''}" data-mi="${i}" d="${arco(150, 150, 88, 140, a0, a1)}" fill="${MCOR[i]}"/><text x="${150 + 114 * Math.sin(am)}" y="${150 - 114 * Math.cos(am)}" style="fill:#fff">${MESES[i].slice(0, 3)}</text>`; }).join('');
      const cic = C.slice(0, 4).map((c, j) => { const r = 80 - j * 12; return `<circle cx="150" cy="150" r="${r}" fill="none" stroke="var(--line)"/>` + (c.passos || []).map(p => { const a = (p.m - .5) / 12 * 2 * Math.PI; return `<circle cx="${150 + r * Math.sin(a)}" cy="${150 - r * Math.cos(a)}" r="3.2" fill="${CORES[j]}"><title>${esc(c.nome + ': ' + p.o_que)}</title></circle>`; }).join(''); }).join('');
      el.innerHTML = `<div class="ce-g"><div><svg class="ce-roda foco" viewBox="0 0 300 300" role="img" aria-label="O ano em roda">${sect}${cic}<text x="150" y="146" style="font:700 15px Fraunces,serif">${MESES[mi]}</text><text x="150" y="164" class="cic">${mi === new Date().getMonth() ? 'este mês' : ''}</text></svg>
        <div class="ce-leg">${C.slice(0, 4).map((c, j) => `<span><i style="background:${CORES[j]}"></i>${esc(c.nome)}</span>`).join('')}</div></div>
      <div class="ce-box ce-txt"><h4>${esc(x.nome || MESES[mi])}</h4><p>${esc(x.texto)}</p>
        <dl class="ce-tabela">${x.trabalhos ? `<dt>Trabalhos</dt><dd>${esc(x.trabalhos.join(', '))}</dd>` : ''}${x.festas ? `<dt>Festas</dt><dd>${esc(x.festas.join(', '))}</dd>` : ''}${x.comer ? `<dt>À mesa</dt><dd>${esc(x.comer)}</dd>` : ''}</dl>
        ${C.length ? `<p class="ce-nota">${C.map(c => (c.passos || []).filter(p => p.m === mi + 1).map(p => `${c.nome}: ${p.o_que}`).join('; ')).filter(Boolean).map(esc).join(' · ')}</p>` : ''}
        ${ouvir((x.nome || MESES[mi]) + '. ' + x.texto)}<p><button type="button" class="ce-bt" data-mm="-1">‹ Mês antes</button><button type="button" class="ce-bt" data-mm="1">Mês seguinte ›</button></p></div></div>`;
    }
    el.addEventListener('click', e => { const s = e.target.closest('[data-mi]'); if(s){ mi = +s.dataset.mi; draw(); return; } const b = e.target.closest('[data-mm]'); if(b){ mi = (mi + 12 + (+b.dataset.mm)) % 12; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ 12. objetos que contam (vitrine)
  function vitrine(el, m){
    let oi = -1;
    function draw(){
      const O = m.objetos, o = O[oi];
      el.innerHTML = `<div class="ce-vit">${O.map((x, i) => `<button type="button" data-oi="${i}" aria-pressed="${i === oi}">${svgDes('obj/' + x.id, {semNum: true, rotulo: x.nome})}<b>${esc(x.nome)}</b><small>${esc(x.epoca || '')}</small></button>`).join('')}</div>
      ${o ? `<div class="ce-g" style="margin-top:12px" id="ce-obj"><div>${svgDes('obj/' + o.id, {ordem: (o.pecas || []).map(p => p.id), rotulo: o.nome})}<p><button type="button" class="ce-bt" data-traco>🖍 Só o traço</button><button type="button" class="ce-bt" data-imprime>🖨 Imprimir para colorir</button></p></div>
        <div class="ce-box ce-txt"><div class="ce-t"><h4>${esc(o.nome)}</h4><p><b>${esc(o.para_que || '')}.</b> ${esc(o.texto)}</p>${ouvir(o.nome + '. ' + o.texto)}</div>${listaPecas(o.pecas || [])}
        ${o.substituido_por ? `<p class="ce-nota">Depois veio: ${(() => { const s = O.findIndex(x => x.id === o.substituido_por); return s >= 0 ? `<button type="button" class="ce-bt" data-oi="${s}">${esc(O[s].nome)} ›</button>` : esc(o.substituido_por); })()}</p>` : ''}
        ${o.onde_ver ? `<p class="ce-nota">Onde ver: ${esc(o.onde_ver)}</p>` : ''}</div></div>` : '<p class="ce-nota">Toca num objeto.</p>'}`;
      const c = $(el, '#ce-obj'); if(c) ligaPecas(c, o.pecas || [], $(c, '.ce-t'));
    }
    el.addEventListener('click', e => { const b = e.target.closest('[data-oi]'); if(b){ oi = +b.dataset.oi; draw(); const c = $(el, '#ce-obj'); if(c && c.scrollIntoView) c.scrollIntoView({behavior: 'smooth', block: 'nearest'}); return; }
      if(e.target.closest('[data-traco]')){ const s = $(el, '#ce-obj .ce-svg'); if(s) s.classList.toggle('traco'); } });
    draw();
  }

  // ------------------------------------------------------------ 13. antes e depois
  function antesDepois(el, m){
    let ci = 0, lado = 'antes';
    function draw(){
      const c = m.casos[ci], s = c[lado], outro = c[lado === 'antes' ? 'depois' : 'antes'], ids = new Set((outro.pecas || []).map(p => p.id));
      const mud = new Set((s.pecas || []).filter(p => ids.has(p.id)).map(p => p.id));
      el.innerHTML = `<div class="ce-tabs" role="group">${m.casos.map((x, i) => `<button type="button" data-ci="${i}" aria-pressed="${i === ci}">${esc(x.nome)}<small>${esc(x.ano)}</small></button>`).join('')}</div>
      <div class="ce-tabs" role="group"><button type="button" data-lado="antes" aria-pressed="${lado === 'antes'}">Antes</button><button type="button" data-lado="depois" aria-pressed="${lado === 'depois'}">Depois</button></div>
      <div class="ce-g"><div>${svgDes('ad/' + c.id + '/' + lado, {ordem: (s.pecas || []).map(p => p.id), mud, rotulo: c.nome + ', ' + lado})}<p><button type="button" class="ce-bt" data-traco>🖍 Só o traço</button><button type="button" class="ce-bt" data-imprime>🖨 Imprimir para colorir</button></p></div>
      <div class="ce-box ce-txt"><div class="ce-t"><h4>${esc(s.titulo || (lado === 'antes' ? 'Antes' : 'Depois'))}</h4><p>${esc(s.texto)}</p>${ouvir(s.texto)}</div>${listaPecas(s.pecas || [], mud, lado === 'antes' ? 'vai mudar' : 'mudou')}</div></div>`;
      ligaPecas(el, s.pecas || [], $(el, '.ce-t'));
    }
    el.addEventListener('click', e => { const b = e.target.closest('[data-ci]'); if(b){ ci = +b.dataset.ci; lado = 'antes'; draw(); return; } const l = e.target.closest('[data-lado]'); if(l){ lado = l.dataset.lado; draw(); return; }
      if(e.target.closest('[data-traco]')){ const s = $(el, '.ce-svg'); if(s) s.classList.toggle('traco'); } });
    draw();
  }

  // ------------------------------------------------------------ 14. linha do tempo que se percorre
  function linha(el, m){
    const L = D().l || {s: {}}, ERAS = m.eras || [];
    const sec = Object.keys(L.s).map(Number).sort((a, b) => a - b), mx = Math.max(1, ...sec.map(s => L.s[s][0]));
    const nomeSec = s => s < 0 ? `${-s}.º milénio a.C.` : `século ${rom(s)}`;
    function rom(n){ const r = [[1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'], [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'], [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']]; let o = ''; for(const [v, s] of r) while(n >= v){ o += s; n -= v; } return o; }
    const marcos = (m.marcos || []).slice().sort((a, b) => a.ano - b.ano);
    let html = '<div class="ce-linha">';
    ERAS.forEach((e, ei) => {
      const c = CORES[ei % CORES.length];
      html += `<div class="ce-era" style="--c:${c}"><h4>${esc(e.nome)}</h4><div class="anos">${e.de < 0 ? -e.de + ' a.C.' : e.de} a ${e.ate < 0 ? -e.ate + ' a.C.' : e.ate}</div><p style="margin:4px 0;font-size:15px">${esc(e.texto)}</p></div>`;
      // séculos desta era (altura proporcional aos anos: os séculos vazios ficam vazios)
      sec.filter(s => { const a = s < 0 ? s * 1000 : (s - 1) * 100; return a >= e.de && a < e.ate; }).forEach(s => {
        const [n, ex] = L.s[s];
        html += `<div class="ce-sec" style="--c:${c}"><span class="s">${nomeSec(s)}</span><span class="n" style="width:${Math.max(4, Math.sqrt(n / mx) * 160).toFixed(0)}px"></span>${n} locais${ex && ex.length ? ': ' + ex.map(x => `<a href="../#ponto=${x[1]},${x[2]},${encodeURIComponent(x[0])}">${esc(x[0])}</a>`).join(', ') : ''}</div>`;
      });
      marcos.filter(x => x.ano >= e.de && x.ano < e.ate).forEach(x => { html += `<div class="ce-marco"><b>${x.ano < 0 ? -x.ano + ' a.C.' : x.ano}</b> ${esc(x.texto)}</div>`; });
      const vazio = e.ate - e.de; if(vazio > 1500) html += `<div style="height:${Math.min(240, vazio / 40)}px;border-left:6px dotted ${c};margin-left:-4.5px" aria-hidden="true"></div>`;
    });
    el.innerHTML = html + '</div><p class="ce-nota">Os locais contam-se pelo ano de construção conhecido (Wikidata ou estimado pelo estilo). Toca num nome para o abrir no mapa.</p>';
  }

  // ------------------------------------------------------------ jogo de cada módulo
  function jogo(el, m){
    const J = (m.jogo || []).slice(); if(!J.length){ el.innerHTML = ''; return; }
    let i = 0, ok = 0;
    function draw(){
      if(i >= J.length){ el.innerHTML = `<p><b>Acertaste ${ok} de ${J.length}.</b> ${ok === J.length ? 'Em cheio! ⭐' : 'Boa! Já sabes mais do que sabias.'}</p><button type="button" class="ce-bt" data-rep>Jogar outra vez</button>`;
        if(ok === J.length){ try{ const s = JSON.parse(localStorage.getItem('dc_ce_est') || '{}'); s[m.id] = 1; localStorage.setItem('dc_ce_est', JSON.stringify(s)); }catch(x){} } return; }
      const q = J[i], ops = [q.certa].concat(q.erradas || []).sort(() => Math.random() - .5);
      el.innerHTML = `<p class="ce-nota">${i + 1} de ${J.length}</p><p><b>${esc(q.p)}</b></p>${ops.map(o => `<button type="button" class="op" data-op="${esc(o)}">${esc(o)}</button>`).join('')}<div class="pq"></div>`;
    }
    el.addEventListener('click', e => {
      if(e.target.closest('[data-rep]')){ i = 0; ok = 0; draw(); return; }
      const b = e.target.closest('[data-op]'); if(!b || b.disabled) return; const q = J[i], cert = b.dataset.op === q.certa;
      if(cert) ok++;
      $$(el, '.op').forEach(x => { x.disabled = true; x.classList.add(x.dataset.op === q.certa ? 'cert' : 'err'); });
      $(el, '.pq').innerHTML = `<p>${cert ? 'Certo! ' : 'Era «' + esc(q.certa) + '». '}${esc(q.porque || '')}</p><button type="button" class="ce-bt" data-seg>Seguinte ›</button>`;
    });
    el.addEventListener('click', e => { if(e.target.closest('[data-seg]')){ i++; draw(); } });
    draw();
  }

  // ------------------------------------------------------------ montar um módulo
  const MOTOR = {casa: regua, mesa: regua, seculo: regua, dia: relogio, mosteiro, viagem, mapa, sociedade: piramide, funcionava: fluxo, vida: fila, ano: roda, objetos: vitrine, antesdepois: antesDepois, linha};
  function montar(el, id){
    estilo(); const m = mod(id); if(!m){ el.innerHTML = ''; return; }
    el.classList.add('ce');
    el.innerHTML = `<div class="ce-corpo"></div>`;
    try{ MOTOR[id](el.firstElementChild, m); }catch(e){ el.firstElementChild.innerHTML = '<p class="ce-nota">Este esquema não abriu neste aparelho.</p>'; if(window.console) console.error(e); }
  }
  document.addEventListener('click', e => { const b = e.target.closest('.ce-ouv'); if(b) falar(b.dataset.fala, b);
    const im = e.target.closest('[data-imprime]'); if(im){ const c = im.closest('.ce-g') || im.parentNode.parentNode, sv = c && c.querySelector('.ce-svg'), sec = im.closest('section') || c; if(!sv) return;
      const tinha = sv.classList.contains('traco'); sv.classList.add('traco'); c.classList.add('ce-imp-on'); if(sec) sec.classList.add('ce-imp-sec'); document.body.classList.add('ce-imp');
      setTimeout(() => { window.print(); setTimeout(() => { if(!tinha) sv.classList.remove('traco'); c.classList.remove('ce-imp-on'); if(sec) sec.classList.remove('ce-imp-sec'); document.body.classList.remove('ce-imp'); }, 400); }, 50); } });

  // ------------------------------------------------------------ nas fichas e na Companhia de viagem
  const RX = {};
  function paraLocal(loc){
    const d = D(); if(!d || !loc) return [];
    const t = sem([loc.nome, loc.tipo, loc.cat].filter(Boolean).join(' '));
    return d.m.filter(m => { if(!m.aplica) return false; try{ RX[m.id] = RX[m.id] || new RegExp(m.aplica, 'i'); return RX[m.id].test(t); }catch(e){ return false; } });
  }
  function card(loc, base){
    estilo();
    const PR = ['mosteiro', 'seculo', 'antesdepois', 'viagem', 'casa', 'mesa', 'objetos', 'mapa', 'sociedade', 'funcionava', 'dia', 'vida', 'ano'];
    const L = paraLocal(loc).sort((a, b) => PR.indexOf(a.id) - PR.indexOf(b.id)).slice(0, 2); if(!L.length) return '';
    base = base == null ? '' : base;
    return L.map(m => `<a class="ce-cart" href="${base}comoera/#${m.id}"><b>Como era · ${esc(m.titulo)}</b><small>${esc((m.na_viagem && m.na_viagem[0] || m.subtitulo || '').replace(/\{nome\}/g, loc.nome || 'aqui'))}</small></a>`).join('');
  }
  function frase(loc){ const L = paraLocal(loc).filter(m => (m.na_viagem || []).length); if(!L.length) return ''; const m = L[Math.floor(Math.random() * L.length)], f = m.na_viagem; window.CE.ultimo = m; return f[Math.floor(Math.random() * f.length)].replace(/\{nome\}/g, loc.nome || 'aqui'); }

  window.CE = {montar, card, frase, paraLocal, tempos, fraseViagem, jogo: (el, id) => { estilo(); const m = mod(id); if(m) jogo(el, m); }, estilo, svgDes, calar};
})();
