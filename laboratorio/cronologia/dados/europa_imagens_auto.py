#!/usr/bin/env python3
"""Imagens para os momentos da Europa e do mundo (4 dez 2026), para a vista Mosaico. Igual a imagens_auto.py, mas lê europa.tsv e grava europa_imagens_auto.tsv.
Correr no PC, sem Claude (demora horas; retoma onde ficou):  python europa_imagens_auto.py   e depois  python build_mosaico.py.

Imagens para todos os momentos (28 nov 2026, pedido do Paulo: «procura para todos os momentos»).

Para cada momento sem imagem escolhida à mão (imagens.tsv), procura na Wikipédia em português com os nomes próprios
do título e do texto (e o ano), e aceita o primeiro artigo cujo título partilhe um nome com o momento. Usa a imagem
principal desse artigo se a Commons disser que é de domínio público ou de licença livre, e se não for brasão,
bandeira, logótipo, selo ou mapa de localização. A mesma imagem serve no máximo 4 momentos.
Não descarrega nada: guarda a miniatura da Commons (400 px) e o crédito em europa_imagens_auto.tsv.
Correr: python imagens_auto.py   (retoma onde ficou; depois python build3.py)"""
import csv, html, io, json, pathlib, re, time, unicodedata, urllib.parse, urllib.request
D = pathlib.Path(__file__).resolve().parent
UA = {'User-Agent': 'decaminho-cronologia/1.0 (https://decaminho.pt)'}
LIVRE = re.compile(r'^(public domain|pd|cc0|cc by(-sa)? \d|cc-by(-sa)?-\d|attribution|no restrictions|copyrighted free use)', re.I)
MAU = re.compile(r'coat|arms|bras[aã]o|bandeira|flag|logo|seal|selo|emblem|locat|locator|mapa_de_localiza|signature|assinatura|icon|symbol|s[ií]mbolo', re.I)
GERAL = set('portugal portugues portuguesa lisboa porto brasil espanha india africa europa europeia rei reino rainha igreja estado governo '
            'assembleia republica camara sao santa santo dom dona nacional partido conselho ministro presidente cidade guerra norte sul '
            'janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro'.split())
STOP = set('o a os as um uma de do da dos das em no na nos nas e com por para pelo pela ao aos entre sem sob sobre'.split())


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def api(base, **p):
    p.update(format='json', formatversion=2)
    req = urllib.request.Request(base + '?' + urllib.parse.urlencode(p), headers=UA)
    for t in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception: time.sleep(5 * (t + 1))
    return {}


def limpa(s):
    s = re.sub(r'<[^>]+>', '', html.unescape(s or '')); return re.sub(r'\s+', ' ', s).strip()[:120]


def nomes(titulo, texto):
    """Nomes próprios (palavras com maiúscula que não abrem frase), por ordem."""
    out = []
    for frase in re.split(r'(?<=[.!?:])\s+', titulo + '. ' + texto):
        ws = re.findall(r"[A-Za-zÀ-ÿ][\wÀ-ÿ'’-]*", frase)
        for i, w in enumerate(ws):
            if w[0].isupper() and len(w) > 2 and norm(w) not in STOP and (i > 0 or norm(w) not in STOP):
                if i == 0 and not any(c.isupper() for c in w[1:]) and norm(w) in STOP: continue
                out.append(w)
    vistos, r = set(), []
    for w in out:
        if norm(w) not in vistos: vistos.add(norm(w)); r.append(w)
    return r


rows = list(csv.DictReader(io.open(D / 'europa.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
manual = set()
SAI = D / 'europa_imagens_auto.tsv'
feito, usos = {}, {}
if SAI.exists():
    for l in io.open(SAI, encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if p[0] != 'id': feito[p[0]] = p
for p in feito.values():
    if len(p) > 1 and p[1]: usos[p[1]] = usos.get(p[1], 0) + 1
out = io.open(SAI, 'a', encoding='utf-8', newline='\n')
if not feito: out.write('id\tficheiro\tautor\tlicenca\tcommons\tthumb\tartigo\n')
pend = [r for r in rows if r['id'] not in manual and r['id'] not in feito]
print(len(pend), 'momentos por procurar', flush=True)
lote = []


def fecha(lote):
    """Confirma licenças na Commons para um lote de (id, artigo, ficheiro) e escreve."""
    fs = sorted({f for _, _, f in lote if f})
    meta = {}
    for i in range(0, len(fs), 40):
        r = api('https://commons.wikimedia.org/w/api.php', action='query', prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=400,
                titles='|'.join('File:' + f for f in fs[i:i + 40]))
        for pg in r.get('query', {}).get('pages', []):
            if not pg.get('imageinfo'): continue
            ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {})
            aut = re.sub(r'^(.+?)\1$', r'\1', limpa(em.get('Artist', {}).get('value')) or '')
            aut = re.sub(r'(?i)^unknown( author)?$', 'autor desconhecido', aut) or 'autor desconhecido'
            meta[pg['title'][5:].replace(' ', '_')] = (limpa(em.get('LicenseShortName', {}).get('value')), aut, ii.get('descriptionurl'), ii.get('thumburl'))
    for idm, art, f in lote:
        m = meta.get((f or '').replace(' ', '_'))
        if f and m and LIVRE.match(m[0]) and m[3] and usos.get(f, 0) < 4:
            usos[f] = usos.get(f, 0) + 1
            out.write('\t'.join([idm, f, m[1], m[0], m[2], m[3], art]) + '\n')
        else:
            out.write('\t'.join([idm, '', '', '', '', '', art]) + '\n')
    out.flush()


for k, r in enumerate(pend):
    ns = nomes(r['titulo'], r['texto'])
    chave = [w for w in ns if norm(w) not in GERAL]
    art = f = ''
    if chave:
        ano = int(r['ano'])
        q = ' '.join(ns[:5]) + (' %d' % ano if ano > 0 else '')
        res = api('https://pt.wikipedia.org/w/api.php', action='query', generator='search', gsrsearch=q, gsrlimit=5, gsrnamespace=0,
                  prop='pageimages', piprop='name')
        pages = sorted(res.get('query', {}).get('pages', []), key=lambda x: x.get('index', 99))
        ck = {norm(w) for w in chave}
        for pg in pages:
            tt = set(re.findall(r'[a-z]{3,}', norm(pg['title'])))
            img = pg.get('pageimage') or ''
            if tt & ck and img and not MAU.search(img) and not img.lower().endswith(('.svg', '.pdf', '.tif', '.tiff', '.gif')):
                art, f = pg['title'], img; break
        time.sleep(0.3)
    lote.append((r['id'], art, f))
    if len(lote) >= 40:
        fecha(lote); lote = []
        print(k + 1, flush=True)
if lote: fecha(lote)
out.close()
n = sum(1 for l in io.open(SAI, encoding='utf-8') if l.split('\t')[1:2] and l.split('\t')[1])
print('feito;', n - 1, 'momentos com imagem automática')
