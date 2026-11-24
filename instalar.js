// De Caminho: convite discreto para pôr o site no ecrã do telemóvel, como uma app (24 nov 2026).
// Nunca à primeira entrada: só à 2.ª visita ou logo depois de guardar alguma coisa no Caderno.
// Android/Chrome: botão «Instalar» (beforeinstallprompt). iPhone/iPad: os dois passos do Safari.
// Não aparece se já estiver instalado, nem no computador. «Agora não» guarda a data e só volta a perguntar 60 dias depois.
// Tudo fica neste aparelho (localStorage). Carregado pelo marca/lema.js, por isso está em todas as páginas.
(function () {
  if (window.DCINSTALAR) return; window.DCINSTALAR = 1;
  var me = document.currentScript && document.currentScript.src;
  var raiz = me ? me.replace(/instalar\.js(\?.*)?$/, '') : '/';
  var ler = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var gravar = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  var sess = function (k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } };

  // Todas as páginas passam a dizer ao telemóvel que o site se pode instalar (o manifesto estava só na entrada).
  if (!document.querySelector('link[rel="manifest"]')) {
    var l = document.createElement('link'); l.rel = 'manifest'; l.href = raiz + 'manifest.webmanifest'; document.head.appendChild(l);
  }
  if ('serviceWorker' in navigator && location.protocol === 'https:' && !navigator.serviceWorker.controller) {
    window.addEventListener('load', function () { navigator.serviceWorker.register(raiz + 'sw.js').catch(function () {}); });
  }

  var instalado = function () {
    return navigator.standalone === true || (window.matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || matchMedia('(display-mode: minimal-ui)').matches));
  };
  if (instalado()) { gravar('dc_app_instalada', '1'); contarInstalar(); return; } // a 1.ª abertura como app também conta (é assim que se apanha o iPhone)

  // Contar visitas (uma por sessão do browser).
  if (!sess('dc_app_sessao')) { sess('dc_app_sessao', '1'); gravar('dc_app_visitas', String((+ler('dc_app_visitas') || 0) + 1)); }

  var ua = navigator.userAgent || '';
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var telemovel = ios || /Android|Mobi/i.test(ua) || (window.matchMedia && matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 820);
  var adiado = function () { var t = +ler('dc_app_nao') || 0; return t && Date.now() - t < 60 * 864e5; };
  var pedido = null, mostrado = false;

  function podeMostrar(porGuardar) {
    if (mostrado || !telemovel || adiado() || ler('dc_app_instalada') || instalado()) return false;
    if (!ios && !pedido) return false; // sem o pedido do browser não há botão que funcione
    return porGuardar || (+ler('dc_app_visitas') || 0) >= 2;
  }

  function mostrar(porGuardar) {
    if (!podeMostrar(porGuardar)) return;
    mostrado = true;
    var st = document.createElement('style');
    st.textContent = '.dc-app{position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));z-index:3200;max-width:460px;margin:0 auto;background:var(--card,#fff);color:var(--ink,#1b1916);border:1px solid var(--line,#e4ddd1);border-radius:14px;box-shadow:0 10px 30px rgba(40,30,15,.18);padding:14px 14px 12px;font:15px/1.45 Inter,system-ui,sans-serif;display:flex;gap:12px;align-items:flex-start;animation:dcapp .35s ease-out}'
      + '@keyframes dcapp{from{transform:translateY(20px);opacity:0}}'
      + '.dc-app img{width:44px;height:44px;border-radius:10px;flex:none}'
      + '.dc-app b{display:block;font:600 17px/1.25 Fraunces,serif;margin-bottom:2px}'
      + '.dc-app p{margin:0;color:var(--mut,#665e54);font-size:14px}'
      + '.dc-app ol{margin:6px 0 0;padding-left:20px;font-size:14px}.dc-app li{margin:2px 0}'
      + '.dc-app .bts{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}'
      + '.dc-app button{font:600 14px Inter,system-ui,sans-serif;border:0;border-radius:999px;padding:9px 16px;cursor:pointer;background:transparent;color:var(--ink,#1b1916);box-shadow:inset 0 0 0 1.5px var(--line,#e4ddd1)}'
      + '.dc-app button.sim{background:var(--acc,#a8381f);color:var(--on,#fff);box-shadow:none}'
      + '.dc-app .x{position:absolute;top:4px;right:4px;box-shadow:none;padding:6px 10px;font-size:18px;line-height:1;color:var(--mut,#665e54)}'
      + '.dc-app .partilha{display:inline-block;vertical-align:-3px;width:16px;height:16px}'
      + '@media (prefers-reduced-motion:reduce){.dc-app{animation:none}}';
    document.head.appendChild(st);
    var d = document.createElement('div'); d.className = 'dc-app'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-label', 'Pôr o De Caminho no ecrã do telemóvel');
    var icone = '<svg class="partilha" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M8 7l4-4 4 4"/><path d="M6 11H5v10h14V11h-1"/></svg>';
    var txt = porGuardar ? 'Já tens coisas no teu Caderno. Põe o De Caminho no ecrã do telemóvel e abre-o num toque, mesmo com pouca rede.' : 'Abre-o num toque, em ecrã inteiro, e funciona mesmo com pouca rede. Não ocupa quase nada.';
    d.innerHTML = '<img src="' + raiz + 'marca/icone-192.png" alt=""><div style="flex:1;min-width:0;padding-right:18px"><b>Ter o De Caminho como app</b><p>' + txt + '</p>'
      + (ios ? '<ol><li>Toca em Partilhar ' + icone + ' na barra do Safari.</li><li>Escolhe «Adicionar ao ecrã principal».</li></ol><div class="bts"><button class="nao" type="button">Agora não</button></div>'
             : '<div class="bts"><button class="sim" type="button">Instalar</button><button class="nao" type="button">Agora não</button></div>')
      + '</div><button class="x" type="button" aria-label="Fechar">×</button>';
    document.body.appendChild(d);
    var fechar = function () { d.remove(); };
    var nao = function () { gravar('dc_app_nao', String(Date.now())); fechar(); };
    d.querySelector('.nao').onclick = nao;
    d.querySelector('.x').onclick = nao;
    var sim = d.querySelector('.sim');
    if (sim) sim.onclick = function () {
      var p = pedido; pedido = null; fechar();
      if (!p) return;
      p.prompt();
      if (p.userChoice) p.userChoice.then(function (r) { if (r && r.outcome === 'accepted') { gravar('dc_app_instalada', '1'); contarInstalar(); } else gravar('dc_app_nao', String(Date.now())); });
    };
  }

  // indicador «instalações como app» (bloco 9): soma 1 a «instalar» no contar.php, uma só vez por aparelho, só o total
  function contarInstalar() {
    try {
      if (ler('dc_app_contada') || location.protocol !== 'https:' || ler('dc_nao_contar') === '1') return;
      gravar('dc_app_contada', '1');
      var u = raiz + 'contar.php?e=instalar';
      if (!(navigator.sendBeacon && navigator.sendBeacon(u))) fetch(u, { method: 'POST', keepalive: true });
    } catch (e) {}
  }

  window.addEventListener('beforeinstallprompt', function (e) {
    if (!telemovel || adiado() || ler('dc_app_instalada')) return; // o browser trata do resto como quiser
    e.preventDefault(); pedido = e;
    setTimeout(function () { mostrar(false); }, 4000);
  });
  window.addEventListener('appinstalled', function () { gravar('dc_app_instalada', '1'); contarInstalar(); var d = document.querySelector('.dc-app'); if (d) d.remove(); });

  // Guardar alguma coisa no Caderno também abre o convite (logo a seguir, sem atrapalhar).
  var GUARDAR = /^dc_(favoritos|perc_guardados|passeios|selos|palavras|santos|esquemas|colecoes|visita)$/;
  try {
    var LS = window.localStorage, orig = Storage.prototype.setItem;
    Storage.prototype.setItem = function (k, v) {
      var antes = this === LS && GUARDAR.test(k) ? this.getItem(k) : null;
      orig.apply(this, arguments);
      if (this === LS && GUARDAR.test(k) && String(v) !== antes && String(v).length > (antes || '').length) setTimeout(function () { mostrar(true); }, 1500);
    };
  } catch (e) {}

  // iPhone: não há aviso do browser, por isso decide-se ao carregar.
  if (ios) setTimeout(function () { mostrar(false); }, 4000);
  window.DCINSTALAR_TESTE = { mostrar: mostrar };
})();
