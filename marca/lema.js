// De Caminho: o lema «Aproveita cada ida.» ocupa a largura do nome, do D ao o.
// Mede no próprio browser (a letra muda de aparelho para aparelho) e espalha a diferença
// por igual entre todas as letras, em vez de a pôr só entre as palavras.
(function () {
  function acertar(b) {
    var h = b.querySelector('h1'), s = b.querySelector('small');
    if (!h || !s) return;
    var r = document.createRange();
    r.selectNodeContents(h); var hw = r.getBoundingClientRect().width;
    s.style.letterSpacing = '0px'; s.style.marginRight = '0px';
    r.selectNodeContents(s); var sw = r.getBoundingClientRect().width;
    var n = s.textContent.length;
    if (!hw || !sw || n < 2) return;
    var ls = (hw - sw) / (n - 1);
    if (ls < -1 || ls > 4) return;
    s.style.letterSpacing = ls.toFixed(3) + 'px';
    s.style.marginRight = (-ls).toFixed(3) + 'px'; // o espaço depois da última letra não conta
  }
  function tudo() { document.querySelectorAll('.brand').forEach(acertar); }
  tudo();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(tudo);
  if (window.ResizeObserver) {
    var ro = new ResizeObserver(tudo);
    document.querySelectorAll('.brand h1').forEach(function (h) { ro.observe(h); });
  }
})();

// Menu comum (17 nov 2026): todas as páginas já carregam este ficheiro, por isso é ele que traz o menu.js, da raiz do site.
(function () {
  var me = document.currentScript && document.currentScript.src;
  if (!me || window.DCMENU || document.querySelector('script[src*="menu.js"]')) return;
  var s = document.createElement('script'); s.src = me.replace(/marca\/lema\.js(\?.*)?$/, 'menu.js?v=8'); s.async = false; document.body.appendChild(s);
})();

// Filas de botões (22 nov 2026): passam à linha ou deslizam com a borda a desvanecer, em vez de um botão cortado. Ver filas.js.
(function () {
  var me = document.currentScript && document.currentScript.src;
  if (!me || window.DCFILAS || document.querySelector('script[src*="filas.js"]')) return;
  var s = document.createElement('script'); s.src = me.replace(/marca\/lema\.js(\?.*)?$/, 'filas.js?v=1'); s.async = false; document.body.appendChild(s);
})();

// Convite para pôr o site no ecrã do telemóvel como app (24 nov 2026): à 2.ª visita ou depois de guardar no Caderno. Ver instalar.js.
(function () {
  var me = document.currentScript && document.currentScript.src;
  if (!me || window.DCINSTALAR || document.querySelector('script[src*="instalar.js"]')) return;
  var s = document.createElement('script'); s.src = me.replace(/marca\/lema\.js(\?.*)?$/, 'instalar.js?v=1'); s.async = false; document.body.appendChild(s);
})();
