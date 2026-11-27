#!/usr/bin/env python3
"""Imagens da cronologia (27 nov 2026): para cada momento em artigos.tsv (id<TAB>artigo da Wikipédia em português)
vai buscar a imagem principal do artigo, confirma na Wikimedia Commons que é de domínio público ou de licença livre,
descarrega uma miniatura para ../img/<id>.jpg e escreve imagens.tsv (id, ficheiro, autor, licença, endereço da Commons).
Correr: python imagens.py   (depois: python build3.py)"""
from PIL import Image
import csv, html, io, json, pathlib, re, time, urllib.parse, urllib.request
D = pathlib.Path(__file__).resolve().parent
IMG = D.parent / 'img'; IMG.mkdir(exist_ok=True)
UA = {'User-Agent': 'decaminho-cronologia/1.0 (https://decaminho.pt)'}
LIVRE = re.compile(r'^(public domain|pd|cc0|cc by(-sa)? \d|cc-by(-sa)?-\d|attribution|no restrictions|copyrighted free use)', re.I)

def api(base, **p):
    p.update(format='json', formatversion=2)
    req = urllib.request.Request(base + '?' + urllib.parse.urlencode(p), headers=UA)
    for t in range(4):
        try: return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            time.sleep(3 * (t + 1))
    raise SystemExit('falhou: ' + base)

def limpa(s):
    s = re.sub(r'<[^>]+>', '', html.unescape(s or '')); return re.sub(r'\s+', ' ', s).strip()[:120]

# terceira coluna opcional: «-» = sem imagem (a do artigo não serve), ou o nome de um ficheiro da Commons escolhido à mão
linhas = [l.rstrip('\n').split('\t') for l in io.open(D / 'artigos.tsv', encoding='utf-8') if '\t' in l]
pares = [(p[0], p[1]) for p in linhas if not (len(p) > 2 and p[2] == '-')]
escolha = {p[0]: p[2] for p in linhas if len(p) > 2 and p[2] != '-'}
velhos = {}
if (D / 'imagens.tsv').exists():
    for l in io.open(D / 'imagens.tsv', encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if len(p) == 5 and p[0] != 'id': velhos[p[0]] = p
tits = sorted({a for _, a in pares})
pimg = {}
for i in range(0, len(tits), 40):
    r = api('https://pt.wikipedia.org/w/api.php', action='query', prop='pageimages', piprop='name', redirects=1, titles='|'.join(tits[i:i + 40]))
    m = {x['from']: x['to'] for x in r['query'].get('redirects', [])}
    m.update({x['from']: x['to'] for x in r['query'].get('normalized', [])})
    got = {pg['title']: pg.get('pageimage') for pg in r['query']['pages']}
    for t in tits[i:i + 40]:
        u = m.get(t, t); u = m.get(u, u); pimg[t] = got.get(u)
fich = sorted({f for f in pimg.values() if f} | set(escolha.values()))
meta = {}
for i in range(0, len(fich), 40):
    r = api('https://commons.wikimedia.org/w/api.php', action='query', prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=640,
            titles='|'.join('File:' + f for f in fich[i:i + 40]))
    for pg in r['query']['pages']:
        if not pg.get('imageinfo'): continue
        ii = pg['imageinfo'][0]; em = ii.get('extmetadata', {})
        lic = limpa(em.get('LicenseShortName', {}).get('value'))
        aut = re.sub(r'^(.+?)$', r'', limpa(em.get('Artist', {}).get('value')) or '')
        aut = re.sub(r'(?i)^unknown( author)?$', 'autor desconhecido', aut) or 'autor desconhecido'
        meta[pg['title'][5:].replace(' ', '_')] = (lic, aut, ii.get('thumburl'), ii.get('descriptionurl'))
out = io.open(D / 'imagens.tsv', 'w', encoding='utf-8', newline='\n')
out.write('id\tficheiro\tautor\tlicenca\tcommons\n')
n = rej = 0
for idm, art in pares:
    f = escolha.get(idm) or pimg.get(art)
    if idm in velhos and (IMG / (idm + '.jpg')).exists() and (not f or velhos[idm][1] == f):
        out.write('\t'.join(velhos[idm]) + '\n'); n += 1; continue
    if not f or f.replace(' ', '_') not in meta: continue
    lic, aut, thumb, desc = meta[f.replace(' ', '_')]
    if not LIVRE.match(lic) or not thumb or f.lower().endswith(('.svg', '.png')) and 'flag' in f.lower():
        rej += 1; print('fora:', idm, f, lic); continue
    req = urllib.request.Request(thumb, headers=UA)
    im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read())).convert('RGB')
    im.thumbnail((560, 420)); im.save(IMG / (idm + '.jpg'), 'JPEG', quality=72, optimize=True, progressive=True); time.sleep(0.5)
    out.write('\t'.join([idm, f, aut, lic, desc]) + '\n'); n += 1
out.close()
print(n, 'imagens;', rej, 'recusadas pela licença')
