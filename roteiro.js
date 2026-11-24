// Partilha que aterra (24 nov 2026, estratégia de crescimento, bloco 5).
// 1. DCROT.url / DCROT.partilhar: as idas, passeios e sábados partilhados abrem a página leve r/ (imagem desenhada para o
//    WhatsApp, lista das paragens, botão para abrir no mapa) em vez da entrada pesada. A ligação leva ?p= (r, f, s) para
//    o contar.php somar as chegadas por partilha (só totais, ver marca/lema.js).
// 2. Cartão «Fui ali»: 2 minutos depois de chegares a um sítio (a pé ou «Parei aqui» de carro), uma só vez por sítio,
//    aparece um cartão com a foto, o porquê parar e «Mandar a alguém». Nada sai do aparelho sem tocares em mandar.
// Usa M, key, nomeVis, porqueDe, thumb, esc, toast, conta, contaLugar do index.html.
(function(){
  const BASE = location.origin + location.pathname.replace(/[^/]*$/, '');
  const cod = m => m && m.qid && /^Q\d+$/.test(m.qid) ? m.qid : (m && m.sipa && /^\d+$/.test(m.sipa) ? 'S' + m.sipa : '');
  function url(o){ // o: {t, d, ms:[m…], a:'ida=…', p:'r'}
    const q = new URLSearchParams();
    if(o.t) q.set('t', o.t.slice(0, 90));
    if(o.d) q.set('d', o.d.slice(0, 160));
    const s = (o.ms || []).map(cod).filter(Boolean).slice(0, 30);
    if(s.length) q.set('s', s.join('.'));
    if(o.a) q.set('a', o.a.replace(/^#/, ''));
    q.set('p', o.p || 'r');
    return BASE + 'r/?' + q.toString();
  }
  async function partilhar(o){
    const u = url(o), txt = o.txt || o.t || 'De Caminho';
    try{ if(typeof conta === 'function') conta('partilha'); }catch(e){}
    try{ if(navigator.share){ await navigator.share({title: 'De Caminho', text: txt, url: u}); return; } }catch(e){ if(e && e.name === 'AbortError') return; }
    try{ await navigator.clipboard.writeText(txt + ' ' + u); toast('Ligação copiada: cola-a numa mensagem.'); }catch(e){ window.open('https://wa.me/?text=' + encodeURIComponent(txt + ' ' + u), '_blank'); }
  }

  // ---- cartão «Fui ali» ----
  let FUI = {}; try{ FUI = JSON.parse(localStorage.getItem('dc_fuiali') || '{}') || {}; }catch(e){}
  const espera = [];
  function agendar(m, carro){
    const c = cod(m); if(!c || FUI[c]) return;
    FUI[c] = Date.now(); try{ localStorage.setItem('dc_fuiali', JSON.stringify(FUI)); }catch(e){}
    setTimeout(() => { espera.push({m, carro}); mostrar(); }, 2 * 60000);
  }
  function mostrar(){
    if(document.hidden || !espera.length || document.getElementById('fuiali')) return;
    const {m, carro} = espera.shift(), pq = (typeof porqueDe === 'function' && porqueDe(m)) || '', nome = nomeVis(m);
    const I = idaAtual(), noIda = I && I.stops ? I.stops.find(x => x.m === m) : null;
    const d = document.createElement('div'); d.id = 'fuiali'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-label', 'Fui ali');
    d.innerHTML = `<style>#fuiali{position:fixed;left:12px;right:12px;bottom:calc(78px + env(safe-area-inset-bottom));z-index:5000;max-width:460px;margin:0 auto;background:#fff8ea;color:#23201b;border-radius:16px;box-shadow:0 10px 34px #0005;overflow:hidden;font:15px/1.4 Inter,sans-serif}
      #fuiali img{width:100%;height:150px;object-fit:cover;display:block}#fuiali .c{padding:12px 14px}#fuiali b.k{font:600 12px Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#7a2e1f}
      #fuiali h3{margin:2px 0 6px;font:600 19px Fraunces,serif}#fuiali .a{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}#fuiali button{border:0;border-radius:999px;padding:10px 16px;font:600 15px Inter,sans-serif;cursor:pointer}
      #fuiali .pri{background:#7a2e1f;color:#fff}#fuiali .sec{background:#efe6d6;color:#23201b}</style>
      ${m.img ? `<img src="${thumb(m.img, 700)}" alt="" onerror="this.remove()">` : ''}
      <div class="c"><b class="k">Fui ali</b><h3>${esc(nome)}</h3>${pq ? `<div>${esc(pq.length > 180 ? pq.slice(0, 177).replace(/\s+\S*$/, '') + '…' : pq)}</div>` : ''}
      ${noIda ? `<div class="note" style="margin-top:6px;opacity:.8">No caminho de ${esc(I.la)} para ${esc(I.lb)}.</div>` : ''}
      <div class="a"><button class="pri" type="button" data-m>Mandar a alguém</button><button class="sec" type="button" data-x>Agora não</button></div></div>`;
    document.body.appendChild(d);
    const fechar = () => { d.remove(); setTimeout(mostrar, 1000); };
    d.querySelector('[data-x]').onclick = fechar;
    d.querySelector('[data-m]').onclick = async () => {
      const frase = 'Parei em ' + nome + (carro ? ' (era mesmo no caminho)' : '') + '. ' + (pq ? pq.split(/(?<=[.!?])\s/)[0] : 'Vale a pena.');
      await partilhar({ms: [m], p: 'f', txt: frase}); fechar(); };
  }
  function idaAtual(){ try{ return typeof ida !== 'undefined' ? ida : null; }catch(e){ return null; } } // «let ida» do index.html (mesmo âmbito global)
  document.addEventListener('visibilitychange', mostrar);
  if(typeof window.contaLugar === 'function'){
    const orig = window.contaLugar;
    window.contaLugar = function(m, carro){ try{ agendar(m, carro); }catch(e){} return orig.apply(this, arguments); };
  }
  window.DCROT = {url, partilhar, cod};
})();
