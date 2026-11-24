// «Passear e ouvir» (24 nov 2026, estratégia de crescimento, bloco 8; ideia do Paulo: «ao chegar perto, o texto aparece sem QR»).
// Um toque, sem montar passeio: ecrã aceso, GPS ligado, e a menos de ~40 m de um sítio abre o cartão com o texto
// interpretativo (porquê parar e a história curta) e lê-o em voz, se a pessoa quiser. Cada sítio uma vez por passeio.
// A posição fica só no aparelho: a comparação «estou perto?» faz-se aqui, com a lista de sítios já carregada.
// Limite honesto: um site só sabe a posição enquanto está aberto (com o telemóvel no bolso e o ecrã apagado não dá).
// Entrada: #passear (menu «Ir») ou DCOUVIR.comecar(). Usa M, dist, key, nomeVis, porqueDe, thumb, esc, toast, viu, contaLugar, Voz.
(function(){
  const S = {watch: null, lock: null, ouvidos: new Set(), voz: true, n: 0, ultimo: null};
  const RAIO = 0.04;  // km
  function barra(){
    let b = document.getElementById('pouv');
    if(!b){ b = document.createElement('div'); b.id = 'pouv'; b.setAttribute('role', 'status');
      b.innerHTML = `<style>#pouv{position:fixed;left:10px;right:10px;bottom:calc(76px + env(safe-area-inset-bottom));z-index:4900;max-width:520px;margin:0 auto;background:#23201b;color:#fff8ea;border-radius:14px;padding:10px 12px;display:flex;gap:10px;align-items:center;font:14px/1.3 Inter,sans-serif;box-shadow:0 8px 26px #0006}
        #pouv .t{flex:1;min-width:0}#pouv b{display:block;font-size:15px}#pouv button{border:0;border-radius:999px;padding:8px 12px;font:600 14px Inter,sans-serif;cursor:pointer}
        #pouv .v{background:#3b352d;color:#fff8ea}#pouv .x{background:#7a2e1f;color:#fff}
        #pouvc{position:fixed;left:10px;right:10px;top:calc(12px + env(safe-area-inset-top));z-index:4950;max-width:520px;margin:0 auto;background:#fff8ea;color:#23201b;border-radius:16px;box-shadow:0 10px 34px #0005;overflow:hidden;font:15px/1.45 Inter,sans-serif;max-height:70vh;overflow-y:auto}
        #pouvc img{width:100%;height:170px;object-fit:cover;display:block}#pouvc .c{padding:12px 14px}#pouvc h3{margin:2px 0 6px;font:600 20px Fraunces,serif}
        #pouvc .k{font:600 12px Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#7a2e1f}#pouvc .a{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
        #pouvc button{border:0;border-radius:999px;padding:9px 14px;font:600 14px Inter,sans-serif;cursor:pointer;background:#efe6d6;color:#23201b}#pouvc .p{background:#7a2e1f;color:#fff}</style>
        <div class="t"><b>🎧 Passear e ouvir</b><span id="pouvt">À procura da tua posição…</span></div>
        <button type="button" class="v" id="pouvv" aria-pressed="true">Voz: sim</button><button type="button" class="x" id="pouvx">Parar</button>`;
      document.body.appendChild(b);
      b.querySelector('#pouvx').onclick = parar;
      b.querySelector('#pouvv').onclick = e => { S.voz = !S.voz; e.target.textContent = 'Voz: ' + (S.voz ? 'sim' : 'não'); e.target.setAttribute('aria-pressed', S.voz); if(!S.voz && window.Voz && Voz.calar) Voz.calar(); };
    }
    return b;
  }
  const estado = t => { const e = document.getElementById('pouvt'); if(e) e.textContent = t; };
  async function acender(){ try{ if('wakeLock' in navigator) S.lock = await navigator.wakeLock.request('screen'); }catch(e){} }
  function comecar(){
    if(!navigator.geolocation){ toast('Este aparelho não dá a localização.'); return; }
    if(S.watch != null) return;
    barra(); acender(); S.n = 0;
    S.watch = navigator.geolocation.watchPosition(p => perto(p.coords.latitude, p.coords.longitude, p.coords.accuracy),
      () => estado('Não consegui a tua posição. Confirma que o GPS está ligado e que deste licença ao site.'), {enableHighAccuracy: true, maximumAge: 5000, timeout: 20000});
    try{ if(typeof conta === 'function') conta('ouvir'); }catch(e){}
  }
  function parar(){
    if(S.watch != null) navigator.geolocation.clearWatch(S.watch); S.watch = null;
    try{ if(S.lock) S.lock.release(); }catch(e){} S.lock = null;
    ['pouv', 'pouvc'].forEach(id => { const e = document.getElementById(id); if(e) e.remove(); });
    if(window.Voz && Voz.calar) try{ Voz.calar(); }catch(e){}
    if(location.hash === '#passear') history.replaceState(null, '', location.pathname + location.search);
  }
  function perto(la, lo, acc){
    if(typeof M === 'undefined') return;
    let best = null, bd = RAIO;
    for(const m of M){ if(Math.abs(m.lat - la) > .0006 || Math.abs(m.lon - lo) > .0008) continue; const d = dist(la, lo, m.lat, m.lon); if(d < bd && !S.ouvidos.has(key(m))){ bd = d; best = m; } }
    if(!best){ estado(S.n ? S.n + ' sítio' + (S.n > 1 ? 's' : '') + ' neste passeio. Continua a andar.' : 'Anda à vontade: quando passares a menos de 40 m de um sítio, contamos-te a história.' + (acc > 60 ? ' (GPS ainda impreciso)' : '')); return; }
    S.ouvidos.add(key(best)); S.n++; cartao(best);
  }
  function texto(m){
    const p = (typeof porqueDe === 'function' && porqueDe(m)) || '';
    return {p, h: ''};  // a história longa fica na ficha («Ver a ficha toda»), para o cartão ser curto a andar
  }
  function cartao(m){
    const {p, h} = texto(m), nome = nomeVis(m);
    let c = document.getElementById('pouvc'); if(c) c.remove();
    c = document.createElement('div'); c.id = 'pouvc'; c.setAttribute('role', 'dialog'); c.setAttribute('aria-label', nome);
    c.innerHTML = (m.img ? `<img src="${thumb(m.img, 700)}" alt="" onerror="this.remove()">` : '') +
      `<div class="c"><span class="k">Estás aqui</span><h3>${esc(nome)}</h3>${p ? `<p>${esc(p)}</p>` : `<p>${esc(typeof classifTxt === 'function' ? classifTxt(m) : m.classif || '')}</p>`}${h ? `<p>${esc(h.slice(0, 900))}</p>` : ''}
      <div class="a"><button type="button" class="p" data-f>Ver a ficha toda</button><button type="button" data-o>${S.voz ? 'Ouvir outra vez' : 'Ouvir'}</button><button type="button" data-x>Fechar</button></div></div>`;
    document.body.appendChild(c);
    c.querySelector('[data-x]').onclick = () => c.remove();
    c.querySelector('[data-o]').onclick = () => ler(m, true);
    c.querySelector('[data-f]').onclick = () => { c.remove(); try{ const x = {m, d: 0}; if(typeof showHero === 'function') showHero(x); window.scrollTo(0, 0); }catch(e){} };
    try{ if(typeof viu === 'function') viu(m); if(typeof contaLugar === 'function') contaLugar(m); }catch(e){}
    try{ if(navigator.vibrate) navigator.vibrate(120); }catch(e){}
    estado('Agora: ' + nome);
    if(S.voz) ler(m, false);
  }
  function ler(m, forcar){
    const {p, h} = texto(m), t = nomeVis(m) + '. ' + (p || '') + (h ? ' ' + h : '');
    if(window.Voz && Voz.disponivel && (S.voz || forcar)){ try{ Voz.falar(t); }catch(e){} }
  }
  function doEndereco(){ if(location.hash === '#passear') comecar(); }
  addEventListener('hashchange', doEndereco); doEndereco();
  document.addEventListener('click', e => { if(e.target.closest('[data-passear]')){ e.preventDefault(); comecar(); } });
  window.DCOUVIR = {comecar, parar, ativo: () => S.watch != null};
})();
