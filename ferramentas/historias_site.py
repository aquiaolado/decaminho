#!/usr/bin/env python3
"""Gera o historias.js do site a partir da base comum («Histórias à volta», 15 nov 2026).

A base é o comum/historias_lugar.json do repositório asfeiras (formato em docs/decaminho/historias-a-volta.md):
o que já não existe, quem viveu aqui, aqui aconteceu, sons e palavras, paisagem pela janela, filmes e livros.
Correr:
    python3 ferramentas/historias_site.py ../asfeiras/comum/historias_lugar.json
e depois python3 ferramentas/versao_locais.py. A deteção faz-se no aparelho (index.html, histTick).
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))['historias']
progs, rows = [], []
for h in src:
    if h.get('estado') != 'escrito':
        continue
    if h['programa'] not in progs:
        progs.append(h['programa'])
    d = h.get('data') or ''
    rows.append([h['titulo'], h['texto'], round(h['lat'], 5), round(h['lon'], 5), h['raio_m'], 1 if h.get('carro') else 0,
                 progs.index(h['programa']), d[5:10] if len(d) == 10 else '', int(d[:4]) if d[:4].isdigit() else 0])  # 22 nov 2026: também só o ano
out = ('// Histórias à volta do De Caminho. Gerado por ferramentas/historias_site.py a partir de comum/historias_lugar.json (asfeiras): '
       'não editar à mão. Textos próprios (CC BY 4.0), alguns a partir da Wikidata (CC0).\n'
       'const HISTORIAS = ' + json.dumps({'p': progs, 'h': rows}, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'historias.js').write_text(out, encoding='utf-8')
print(len(rows), 'histórias', len(out) // 1024, 'KB')
