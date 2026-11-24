// Cartão de promessa e «Daqui segue» (24 nov 2026, estratégia de crescimento, frente 4).
// Promessa (topo da ficha): quanto tempo pede, que nível (Essencial / Vale o desvio / Se passares) e o que a torna especial.
// Daqui segue (fim da ficha): perto a pé, combina com este, continua por aqui e o que te falta. Tudo calculado no aparelho;
// o «o que te falta» lê os vistos (dc_known) deste aparelho e nada sai dele. Usa M, dist, nomeVis, porqueDe, scoreOf, KNOWN, key, esc, norm do index.html.
(function(){
  const nn = s => (typeof norm === 'function' ? norm(s || '') : String(s || '').toLowerCase());
  const TEMPOS = [  // [expressão no tipo ou nome, tempo]
    [/mosteiro|convento|\bse\b|catedral|basilica|palacio|paco\b/, '45 min por fora · 1h30 se entrares'],
    [/castelo|fortaleza|forte\b|cidadela|muralha|torre de menagem/, '30 a 45 min'],
    [/centro historico|nucleo|aldeia|bairro|vila |zona historica/, '1 a 2 h a pé'],
    [/museu|jardim|parque|mata\b|quinta/, 'cerca de 1 h'],
    [/anta|dolmen|castro|citania|villa|ruinas|arqueolog|necropole|menir|cromeleque|gravuras/, '20 a 30 min'],
    [/igreja|matriz|santuario|misericordia/, '15 min por fora · 30 se entrares'],
    [/capela|ermida|alminhas|cruzeiro|pelourinho|fonte|chafariz|padrao|marco|cruz\b|nicho|estatua|monumento a/, '5 a 10 min'],
    [/ponte|aqueduto|casa|solar|edificio|teatro|estacao|mercado|moinho/, '10 a 15 min']
  ];
  function tempo(m){ const t = nn(m.tipo + ' ' + m.nome); for(const [r, v] of TEMPOS) if(r.test(t)) return v; return 'cerca de 15 min'; }
  function rico(m){ return !!(porqueDe(m) || (typeof CONTOS !== 'undefined' && m.qid && CONTOS[m.qid]) || (typeof ARTIGOS !== 'undefined' && m.qid && ARTIGOS[m.qid])); }
  function nivel(m){
    const c = nn(m.classif);
    if(/mundial/.test(c) || (/monumento nacional/.test(c) && rico(m))) return ['ess', 'Essencial', 'vale a viagem'];
    if(/monumento nacional|interesse publico/.test(c) || (rico(m) && m.img)) return ['des', 'Vale o desvio', 'vale parar se passares perto'];
    return ['pas', 'Se passares', 'para quem gosta de ver tudo'];
  }
  const frase1 = t => { t = String(t || '').split(/(?<=[.!?])\s+/)[0] || ''; return t.length > 170 ? t.slice(0, 167).replace(/\s+\S*$/, '') + '…' : t; };
  function gancho(m){  // o começo de uma história, para dar vontade
    const c = typeof CONTOS !== 'undefined' && m.qid && CONTOS[m.qid];
    return c ? '«' + c[0] + '»' : frase1(porqueDe(m)) || (m.classif || '');
  }
  function promessa(m){
    if(!m || !m.nome) return '';
    const [k, n, d] = nivel(m), esp = frase1(porqueDe(m));
    return `<div class="prom prom-${k}"><div class="promt"><b>${esc(n)}</b> <span>${esc(d)}</span></div>
      <div class="promi"><span>⏱ ${esc(tempo(m))}</span>${esp ? `<span>✨ ${esc(esp)}</span>` : ''}</div></div>`;
  }
  const fam = m => (nn(m.tipo + ' ' + m.nome).match(/igreja|capela|castelo|mosteiro|convento|pelourinho|anta|castro|palacio|ponte|fonte|solar|casa|torre|cruzeiro|ermida|santuario|museu/) || [''])[0];
  function segue(m){
    if(!m || !m.nome || typeof M === 'undefined') return '';
    const perto = [], comb = [], f = fam(m);
    for(const x of M){
      if(x === m || !x.nome) continue;
      if(Math.abs(x.lat - m.lat) > .3 || Math.abs(x.lon - m.lon) > .4) continue;
      const d = dist(m.lat, m.lon, x.lat, x.lon), s = scoreOf(x) + (rico(x) ? 3 : 0);
      if(d < .9 && s > 2) perto.push({x, d, s});
      else if(f && d < 30 && fam(x) === f && s > 4) comb.push({x, d, s});
    }
    perto.sort((a, b) => b.s - a.s || a.d - b.d); comb.sort((a, b) => b.s - a.s || a.d - b.d);
    const p = perto[0], c = comb.find(o => !p || o.x !== p.x);
    const conc = m.conc || '', noC = M.filter(x => x.conc === conc && scoreOf(x) > 5), vistos = noC.filter(x => KNOWN.has(key(x))).length;
    const cart = [];
    const ln = (o, cab, extra) => `<button type="button" class="seg slnk" data-sv="${M.indexOf(o.x)}" data-seg="${cab}"><small>${extra}</small><b>${esc(nomeVis(o.x))}</b><span>${esc(gancho(o.x))}</span></button>`;
    if(p) cart.push(ln(p, 'perto', `Perto, a pé · ${Math.max(1, Math.round(p.d * 13))} min`));
    if(c) cart.push(ln(c, 'combina', `Combina com este · a ${c.d < 1 ? Math.round(c.d * 1000) + ' m' : Math.round(c.d) + ' km'}`));
    if(conc) cart.push(`<a class="seg" data-seg="continua" href="#pe=${encodeURIComponent(conc)};120"><small>Continua por aqui</small><b>Passear a pé em ${esc(conc)}</b><span>Um passeio de 2 horas que passa pelo melhor da terra, com a história de cada paragem.</span></a>`);
    if(conc && noC.length > 1) cart.push(`<a class="seg" data-seg="falta" href="terras/${encodeURIComponent(nn(conc).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''))}/"><small>O que te falta</small><b>${vistos ? `Já viste ${vistos} de ${noC.length} em ${esc(conc)}` : `${noC.length} sítios que valem a pena em ${esc(conc)}`}</b><span>${vistos ? 'Faltam ' + (noC.length - vistos) + '. Vê quais na página da terra.' : 'Marca como visto o que já conheces e vê o que te falta.'}</span></a>`);
    return cart.length ? `<div class="segue"><div class="lk">Daqui segue</div><div class="segg">${cart.join('')}</div></div>` : '';
  }
  // conta só totais de cada cartão tocado (indicador «passagem para a seguinte»)
  document.addEventListener('click', e => { const s = e.target.closest('[data-seg]'); if(s && typeof conta === 'function') conta('seg-' + s.dataset.seg); }, true);
  const css = document.createElement('style');
  css.textContent = `.prom{border:1px solid var(--line,#ddd);border-radius:12px;padding:10px 12px;margin:8px 0}.promt b{font-size:15px}.promt span{color:var(--mut,#666);font-size:13px}
.prom-ess{border-color:var(--acc,#7a2e1f)}.prom-ess .promt b{color:var(--acc,#7a2e1f)}.promi{display:flex;flex-direction:column;gap:4px;margin-top:6px;font-size:14px}
.segue{margin:14px 0}.segg{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin-top:6px}
.seg{display:flex;flex-direction:column;gap:2px;text-align:left;border:1px solid var(--line,#ddd);background:var(--card,#fff);color:inherit;border-radius:12px;padding:10px 12px;font:inherit;text-decoration:none;cursor:pointer;min-width:0}
.seg small{color:var(--mut,#666);font-size:12px;text-transform:uppercase;letter-spacing:.04em}.seg b{font-size:15px}.seg span{font-size:13.5px;color:var(--mut,#666)}.seg:hover{border-color:var(--acc,#7a2e1f)}`;
  document.head.appendChild(css);
  window.SEGUE = {promessa, segue, tempo, nivel};
})();
