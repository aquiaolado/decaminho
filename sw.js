// De Caminho: guarda o site no aparelho para abrir depressa e funcionar com pouca rede.
// O locais.js, o lendas.js e o notas.js têm a versão no endereço (ferramentas/versao_locais.py atualiza-a aqui e no index.html).
const CACHE = 'decaminho-locais.js?v=5b9e84623b-notas.js?v=89a7d0ebe2-lendas.js?v=68ea653a98-extras.js?v=474a6ad397-porque.js?v=209d2a2ca4-genericas.js?v=9b1312b711-ruas.js?v=13f02a8edf-historias.js?v=bdbc21a6c4-artigos.js?v=c1a6c15082-contos.js?v=644f65a266-pedagogicos.js?v=36cd607ea2-series.js?v=fa26f6dd95-epocas.js?v=1d4788b14b-palavras.js?v=4ff9a55d23-produtos.js?v=61a0982398-saber.js?v=e7f2316534-chao.js?v=a344bd898a-jogo.js?v=d53bd24fd4-ler.js?v=12aafc3d86-esqcor.js?v=de95a6277f-formas.js?v=b9c6494546-icones.js?v=0535f4481c-desenhos.js?v=4f733fd8c0-monumento.js?v=dbe9404064-mais.js?v=83ca421ce9-antes.js?v=0b57f18668-acesso.js?v=c2c01cf7c0-companhia.js?v=621f905b57-saidas.js?v=896296d78c-sair.js?v=1738a88b81-hora.js?v=3cb354383e-carregar.js?v=45bdfa3304-estilos.js?v=f5b013f9bf-postal.js?v=b9f4f4c656-paragens.js?v=30da020478-anos.js?v=1b13818998-agora.js?v=cc268277eb-radio.js?v=5eb71020dc-sabado.js?v=32828dec79-factos.js?v=8724f92b32-oficiais.js?v=6ae62393b2-vidafe.js?v=3b0a4c387f-contexto.js?v=c4b52ad053-paisagem.js?v=ab99d85207';
// bibliotecas no próprio site desde 13 nov 2026 (lib/), sem CDNs
const FIXOS = ['lib/leaflet/leaflet.js', 'lib/leaflet/leaflet.css', 'lib/supercluster.min.js', 'lib/maplibre/maplibre-gl.js', 'lib/maplibre/maplibre-gl.css', 'lib/maplibre/leaflet-maplibre-gl.js'];
// mapa: o que já se viu fica guardado no aparelho para funcionar sem rede (até MAX_MAPA pedidos; os mais antigos saem)
const MAPA = 'decaminho-mapa-1', MAX_MAPA = 3000;
const ehMapa = u => u.hostname === 'tiles.openfreemap.org' || u.hostname === 'tile.openstreetmap.org' || u.hostname === 'geo.dgterritorio.gov.pt'; // + fotografia aérea da DGT (15 nov 2026)

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', 'agora.js?v=cc268277eb', 'radio.js?v=5eb71020dc', 'sabado.js?v=32828dec79', 'factos.js?v=8724f92b32', 'oficiais.js?v=6ae62393b2', 'vidafe.js?v=3b0a4c387f', 'contexto.js?v=c4b52ad053', 'paisagem.js?v=ab99d85207', 'locais.js?v=5b9e84623b', 'notas.js?v=89a7d0ebe2', 'extras.js?v=474a6ad397', 'lendas.js?v=68ea653a98', 'porque.js?v=209d2a2ca4', 'genericas.js?v=9b1312b711', 'ruas.js?v=13f02a8edf', 'historias.js?v=bdbc21a6c4', 'artigos.js?v=c1a6c15082', 'contos.js?v=644f65a266', 'pedagogicos.js?v=36cd607ea2', 'series.js?v=fa26f6dd95', 'epocas.js?v=1d4788b14b', 'palavras.js?v=4ff9a55d23', 'produtos.js?v=61a0982398', 'saber.js?v=e7f2316534', 'chao.js?v=a344bd898a', 'jogo.js?v=d53bd24fd4', 'ler.js?v=12aafc3d86', 'icones.js?v=0535f4481c', 'desenhos.js?v=4f733fd8c0', 'monumento.js?v=dbe9404064', 'esqcor.js?v=de95a6277f', 'formas.js?v=b9c6494546', 'mais.js?v=83ca421ce9', 'antes.js?v=0b57f18668', 'acesso.js?v=c2c01cf7c0', 'companhia.js?v=621f905b57', 'saidas.js?v=896296d78c', 'sair.js?v=1738a88b81', 'hora.js?v=3cb354383e', 'carregar.js?v=45bdfa3304', 'estilos.js?v=f5b013f9bf', 'postal.js?v=b9f4f4c656', 'paragens.js?v=30da020478', 'anos.js?v=1b13818998', 'carregadores.js?v=e8c1bad18c', 'ler/', 'voz.js?v=04d6c89665', 'desvio.js', 'visita.js?v=f7c1e99a34', 'palavras/', 'paginas.css', 'fontes/fontes.css', 'fontes/fraunces-latin.woff2', 'fontes/inter-latin.woff2', 'fontes/familjen-grotesk-latin.woff2', 'marca/lema.js', 'instalar.js?v=2', 'querover.js?v=1', 'manifest.webmanifest'].concat(FIXOS)).catch(() => {})).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('decaminho-') && k !== CACHE && k !== MAPA).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (ehMapa(u)) {
    // mapa: do aparelho se já lá estiver, senão da rede (e guarda)
    e.respondWith(caches.open(MAPA).then(c => c.match(r).then(x => x || fetch(r).then(res => {
      if (res.ok) {
        c.put(r, res.clone());
        c.keys().then(ks => { if (ks.length > MAX_MAPA) ks.slice(0, ks.length - MAX_MAPA).forEach(k => c.delete(k)); });
      }
      return res;
    }))));
    return;
  }
  const fixo = u.origin === location.origin && FIXOS.some(f => u.pathname.endsWith('/' + f));
  const versionado = (u.origin === location.origin && /\/(locais|lendas|notas|extras)\.js$/.test(u.pathname) && u.search) || fixo;
  if (versionado) {
    // endereço com versão: nunca muda, serve-se do aparelho
    e.respondWith(caches.match(r).then(x => x || fetch(r).then(res => {
      if (res.ok) { const cp = res.clone(); caches.open(CACHE).then(c => c.put(r, cp)); }
      return res;
    })));
  } else if (u.origin === location.origin) {
    // páginas: sempre da rede (para ver logo as mudanças); sem rede, a cópia guardada
    e.respondWith(fetch(r).then(res => {
      if (res.ok) { const cp = res.clone(); caches.open(CACHE).then(c => c.put(r, cp)); }
      return res;
    }).catch(() => caches.match(r, { ignoreSearch: true })));
  }
});
