// De Caminho: filas de botões que não cabem na largura (22 nov 2026, pedido do Paulo).
// Antes, uma fila que deslizava para o lado mostrava o último botão cortado à borda, sem sinal de que havia mais.
// Regra comum, para todas as páginas (o marca/lema.js traz este ficheiro):
//  - fila curta (cabe em 2 linhas no telemóvel, 3 no PC): passa à linha seguinte e fica toda à vista;
//  - fila comprida: continua a deslizar, mas com a borda a desvanecer do lado onde há mais
//    e, no PC, a roda do rato também a faz andar para o lado.
// Funciona sozinho: encontra qualquer elemento com overflow-x:auto que transborde, também os que aparecem depois de um toque.
(function () {
  if (window.DCFILAS) return; window.DCFILAS = 1;
  var PC = window.matchMedia && matchMedia('(hover:hover) and (pointer:fine)').matches;
  var st = document.createElement('style');
  st.textContent =
    '.dcf-quebra{flex-wrap:wrap!important;overflow-x:visible!important}' +
    '.dcf-quebra>*{flex-shrink:1;max-width:100%}' +
    '.dcf-desliza{--dcf-i:0px;--dcf-f:0px;-webkit-mask-image:linear-gradient(to right,transparent 0,#000 var(--dcf-i),#000 calc(100% - var(--dcf-f)),transparent 100%);mask-image:linear-gradient(to right,transparent 0,#000 var(--dcf-i),#000 calc(100% - var(--dcf-f)),transparent 100%);scroll-behavior:smooth}' +
    '.dcf-desliza.dcf-ini{--dcf-i:34px}.dcf-desliza.dcf-fim{--dcf-f:48px}';
  document.head.appendChild(st);

  function marca(el) {
    var max = el.scrollWidth - el.clientWidth;
    el.classList.toggle('dcf-ini', el.scrollLeft > 2);
    el.classList.toggle('dcf-fim', el.scrollLeft < max - 2);
  }
  function roda(e) {
    var el = e.currentTarget;
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY) || !e.deltaY) return;
    var max = el.scrollWidth - el.clientWidth;
    if ((e.deltaY > 0 && el.scrollLeft >= max - 1) || (e.deltaY < 0 && el.scrollLeft <= 0)) return; // no fim, deixa a página descer
    el.scrollLeft += e.deltaY; e.preventDefault();
  }
  function soBotoes(el) {
    // só se quebra uma fila de botões/ligações/etiquetas; carrosséis de cartões e tabelas continuam a deslizar
    var cs = getComputedStyle(el);
    if (cs.display.indexOf('flex') < 0 || cs.flexDirection.indexOf('row') < 0) return false;
    var k = el.children; if (!k.length) return false;
    for (var i = 0; i < k.length; i++) {
      var w = k[i].getBoundingClientRect().width;
      if (w > el.clientWidth * 0.6) return false;
      if (!/^(A|BUTTON|LABEL|SPAN|B|SMALL|INPUT)$/.test(k[i].tagName)) return false;
    }
    return true;
  }
  function trata(el) {
    if (el.classList.contains('dcf-quebra')) return;
    var cs = getComputedStyle(el);
    if (cs.overflowX !== 'auto' && cs.overflowX !== 'scroll') {
      if (el.classList.contains('dcf-desliza')) el.classList.remove('dcf-desliza', 'dcf-ini', 'dcf-fim');
      return;
    }
    var r = el.getBoundingClientRect();
    if (!r.width || r.height > innerHeight * 0.6) return; // painéis e janelas inteiras não são filas
    if (el.scrollWidth <= el.clientWidth + 2) { el.classList.remove('dcf-ini', 'dcf-fim'); return; }
    if (!el.classList.contains('dcf-desliza') && el.scrollWidth <= el.clientWidth * (PC ? 3 : 2) && soBotoes(el)) {
      el.classList.add('dcf-quebra'); return;
    }
    if (!el.classList.contains('dcf-desliza')) {
      el.classList.add('dcf-desliza');
      el.addEventListener('scroll', function () { marca(el); }, { passive: true });
      if (PC) el.addEventListener('wheel', roda, { passive: false });
    }
    marca(el);
  }
  var vez = 0;
  function varre() {
    clearTimeout(vez);
    vez = setTimeout(function () {
      vez = 0;
      var t = document.body.getElementsByTagName('*');
      for (var i = 0; i < t.length; i++) {
        var el = t[i];
        if (el.namespaceURI !== 'http://www.w3.org/1999/xhtml' || el.closest('.leaflet-container')) continue;
        if (el.scrollWidth > el.clientWidth + 2 || el.classList.contains('dcf-desliza')) trata(el);
      }
    }, 120);
  }
  if (document.readyState === 'complete') varre(); else addEventListener('load', varre);
  document.addEventListener('DOMContentLoaded', varre);
  addEventListener('resize', varre);
  // o conteúdo muda quase sempre depois de um toque (separadores, fichas, janelas)
  document.addEventListener('click', function () { varre(); setTimeout(varre, 600); }, true);
  addEventListener('hashchange', varre);
  // e quando uma página desenha mais conteúdo sozinha (ao descer, ao carregar dados); o mapa não conta
  if (window.MutationObserver) new MutationObserver(function (ms) {
    for (var i = 0; i < ms.length; i++) {
      var t = ms[i].target;
      if (ms[i].addedNodes.length && t.nodeType === 1 && !(t.closest && t.closest('.leaflet-container'))) { varre(); return; }
    }
  }).observe(document.body, { childList: true, subtree: true });
})();
