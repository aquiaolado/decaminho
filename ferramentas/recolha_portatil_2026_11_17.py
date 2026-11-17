#!/usr/bin/env python3
"""Recolhas de 17 nov 2026 que só correm no portátil (a nuvem não chega ao Commons, ao Overpass nem à DGT).
Só biblioteca padrão. Correr na raiz do repositório decaminho:  py ferramentas/recolha_portatil_2026_11_17.py [--horas 2]
Escreve em dados/ideias-2026-11-17/:
  fotos_antigas.json  «Antes e agora»: fotografias antigas (até 1960) de licença livre, da categoria do Commons de cada local
  acesso_osm.json     acessibilidade (wheelchair=*) do OpenStreetMap em património, museus e miradouros de Portugal
  dgt_servicos.json   serviços WMS da DGT com cartografia antiga (para «Mapa antigo»), com o texto das condições de uso
Grava a meio (pode parar-se e voltar a correr: continua de onde ficou)."""
import json, os, re, sys, time, html, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
ERROS = [0]
UA = {'User-Agent': 'decaminho-recolha/1.0 (projeto pessoal, sem fins comerciais)'}
D = 'dados/ideias-2026-11-17/'
HORAS = float(sys.argv[sys.argv.index('--horas') + 1]) if '--horas' in sys.argv else 2.0
FIM = time.time() + HORAS * 3600

def get(url, data=None, t=60):
    for i in range(5):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            return urllib.request.urlopen(req, timeout=t).read()
        except Exception as e:
            ERROS[0] += 1
            if '404' in str(e): return b''
            time.sleep(30 if '429' in str(e) else 2 * (i + 1))  # 429: o Commons pede para abrandar
    return b''

def limpa(s, n=300):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))
    return re.sub(r'\s+', ' ', s).strip()[:n]

# ---------- 1. fotografias antigas ----------
LIVRE = re.compile(r'public domain|^pd|cc0|cc[ -]by(-sa)?[ -]\d|cc[ -]by(-sa)?$', re.I)
NAO = re.compile(r'\bnc\b|\bnd\b|non-?commercial|fair use|no derivative', re.I)
VELHA = re.compile(r'old photograph|fotografias antigas|\b1[89]\d0s\b|\b18\d\d\b|\b19[0-5]\d\b|\b(18|19th|early 20th) century', re.I)

def ano_de(meta):
    v = limpa(meta.get('DateTimeOriginal', {}).get('value', ''), 80)
    m = re.search(r'\b(1[89]\d\d)\b', v)
    if m: return int(m.group(1))
    m = re.search(r'\b(1[89])\d0s\b', v)
    return int(m.group(0)[:4]) if m else None

def ficheiros(cat):
    u = ('https://commons.wikimedia.org/w/api.php?action=query&format=json&maxlag=5&generator=categorymembers'
         '&gcmtype=file&gcmlimit=100&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=900&gcmtitle=' + urllib.parse.quote('Category:' + cat))
    j = json.loads(get(u) or b'{}')
    return list(j.get('query', {}).get('pages', {}).values())

def subcats(cat):
    u = ('https://commons.wikimedia.org/w/api.php?action=query&format=json&maxlag=5&list=categorymembers&cmtype=subcat&cmlimit=200&cmtitle='
         + urllib.parse.quote('Category:' + cat))
    j = json.loads(get(u) or b'{}')
    return [c['title'][9:] for c in j.get('query', {}).get('categorymembers', [])]

def fotos_antigas():
    cats = json.load(open(D + 'categorias.json', encoding='utf-8'))
    saida = D + 'fotos_antigas.json'
    res = json.load(open(saida, encoding='utf-8')) if os.path.exists(saida) else {'feitos': [], 'fotos': {}}
    feitos = set(res['feitos'])
    src = open('locais.js', encoding='utf-8').read(); raw = json.loads(src[src.index('{'):src.rindex('}') + 1])['d']
    peso = {}
    for r in raw:
        c = (r[5] or '').lower(); w = 0 if 'mundial' in c else 1 if 'monumento nacional' in c else 2 if 'interesse p' in c else 3 if 'sem prote' not in c else 4
        if r[8]: peso[r[8]] = min(w, peso.get(r[8], 9))
    fila = [(q, c) for q, c in sorted(cats.items(), key=lambda x: (peso.get(x[0], 9), x[0])) if q not in feitos]
    def busca(qc):
        q, cat = qc; pags = ficheiros(cat)
        for sc in subcats(cat):
            if VELHA.search(sc): pags += ficheiros(sc)
        return q, pags
    ex = ThreadPoolExecutor(2)  # 4 dava muitas recusas do Commons
    for n, (q, pags) in enumerate(ex.map(busca, fila)):
        if time.time() > FIM: print('tempo esgotado: volta a correr para continuar'); ex.shutdown(cancel_futures=True); break
        boas = []
        for p in pags:
            ii = (p.get('imageinfo') or [{}])[0]; me = ii.get('extmetadata', {})
            lic = limpa(me.get('LicenseShortName', {}).get('value', ''), 60)
            if not LIVRE.search(lic) or NAO.search(lic + ' ' + limpa(me.get('UsageTerms', {}).get('value', ''), 200)): continue
            ano = ano_de(me); cs = me.get('Categories', {}).get('value', '')
            if ano is None and not VELHA.search(cs + ' ' + p['title']): continue
            if ano is not None and ano > 1960: continue
            if not ii.get('thumburl'): continue
            boas.append({'f': p['title'][5:], 'u': ii['thumburl'], 'w': ii.get('thumbwidth'), 'h': ii.get('thumbheight'),
                         'ano': ano, 'aut': limpa(me.get('Artist', {}).get('value', ''), 120) or 'desconhecido',
                         'lic': lic, 'licurl': me.get('LicenseUrl', {}).get('value', ''),
                         'desc': limpa(me.get('ImageDescription', {}).get('value', ''), 220)})
        if boas:
            boas.sort(key=lambda b: (b['ano'] or 1955))
            res['fotos'][q] = boas[:4]
        res['feitos'].append(q); feitos.add(q)
        if n % 500 == 499 and '--push' in sys.argv: json.dump(res, open(saida, 'w', encoding='utf-8'), ensure_ascii=False); envia()
        if n % 50 == 0:
            json.dump(res, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
            print(f'{len(feitos)}/{len(cats)} categorias, {len(res["fotos"])} locais com foto antiga, {ERROS[0]} falhas')
    json.dump(res, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
    print('fotos antigas:', len(res['fotos']), 'locais;', len(feitos), 'de', len(cats), 'categorias vistas')

def envia():
    """Com --push: junta e envia os dados para o ramo dados/ideias-2026-11-17 (nunca para o main)."""
    import subprocess
    r = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True)
    r('add', D); r('commit', '-m', 'Recolha de fotos antigas (portátil)')
    r('pull', '--no-edit', '--no-rebase', 'origin', 'dados/ideias-2026-11-17'); print('push:', r('push', 'origin', 'HEAD:dados/ideias-2026-11-17').returncode)

# ---------- 2. acessibilidade ----------
def acesso():
    q = """[out:json][timeout:300];area["ISO3166-1"="PT"][admin_level=2]->.a;
(nwr["wheelchair"]["historic"](area.a);nwr["wheelchair"]["heritage"](area.a);
 nwr["wheelchair"]["tourism"~"^(museum|attraction|viewpoint|gallery|artwork)$"](area.a);
 nwr["wheelchair"]["amenity"="place_of_worship"]["building"~"church|chapel|cathedral"](area.a););out center tags;"""
    j = json.loads(get('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': q}).encode(), 400) or b'{}')
    out = []
    for e in j.get('elements', []):
        t = e.get('tags', {}); c = e.get('center') or e
        if 'lat' not in c: continue
        out.append({'id': e['type'][0] + str(e['id']), 'lat': round(c['lat'], 5), 'lon': round(c['lon'], 5), 'nome': t.get('name', ''),
                    'wd': t.get('wikidata', ''), 'cr': t['wheelchair'], 'desc': t.get('wheelchair:description:pt') or t.get('wheelchair:description', ''),
                    'wc': t.get('toilets:wheelchair', '')})
    json.dump(out, open(D + 'acesso_osm.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('acessibilidade OSM:', len(out), 'elementos')

# ---------- 3. cartografia antiga da DGT ----------
def dgt():
    res = {'indice': limpa(get('https://geo.dgterritorio.gov.pt/wms/').decode('utf-8', 'replace'), 20000), 'servicos': {}}
    nomes = set(re.findall(r'wms/([A-Za-z0-9_\-]+)', get('https://geo.dgterritorio.gov.pt/wms/').decode('utf-8', 'replace')))
    nomes |= {'cartografiahistorica', 'cartahistorica', 'cartacorografica', 'cartacorografica100k', 'cartamilitar', 'cartografia-historica', 'cadastro', 'ortos1947', 'ortos1958'}
    for n in sorted(nomes):
        x = get(f'https://geo.dgterritorio.gov.pt/wms/{n}?service=WMS&request=GetCapabilities', t=40).decode('utf-8', 'replace')
        if '<Layer' not in x: continue
        res['servicos'][n] = {'titulo': limpa(''.join(re.findall(r'<Title>(.*?)</Title>', x)[:1]), 200),
                              'camadas': re.findall(r'<Name>(.*?)</Name>', x)[:40],
                              'condicoes': limpa(' '.join(re.findall(r'<(?:AccessConstraints|Fees)>(.*?)</', x, re.S)), 600),
                              'crs': sorted(set(re.findall(r'<(?:CRS|SRS)>(EPSG:\d+)</', x)))[:12]}
    json.dump(res, open(D + 'dgt_servicos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DGT:', len(res['servicos']), 'serviços lidos')

# ---------- 3b. mapas antigos no catálogo nacional (SNIG, GeoNetwork): serviços WMS e licença ----------
def mapas():
    res = {}
    for termo in ('cartografia histórica', 'Carta Corográfica', 'Carta Militar antiga', 'cartografia antiga', 'planta histórica'):
        u = 'https://snig.dgterritorio.gov.pt/rndg/srv/por/q?_content_type=json&fast=index&from=1&to=40&any=' + urllib.parse.quote(termo)
        t = get(u, t=60).decode('utf-8', 'replace')
        try:
            j = json.loads(t); md = j.get('metadata', [])
            md = md if isinstance(md, list) else [md]
            res[termo] = [{'titulo': m.get('title') or m.get('defaultTitle'), 'uuid': (m.get('geonet:info') or {}).get('uuid'),
                           'links': [l for l in (m.get('link') if isinstance(m.get('link'), list) else [m.get('link')]) if l and ('wms' in str(l).lower() or 'wmts' in str(l).lower())],
                           'licenca': m.get('legalConstraints') or m.get('useLimitation') or m.get('licence')} for m in md]
        except Exception as e:
            res[termo] = {'erro': str(e), 'inicio': t[:800]}
    json.dump(res, open(D + 'mapas_snig.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SNIG:', {k: (len(v) if isinstance(v, list) else 'erro') for k, v in res.items()})

if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    so = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else ''
    if so in ('', 'dgt'): dgt()
    if so in ('', 'mapas'): mapas()
    if so in ('', 'acesso'): acesso()
    if so in ('', 'fotos'): fotos_antigas()
    if '--push' in sys.argv: envia()
