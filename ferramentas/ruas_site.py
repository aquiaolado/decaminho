#!/usr/bin/env python3
"""Gera o ruas.js do site a partir da base comum (Ruas com história, 15 nov 2026).

A base é o comum/ruas_historia.json do repositório asfeiras (formato em docs/decaminho/ruas-com-historia.md).
Só entram as ruas com estado «escrito» (texto e traçado do OpenStreetMap). Correr:
    python3 ferramentas/ruas_site.py ../asfeiras/comum/ruas_historia.json
e depois python3 ferramentas/versao_locais.py (atualiza a versão no index.html e no sw.js).
A deteção da rua faz-se no aparelho (index.html, ruasTick): a posição não sai do telemóvel para isto.
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))['ruas']
cids, rows = [], []
for r in src:
    if r.get('estado') != 'escrito' or not r.get('linhas'):
        continue
    if r['cidade'] not in cids:
        cids.append(r['cidade'])
    linhas = [[[round(a, 5), round(b, 5)] for a, b in l] for l in r['linhas']]
    rows.append([r['nome'], cids.index(r['cidade']), 1 if r.get('principal') else 0, r['texto'], ' '.join(r.get('etiquetas', [])), linhas])
out = ('// Ruas com história do De Caminho. Gerado por ferramentas/ruas_site.py a partir de comum/ruas_historia.json (asfeiras): '
       'não editar à mão. Textos próprios (CC BY 4.0); traçados © colaboradores do OpenStreetMap (ODbL).\n'
       'const RUAS = ' + json.dumps({'c': cids, 'r': rows}, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'ruas.js').write_text(out, encoding='utf-8')
print(len(rows), 'ruas', len(out) // 1024, 'KB')
