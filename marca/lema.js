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
  var s = document.createElement('script'); s.src = me.replace(/marca\/lema\.js(\?.*)?$/, 'menu.js?v=16'); s.async = false; document.body.appendChild(s);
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
  var s = document.createElement('script'); s.src = me.replace(/marca\/lema\.js(\?.*)?$/, 'instalar.js?v=2'); s.async = false; document.body.appendChild(s);
})();

// Lista «Quero ver» (24 nov 2026, bloco 9): sítios para ir um dia, só neste aparelho. Ver querover.js.
(function () {
  var me = document.currentScript && document.currentScript.src;
  if (!me || window.DCQUERO || document.querySelector('script[src*="querover.js"]')) return;
  var s = document.createElement('script'); s.src = me.replace(/marca\/lema\.js(\?.*)?$/, 'querover.js?v=1'); s.async = false; document.body.appendChild(s);
})();

// Chegadas por partilha (24 nov 2026, estratégia de crescimento): as ligações partilhadas levam ?p= (f: «Fui ali», r: roteiro,
// s: selo, c: postal, q: autocolante QR, k: cartaz e «Prove aqui» do kit). Soma 1 a «chega-<p>» no contar.php (só totais, sem cookies nem identificadores)
// e tira o ?p= do endereço, para não contar outra vez nem passar adiante se a pessoa partilhar de novo.
(function () {
  try {
    var m = location.search.match(/[?&]p=([a-z])(?:&|$)/);
    if (!m || 'frscqk'.indexOf(m[1]) < 0) return;
    var me = document.currentScript && document.currentScript.src;
    if (me && location.protocol === 'https:' && localStorage.getItem('dc_nao_contar') !== '1') {
      var u = me.replace(/marca\/lema\.js(\?.*)?$/, 'contar.php?e=chega-' + m[1]);
      if (!(navigator.sendBeacon && navigator.sendBeacon(u))) fetch(u, { method: 'POST', keepalive: true });
    }
    var q = location.search.replace(/([?&])p=[a-z](&|$)/, function (x, a, b) { return b ? a : ''; }).replace(/^&/, '?');
    history.replaceState(history.state, '', location.pathname + (q === '?' ? '' : q) + location.hash);
  } catch (e) {}
})();

// Contagem semanal de regresso (1 dez 2026, aprovada pelo Paulo): uma vez por semana, um só número sem identificador:
// «regresso-1» (1.ª semana em que este aparelho aparece), «regresso-2» (2.ª a 4.ª) ou «regresso-5» (5.ª ou mais). A lista das semanas
// fica só no aparelho (dc_semanas) e nunca é enviada. Desliga-se com «Não contar as minhas visitas» (Privacidade).
(function () {
  try {
    var me = document.currentScript && document.currentScript.src;
    if (!me || location.protocol !== 'https:' || localStorage.getItem('dc_nao_contar') === '1') return;
    var d = new Date(), t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
    t.setUTCDate(t.getUTCDate() + 4 - (t.getUTCDay() || 7));
    var sem = t.getUTCFullYear() + 'W' + Math.ceil(((t - Date.UTC(t.getUTCFullYear(), 0, 1)) / 864e5 + 1) / 7);
    var l = []; try { l = JSON.parse(localStorage.getItem('dc_semanas') || '[]'); } catch (e) {}
    if (!Array.isArray(l) || l.indexOf(sem) >= 0) return;
    l.push(sem); localStorage.setItem('dc_semanas', JSON.stringify(l.slice(-60)));
    var u = me.replace(/marca\/lema\.js(\?.*)?$/, 'contar.php?e=regresso-' + (l.length >= 5 ? '5' : l.length >= 2 ? '2' : '1'));
    if (!(navigator.sendBeacon && navigator.sendBeacon(u))) fetch(u, { method: 'POST', keepalive: true });
  } catch (e) {}
})();
