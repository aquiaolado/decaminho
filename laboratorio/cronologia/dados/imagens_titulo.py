#!/usr/bin/env python3
"""Imagens próprias para os momentos que só tinham o retrato de quem reinava (29 nov 2026, pedido do Paulo:
«o Ibn Qasi até tem uma estátua em Portugal; porque não está a fotografia no cartão dele? E isso em todos os cartões»).

A primeira passagem (imagens_auto.py) procurava com os nomes do título e do texto juntos e ficava muitas vezes com o lugar
(«Silves») em vez da pessoa («Ibn Qasi»). Esta passagem olha só para o TÍTULO, por esta ordem:
  1. artigo da pt.wikipedia com o nome exato do título ou do seu nome próprio (segue redirecionamentos: Ibn Qasi -> Ibne Caci);
  2. ficheiros da Commons cujo nome contém um nome raro do título (prefere estátua, retrato, busto, monumento);
  3. procura na pt.wikipedia só com os nomes do título; o artigo tem de partilhar um nome raro com o título.
Só licenças livres; nada de brasões, bandeiras, mapas de localização, logótipos; a mesma imagem serve no máximo 4 momentos.
Correr: python imagens_titulo.py  (retoma onde ficou) -> imagens_titulo.tsv; depois build3.py, imagens_baixar.py, build3.py."""
import csv, collections, html, io, json, os, pathlib, re, sys, time, unicodedata, urllib.parse, urllib.request
D = pathlib.Path(__file__).resolve().parent
UA = {'User-Agent': 'decaminho-cronologia/1.0 (https://decaminho.pt)'}
LIVRE = re.compile(r'^(public domain|pd|cc0|cc by(-sa)? \d|cc-by(-sa)?-\d|attribution|no restrictions|copyrighted free use)', re.I)
MAU = re.compile(r'coat|arms|bras[aã]o|bandeira|flag|logo|seal|selo|emblem|locat|locator|mapa_de_localiza|signature|assinatura|icon|symbol|s[ií]mbolo|'
                 r'satellite|skyline|skyscraper|collage|colagem|panorama|aerial|montage|wikidata|commons-|edit-|arrows', re.I)
EXT = ('.svg', '.pdf', '.tif', '.tiff', '.gif', '.webm', '.ogg', '.ogv', '.mp3', '.wav', '.djvu')
LUGAR = re.compile(r'(?i)placa|plaque|\brua\b|avenida|street|biblioteca|library|escola|school|est[aá]dio|stadium|casa-museu|museu|tumulo|grave|tomb')
PREF = set('retrato portrait of de do da dos das estatua statue busto bust monumento monument a ao d dom dona the general cardeal padre frei '
           'rei king queen rainha infante infanta principe prince marques conde duque bispo'.split())
BOM = re.compile(r'(?i)est[aá]tua|statue|retrato|portrait|busto|bust|monumento|monument')
GERAL = set('portugal portugues portuguesa portugueses lisboa porto brasil espanha india africa europa europeia rei reino rainha igreja estado governo '
            'assembleia republica camara sao santa santo dom dona nacional partido conselho ministro presidente cidade guerra norte sul '
            'janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro morre nasce morte nascimento '
            'primeira primeiro nova novo grande lei tratado batalha paz carta concilio cortes ordem'.split())
STOP = set('o a os as um uma de do da dos das em no na nos nas e com por para pelo pela ao aos entre sem sob sobre d'.split())


def norm(s): return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
def limpa(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape(s or ''))).strip()[:120]


def api(base, **p):
    p.update(format='json', formatversion=2)
    req = urllib.request.Request(base + '?' + urllib.parse.urlencode(p), headers=UA)
    for t in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception: time.sleep(5 * (t + 1))
    return {}


WP, CO = 'https://pt.wikipedia.org/w/api.php', 'https://commons.wikimedia.org/w/api.php'
rows = list(csv.DictReader(io.open(D / 'cronologia.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
DF = collections.Counter()
for r in rows: DF.update(set(re.findall(r'[a-z0-9]+', norm(r['titulo'] + ' ' + r['texto']))))


# palavras que aparecem com minúscula algures (perdão, incêndio, retornados...) não são nomes próprios
LOW = set()
for r in rows: LOW.update(norm(w) for w in re.findall(r"(?<![\wÀ-ÿ])[a-zà-ÿ][\wÀ-ÿ]*", r['titulo'] + ' ' + r['texto']))


# palavras vistas com maiúscula a meio de uma frase (nomes a sério, não só o início de um título como «Palco» ou «Fomes»)
MEIO = set()
for r in rows:
    for fr in re.split(r'(?<=[.!?:])\s+', r['titulo'] + '. ' + r['texto']):
        MEIO.update(norm(w) for w in re.findall(r"[\wÀ-ÿ]+", fr)[1:] if w[0].isupper())


def raro(w): w = norm(w); return len(w) >= 3 and w not in GERAL and w not in STOP and w not in LOW and w in MEIO


def encaixa(artigo, r, nomes_t):
    """O artigo trazido pela procura é mesmo deste momento? Partilha os nomes do título e quase não traz palavras de fora."""
    a = [w for w in re.findall(r'[a-z0-9]+', norm(re.sub(r'\s*\(.*?\)', '', artigo))) if w not in STOP and not re.fullmatch(r'[ivxl]+', w)]
    txt = set(re.findall(r'[a-z0-9]+', norm(r['titulo'] + ' ' + r['texto'])))
    com = [w for w in a if w in {norm(x) for x in nomes_t}]
    fora = [w for w in a if w not in txt]
    par = re.findall(r'\((.*?)\)', artigo)
    if par and any(w not in txt and w not in STOP for w in re.findall(r'[a-z]{3,}', norm(par[0]))): return False   # Cochim (galinha)
    return bool(com) and not fora


# momentos que já têm imagem própria (à mão ou automática aceite) ficam como estão
tem = set()
for l in io.open(D / 'imagens.tsv', encoding='utf-8'):
    i = l.split('\t')[0]
    if (D.parent / 'img' / (i + '.jpg')).exists(): tem.add(i)
for l in io.open(D / 'imagens_auto_aceites.tsv', encoding='utf-8'): tem.add(l.split('\t')[0])
FORA = {l.strip() for l in io.open(D / 'imagens_fora.txt', encoding='utf-8')} if (D / 'imagens_fora.txt').exists() else set()

SAI = D / ('imagens_titulo_teste.tsv' if len(sys.argv) > 1 else 'imagens_titulo.tsv')
feito, usos = {}, collections.Counter()
if SAI.exists():
    for l in io.open(SAI, encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if p[0] != 'id': feito[p[0]] = p
for p in feito.values():
    if len(p) > 1 and p[1]: usos[p[1]] += 1
out = io.open(SAI, 'a', encoding='utf-8', newline='\n')
if not feito: out.write('id\tficheiro\tautor\tlicenca\tcommons\tthumb\tartigo\tvia\n')
pend = [r for r in rows if r['id'] not in tem and r['id'] not in FORA and r['id'] not in feito]
if len(sys.argv) > 1: pend = pend[::len(pend) // int(sys.argv[1])][:int(sys.argv[1])] + [r for r in rows if r['id'] == 'hd240']  # amostra
print(len(pend), 'momentos por procurar', flush=True)


def nomes(t):
    ws = re.findall(r"[A-Za-zÀ-ÿ][\wÀ-ÿ'’.-]*", t)
    return [w.strip('.') for w in ws if w[0].isupper() and norm(w.strip('.')) not in STOP]


def candidatos(t):
    """Títulos de artigo a experimentar à letra: o título, sem artigo inicial, e a maior sequência de nomes próprios."""
    t = t.strip(); c = [t, re.sub(r'^(O|A|Os|As|Um|Uma)\s+', '', t)]
    c = [x for x in c if all(raro(w) for w in re.findall(r"[\wÀ-ÿ]+", x) if norm(w) not in STOP)]
    for m in re.finditer(r"(?:[A-ZÀ-Ý][\wÀ-ÿ'’.-]*)(?:\s+(?:de|da|do|dos|das|e|ibn|ben|al|el|von|van)?\s*[A-ZÀ-Ý][\wÀ-ÿ'’.-]*)*", t):
        c.append(m.group(0).strip())
    vis, r = set(), []
    for x in c:
        ws = [w for w in re.findall(r"[\wÀ-ÿ]+", x) if norm(w) not in STOP]
        if x and x not in vis and ws and all(raro(w) for w in ws): vis.add(x); r.append(x)
    return r


def bom_ficheiro(f): return f and not MAU.search(f) and not f.lower().endswith(EXT)


META = {}


def meta(fs):
    fs = [f for f in {f.replace(' ', '_') for f in fs} if f not in META]
    for i in range(0, len(fs), 40):
        r = api(CO, action='query', prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=500, titles='|'.join('File:' + f for f in fs[i:i + 40]))
        for pg in r.get('query', {}).get('pages', []):
            k = pg['title'][5:].replace(' ', '_')
            if not pg.get('imageinfo'): META[k] = None; continue
            ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {})
            aut = re.sub(r'^(.+?)\1$', r'\1', limpa(em.get('Artist', {}).get('value')) or '')
            aut = re.sub(r'(?i)^unknown( author)?$', 'autor desconhecido', aut) or 'autor desconhecido'
            META[k] = (limpa(em.get('LicenseShortName', {}).get('value')), aut, ii.get('descriptionurl'), ii.get('thumburl'))
        for f in fs[i:i + 40]: META.setdefault(f, None)


def serve(f):
    f = f.replace(' ', '_'); meta([f]); m = META.get(f)
    return m if m and LIVRE.match(m[0]) and m[3] and usos[f] < 4 else None


# passo 1 em lote: títulos exatos na pt.wikipedia
cand = {r['id']: candidatos(r['titulo']) for r in pend}
todos = sorted({c for cs in cand.values() for c in cs})
EXATO = {}
for i in range(0, len(todos), 50):
    r = api(WP, action='query', titles='|'.join(todos[i:i + 50]), prop='pageimages|pageprops', piprop='name', redirects=1)
    q = r.get('query', {}); mp = {}
    for x in q.get('normalized', []) + q.get('redirects', []): mp[x['from']] = x['to']
    pgs = {p['title']: p for p in q.get('pages', [])}
    for t in todos[i:i + 50]:
        tt = t
        while tt in mp and mp[tt] != tt: tt = mp[tt]
        p = pgs.get(tt)
        if p and not p.get('missing') and 'disambiguation' not in (p.get('pageprops') or {}) and p.get('pageimage'):
            EXATO[t] = (p['title'], p['pageimage'])
    time.sleep(0.2)
print('passo 1:', len(EXATO), 'títulos com artigo', flush=True)

for k, r in enumerate(pend):
    res = None
    for c in cand[r['id']]:
        if c in EXATO and bom_ficheiro(EXATO[c][1]) and (len(c.split()) > 1 or set(re.findall(r'[a-z]{3,}', norm(EXATO[c][0]))) & {norm(c)}):
            m = serve(EXATO[c][1])
            if m: res = (EXATO[c][1], m, EXATO[c][0], 'titulo'); break
    rs = [w for w in nomes(r['titulo']) if raro(w)]
    if not res and rs:
        q = ' '.join(rs[:4])
        g = api(CO, action='query', generator='search', gsrsearch='filetype:bitmap ' + q, gsrnamespace=6, gsrlimit=12, prop='imageinfo',
                iiprop='url|extmetadata', iiurlwidth=500)
        fs = []
        for pg in sorted(g.get('query', {}).get('pages', []), key=lambda x: x.get('index', 99)):
            f = pg['title'][5:].replace(' ', '_'); nf = norm(f.replace('_', ' '))
            if not bom_ficheiro(f) or not pg.get('imageinfo'): continue
            if LUGAR.search(f): continue
            if len(rs) >= 2:
                mm = re.search(r'\W+(?:(?:de|da|do|dos|das|e)\W+)?'.join(re.escape(norm(w)) for w in rs[:2]), nf)
                if not mm: continue
                # o que vem antes do nome tem de ser «retrato de», «estátua de»... ou palavras do próprio momento (não «Anabela» Mota Pinto)
                txt = set(re.findall(r'[a-z0-9]+', norm(r['titulo'] + ' ' + r['texto'])))
                if any(w not in txt and w not in PREF and not w.isdigit() for w in re.findall(r'[a-z0-9]+', nf[:mm.start()])): continue
            elif not (BOM.search(f) and DF[norm(rs[0])] <= 3 and len(rs[0]) >= 6 and norm(rs[0]) in nf): continue
            else:
                mm = re.search(r'\b%s\b' % re.escape(norm(rs[0])), nf)
                txt = set(re.findall(r'[a-z0-9]+', norm(r['titulo'] + ' ' + r['texto'])))
                if not mm or any(w not in txt and w not in PREF for w in re.findall(r'[a-z0-9]+', nf[:mm.start()])): continue
            rom = re.findall(r'\b([IVX]+)\b', r['titulo'])
            if rom and not re.search(r'\b%s\b' % rom[0].lower(), nf): continue
            if not re.search(r'\b%s\b' % re.escape(norm(rs[0])), nf): continue   # «Espada» não vale dentro de outro nome
            ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {})
            aut = re.sub(r'(?i)^unknown( author)?$', 'autor desconhecido', limpa(em.get('Artist', {}).get('value')) or '') or 'autor desconhecido'
            META[f] = (limpa(em.get('LicenseShortName', {}).get('value')), aut, ii.get('descriptionurl'), ii.get('thumburl'))
            fs.append(f)
        fs.sort(key=lambda f: 0 if BOM.search(f) else 1)
        for f in fs:
            m = serve(f)
            if m: res = (f, m, 'Commons: ' + q, 'commons'); break
        time.sleep(0.3)
    if not res and rs:
        s = api(WP, action='query', generator='search', gsrsearch=' '.join(nomes(r['titulo'])[:5]), gsrlimit=5, gsrnamespace=0, prop='pageimages', piprop='name')
        ck = {norm(w) for w in rs}
        for pg in sorted(s.get('query', {}).get('pages', []), key=lambda x: x.get('index', 99)):
            tt = set(re.findall(r'[a-z]{4,}', norm(pg['title'])))
            img = pg.get('pageimage') or ''
            if tt & ck and bom_ficheiro(img) and encaixa(pg['title'], r, rs) and not re.match(r'(Lista|História d|Cronologia)', pg['title']):
                m = serve(img)
                if m: res = (img, m, pg['title'], 'procura'); break
        time.sleep(0.3)
    if res:
        f, m, art, via = res; usos[f.replace(' ', '_')] += 1
        out.write('\t'.join([r['id'], f.replace(' ', '_'), m[1].replace('\t', ' '), m[0], m[2], m[3], art, via]) + '\n')
    else:
        out.write('\t'.join([r['id'], '', '', '', '', '', '', '']) + '\n')
    if k % 50 == 49: out.flush(); print(k + 1, flush=True)
out.close()
n = sum(1 for l in io.open(SAI, encoding='utf-8') if l.split('\t')[1:2] and l.split('\t')[1])
print('feito;', n - 1, 'momentos com imagem pelo título')
