#!/usr/bin/env python3
"""Gera mosaico/dados.json (vista «Mosaico em volta do momento») a partir dos dados já construídos em ../index.html (const ev, const EU).
Correr depois de build3.py:  python3 build_mosaico.py   (na pasta dados)."""
import re, json, io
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
for e in ev:
    ims = [i for i in (img(x) for x in e[12:]) if i]
    P.append([e[6], e[1], e[2], cut(e[3], 300), e[7], ims[0] if ims else 0, ims[1] if len(ims) > 1 else 0, e[11]])
E = [[u[0], u[1], u[2], cut(u[3], 170), u[4], u[5], u[9]] for u in eu]
io.open('../mosaico/dados.json', 'w', encoding='utf-8', newline='\n').write(json.dumps({'p': P, 'e': E}, ensure_ascii=False, separators=(',', ':')))
print(len(P), 'Portugal;', len(E), 'Europa e mundo')
