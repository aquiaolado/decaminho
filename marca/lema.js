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
