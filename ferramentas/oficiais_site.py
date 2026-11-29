#!/usr/bin/env python3
"""Gera o oficiais.js do site (28 nov 2026): por local, as páginas dos sites oficiais de turismo (regiões, CIM, redes como
a Rota do Românico, Turismo de Portugal) que o propõem, só com o nome da entidade, o nome da página e a ligação.
Fonte: comum/propostas_oficiais.json do asfeiras (ferramentas/turismo_oficial/). Correr:
    python3 ferramentas/oficiais_site.py ../asfeiras/comum/propostas_oficiais.json ../asfeiras/comum/lugares_patrimonio.json
e depois python3 ferramentas/versao_locais.py.
"""
import json, pathlib, sys
raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))
lug = {x['id']: x for x in json.load(open(sys.argv[2], encoding='utf-8'))['lugares']}
ents = list(src['entidades']); ei = {k: i for i, k in enumerate(ents)}
TIPOS = ['ficha', 'percurso', 'rota', 'roteiro']
L = {}
for i, l in src['locais'].items():
    x = lug.get(i)
    if not x: continue
    k = x.get('wikidata') or (x['nome'] + '|' + (x.get('concelho') or ''))
    L[k] = [[ei[e], TIPOS.index(t), n, u] for e, t, n, u, s in l[:6]]
out = {'e': [[src['entidades'][k]['nome'], src['entidades'][k]['site']] for k in ents], 'l': L, 'd': src.get('recolhido', '')}
(raiz / 'oficiais.js').write_text('// Propostas das entidades oficiais de turismo por local (só nomes e ligações). Gerado por ferramentas/oficiais_site.py '
                                  'a partir de comum/propostas_oficiais.json (asfeiras): não editar à mão.\nconst OFICIAIS = '
                                  + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print(len(L), 'locais com propostas oficiais')
