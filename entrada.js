// De Caminho: os cartões da entrada «Revista» (18 nov 2026). Lê entrada-dados.js (ferramentas/entrada_dados.py).
// 25 nov 2026: entrada simplificada (três cartões, paragem de hoje com leitor em baixo, idas prontas, confiança); o que não tem sítio na entrada não faz nada.
// 21 nov 2026: entrada por momento (três portas), «Continuar» e três prateleiras; o resto está em «Tudo o que há» (rodapé). Nada aqui precisa do mapa nem do locais.js.
(function () {
  if (typeof ENTRADA === 'undefined') return;
  var P = ENTRADA, d = document, $ = function (id) { return d.getElementById(id); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var th = function (f, w) { return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(f) + '?width=' + w; };
  var foto = function (f, w, alt) { return '<div class="efoto">' + (f ? '<img loading="lazy" decoding="async" src="' + th(f, w) + '" alt="" onerror="this.remove()">' : '') + '<span class="alt" aria-hidden="true">' + esc(alt) + '</span></div>'; };
  var n = function (x) { return Number(x).toLocaleString('pt-PT'); };
  var put = function (id, h) { var el = $(id); if (el) el.innerHTML = h; };
  var dia = Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5), H = P.hoje;

  // a paragem de hoje: muda todos os dias; «Ouvir» toca a voz gravada e mostra o leitor em baixo (25 nov 2026)
  var h = H[dia % H.length], eh = $('ehoje');
  if (eh && h) {
    var ico = function (i) { return '<svg class="ic"><use href="#i-' + i + '"/></svg>'; };
    eh.href = '#ponto=' + h.lat + ',' + h.lon + ',' + encodeURIComponent(h.n);
    eh.setAttribute('aria-label', 'A paragem de hoje: ' + h.n + ', ' + h.c);
    eh.innerHTML = foto(h.img, innerWidth < 761 ? 800 : 1200, h.n) + '<div class="t"><div class="k">A paragem de hoje · ' + esc(h.c) + '</div><h2>' + esc(h.n) + '</h2><p>' + esc(h.p) + '</p>' +
      '<span class="acts">' + (h.a ? '<button type="button" class="ebtn" data-ouvir>' + ico('ouvir') + ' Ouvir a história</button>' : '') + '<span class="ebtn sec">' + ico('mapa') + ' Ver no mapa</span></span></div>';
    var au = null, b = eh.querySelector('[data-ouvir]'), bar = $('eaudio'), bb = $('eaub');
    var estado = function () {
      var toca = au && !au.paused;
      if (b) b.innerHTML = ico(toca ? 'pausa' : 'ouvir') + (toca ? ' Pausa' : ' Ouvir a história');
      if (bar) { bar.classList.toggle('pausa', !toca); bb.innerHTML = ico(toca ? 'pausa' : 'play'); bb.setAttribute('aria-label', toca ? 'Pausa' : 'Continuar'); }
    };
    var alternar = function () {
      if (au && !au.paused) { au.pause(); return; }
      if (!au) { au = new Audio('audio/' + h.q + '.mp3'); au.onplay = au.onpause = estado; au.onended = function () { if (bar) bar.hidden = true; estado(); }; }
      if (bar) { $('eaun').textContent = h.n; bar.hidden = false; }
      au.play().catch(function () { if (b) b.textContent = 'Sem som agora'; if (bar) bar.hidden = true; });
    };
    if (b) b.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); alternar(); });
    if (bb) bb.addEventListener('click', alternar);
    var bx = $('eaux'); if (bx) bx.addEventListener('click', function () { if (au) { au.pause(); au.currentTime = 0; } bar.hidden = true; });
  }
  put('envoz', n(P.n.voz));

  var endia = $('endia'); if (endia) try { endia.textContent = 'Hoje, ' + new Date().toLocaleDateString('pt-PT', { day: 'numeric', month: 'long' }); } catch (e) {}
  // três portas (21 nov 2026): pergunta-se o momento, não quem és. Telemóvel abre em «Estou aqui», PC em «Vou a caminho»; lembra a última.
  var portas = d.querySelectorAll('[data-porta]'), tabs = d.querySelectorAll('.eportas [data-porta]'), secs = d.querySelectorAll('#entrada [data-portas]');
  function porta(id, guardar) {
    portas.forEach(function (b) {
      var on = b.dataset.porta === id; b.setAttribute('aria-selected', on ? 'true' : 'false');
      if (b.closest('.eportas')) b.tabIndex = on ? 0 : -1;
      var pn = $('epn-' + b.dataset.porta); if (pn && on) pn.hidden = false; else if (pn) pn.hidden = true;
    });
    // o resto da página muda com a porta; a paragem de hoje e «Continuar» ficam sempre
    secs.forEach(function (x) { x.classList.toggle('fora', x.dataset.portas.split(' ').indexOf(id) < 0); });
    if (guardar) try { localStorage.setItem('dc_porta', id); localStorage.setItem('dc_porta_t', Date.now()); } catch (e) {}
    var nm = $('emom'); if (nm && guardar) nm.hidden = true;
  }
  if (portas.length) {
    var ini = null; try { ini = localStorage.getItem('dc_porta'); } catch (e) {}
    if (!/^(ir|aqui|casa)$/.test(ini || '')) ini = matchMedia('(min-width:761px)').matches ? 'ir' : 'aqui';
    porta(ini);
    portas.forEach(function (b) {
      b.addEventListener('click', function () {
        porta(b.dataset.porta, true);
        if (b.closest('.ebarra')) { var E = $('entrada'), t = d.querySelector('.eportas'); if (E && t) E.scrollTo({ top: Math.max(0, t.offsetTop - 80), behavior: 'smooth' }); }
      });
    });
    tabs.forEach(function (b, i) {
      b.addEventListener('keydown', function (e) {
        var k = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!k) return;
        var nb = tabs[(i + k + tabs.length) % tabs.length]; porta(nb.dataset.porta, true); nb.focus(); e.preventDefault();
      });
    });
    window.dcPorta = function (id, guardar) { porta(id, guardar !== false); };
  }

  // Quem volta vê o que é seu, no topo (25 nov 2026): continuar a última ida, os sítios que quer ver e o passaporte. Só com o que está neste aparelho.
  (function () {
    var el = $('evolta'); if (!el) return;
    var ler = function (k, v) { try { var x = JSON.parse(localStorage.getItem(k)); return x == null ? v : x; } catch (e) { return v; } };
    var h = '', ci = ler('dc_continuar', null), qv = (ler('dc_querover', []) || []).length, vis = ler('dc_known', []).length, sel = Object.keys(ler('dc_selos', {}) || {}).length;
    if (ci && ci.la && ci.lb && Date.now() - ci.t < 60 * 864e5)
      h += '<a href="#ida=' + encodeURIComponent(ci.la) + ';' + encodeURIComponent(ci.lb) + ';' + (ci.f || 2) + '" data-ida><small>Continuar onde ficaste</small><b>' + esc(ci.la) + ' → ' + esc(ci.lb) + '</b></a>';
    if (qv) h += '<a href="caderno/#querover"><small>Quero ver</small><b>' + n(qv) + (qv === 1 ? ' sítio guardado' : ' sítios guardados') + '</b></a>';
    if (vis || sel) h += '<a href="passaporte/"><small>O teu passaporte</small><b>' + n(vis) + (vis === 1 ? ' sítio' : ' sítios') + (sel ? ' · ' + n(sel) + (sel === 1 ? ' selo' : ' selos') : '') + '</b></a>';
    if (!h) return;
    el.innerHTML = h; el.hidden = false;
    // #ida= abre a ida no mapa: o index.html lê o endereço ao carregar; aqui basta recarregar com ele
    var li = el.querySelector('[data-ida]'); if (li) li.addEventListener('click', function (e) { e.preventDefault(); location.hash = li.getAttribute('href'); location.reload(); });
  })();

  // «Desde a tua última visita» e «Este fim de semana» (24 nov 2026): compara os números do site com os da última visita, guardados só neste aparelho
  (function () {
    var el = $('econt'); if (!el || !P.n) return;
    var ant = null; try { ant = JSON.parse(localStorage.getItem('dc_ultima') || 'null'); } catch (e) {}
    try { localStorage.setItem('dc_ultima', JSON.stringify({ t: Date.now(), n: P.n })); } catch (e) {}
    var bits = [], NOMES = { locais: ['sítio novo no mapa', 'sítios novos no mapa'], porque: ['«porquê parar» novo', '«porquê parar» novos'], voz: ['história nova em voz', 'histórias novas em voz'],
      lendas: ['lenda nova', 'lendas novas'], produtos: ['produto da terra novo', 'produtos da terra novos'], palavras: ['palavra nova', 'palavras novas'], esquemas: ['esquema novo', 'esquemas novos'] };
    if (ant && ant.n && Date.now() - ant.t > 2 * 864e5) for (var k in NOMES) { var dlt = (P.n[k] || 0) - (ant.n[k] || 0); if (dlt > 0) bits.push(n(dlt) + ' ' + NOMES[k][dlt === 1 ? 0 : 1]); }
    var dw = new Date().getDay(), fds = dw >= 4 || dw === 0;
    if (!bits.length && !fds) return;
    var box = d.createElement('div'); box.className = 'enov';
    box.innerHTML = (bits.length ? '<p><b>Desde a tua última visita:</b> ' + esc(bits.slice(0, 3).join(', ')) + '.</p>' : '') +
      (fds ? '<p><a href="fim-de-semana/">📅 Este fim de semana: feiras, mercados e festas perto de ti →</a></p>' : '');
    el.parentNode.insertBefore(box, el.nextSibling);
    var st = d.createElement('style'); st.textContent = '.enov{margin-top:14px;padding:12px 18px;border-radius:8px;background:var(--soft);font-size:15px}.enov p{margin:4px 0}';
    d.head.appendChild(st);
  })();

  // hoje no De Caminho: quatro coisas por dia
  var q = H[(dia + 5) % H.length], l = P.lendas[dia % P.lendas.length], pa = P.palavras[dia % P.palavras.length], sa = P.santos[dia % P.santos.length];
  // jogos de hoje: cartões com imagem; os desenhos (palavras.js, ler.js) chegam depois e substituem a letra
  var img = function (f, w, cl) { return f ? '<img loading="lazy" decoding="async" src="' + th(f, w) + '" alt=""' + (cl ? ' class="' + cl + '"' : '') + ' onerror="this.remove()">' : ''; };
  var ini = function (t) { return '<span class="ini">' + esc(String(t).replace(/^(São|Santo|Santa|Senhora d[aoe]s?|Nossa Senhora d[aoe]s?)\s+/i, '').charAt(0)) + '</span>'; };
  var tile = function (href, mid, media, k, t, sub) { return '<a class="etl" href="' + href + '"><span class="em" data-mid="' + mid + '" aria-hidden="true">' + media + '</span><span class="k">' + esc(k) + '</span><b>' + esc(t) + '</b><small>' + esc(sub) + '</small></a>'; };
  put('edia',
    tile('dia/', 'onde', img(q.img, 600, 'zoom') + '<span class="q">?</span>', 'Onde é isto?', 'Adivinha o concelho', 'Uma fotografia, poucas tentativas') +
    tile('palavras/', 'palavra', ini(pa.t), 'Palavra do dia', pa.t, pa.r.length > 70 ? pa.r.slice(0, 68) + '…' : pa.r) +
    tile('palavras/#jogo', 'santo', ini(sa.n), 'Quem é este santo?', sa.v.length > 60 ? sa.v.slice(0, 58) + '…' : sa.v, 'Pista: ' + sa.pr) +
    tile('lendas/', 'lenda', '<i>🐉</i>', 'Lenda do dia', l.t, (l.r.slice(0, 60)) + '…'));
  var se = P.series[dia % P.series.length], tm = function (u) { return (P.temas || []).filter(function (t) { return t.u === u; })[0]; };
  var mid = function (k, h) { d.querySelectorAll('[data-mid="' + k + '"]').forEach(function (x) { if (h) x.innerHTML = h; }); };
  mid('series', img(se.img, 600)); var sb = d.querySelector('[data-mid="series"]'); if (sb && sb.parentNode.querySelector('small')) sb.parentNode.querySelector('small').textContent = se.t + (se.n ? ', ' + n(se.n) + ' no país' : '');
  mid('ruas', img((tm('ruas/') || {}).img, 600)); mid('paragens', img((tm('paragens/') || {}).img, 600));
  mid('ensaio', '<svg viewBox="0 0 160 90"><path d="M18 70 C50 66 46 30 80 34 S118 18 142 20" fill="none" stroke="var(--acc)" stroke-width="3" stroke-dasharray="6 5" stroke-linecap="round"/><circle cx="18" cy="70" r="6" fill="var(--ink)"/><circle cx="80" cy="34" r="5" fill="var(--acc2)"/><circle cx="142" cy="20" r="6" fill="var(--ink)"/></svg>');
  mid('concelhos', '<svg viewBox="0 0 120 200"><path d="M60 6c12 3 26 6 34 15 4 20-4 35 0 54 3 18 15 30 8 49-5 15-20 20-29 38-17-3-31-4-41-16 3-19-7-30-4-47 3-20-3-35 4-55 7-18 15-31 28-38z" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><path d="M44 40l14-4 6 12-12 8zM52 96l14-2 4 14-14 4zM34 150l14 0 2 12-14 2z" fill="var(--acc)"/></svg>');
  // portas «Vou a caminho» e «Estou aqui»: fotografias das cidades e dos temas, desenhos simples onde não há foto
  d.querySelectorAll('[data-mid^="c:"],[data-mid^="t:"]').forEach(function (x) {
    var k = x.dataset.mid, f = k.charAt(0) === 'c' ? (P.cidades.filter(function (c) { return c.n === k.slice(2); })[0] || {}).img : (tm(k.slice(2)) || {}).img;
    if (f) x.innerHTML = img(f, x.classList.contains('ef') ? 480 : 600);
  });
  var sv = function (b) { return '<svg viewBox="0 0 160 90" fill="none" stroke-linecap="round" stroke-linejoin="round">' + b + '</svg>'; };
  mid('gps', sv('<path d="M60 86 L76 10 M100 86 L84 10" stroke="var(--ink)" stroke-width="2.5"/><path d="M80 80v-8M80 60v-8M80 40v-6M80 24v-4" stroke="var(--acc)" stroke-width="2.5"/><path d="M112 30a10 10 0 0 1 0 16M120 24a20 20 0 0 1 0 28" stroke="var(--acc2)" stroke-width="2.5"/><circle cx="80" cy="12" r="5" fill="var(--acc)" stroke="none"/>'));
  mid('radio', sv('<rect x="44" y="34" width="72" height="44" rx="6" stroke="var(--ink)" stroke-width="2.5"/><circle cx="66" cy="56" r="11" stroke="var(--acc)" stroke-width="2.5"/><path d="M90 48h16M90 56h16M90 64h10M58 34l40-22" stroke="var(--ink)" stroke-width="2.5"/><path d="M118 16a14 14 0 0 1 8 12M124 8a24 24 0 0 1 12 20" stroke="var(--acc2)" stroke-width="2.5"/>'));
  mid('sabado', sv('<circle cx="80" cy="44" r="14" fill="var(--acc)" stroke="none"/><path d="M80 18v-8M80 78v-6M54 44h-8M114 44h-8M62 26l-6-6M98 26l6-6" stroke="var(--acc)" stroke-width="2.5"/><path d="M10 84c30-18 50-18 70-6s46 10 70-4" stroke="var(--acc2)" stroke-width="3"/>'));
  mid('daterra', sv('<path d="M58 30h44v6c8 6 10 14 10 22 0 14-10 24-32 24S48 72 48 58c0-8 2-16 10-22z" fill="var(--card)" stroke="var(--ink)" stroke-width="2.5"/><path d="M54 22h52v8H54z" fill="var(--acc)" stroke="var(--ink)" stroke-width="2.5"/><path d="M62 54h36M66 64h28" stroke="var(--acc2)" stroke-width="2.5"/>'));
  function desenhos() {
    if (typeof PALAVRAS === 'undefined') return;
    var W = PALAVRAS, ic = function (k) { return W.i && W.i[k] ? '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">' + W.i[k] + '</svg>' : ''; };
    var esq = function (id) { var e = (W.e || []).filter(function (x) { return x[0] === id; })[0]; return e && e[7] ? '<svg viewBox="' + e[6] + '">' + e[7] + '</svg>' : ''; };
    var w = (W.p || []).filter(function (x) { return x[1] === pa.t; })[0]; if (w && w[5] && w[5].length) mid('palavra', esq(w[5][0]));
    var s = (W.s || []).filter(function (x) { return x[1] === sa.n; })[0];
    if (s) mid('santo', s[10] && s[10].length ? img(s[10][0][0], 500) : ic((s[3] || [])[0]));
    mid('lenda', ic('dragao')); mid('lendas', ic('dragao'));
    mid('estilo', esq('manuelina'));
    if (typeof LER !== 'undefined' && LER.doDia) { try { var e = LER.doDia(); if (e) { mid('ler', esq(e[0])); var lb = d.querySelector('[data-mid="ler"]'); if (lb) lb.parentNode.querySelector('small').textContent = 'Hoje: ' + e[1].replace(/^Ler (um|uma|o|a) /, ''); } } catch (er) {} }
  }
  desenhos(); d.addEventListener('dc:palavras', desenhos);

  put('eseries', P.series.map(function (s) { return '<a class="ecf" href="series/' + (s.id ? s.id + '/' : '') + '">' + foto(s.img, 600, s.t) + '<b>' + esc(s.t) + '</b><small>' + (s.n ? n(s.n) + ' no país' : 'Série') + '</small></a>'; }).join(''));
  put('eesq', P.esquemas.map(function (e) { return '<a href="ler/#' + esc(e.id) + '">' + esc(e.t) + '</a>'; }).join('') + '<a href="ler/">e mais ' + (P.n.esquemas - P.esquemas.length) + '…</a>');
  put('ecidades', '<button type="button" class="etl" data-modo="pe"><span class="em" aria-hidden="true"><i>🚶</i></span><b>Passeio aqui</b><small>1 a 3 horas, onde estás</small></button>' + P.cidades.slice(0, 3).map(function (c) { return '<button type="button" class="etl" data-epe="' + esc(c.n) + '"><span class="em" aria-hidden="true">' + img(c.img, 600) + '</span><b>' + esc(c.n) + '</b><small>Passeio a pé de 2 horas</small></button>'; }).join(''));
  put('elendas', P.lendas.slice(0, 5).map(function (x) { return '<a class="eld" href="lendas/"><h3>' + esc(x.t) + '</h3><p>' + esc(x.r) + (x.r.length >= 260 ? '…' : '') + '</p><small>' + esc(x.f) + '</small></a>'; }).join(''));
  put('eterra', P.produtos.map(function (x) { return '<a class="ept" href="da-terra/"><span class="selo">' + esc(x.s) + '</span><b>' + esc(x.n) + '</b><small>' + esc(x.c) + '</small></a>'; }).join(''));
  put('etemas', (P.temas || []).map(function (t) { return '<a class="ecf" href="' + esc(t.u) + '">' + foto(t.img, 600, t.t) + '<b>' + esc(t.t) + '</b><small>' + esc(t.d) + '</small></a>'; }).join(''));

  // rodapé: o site inteiro, a partir do menu comum (menu.js chega no fim da página)
  function rodape() {
    var G = window.DCMENU && window.DCMENU.grupos; if (!G) return false;
    put('esite', G.map(function (g) {
      return '<div><h4>' + esc(g.t) + '</h4>' + g.itens.map(function (x) { return '<a href="' + esc(x[1]) + '">' + esc(x[0]) + '</a>'; }).join('') + '</div>';
    }).join(''));
    return true;
  }
  if (!rodape()) window.addEventListener('load', rodape);
})();
