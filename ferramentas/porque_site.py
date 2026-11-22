#!/usr/bin/env python3
"""Gera o porque.js do site a partir da base comum (14 nov 2026).

A base comum dos textos «Porquê parar» é o comum/porque_parar.json do repositório asfeiras
(formato em docs/decaminho/porque-parar.md). Só entram os textos com estado «escrito». Correr:
    python3 ferramentas/porque_site.py ../asfeiras/comum/porque_parar.json
e depois python3 ferramentas/versao_locais.py (atualiza a versão no index.html e no sw.js).
"""
import json, pathlib, re, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))['textos']
Q, N = {}, {}
for t in src:
    m = re.match(r'pat-(Q\d+)$', t.get('lugar', ''))
    if m and t.get('estado') == 'escrito' and t.get('texto'):
        Q[m.group(1)] = t['texto']
        if t.get('nome'): N[m.group(1)] = t['nome']  # nome conhecido, mostrado primeiro (o oficial fica por baixo)
# 22 nov 2026: locais sem Wikidata própria (lugares de memória do séc. XX, ids «memoria-…»): pela chave «lat,lon» do locais.js
C = {}
lug = pathlib.Path(sys.argv[1]).resolve().parent / 'lugares_patrimonio.json'
if lug.exists():
    pos = {x['id']: x for x in json.load(open(lug, encoding='utf-8'))['lugares']}
    num = lambda v: str(int(v)) if float(v).is_integer() else json.dumps(v)
    for t in src:
        x = pos.get(t.get('lugar', ''))
        if x and not re.match(r'pat-Q\d+$', x['id']) and t.get('estado') == 'escrito' and t.get('texto'):
            C[num(x['lat']) + ',' + num(x['lon'])] = t['texto']
out = ('// «Porquê parar» do De Caminho. Gerado por ferramentas/porque_site.py a partir de comum/porque_parar.json (asfeiras): '
       'não editar à mão. Textos próprios, licença CC BY 4.0.\nconst PORQUE = ' + json.dumps({'q': Q, 'n': N, 'c': C}, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'porque.js').write_text(out, encoding='utf-8')
print(len(Q) + len(C), 'textos')
