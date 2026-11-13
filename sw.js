// De Caminho: guarda o site no aparelho para abrir depressa e funcionar com pouca rede.
// O locais.js, o lendas.js e o notas.js têm a versão no endereço (ferramentas/versao_locais.py atualiza-a aqui e no index.html).
const CACHE = 'decaminho-locais.js?v=a987d6b50f-notas.js?v=74666e0b23-lendas.js?v=6e044cf3dc';
const FIXOS = [
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
  'https://cdn.jsdelivr.net/npm/supercluster@8.0.1/dist/supercluster.min.js'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', 'locais.js?v=a987d6b50f', 'notas.js?v=74666e0b23', 'lendas.js?v=6e044cf3dc', 'desvio.js', 'paginas.css', 'fontes/fontes.css', 'fontes/fraunces-latin.woff2', 'fontes/inter-latin.woff2', 'fontes/familjen-grotesk-latin.woff2', 'marca/lema.js', 'manifest.webmanifest'].concat(FIXOS)).catch(() => {})).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('decaminho-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  const versionado = (u.origin === location.origin && /\/(locais|lendas|notas)\.js$/.test(u.pathname) && u.search) || FIXOS.includes(r.url);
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
