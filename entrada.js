// De Caminho: os cartões da entrada «Revista» (18 nov 2026). Lê entrada-dados.js (ferramentas/entrada_dados.py).
// Tudo o que o site tem fica à vista, com fotografias reais do Wikimedia Commons; nada aqui precisa do mapa nem do locais.js.
(function () {
  if (typeof ENTRADA === 'undefined') return;
  var P = ENTRADA, d = document, $ = function (id) { return d.getElementById(id); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var th = function (f, w) { return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(f) + '?width=' + w; };
  var foto = function (f, w, alt) { return '<div class="efoto">' + (f ? '<img loading="lazy" decoding="async" src="' + th(f, w) + '" alt="" onerror="this.remove()">' : '') + '<span class="alt" aria-hidden="true">' + esc(alt) + '</span></div>'; };
  var n = function (x) { return Number(x).toLocaleString('pt-PT'); };
  var put = function (id, h) { var el = $(id); if (el) el.innerHTML = h; };
  var dia = Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5), H = P.hoje;

  // a paragem de hoje: muda todos os dias; «Ouvir» toca a voz gravada
  var h = H[dia % H.length], eh = $('ehoje');
  if (eh && h) {
    eh.href = '#ponto=' + h.lat + ',' + h.lon + ',' + encodeURIComponent(h.n);
    eh.setAttribute('aria-label', 'A paragem de hoje: ' + h.n + ', ' + h.c);
    eh.innerHTML = foto(h.img, 1600, h.n) + '<div class="t"><div class="k">A paragem de hoje · ' + esc(h.c) + '</div><h2>' + esc(h.n) + '</h2><p>' + esc(h.p) + '</p>' +
      '<span class="acts">' + (h.a ? '<button type="button" class="ebtn" data-ouvir>▶ Ouvir a história</button>' : '') + '<span class="ebtn sec">Ver no mapa</span></span></div>';
    var au = null, b = eh.querySelector('[data-ouvir]');
    if (b) b.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      if (au && !au.paused) { au.pause(); b.textContent = '▶ Ouvir a história'; return; }
      au = au || new Audio('audio/' + h.q + '.mp3'); au.onended = function () { b.textContent = '▶ Ouvir a história'; };
      au.play().then(function () { b.textContent = '❚❚ Pausa'; }).catch(function () { b.textContent = 'Sem som agora'; });
    });
  }
  put('envoz', n(P.n.voz));

  // hoje no De Caminho: quatro coisas por dia
  var q = H[(dia + 5) % H.length], l = P.lendas[dia % P.lendas.length], pa = P.palavras[dia % P.palavras.length], sa = P.santos[dia % P.santos.length];
  put('edia',
    '<a class="ecd fq" href="dia/">' + foto(q.img, 700, '') + '<div class="t"><div class="k">Onde é isto?</div><h3>Adivinha o concelho</h3><p>Uma fotografia, poucas tentativas. Quanto mais perto, mais pontos.</p></div></a>' +
    '<a class="ecd" href="palavras/"><div class="k">Palavra do dia</div><h3>' + esc(pa.t) + '</h3><p>' + esc(pa.r) + '</p><em>Mais ' + n(P.n.palavras - 1) + ' palavras →</em></a>' +
    '<a class="ecd" href="palavras/#jogo"><div class="k">Quem é este santo?</div><h3>' + esc(sa.v) + '</h3><p>Pista: ' + esc(sa.pr) + '. Festa a ' + esc(sa.d) + '.</p><em>Ver a resposta →</em></a>' +
    '<a class="ecd" href="lendas/"><div class="k">Lenda do dia</div><h3>' + esc(l.t) + '</h3><p>' + esc(l.r.slice(0, 150)) + '…</p><em>Ler a lenda →</em></a>');

  put('eseries', P.series.map(function (s) { return '<a class="ecf" href="series/' + (s.id ? s.id + '/' : '') + '">' + foto(s.img, 600, s.t) + '<b>' + esc(s.t) + '</b><small>' + (s.n ? n(s.n) + ' no país' : 'Série') + '</small></a>'; }).join(''));
  put('eesq', P.esquemas.map(function (e) { return '<a href="ler/#' + esc(e.id) + '">' + esc(e.t) + '</a>'; }).join('') + '<a href="ler/">e mais ' + (P.n.esquemas - P.esquemas.length) + '…</a>');
  put('ecidades', P.cidades.map(function (c) { return '<button type="button" class="ecf" data-epe="' + esc(c.n) + '">' + foto(c.img, 600, c.n) + '<b>' + esc(c.n) + '</b><small>Passeio a pé de 2 horas</small></button>'; }).join(''));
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
