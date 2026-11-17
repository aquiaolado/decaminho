/*
 * desvio.js — distâncias e desvios reais pela estrada, com o OSRM público (gratuito).
 *
 * Feito para o De Caminho, pensado para poder ser reutilizado noutros sites:
 * não depende de nada do site (nem do mapa, nem da lista de locais). Basta incluir o ficheiro.
 *
 *   Desvio.distancias(origem, pontos, {perfil})  -> Promise<[{km, min} | null, ...]>
 *       distância e tempo pela estrada da origem até cada ponto.
 *   Desvio.desvios(A, B, pontos, {perfil})       -> Promise<{base:{km,min}, lista:[{km, min, viaKm} | null, ...]}>
 *       quanto mais se anda por passar em cada ponto no caminho de A para B:
 *       (A → ponto → B) − (A → B), pela estrada.
 *   Desvio.matriz(pontos, {perfil})              -> Promise<{km:[[...]], min:[[...]]}>
 *       distâncias pela estrada entre todos os pontos (até 40), para percursos a pé.
 *   Desvio.linhaReta(a, b)                       -> km em linha reta (para quando não há rede).
 *
 * Os pontos são objetos {lat, lon}. perfil: 'carro' (por omissão), 'pe' ou 'bicicleta'.
 * Se o serviço falhar (sem rede, limite atingido, demora), as promessas são rejeitadas:
 * quem chama deve continuar com a linha reta.
 *
 * Regras dos serviços gratuitos (respeitadas aqui):
 *  - router.project-osrm.org (carro): https://github.com/Project-OSRM/osrm-backend/wiki/Api-usage-policy
 *  - routing.openstreetmap.de, da FOSSGIS (a pé e de bicicleta): https://routing.openstreetmap.de/about.html
 *  No máximo um pedido por segundo, sem uso intensivo, e com atribuição visível
 *  («Percursos: OSRM / FOSSGIS, dados © OpenStreetMap»). Por isso: fila com 1,1 s entre pedidos
 *  a cada servidor, até 40 pontos por pedido (uma tabela pede tudo de uma vez), respostas guardadas
 *  em memória, e quem chama deve pedir só quando a posição muda de forma visível.
 */
(function (g) {
  'use strict';
  const SERV = {
    carro: 'https://router.project-osrm.org/table/v1/driving/',
    pe: 'https://routing.openstreetmap.de/routed-foot/table/v1/driving/',
    bicicleta: 'https://routing.openstreetmap.de/routed-bike/table/v1/driving/'
  };
  // plano B (14 nov 2026): se o servidor principal recusar ou demorar, tenta o outro servidor gratuito para o mesmo perfil
  // (carro: o perfil de carro da FOSSGIS) e deixa o principal de lado durante 10 minutos.
  const RESERVA = { carro: 'https://routing.openstreetmap.de/routed-car/table/v1/driving/' };
  const emBaixo = {}, PAUSA = 10 * 60 * 1000;
  const MAX_PONTOS = 40, INTERVALO = 1100, ESPERA = 9000;
  const cache = new Map(), MAX_CACHE = 300;
  const ultimo = {};      // hora do último pedido a cada servidor
  const filas = {};       // cadeia de promessas por servidor (um pedido de cada vez)

  const rad = d => d * Math.PI / 180;
  function linhaReta(a, b) {
    const x = rad(b.lat - a.lat), y = rad(b.lon - a.lon);
    const h = Math.sin(x / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(y / 2) ** 2;
    return 2 * 6371 * Math.asin(Math.sqrt(h));
  }
  const coord = p => (+p.lon).toFixed(5) + ',' + (+p.lat).toFixed(5);
  const servidor = perfil => SERV[perfil] || SERV.carro;
  const dorme = ms => new Promise(r => setTimeout(r, ms));

  // um pedido de cada vez a cada servidor, com pelo menos 1,1 s entre pedidos
  function naFila(base, tarefa) {
    const antes = filas[base] || Promise.resolve();
    const esta = antes.catch(() => {}).then(async () => {
      const falta = (ultimo[base] || 0) + INTERVALO - Date.now();
      if (falta > 0) await dorme(falta);
      ultimo[base] = Date.now();
      return tarefa();
    });
    filas[base] = esta.catch(() => {});
    return esta;
  }

  // tabela OSRM: distâncias (m) e tempos (s) das origens aos destinos (índices em pts)
  async function tabela(pts, origens, destinos, perfil) {
    const prim = servidor(perfil), res = RESERVA[perfil];
    if (res && (emBaixo[prim] || 0) > Date.now()) return tabelaEm(res, pts, origens, destinos);
    try { return await tabelaEm(prim, pts, origens, destinos); }
    catch (e) {
      if (!res || /demasiados|não há caminho/.test(e.message)) throw e;
      emBaixo[prim] = Date.now() + PAUSA;
      return tabelaEm(res, pts, origens, destinos);
    }
  }
  async function tabelaEm(base, pts, origens, destinos) {
    if (pts.length > MAX_PONTOS) throw new Error('demasiados pontos para um pedido (' + pts.length + ')');
    const url = base + pts.map(coord).join(';') + '?annotations=distance,duration' +
      (origens ? '&sources=' + origens.join(';') : '') + (destinos ? '&destinations=' + destinos.join(';') : '');
    if (cache.has(url)) return cache.get(url);
    const r = await naFila(base, async () => {
      if (cache.has(url)) return cache.get(url);
      const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null;
      const t = ctl && setTimeout(() => ctl.abort(), ESPERA);
      try {
        const res = await fetch(url, ctl ? { signal: ctl.signal } : {});
        if (!res.ok) throw new Error('OSRM respondeu ' + res.status);
        const j = await res.json();
        if (j.code !== 'Ok' || !j.distances) throw new Error('OSRM: ' + (j.message || j.code));
        return { km: j.distances.map(l => l.map(v => v == null ? null : v / 1000)), min: j.durations ? j.durations.map(l => l.map(v => v == null ? null : v / 60)) : null };
      } finally { if (t) clearTimeout(t); }
    });
    if (cache.size >= MAX_CACHE) cache.delete(cache.keys().next().value);
    cache.set(url, r);
    return r;
  }
  const cel = (t, i, j) => t.km[i][j] == null ? null : { km: t.km[i][j], min: t.min ? t.min[i][j] : null };

  // divide listas grandes em pedidos de até 40 pontos
  async function aos(pontos, cabe, faz) {
    const out = [];
    for (let i = 0; i < pontos.length; i += cabe) out.push(...await faz(pontos.slice(i, i + cabe)));
    return out;
  }

  function distancias(origem, pontos, op) {
    const perfil = (op && op.perfil) || 'carro';
    return aos(pontos, MAX_PONTOS - 1, async parte => {
      const t = await tabela([origem].concat(parte), [0], parte.map((_, i) => i + 1), perfil);
      return parte.map((_, i) => cel(t, 0, i));
    });
  }

  async function desvios(A, B, pontos, op) {
    const perfil = (op && op.perfil) || 'carro';
    let base = null;
    const lista = await aos(pontos, MAX_PONTOS - 2, async parte => {
      // pts: 0 = A, 1 = B, 2.. = pontos. Origens: A e os pontos; destinos: B e os pontos.
      const pts = [A, B].concat(parte), idx = parte.map((_, i) => i + 2);
      const t = await tabela(pts, [0].concat(idx), [1].concat(idx), perfil);
      // linha 0 = A; linhas 1.. = pontos. Coluna 0 = B; colunas 1.. = pontos.
      const ab = cel(t, 0, 0); if (!ab) throw new Error('não há caminho de A para B');
      base = base || ab;
      return parte.map((_, i) => {
        const ap = cel(t, 0, i + 1), pb = cel(t, i + 1, 0);
        if (!ap || !pb) return null;
        return { km: Math.max(0, ap.km + pb.km - ab.km), min: ap.min != null && pb.min != null && ab.min != null ? Math.max(0, ap.min + pb.min - ab.min) : null, viaKm: ap.km };
      });
    });
    if (!base) { const t = await tabela([A, B], [0], [1], perfil); base = cel(t, 0, 0); }
    return { base, lista };
  }

  async function matriz(pontos, op) {
    const perfil = (op && op.perfil) || 'pe';
    return tabela(pontos, null, null, perfil);
  }

  // caminho completo de carro (para «a ida toda»), com o mesmo plano B
  async function rota(A, B) { return (await rotas(A, B, false))[0]; }
  // várias maneiras de ir (17 nov 2026, «se eu for assim ou assado» da viagem de ensaio): alternativas do OSRM, com o resumo das estradas
  async function rotas(A, B, alt) {
    const c = p => (+p.lon).toFixed(5) + ',' + (+p.lat).toFixed(5), q = c(A) + ';' + c(B) + '?overview=simplified&geometries=geojson' + (alt === false ? '' : '&alternatives=true&steps=true');
    const bases = ['https://router.project-osrm.org/route/v1/driving/', 'https://routing.openstreetmap.de/routed-car/route/v1/driving/'];
    if ((emBaixo[SERV.carro] || 0) > Date.now()) bases.reverse();
    let erro;
    for (const b of bases) {
      const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null, t = ctl && setTimeout(() => ctl.abort(), 12000);
      try { const r = await fetch(b + q, ctl ? { signal: ctl.signal } : {}); if (!r.ok) throw new Error('OSRM respondeu ' + r.status); const j = await r.json(); if (j.code !== 'Ok' || !j.routes || !j.routes[0]) throw new Error('OSRM: ' + (j.message || j.code)); return j.routes; }
      catch (e) { erro = e; if (b === bases[0] && /project-osrm/.test(b)) emBaixo[SERV.carro] = Date.now() + PAUSA; }
      finally { if (t) clearTimeout(t); }
    }
    throw erro;
  }

  g.Desvio = { distancias, desvios, matriz, linhaReta, rota, rotas, MAX_PONTOS, atribuicao: 'Percursos: OSRM / FOSSGIS, dados © OpenStreetMap' };
})(typeof window !== 'undefined' ? window : globalThis);
