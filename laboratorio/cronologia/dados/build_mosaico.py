#!/usr/bin/env python3
"""Gera mosaico/dados.json (vista «Mosaico em volta do momento») a partir dos dados já construídos em ../index.html (const ev, const EU).
Correr depois de build3.py:  python3 build_mosaico.py   (na pasta dados)."""
import re, json, io, csv, os
h = io.open('../index.html', encoding='utf-8').read()
ev = json.loads(re.search(r'^const ev=(\[\[.*?\]\]);$', h, re.M | re.S).group(1))
eu = json.loads(re.search(r'^const EU=(\[\[.*?\]\]);$', h, re.M | re.S).group(1))
def cut(s, n):
    s = s.strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0] + '…'
def img(x):
    if isinstance(x, list) and x and isinstance(x[0], str) and (x[0].startswith('https://') or x[0].startswith('img/')):
        u = x[0] if x[0].startswith('https://') else '../' + x[0]
        return [u] + x[1:4]
    return None
P = []
FX = []
for e in ev:
    ims = [i for i in (img(x) for x in e[12:]) if i]
    fx = [x for x in e[12:] if isinstance(x, list) and x and all(isinstance(t, str) for t in x) and not img(x)]
    FX.append([fx[0] if fx else [], e[9], e[10]])
    P.append([e[6], e[1], e[2], cut(e[3], 300), e[7], ims[0] if ims else 0, ims[1] if len(ims) > 1 else 0, e[11]])
E = [[u[0], u[1], u[2], cut(u[3], 170), u[4], u[5], u[9]] for u in eu]
# imagens da Europa e do mundo (europa_imagens_auto.tsv, de europa_imagens_auto.py; opcional): mesma ordem de EU (por ano, estável)
if os.path.exists('europa_imagens_auto.tsv'):
    rows = list(csv.DictReader(io.open('europa.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    rows.sort(key=lambda r: int(r['ano']))
    assert len(rows) == len(E), 'europa.tsv e EU em index.html fora de sincronia: correr build3.py'
    IMG = {}
    for r in csv.DictReader(io.open('europa_imagens_auto.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r.get('thumb'): IMG[r['id']] = [r['thumb'], r['autor'], r['licenca'], r['commons']]
    for e, r in zip(E, rows):
        if r['id'] in IMG: e.append(IMG[r['id']])
io.open('../mosaico/dados.json', 'w', encoding='utf-8', newline='\n').write(json.dumps({'p': P, 'e': E}, ensure_ascii=False, separators=(',', ':')))
print(len(P), 'Portugal;', len(E), 'Europa e mundo')
# fichas longas em ficheiros de 150 momentos, carregadas só quando se abre a ficha
os.makedirs('../mosaico/fichas', exist_ok=True)
for k in range(0, len(FX), 150):
    io.open('../mosaico/fichas/%d.json' % (k // 150), 'w', encoding='utf-8', newline='\n').write(json.dumps(FX[k:k + 150], ensure_ascii=False, separators=(',', ':')))
print(sum(1 for f in FX if f[0]), 'fichas')
