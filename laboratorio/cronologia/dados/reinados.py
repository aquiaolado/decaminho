#!/usr/bin/env python3
"""Imagem de contexto (28 nov 2026): para os momentos sem imagem própria, o retrato de quem reinava ou presidia
nesse ano (reinados.tsv: ano de início, artigo da Wikipédia, legenda). Só retratos de domínio público ou licença
livre; miniatura em ../img/rei_<ano>.jpg e crédito em reinados_img.tsv. Depois build3.py."""
import html, io, json, pathlib, re, time, urllib.parse, urllib.request
from PIL import Image
D = pathlib.Path(__file__).resolve().parent
IMG = D.parent / 'img'
UA = {'User-Agent': 'decaminho-cronologia/1.0 (https://decaminho.pt)'}
LIVRE = re.compile(r'^(public domain|pd|cc0|cc by(-sa)? \d|cc-by(-sa)?-\d|attribution|no restrictions|copyrighted free use)', re.I)


def api(base, **p):
    p.update(format='json', formatversion=2)
    return json.load(urllib.request.urlopen(urllib.request.Request(base + '?' + urllib.parse.urlencode(p), headers=UA), timeout=60))


def limpa(s):
    s = re.sub(r'<[^>]+>', '', html.unescape(s or '')); return re.sub(r'\s+', ' ', s).strip()[:120]


R = [l.rstrip('\n').split('\t') for l in io.open(D / 'reinados.tsv', encoding='utf-8') if l.strip()]
out = io.open(D / 'reinados_img.tsv', 'w', encoding='utf-8', newline='\n')
out.write('ano\tlegenda\tficheiro\tautor\tlicenca\tcommons\n')
for ano, art, leg in R:
    r = api('https://pt.wikipedia.org/w/api.php', action='query', prop='pageimages', piprop='name', redirects=1, titles=art)
    f = (r['query']['pages'][0].get('pageimage') or '')
    if not f or re.search(r'(?i)sign|assinatura|coat|bras[aã]o', f): print('sem retrato:', art, f); continue
    r = api('https://commons.wikimedia.org/w/api.php', action='query', prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=440, titles='File:' + f)
    pg = r['query']['pages'][0]
    if not pg.get('imageinfo'): print('sem info:', f); continue
    ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {})
    lic = limpa(em.get('LicenseShortName', {}).get('value'))
    aut = re.sub(r'^(.+?)\1$', r'\1', limpa(em.get('Artist', {}).get('value')) or '')
    aut = re.sub(r'(?i)^unknown( author)?$', 'autor desconhecido', aut) or 'autor desconhecido'
    if not LIVRE.match(lic): print('licença:', art, lic); continue
    im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(ii['thumburl'], headers=UA), timeout=60).read())).convert('RGB')
    im.thumbnail((440, 330)); im.save(IMG / ('rei_%s.jpg' % ano), 'JPEG', quality=70, optimize=True, progressive=True)
    out.write('\t'.join([ano, leg, f, aut, lic, ii['descriptionurl']]) + '\n'); time.sleep(0.5)
out.close()
print('feito')
