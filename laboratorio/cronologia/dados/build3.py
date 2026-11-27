# -*- coding: utf-8 -*-
"""Gera os dados da página a partir de cronologia.tsv (fonte única desde 26/11/2026).

python build3.py   (na pasta dados/) -> reescreve a linha `const ev=...;` de ../index.html
Colunas: id, epoca, data, ano, titulo, texto, desenho, essencial, cronologias (D,W,P,G),
pag_em_datas, livros, nota.
livros: "M1 217, 219; OM1 44; HG 155-139 a.C.; DE 183"  (ver LEIA-ME para as chaves).
"""
import csv, json, re, io
rows = list(csv.DictReader(open('cronologia.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
ids = [r['id'] for r in rows]
assert len(ids) == len(set(ids)), 'ids repetidos'
# imagens livres da Commons (imagens.tsv, imagens.py): [ficheiro, autor, licença, página da Commons]
IM = {}
import os
if os.path.exists('imagens.tsv'):
    for r in csv.DictReader(open('imagens.tsv', encoding='utf-8'), delimiter='	', quoting=csv.QUOTE_NONE):
        if os.path.exists('../img/%s.jpg' % r['id']): IM[r['id']] = ['img/%s.jpg' % r['id'], r['autor'], r['licenca'], r['commons']]
ev = []
for r in rows:
    pg = int(r['pag_em_datas']) if r['pag_em_datas'] else None
    ev.append([int(r['epoca']), r['data'], r['titulo'], r['texto'], r['desenho'], pg,
               int(r['ano']), int(r['essencial'] or 0), r['cronologias'],
               r['livros'].replace('~', ''), r['nota'], {'auto': 1, 'a confirmar': 2}.get(r.get('estado') or '', 0)] + ([IM[r['id']]] if r['id'] in IM else []))
ev.sort(key=lambda x: (x[6], x[0]))
js = 'const ev=' + json.dumps(ev, ensure_ascii=False) + ';'
p = '../index.html'
h = io.open(p, encoding='utf-8').read()
h2, n = re.subn(r'^const ev=\[\[.*?\]\];$', lambda m: js, h, count=1, flags=re.M | re.S)
assert n == 1
io.open(p, 'w', encoding='utf-8', newline='\n').write(h2)
print(len(ev), 'momentos')
