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
  const out = await pg.evaluate(() => {
    const slug = s => norm(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 50);
    // sem horários do dia, sem gostos nem vistos deste aparelho, sem acaso
    M.forEach(m => { m._hor = m.hor; m.hor = ''; });
    try { KNOWN.clear(); } catch (e) {}
    plan.surp = false; plan.speed = 4.3; plan.loop = true; plan.end = null; plan.startMin = 600;
    $('pmode').value = 'max'; $('ptema').value = ''; $('pfoc').value = 'top';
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
          if (m.img) r.img = m.img; if (m.qid) { r.q = m.qid; if (PORQUE.q && PORQUE.q[m.qid]) r.p = PORQUE.q[m.qid];
            if (LENDAS.q && LENDAS.q[m.qid]) r.lg = LENDAS.q[m.qid].slice(0, 2).map(i => [LENDAS.l[i].t, LENDAS.l[i].r]); }
          return r; });
        const min = Math.round(plan.finish - 600);
        fichas[id] = { id, n: o.label, dur, min, km: Math.round(km * 10) / 10, ini: [o.lat, o.lon], conc: o.conc, freg: o.freg, s: paragens };
        lista.push([id, o.label, o.lat, o.lon, dur, min, Math.round(km * 10) / 10, paragens.length, o.conc.replace(/ \(.*\)$/, ''), paragens.slice(0, 2).map(x => short(x.n)).join(' · ')]);
      }
    }
    return { lista, fichas };
  });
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
