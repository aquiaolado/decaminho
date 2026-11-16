#!/usr/bin/env python3
"""Gera o epocas.js do site a partir da base comum («Aqui ainda é…», 16 nov 2026).

A base é o comum/zonas_epoca.json do repositório asfeiras (formato em docs/decaminho/aqui-ainda-e.md). Correr:
    python3 ferramentas/epocas_site.py ../asfeiras/comum/zonas_epoca.json
e depois python3 ferramentas/versao_locais.py (atualiza a versão no index.html e no sw.js).
A zona em que se está calcula-se no aparelho (index.html, epocasTick): a posição não sai do telemóvel para isto.
"""
import json, pathlib, sys

PER = ['medieval', 'quinhentos', 'pombalino', 'oitocentos', 'novecentos']
raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))
r5 = lambda a: [[round(x, 5), round(y, 5)] for x, y in a]
z = [[q['nome'], q['cidade'], PER.index(q['periodo']), q['frase'], q['texto'], [r5(a) for a in q['aneis']],
      1 if q.get('aproximado') else 0, q['area_km2'], q['centro']] for q in src['zonas']]
m = [r5(q['anel']) for q in src.get('muralhas', [])]
out = ('// «Aqui ainda é…»: zonas das cidades por época. Gerado por ferramentas/epocas_site.py a partir de comum/zonas_epoca.json (asfeiras): '
       'não editar à mão. Textos próprios (CC BY 4.0); polígonos do Atlas do Património Cultural (Património Cultural, I.P.) '
       'e contornos à volta das ruas (© colaboradores do OpenStreetMap, ODbL).\n'
       'const EPOCAS = ' + json.dumps({'z': z, 'm': m}, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'epocas.js').write_text(out, encoding='utf-8')
print(len(z), 'zonas', len(m), 'troços de muralha', len(out) // 1024, 'KB')
