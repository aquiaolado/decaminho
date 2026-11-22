#!/usr/bin/env node
/*
 * Passeios a pé prontos (18 nov 2026): 2 a 3 passeios fixos por cidade ou vila, com o mesmo algoritmo do site.
 *
 * O Paulo (18 nov 2026) quer passeios a pé na cidade como os percursos pedestres: fixos, com ficha, ensaio em casa,
 * GPS e voz, e que «sedimentem» com o uso. Este programa abre o próprio site (index.html) num Chromium sem janela,
 * corre as funções do site — nucleos() e buildRoute(), o «nosso melhor algoritmo» — para cada núcleo e para 1, 2 e
 * 3 horas (volta ao início, «o mais importante», ritmo normal, sem horários do dia) e grava:
 *   passeios/indice.json     lista dos passeios (para a página percurso/ e para o mapa)
 *   passeios/p/<id>.json     paragens pela ordem, com o «porquê parar», as lendas e os minutos de visita
 * O traçado pelas ruas é pedido pelo navegador ao FOSSGIS quando se abre o passeio (a nuvem não chega lá) e fica
 * guardado no aparelho. Correr na raiz do decaminho, depois de mudar o locais.js ou o porque.js:
 *     node ferramentas/passeios_prontos.js
 * (precisa do Playwright; usa o Chromium que já houver).
 */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const raiz = path.resolve(__dirname, '..');
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };

function servidor() {
  return new Promise(ok => {
    const s = http.createServer((q, r) => {
      let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
      const f = path.join(raiz, p);
      if (!f.startsWith(raiz) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
      r.setHeader('Content-Type', TIPOS[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r);
    }).listen(0, () => ok(s));
  });
}

(async () => {
  const srv = await servidor();
  const b = await chromium.launch();
  const pg = await b.newPage();
  await pg.route(u => !u.hostname.startsWith('localhost') && u.hostname !== '127.0.0.1', r => r.abort()); // nada de fora
  await pg.goto(`http://localhost:${srv.address().port}/#mapa`);
  await pg.waitForFunction(() => typeof nucleos === 'function' && typeof M !== 'undefined' && M.length > 1000, null, { timeout: 60000 });
  await pg.waitForFunction(() => typeof PORQUE !== 'undefined' && typeof LENDAS !== 'undefined', null, { timeout: 60000 }).catch(() => {});
  // 21 nov 2026: as fichas das paragens levam também a história (ou o «Para perceber») e o «para que servia»
  await pg.waitForFunction(() => ['CONTOS', 'PEDAG', 'ARTIGOS', 'GENERICAS', 'EXTRAS', 'FACTOS'].every(n => { try { return eval('typeof ' + n) !== 'undefined'; } catch (e) { return false; } }), null, { timeout: 120000 });
  // 22 nov 2026: passeios temáticos (séc. XX), de um ponto a outro, com uma nota por paragem (ferramentas/passeios_temas.json)
  const TEMAS = fs.existsSync(path.join(raiz, 'ferramentas', 'passeios_temas.json')) ? JSON.parse(fs.readFileSync(path.join(raiz, 'ferramentas', 'passeios_temas.json'), 'utf8')).passeios : [];
  const out = await pg.evaluate((TEMAS) => {
    const slug = s => norm(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 50);
    // sem horários do dia, sem gostos nem vistos deste aparelho, sem acaso
    M.forEach(m => { m._hor = m.hor; m.hor = ''; });
    try { KNOWN.clear(); } catch (e) {}
    plan.surp = false; plan.speed = 4.3; plan.loop = true; plan.end = null; plan.startMin = 600;
    $('pmode').value = 'max'; $('ptema').value = ''; $('pfoc').value = 'top';
    M.forEach(m => { m._sc = null; }); // a pontuação muda com a classificação (em vias) e já com tudo carregado
    prepX();
    // textos de cada sítio, os mesmos da ficha do mapa: porquê parar, história (ou lenda, ou «Para perceber»), para que servia
    const frases = (t, n) => (t.match(/[^.!?…]+[.!?…]+(\s|$)/g) || [t]).slice(0, n).join('').trim();
    const textos = m => { const r = {}; const pq = porqueDe(m); if (pq) r.p = pq;
      const c = contoDe(m); if (c) r.h = [c[0], c[1], c[4] ? 'e' : c[2] ? 'l' : 'h'];
      const g = (genDe(m) || {}).tipo; if (g && g[0]) r.sv = [g[0].n[2], g[0].n[3]];
      if (m.qid && (ARTIGOS[m.qid + '|' + m.nome] || ARTIGOS[m.qid])) r.art = 1;
      if (factoDe(m)) r.f = factoDe(m);
      return r; };
    const curto = r => r.p ? frases(r.p, 2) : r.h && r.h[2] !== 'e' ? frases(r.h[1].split(/\n\s*\n/)[0], 2) : r.f ? r.f : r.h ? frases(r.h[1].split(/\n\s*\n/)[0], 2) : r.sv ? frases(r.sv[1], 1) : '';
    // «Ao passar»: o que fica perto do caminho entre paragens sem ser paragem (até 250 m das linhas entre elas; a página
    // volta a medir no traçado pelas ruas e só mostra até 150 m). Património com interesse e, da camada 2, jardins, museus e miradouros.
    const segD = (la, lo, A, B) => { const kx = 111.32 * Math.cos(la * Math.PI / 180), ky = 110.57;
      const x1 = (A[1] - lo) * kx, y1 = (A[0] - la) * ky, x2 = (B[1] - lo) * kx, y2 = (B[0] - la) * ky, vx = x2 - x1, vy = y2 - y1, q = vx * vx + vy * vy;
      const t = q ? Math.max(0, Math.min(1, -(x1 * vx + y1 * vy) / q)) : 0; return Math.hypot(x1 + t * vx, y1 + t * vy); };
    const GENERICO = /^(edif|predio|imove|moradia|casa (na|no|da rua)|conjunto|quarteirao|estacao do metro)/;
    const aoPassar = (S, st) => { const P = [[S.lat, S.lon]].concat(st.map(x => [x.lat, x.lon])).concat([[S.lat, S.lon]]);
      const la0 = Math.min(...P.map(p => p[0])) - .003, la1 = Math.max(...P.map(p => p[0])) + .003, lo0 = Math.min(...P.map(p => p[1])) - .004, lo1 = Math.max(...P.map(p => p[1])) + .004;
      const perto = (la, lo) => { let d = 9; for (let i = 1; i < P.length; i++) d = Math.min(d, segD(la, lo, P[i - 1], P[i])); return d; };
      const nomes = new Set(st.map(x => norm(x.m.nome))), out = [];
      for (const m of M) { if (m.lat < la0 || m.lat > la1 || m.lon < lo0 || m.lon > lo1 || nomes.has(norm(m.nome))) continue;
        const r = textos(m), sc = scoreOf(m), gen = GENERICO.test(norm(m.nome));
        if (!(r.p || (r.h && r.h[2] !== 'e') || r.art || (sc >= 6 && !gen) || (sc >= 8))) continue;
        const d = perto(m.lat, m.lon); if (d > .25) continue;
        nomes.add(norm(m.nome)); out.push({ w: sc + (r.p ? 2 : 0) + (r.h && r.h[2] !== 'e' ? 2 : 0) + (r.art ? 1 : 0), o: Object.assign({ n: nomeVis(m), la: m.lat, lo: m.lon, c: classifTxt(m) }, m.img ? { img: m.img } : {}, m.qid ? { q: m.qid } : {}, curto(r) ? { p: curto(r) } : {}) }); }
      for (const x of XT) { if (!['jardim', 'museu', 'miradouro'].includes(x.t) || (x.t !== 'museu' && !x.qid)) continue;
        if (x.lat < la0 || x.lat > la1 || x.lon < lo0 || x.lon > lo1 || nomes.has(norm(x.nome))) continue;
        const d = perto(x.lat, x.lon); if (d > .25) continue;
        nomes.add(norm(x.nome)); out.push({ w: 6, o: Object.assign({ n: x.nome, la: x.lat, lo: x.lon, t: x.t }, x.qid ? { q: x.qid } : {}, x.info ? { i: x.info } : {}) }); }
      return out.sort((a, b) => b.w - a.w).slice(0, 20).map(x => x.o); };
    const N = nucleos(), lista = [], fichas = {}, usados = new Set();
    for (const o of N) {
      const base = slug(o.label); let anterior = '';
      for (const dur of [60, 120, 180]) {
        const S = { lat: o.lat, lon: o.lon };
        plan.start = S; plan.endMin = 600 + dur;
        let st = buildRoute(S, dur, S, true, new Set());
        if (st.length < 3) st = buildRoute(S, dur, S, false, new Set());
        if (st.length < 3) continue;
        const assin = st.map(x => key(x.m)).join('|');
        if (assin === anterior) continue; // 2 h igual a 1 h: não se repete
        anterior = assin;
        let id = base + '-' + (dur / 60) + 'h'; while (usados.has(id)) id += 'x'; usados.add(id);
        plan.stops = st; plan.pause = null; $('pp').value = 0; schedule();
        let km = 0, p = S; for (const x of st) { km += dist(p.lat, p.lon, x.lat, x.lon) * 1.3; p = x; } km += dist(p.lat, p.lon, S.lat, S.lon) * 1.3;
        const paragens = plan.stops.map(s => { const m = s.m, r = { n: nomeVis(m), la: m.lat, lo: m.lon, c: classifTxt(m), v: s.v };
          if (m.img) r.img = m.img; if (m.qid) { r.q = m.qid;
            if (LENDAS.q && LENDAS.q[m.qid]) r.lg = LENDAS.q[m.qid].slice(0, 2).map(i => [LENDAS.l[i].t, LENDAS.l[i].r]); }
          return Object.assign(r, textos(m)); });
        const min = Math.round(plan.finish - 600);
        fichas[id] = { id, n: o.label, dur, min, km: Math.round(km * 10) / 10, ini: [o.lat, o.lon], conc: o.conc, freg: o.freg, s: paragens, ap: aoPassar(S, st) };
        lista.push([id, o.label, o.lat, o.lon, dur, min, Math.round(km * 10) / 10, paragens.length, o.conc.replace(/ \(.*\)$/, ''), paragens.slice(0, 2).map(x => short(x.n)).join(' · ')]);
      }
    }
    for (const t of TEMAS) {  // temáticos: paragens fixas pela ordem dada, sem voltar ao início
      const st = [];
      for (const [la, lo, nome, nota] of t.s) {
        let m = null, d0 = .06;
        for (const x of M) { const d = dist(la, lo, x.lat, x.lon); if (d < d0) { d0 = d; m = x; } if (d === 0) break; }
        if (!m) continue;
        const r = Object.assign({ n: nomeVis(m), la: m.lat, lo: m.lon, c: classifTxt(m), v: 10 }, m.img ? { img: m.img } : {}, m.qid ? { q: m.qid } : {}, textos(m));
        if (r.p && r.p !== nota) r.pp = r.p;
        r.p = nota; st.push(r);
      }
      if (st.length < 3) continue;
      let km = 0; for (let i = 1; i < st.length; i++) km += dist(st[i - 1].la, st[i - 1].lo, st[i].la, st[i].lo) * 1.3;
      const min = Math.round(km / 4.3 * 60 + st.length * 10), ini = [st[0].la, st[0].lo];
      const S = { lat: ini[0], lon: ini[1] };
      fichas[t.id] = { id: t.id, n: t.n, dur: t.dur, min, km: Math.round(km * 10) / 10, ini, conc: t.conc, freg: '', s: st, ab: 1, tema: 1, desc: t.desc,
        ap: aoPassar(S, st.slice(1).map(x => ({ lat: x.la, lon: x.lo, m: { nome: x.n } }))) };
      lista.unshift([t.id, t.n, ini[0], ini[1], t.dur, min, Math.round(km * 10) / 10, st.length, t.conc, st.slice(0, 2).map(x => short(x.n)).join(' · ')]);
    }
    return { lista, fichas };
  }, TEMAS);
  const dir = path.join(raiz, 'passeios', 'p');
  fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) fs.unlinkSync(path.join(dir, f));
  for (const [id, f] of Object.entries(out.fichas)) fs.writeFileSync(path.join(dir, id + '.json'), JSON.stringify(f));
  fs.writeFileSync(path.join(raiz, 'passeios', 'indice.json'), JSON.stringify({
    data: new Date().toISOString().slice(0, 10),
    campos: ['id', 'nome', 'lat', 'lon', 'duracao', 'min', 'km', 'paragens', 'concelho', 'destaques'], d: out.lista }));
  console.log(`${out.lista.length} passeios prontos em ${new Set(out.lista.map(r => r[1])).size} cidades e vilas.`);
  await b.close(); srv.close();
})();
