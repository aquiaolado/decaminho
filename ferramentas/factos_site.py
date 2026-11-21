#!/usr/bin/env python3
"""Gera o factos.js do site a partir da base comum (21 nov 2026): uma frase curta de factos da Wikidata por local
(arquiteto, ano, estilo, prémio…), montada por ferramentas/factos_wikidata.py no asfeiras. Correr:
    python3 ferramentas/factos_site.py ../asfeiras/comum/factos_wikidata.json
e depois python3 ferramentas/versao_locais.py.
"""
import json, pathlib, sys
raiz = pathlib.Path(__file__).resolve().parent.parent
f = json.load(open(sys.argv[1], encoding='utf-8'))['f']
(raiz / 'factos.js').write_text('// Factos curtos da Wikidata (CC0) por local. Gerado por ferramentas/factos_site.py a partir de comum/factos_wikidata.json '
                                '(asfeiras): não editar à mão.\nconst FACTOS = ' + json.dumps(f, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print(len(f), 'factos')
