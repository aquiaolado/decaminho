// «Quero ver» (24 nov 2026, estratégia de crescimento, bloco 9, proposta R3): a lista de sítios para ir um dia,
// separada do favorito (um por concelho). Guarda-se só neste aparelho (localStorage dc_querover); nada sai dele
// a não ser que a pessoa toque em «Partilhar a lista», que abre a página leve r/ com as paragens.
// Carregado por marca/lema.js em todas as páginas. Botões: qualquer elemento com data-quero="Q123|S456" (e data-quero-n,
// data-quero-z, data-quero-la, data-quero-lo) alterna o sítio na lista. No index.html, DCQUERO.botao(m) faz o botão da ficha
// e DCQUERO.perto(lat, lon) avisa com o GPS ligado quando um sítio da lista fica a menos de 3 km (uma vez por dia e por sítio).
(function () {
  if (window.DCQUERO) return;
  var K = 'dc_querover', MAX = 300;
  var me = document.currentScript && document.currentScript.src || '';
  var B = me.replace(/querover\.js(\?.*)?$/, '');
  function lista() { try { var v = JSON.parse(localStorage.getItem(K) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  function grava(l) { try { localStorage.setItem(K, JSON.stringify(l.slice(0, MAX))); } catch (e) {} }
  function tem(c) { return !!c && lista().some(function (x) { return x.c === c; }); }
  function alterna(o) {
    if (!o || !/^(Q\d{1,12}|S\d{1,8})$/.test(o.c || '')) return false;
    var l = lista(), i = -1;
    for (var j = 0; j < l.length; j++) if (l[j].c === o.c) i = j;
    if (i >= 0) { l.splice(i, 1); grava(l); return false; }
    l.unshift({ c: o.c, n: String(o.n || '').slice(0, 120), z: String(o.z || '').slice(0, 60), la: +o.la || 0, lo: +o.lo || 0, t: new Date().toISOString().slice(0, 10) });
    grava(l); return true;
  }
  function tira(c) { grava(lista().filter(function (x) { return x.c !== c; })); }
  var cod = function (m) { return m && m.qid && /^Q\d+$/.test(m.qid) ? m.qid : (m && m.sipa && /^\d+$/.test(m.sipa) ? 'S' + m.sipa : ''); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  function rotulo(sim) { return sim ? '✓ Na tua lista «Quero ver»' : '＋ Quero ver'; }
  function botao(m) {
    var c = cod(m); if (!c) return '';
    var nome = typeof nomeVis === 'function' ? nomeVis(m) : m.nome;
    return '<p class="dcq-p"><button type="button" class="dcq" data-quero="' + c + '" data-quero-n="' + esc(nome) + '" data-quero-z="' + esc(m.conc || '') +
      '" data-quero-la="' + m.lat + '" data-quero-lo="' + m.lon + '" aria-pressed="' + tem(c) + '">' + rotulo(tem(c)) + '</button>' +
      '<span class="dcq-n">Guarda para ir um dia. A lista está no <a href="' + B + 'caderno/#querover">teu Caderno</a>.</span></p>';
  }
  // endereço da página leve com a lista toda (no máximo 30 paragens, o limite do r/)
  function url(l) {
    l = l || lista();
    var q = new URLSearchParams();
    q.set('t', 'Quero ver'); q.set('d', 'Os sítios que quero ver no caminho: ' + l.slice(0, 3).map(function (x) { return x.n; }).join(', ') + (l.length > 3 ? ' e mais.' : '.'));
    q.set('s', l.slice(0, 30).map(function (x) { return x.c; }).join('.')); q.set('p', 'r');
    return 'https://decaminho.pt/r/?' + q.toString();
  }
  // aviso com o GPS ligado: a menos de 3 km de um sítio da lista, uma vez por dia
  var avisados = {};
  function perto(la, lo) {
    var l = lista(), hoje = new Date().toISOString().slice(0, 10);
    for (var i = 0; i < l.length; i++) {
      var x = l[i]; if (!x.la || avisados[x.c] === hoje) continue;
      var dy = (x.la - la) * 111, dx = (x.lo - lo) * 111 * Math.cos(la * Math.PI / 180);
      if (dx * dx + dy * dy < 9) { avisados[x.c] = hoje; return x; }
    }
    return null;
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-quero]'); if (!b) return;
    e.preventDefault();
    var sim = alterna({ c: b.dataset.quero, n: b.dataset.queroN, z: b.dataset.queroZ, la: b.dataset.queroLa, lo: b.dataset.queroLo });
    document.querySelectorAll('[data-quero="' + b.dataset.quero + '"]').forEach(function (x) { x.setAttribute('aria-pressed', sim); if (x.classList.contains('dcq')) x.textContent = rotulo(sim); });
    if (typeof toast === 'function') toast(sim ? 'Guardado em «Quero ver». Avisamos quando passares perto.' : 'Saiu da lista «Quero ver».');
  });
  var css = document.createElement('style');
  css.textContent = '.dcq-p{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:10px 0}.dcq{font:600 14px Inter,sans-serif;min-height:40px;padding:0 14px;border-radius:999px;border:1.5px solid var(--acc,#7a2e1f);background:var(--card,#fff);color:var(--acc,#7a2e1f);cursor:pointer}' +
    '.dcq[aria-pressed=true]{background:var(--acc,#7a2e1f);color:var(--on,#fff)}.dcq-n{font-size:13px;color:var(--mut,#666)}';
  (document.head || document.documentElement).appendChild(css);
  window.DCQUERO = { lista: lista, tem: tem, alterna: alterna, tira: tira, botao: botao, url: url, perto: perto, cod: cod };
})();
