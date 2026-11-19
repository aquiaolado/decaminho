// ---- código (ferramentas/formas_ui.js): prancha de variantes, ficha da forma e jogo «Que forma é esta?» ----
// Usa as cores dos materiais e a voz do ler.js/voz.js quando existem. Estrelas do jogo: localStorage dc_formas {família: data}.
(function(){
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const baralha = a => { a = a.slice(); for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const FAM = new Map(FORMAS.map(f => [f.id, f]));
  const TODAS = FORMAS.flatMap(f => f.c.map(v => Object.assign({fam: f.id}, v)));
  const VID = new Map(TODAS.map(v => [v.id, v]));
  const ler = (k, d) => { try{ return JSON.parse(localStorage.getItem(k)) || d; }catch(e){ return d; } };
  const por = (k, v) => { try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){} };
  let FB = null;
  function cala(){ if(window.Voz && Voz.disponivel) Voz.calar(); else if('speechSynthesis' in window) speechSynthesis.cancel(); if(FB){ FB.textContent = '▶ Ouvir'; FB = null; } }
  function fala(t, b){
    if(b && FB === b){ cala(); return; } cala();
    const fim = () => { if(b && FB === b){ b.textContent = '▶ Ouvir'; FB = null; } };
    if(b){ FB = b; b.textContent = '■ Parar'; }
    if(window.Voz && Voz.disponivel){ Voz.falar(t, {aoAcabar: fim}); return; }
    if(!('speechSynthesis' in window)) return;
    const u = new SpeechSynthesisUtterance(t.replace(/\bséc\.\s*/g, 'século ')); u.lang = 'pt-PT'; u.onend = u.onerror = fim; speechSynthesis.speak(u);
  }
  const CSS = `.frm{color:var(--ink)}.frm .fsvg{display:block;width:100%;height:auto}.frm .fams{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}
.frm .fams button,.frm .acts button,.frmj button{font:inherit;font-size:14px;border:1px solid var(--line);border-radius:999px;padding:6px 12px;background:var(--card);color:var(--ink);cursor:pointer}
.frm .fams button[aria-pressed=true],.frm .acts button[aria-pressed=true],.frmj button.p{background:var(--acc);color:var(--on,#fff);border-color:var(--acc)}
.frm .ptxt{margin:0 0 10px;font-size:15px;color:var(--mut)}
.frm .lado{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,4fr);gap:14px;align-items:start}
.frm .pr{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:8px}
.frm .pr button{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:6px 6px 8px;cursor:pointer;color:var(--ink);font:600 13px/1.2 Inter,sans-serif;display:grid;gap:3px;text-align:center}
.frm .pr button[aria-pressed=true]{border-color:var(--acc);box-shadow:0 0 0 1px var(--acc)}.frm .pr small{color:var(--mut);font-weight:400;font-size:11.5px}
.frm .pr svg{border-radius:8px;overflow:hidden}
.frm .ficha{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;position:sticky;top:64px}
.frm .ficha h4{font:600 20px/1.2 Fraunces,serif;margin:8px 0 2px;color:var(--acc)}.frm .ficha .ep{font-size:13px;color:var(--mut);margin:0 0 6px}
.frm .ficha p{margin:4px 0;font-size:15px}.frm .ficha .ver{font-size:14px}.frm .ficha svg{max-width:300px;margin:0 auto;border-radius:10px}
.frm .acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.frm .constr path{fill:none;stroke:var(--acc);stroke-width:1;stroke-dasharray:3 3;opacity:.9}.frm .constr .c{fill:var(--acc)}.frm .constr text{fill:var(--acc)}
.frmj{text-align:center}.frmj .q{font:600 19px/1.3 Fraunces,serif;margin:8px 0}.frmj .fig{max-width:200px;margin:6px auto;border-radius:12px;overflow:hidden;border:1px solid var(--line)}
.frmj .ops{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.frmj .ops button{border-radius:14px;padding:10px}
.frmj .ops button.certo{background:var(--okc,#2f6b2f);color:#fff;border-color:var(--okc,#2f6b2f)}.frmj .ops button.errado{background:#a33;color:#fff;border-color:#a33}
.frmj .fb{min-height:22px;font-size:15px;margin:6px 0;text-align:left}.frmj .pt{font-size:13px;color:var(--mut)}.frmj .fams{justify-content:center}
@media (max-width:720px){.frm .lado{grid-template-columns:1fr}.frm .ficha{position:static}}`;
  function estilo(){ if(window.LER) LER.estilo(); if(document.getElementById('frmcss')) return; const s = document.createElement('style'); s.id = 'frmcss'; s.textContent = CSS; document.head.appendChild(s); }

  // desenho de uma forma; o: {k: mostrar a construção (arcos), sil: só a silhueta (jogo)}
  function svg(v, o){
    o = o || {}; const f = FAM.get(v.fam);
    return `<svg class="fsvg esqs cor" viewBox="${o.k && v.k && f.vk ? f.vk : f.v}" role="img" aria-label="${o.sil ? 'Forma misteriosa' : esc(v.n)}">${v.d}${o.k && v.k ? `<g class="constr">${v.k}</g>` : ''}</svg>`;
  }
  function ficha(v, k){
    const pal = v.pal && typeof PALAVRAS !== 'undefined' ? PALAVRAS.p.find(p => p[0] === v.pal) : null;
    return `<div class="fvista">${svg(v, {k})}</div><h4>${esc(v.n)}</h4><p class="ep">${esc(v.s)} · ${esc(v.ep)}</p><p>${esc(v.t)}</p><p class="ver"><b>Onde ver:</b> ${esc(v.ver)}</p>
      ${pal && norm(pal[1]) !== norm(v.n) ? `<p class="note">Palavra do glossário: <b>${esc(pal[1])}</b></p>` : ''}
      <div class="acts"><button type="button" data-fo>▶ Ouvir</button>${v.k ? `<button type="button" data-fk aria-pressed="${!!k}">${k ? 'Esconder a construção' : 'Ver como se traça'}</button>` : ''}</div>`;
  }
  const EST = new WeakMap();
  function prancha(el, fam){
    estilo(); const s = {fam: fam || FORMAS[0].id, v: null, k: false}; EST.set(el, s); el.classList.add('frm');
    const pinta = () => {
      const f = FAM.get(s.fam); if(!s.v || s.v.fam !== f.id) s.v = TODAS.find(v => v.fam === f.id);
      const E = ler('dc_formas', {});
      el.innerHTML = `<div class="fams" role="tablist">${FORMAS.map(x => `<button type="button" data-ff="${x.id}" aria-pressed="${x.id === s.fam}">${esc(x.n)} · ${x.c.length}${E[x.id] ? ' ⭐' : ''}</button>`).join('')}</div>
        <p class="ptxt">${esc(f.t)}</p>
        <div class="lado"><div class="pr">${f.c.map(v => `<button type="button" data-fv="${v.id}" aria-pressed="${v.id === s.v.id}">${svg(Object.assign({fam: f.id}, v))}${esc(v.n)}<small>${esc(v.s)}</small></button>`).join('')}</div>
        <div class="ficha" aria-live="polite">${ficha(s.v, s.k)}</div></div>`;
    };
    el.addEventListener('click', ev => {
      const b = ev.target.closest('button'); if(!b || !el.contains(b)) return;
      if(b.dataset.ff){ cala(); s.fam = b.dataset.ff; s.v = null; s.k = false; pinta(); return; }
      if(b.dataset.fv){ cala(); s.v = VID.get(b.dataset.fv); s.k = false; el.querySelectorAll('[data-fv]').forEach(x => x.setAttribute('aria-pressed', String(x === b))); el.querySelector('.ficha').innerHTML = ficha(s.v, s.k);
        if(matchMedia('(max-width:720px)').matches) el.querySelector('.ficha').scrollIntoView({behavior: 'smooth', block: 'nearest'}); return; }
      if('fk' in b.dataset){ s.k = !s.k; el.querySelector('.ficha').innerHTML = ficha(s.v, s.k); return; }
      if('fo' in b.dataset){ const v = s.v; fala(`${v.n}. ${v.t} ${v.ep} Onde ver: ${v.ver}`, b); }
    });
    pinta();
  }

  // ---------- jogo «Que forma é esta?» ----------
  const RONDA = 8;
  function jogo(el){
    estilo(); el.classList.add('frmj');
    const st = {fam: ''};
    const inicio = () => {
      const E = ler('dc_formas', {});
      el.innerHTML = `<p>Escolhe uma família, ou todas. ${RONDA} perguntas; acerta em todas para ganhar a estrela ⭐ dessa família.</p>
        <div class="fams" style="display:flex;flex-wrap:wrap;gap:6px;justify-content:center"><button type="button" class="p" data-fj="">Todas</button>${FORMAS.map(f => `<button type="button" data-fj="${f.id}">${esc(f.n)}${E[f.id] ? ' ⭐' : ''}</button>`).join('')}</div>`;
    };
    const pergunta = () => {
      const q = st.q; if(q.i >= q.fila.length){ fim(); return; }
      const v = q.fila[q.i], irmas = TODAS.filter(x => x.fam === v.fam && x.id !== v.id);
      const ops = baralha([v].concat(baralha(irmas).slice(0, 3)));
      el.innerHTML = `<p class="pt">Pergunta ${q.i + 1} de ${q.fila.length} · ${q.certos} certas</p><p class="q">Que forma é esta?</p><div class="fig">${svg(v, {sil: true})}</div>
        <div class="ops">${ops.map(o => `<button type="button" data-fr="${o.id}">${esc(o.n)}</button>`).join('')}</div><div class="fb" aria-live="polite"></div>`;
      q.v = v; q.feito = false;
    };
    const responde = b => {
      const q = st.q; if(q.feito) return; q.feito = true; const v = q.v, ok = b.dataset.fr === v.id; if(ok) q.certos++;
      el.querySelectorAll('[data-fr]').forEach(x => { x.disabled = true; if(x.dataset.fr === v.id) x.classList.add('certo'); else if(x === b) x.classList.add('errado'); });
      el.querySelector('.fb').innerHTML = `<p><b>${ok ? 'Certo!' : 'É ' + esc(v.n.toLowerCase()) + '.'}</b> ${esc(v.t)}</p><p class="pt">${esc(v.ep)}</p><button type="button" class="p" data-fs>${q.i + 1 < q.fila.length ? 'Seguinte' : 'Ver resultado'}</button>`;
    };
    const fim = () => {
      const q = st.q, tudo = q.certos === q.fila.length; let txt = `${q.certos} em ${q.fila.length}.`;
      if(tudo && q.fam){ const E = ler('dc_formas', {}); if(!E[q.fam]){ E[q.fam] = new Date().toISOString().slice(0, 10); por('dc_formas', E); txt += ` Ganhaste a estrela ⭐ de «${FAM.get(q.fam).n}».`; } else txt += ' Todas certas!'; }
      else if(tudo) txt += ' Todas certas!'; else txt += ' Olha outra vez para a prancha e tenta de novo.';
      el.innerHTML = `<p class="q">${esc(txt)}</p><button type="button" class="p" data-fj="${q.fam}">Outra vez</button> <button type="button" data-fi>Mudar de família</button>`;
      document.dispatchEvent(new CustomEvent('formas:estrela'));
    };
    el.addEventListener('click', ev => {
      const b = ev.target.closest('button'); if(!b || !el.contains(b)) return;
      if('fj' in b.dataset){ const fam = b.dataset.fj, pool = fam ? TODAS.filter(v => v.fam === fam) : TODAS;
        st.q = {fam, fila: baralha(pool).slice(0, Math.min(RONDA, pool.length)), i: 0, certos: 0}; pergunta(); return; }
      if(b.dataset.fr){ responde(b); return; }
      if('fs' in b.dataset){ st.q.i++; pergunta(); return; }
      if('fi' in b.dataset) inicio();
    });
    inicio();
  }

  // formas citadas num texto (descrição de um monumento), pela ordem das famílias
  function para(texto){ const t = norm(texto); return TODAS.filter(v => v.re && new RegExp(v.re).test(t)); }

  const API = {FORMAS, TODAS, svg, ficha, prancha, jogo, para, estilo};
  if(typeof window !== 'undefined') window.Formas = API;
  if(typeof module !== 'undefined') module.exports = API;
})();
