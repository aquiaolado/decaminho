"""Recolha lenta dos sites oficiais de turismo (De Caminho, 28/11/2026).

Corre no portátil:  python -I recolher_turismo.py   (retoma sozinho)
Lê sites.csv ao lado. Escreve em ./saida/<id>/ :
  urls.txt        todas as URLs conhecidas (sitemaps ou rastreio)
  paginas.jsonl   uma linha por página guardada: url, titulo, h1, descricao,
                  jsonld, coords, ficheiros (gpx/kml/kmz/geojson/pdf), ligacoes internas, texto (até 8000 car.)
  geo/            ficheiros GPX/KML/KMZ/GeoJSON descarregados
  estado.json     para retomar
Respeita robots.txt, 1 pedido a cada 2,5 s por site, 6 sites ao mesmo tempo.
Só biblioteca padrão do Python.
"""
import csv, gzip, html, io, json, os, re, sys, threading, time, urllib.parse, urllib.request, urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, 'saida')
UA = 'Mozilla/5.0 (compatible; DeCaminhoInventario/1.0; leitura lenta para inventario de rotas)'
PAUSA = 2.5
VERSAO = 2                  # v2 (28/11): sem amostras, todas as páginas em português de cada site
MAX_URLS_SITEMAP = 200000
MAX_RASTREIO = 30000        # páginas visitadas por site quando não há sitemap
PARALELO = 6

PALAVRAS = re.compile(r'(rota|roteiro|percurso|trilho|itinerar|circuito|passeio|caminho|caminhada|pedestre|'
                      r'route|trail|itinerary|walk|hiking|tour|grande-rota|pequena-rota|\bpr\d|\bgr\d|'
                      r'aldeia|patrimon|heritage|monument|castel|igreja|mosteiro|convento|museu|miradouro|'
                      r'ponto-de-interesse|poi|o-que-visitar|what-to-see|descobrir|discover|visitar|explore)', re.I)
LINGUAS_OUTRAS = re.compile(r'/(en|es|fr|de|it|nl|ru|ja|zh|ko|pl|sv|da|cn|en-gb|en-us|es-es|fr-fr|de-de|it-it|nl-nl)(/|$)', re.I)
EXT_GEO = re.compile(r'\.(gpx|kml|kmz|geojson)(\?|$)', re.I)
EXT_PDF = re.compile(r'\.pdf(\?|$)', re.I)
EXT_SALTAR = re.compile(r'\.(jpg|jpeg|png|gif|webp|svg|mp4|mp3|zip|docx?|xlsx?|pptx?|css|js|ico|woff2?)(\?|$)', re.I)
COORD = re.compile(r'(?<![\d.])(3[6-9]|4[0-2]|3[2-3])\.(\d{4,})\s*[,; ]\s*(-?(?:[6-9]|[12]\d|3[01])\.\d{4,})')

def dominio_de(u):
    """netloc ou '' para ligações malformadas (ex.: «Invalid IPv6 URL»), que se ignoram."""
    try: return urllib.parse.urlsplit(u).netloc
    except ValueError: return ''

def agora():
    return time.strftime('%Y-%m-%d %H:%M:%S')

class Extrator(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titulo = ''; self.h1 = ''; self.desc = ''; self.jsonld = []; self.ligacoes = []
        self.texto = []; self._em = []; self._buf = ''
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'noscript', 'nav', 'footer', 'header', 'svg'):
            self._em.append(tag)
            if tag == 'script' and (a.get('type') or '').lower() == 'application/ld+json':
                self._em[-1] = 'ld'; self._buf = ''
        if tag == 'title': self._em.append('title')
        if tag == 'h1': self._em.append('h1')
        if tag == 'meta' and (a.get('name') or a.get('property') or '').lower() in ('description', 'og:description'):
            self.desc = self.desc or (a.get('content') or '')
        if tag == 'a' and a.get('href'): self.ligacoes.append(a['href'])
        for k in ('data-lat', 'data-latitude'):
            if a.get(k): self.texto.append(' %s,%s ' % (a.get(k), a.get('data-lng') or a.get('data-lon') or a.get('data-longitude') or ''))
        if tag in ('iframe',) and a.get('src'): self.ligacoes.append(a['src'])
        if tag in ('p', 'li', 'h2', 'h3', 'h4', 'br', 'div', 'td', 'tr'): self.texto.append('\n')
    def handle_endtag(self, tag):
        if self._em and (self._em[-1] == tag or (self._em[-1] == 'ld' and tag == 'script')):
            t = self._em.pop()
            if t == 'ld':
                try: self.jsonld.append(json.loads(self._buf))
                except Exception: pass
    def handle_data(self, d):
        if self._em:
            t = self._em[-1]
            if t == 'ld': self._buf += d
            elif t == 'title': self.titulo += d
            elif t == 'h1': self.h1 += d; self.texto.append(d)
            return
        self.texto.append(d)

class Site:
    def __init__(self, sid, nome, urls):
        self.id = sid; self.nome = nome; self.urls = urls
        self.dir = os.path.join(SAIDA, sid); os.makedirs(os.path.join(self.dir, 'geo'), exist_ok=True)
        self.ultimo = 0.0; self.robots = {}
        self.fest = os.path.join(self.dir, 'estado.json')
        self.estado = json.load(open(self.fest, encoding='utf-8')) if os.path.exists(self.fest) else {'fase': 'inicio', 'feitas': [], 'erros': 0, 'notas': []}
        self.feitas = set(self.estado['feitas'])

    def guardar_estado(self):
        self.estado['feitas'] = sorted(self.feitas)
        tmp = self.fest + '.tmp'
        json.dump(self.estado, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
        os.replace(tmp, self.fest)

    def nota(self, t):
        self.estado['notas'].append(agora() + ' ' + t); print(agora(), self.id, t, flush=True)

    def pode(self, url):
        p = urllib.parse.urlsplit(url); base = p.scheme + '://' + p.netloc
        if base not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                txt = self.obter(base + '/robots.txt', robots=False)
                rp.parse((txt or b'').decode('utf-8', 'replace').splitlines())
                self.robots[base] = (rp, (txt or b'').decode('utf-8', 'replace'))
            except Exception:
                rp.parse([]); self.robots[base] = (rp, '')
        return self.robots[base][0].can_fetch(UA, url)

    def obter(self, url, robots=True, binario=False):
        if robots and not self.pode(url):
            return None
        espera = PAUSA - (time.time() - self.ultimo)
        if espera > 0: time.sleep(espera)
        self.ultimo = time.time()
        for tentativa in range(3):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'pt-PT,pt;q=0.9'})
                with urllib.request.urlopen(req, timeout=40) as r:
                    dados = r.read(15_000_000)
                    if r.headers.get('Content-Encoding') == 'gzip' or url.endswith('.gz'):
                        try: dados = gzip.decompress(dados)
                        except Exception: pass
                    self.ultimo_url = r.geturl()
                    return dados
            except urllib.error.HTTPError as e:
                if e.code in (429, 503):
                    time.sleep(30 * (tentativa + 1)); continue
                return None
            except Exception:
                time.sleep(5 * (tentativa + 1))
        self.estado['erros'] += 1
        return None

    # ---------- descoberta ----------
    def sitemaps(self, base):
        lista = []
        self.pode(base + '/')
        txt = self.robots.get(base, (None, ''))[1]
        lista += re.findall(r'(?im)^\s*sitemap:\s*(\S+)', txt)
        lista += [base + s for s in ('/sitemap.xml', '/sitemap_index.xml', '/wp-sitemap.xml', '/sitemap/sitemap.xml')]
        vistos, urls, fila = set(), [], list(dict.fromkeys(lista))
        while fila and len(urls) < MAX_URLS_SITEMAP:
            sm = fila.pop(0)
            if sm in vistos: continue
            vistos.add(sm)
            d = self.obter(sm)
            if not d or b'<' not in d[:500]: continue
            t = d.decode('utf-8', 'replace')
            locs = [html.unescape(x.strip()) for x in re.findall(r'<loc>\s*(.*?)\s*</loc>', t, re.S)]
            if '<sitemapindex' in t:
                fila += [l for l in locs if l not in vistos]
            else:
                urls += locs
        return urls

    def rastrear(self, base):
        dominio = urllib.parse.urlsplit(base).netloc
        fila, vistos, urls = [base + '/'], set(), []
        while fila and len(vistos) < MAX_RASTREIO:
            u = fila.pop(0)
            if u in vistos: continue
            vistos.add(u)
            d = self.obter(u)
            if not d: continue
            urls.append(u)
            ex = Extrator()
            try: ex.feed(d.decode('utf-8', 'replace'))
            except Exception: continue
            for h in ex.ligacoes:
                try: v = urllib.parse.urljoin(u, h).split('#')[0]
                except ValueError: continue
                if dominio_de(v) == dominio and not EXT_SALTAR.search(v) and not EXT_PDF.search(v) and v not in vistos and not LINGUAS_OUTRAS.search(v):
                    fila.append(v)
        return urls

    def descobrir(self):
        todas = []
        for u in self.urls:
            p = urllib.parse.urlsplit(u); base = p.scheme + '://' + p.netloc
            casa = self.obter(base + '/')
            if casa is None:
                self.nota('não abre: ' + base); continue
            sm = self.sitemaps(base)
            self.nota('%s: %d URLs no sitemap' % (base, len(sm)))
            if len(sm) < 20:
                sm = self.rastrear(base); self.nota('%s: %d URLs por rastreio' % (base, len(sm)))
            todas += sm
        todas = list(dict.fromkeys(todas))
        open(os.path.join(self.dir, 'urls.txt'), 'w', encoding='utf-8').write('\n'.join(todas))
        return todas

    def escolher(self, todas):
        # sem amostras: todas as páginas (só se tiram imagens/ficheiros e as outras línguas quando há português)
        cand = [u for u in todas if not EXT_SALTAR.search(u) and not EXT_PDF.search(u)]
        tem_pt = any(re.search(r'/pt(-pt)?(/|$)', u) for u in cand)
        if tem_pt or any(not LINGUAS_OUTRAS.search(u) for u in cand):
            sem_outras = [u for u in cand if not LINGUAS_OUTRAS.search(u)]
            if sem_outras: cand = sem_outras
        # rotas e percursos primeiro
        cand.sort(key=lambda u: (0 if re.search(r'rota|roteiro|percurso|trilho|itinerar|route|trail|caminho|pr\d|gr\d', u, re.I) else 1 if PALAVRAS.search(u) else 2, len(u)))
        return cand

    # ---------- páginas ----------
    def pagina(self, url, out):
        d = self.obter(url)
        if not d: return
        if EXT_GEO.search(url):
            self.guardar_geo(url, d); return
        ex = Extrator()
        try: ex.feed(d.decode('utf-8', 'replace'))
        except Exception: return
        texto = re.sub(r'[ \t\r\f\v]+', ' ', ''.join(ex.texto))
        texto = re.sub(r'\n\s*\n+', '\n', texto).strip()
        ligs = []; ficheiros = []
        for h in ex.ligacoes:
            try: v = urllib.parse.urljoin(url, h).split('#')[0]
            except ValueError: continue
            if EXT_GEO.search(v) or EXT_PDF.search(v): ficheiros.append(v)
            elif dominio_de(v) and dominio_de(v) == dominio_de(url): ligs.append(v)
            elif re.search(r'google\.[a-z.]+/maps|maps\.app|openstreetmap|wikiloc|komoot|outdooractive', v): ficheiros.append(v)
        coords = list(dict.fromkeys('%s.%s,%s' % m for m in COORD.findall(texto + ' ' + ' '.join(ex.ligacoes))))[:200]
        reg = {'url': url, 'titulo': html.unescape(ex.titulo.strip())[:300], 'h1': ex.h1.strip()[:300],
               'descricao': ex.desc[:600], 'jsonld': ex.jsonld[:10], 'coords': coords,
               'ficheiros': list(dict.fromkeys(ficheiros))[:100], 'ligacoes': list(dict.fromkeys(ligs))[:400],
               'texto': texto[:8000]}
        out.write(json.dumps(reg, ensure_ascii=False) + '\n'); out.flush()
        for f in reg['ficheiros']:
            if f in self.feitas: continue
            if EXT_GEO.search(f):
                g = self.obter(f, binario=True)
                if g: self.guardar_geo(f, g)
                self.feitas.add(f)
            elif EXT_PDF.search(f) and PALAVRAS.search(urllib.parse.unquote(f)):
                g = self.obter(f, binario=True)   # folhetos de rotas e percursos
                if g and g[:4] == b'%PDF': self.guardar_geo(f, g, 'pdf')
                self.feitas.add(f)

    def guardar_geo(self, url, d, pasta='geo'):
        os.makedirs(os.path.join(self.dir, pasta), exist_ok=True)
        nome = re.sub(r'[^A-Za-z0-9._-]+', '_', urllib.parse.unquote(url.split('?')[0].rsplit('/', 1)[-1]))[-120:]
        open(os.path.join(self.dir, pasta, nome), 'wb').write(d)

    def correr(self):
        try:
            if self.estado.get('versao', 1) < VERSAO:
                self.estado['fase'] = 'inicio'; self.estado['versao'] = VERSAO; self.nota('versão %d: volta a descobrir todas as URLs (as páginas já lidas não se repetem)' % VERSAO)
            if self.estado['fase'] == 'feito': return
            if self.estado['fase'] == 'inicio' or not os.path.exists(os.path.join(self.dir, 'urls.txt')):
                todas = self.descobrir(); self.estado['fase'] = 'paginas'; self.guardar_estado()
            else:
                todas = open(os.path.join(self.dir, 'urls.txt'), encoding='utf-8').read().split('\n')
            esc = self.escolher([u for u in todas if u])
            self.nota('%d páginas escolhidas' % len(esc))
            with open(os.path.join(self.dir, 'paginas.jsonl'), 'a', encoding='utf-8') as out:
                for i, u in enumerate(esc):
                    if u in self.feitas: continue
                    self.pagina(u, out); self.feitas.add(u)
                    if i % 25 == 0: self.guardar_estado()
            self.estado['fase'] = 'feito'; self.nota('feito'); self.guardar_estado()
        except Exception as e:
            self.nota('ERRO %r' % e); self.guardar_estado()

def main():
    sites = []
    with open(os.path.join(AQUI, 'sites.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter=';'):
            if len(sys.argv) > 1 and r['id'] not in sys.argv[1:]: continue
            sites.append(Site(r['id'], r['nome'], [u for u in r['urls'].split('|') if u]))
    with ThreadPoolExecutor(PARALELO) as ex:
        list(ex.map(lambda s: s.correr(), sites))
    resumo = {}
    for s in sites:
        n = sum(1 for _ in open(os.path.join(s.dir, 'paginas.jsonl'), encoding='utf-8')) if os.path.exists(os.path.join(s.dir, 'paginas.jsonl')) else 0
        resumo[s.id] = {'fase': s.estado['fase'], 'paginas': n, 'geo': len(os.listdir(os.path.join(s.dir, 'geo'))), 'erros': s.estado['erros'], 'notas': s.estado['notas'][-6:]}
    json.dump(resumo, open(os.path.join(SAIDA, 'resumo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('FIM', agora())

if __name__ == '__main__':
    main()
