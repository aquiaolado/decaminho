#!/usr/bin/env python3
"""Gera o factos.js do site a partir da base comum (21 nov 2026): uma frase curta de factos da Wikidata por local
(arquiteto, ano, estilo, prémio…), montada por ferramentas/factos_wikidata.py no asfeiras. Correr:
    python3 ferramentas/factos_site.py ../asfeiras/comum/factos_wikidata.json
e depois python3 ferramentas/versao_locais.py.
28 nov 2026: junta também FACTOS_ARTE, os factos e estilos de arte escritos por nós a partir dos livros de arte do Paulo
(comum/factos_arte.json, ao lado do factos_wikidata.json). Chave: «Q|nome» (vários locais partilham o Q); sem Q, «nome|concelho».
"""
import json, pathlib, sys
raiz = pathlib.Path(__file__).resolve().parent.parent
f = json.load(open(sys.argv[1], encoding='utf-8'))['f']
(raiz / 'factos.js').write_text('// Factos curtos da Wikidata (CC0) por local. Gerado por ferramentas/factos_site.py a partir de comum/factos_wikidata.json '
                                '(asfeiras): não editar à mão.\nconst FACTOS = ' + json.dumps(f, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
arte, n = {}, {}
fa = pathlib.Path(sys.argv[1]).with_name('factos_arte.json')
if fa.exists():
    A = json.load(open(fa, encoding='utf-8'))['lugares']
    # 1 dez 2026: factos do guia de jardins e geomonumentos de Lisboa (sem Q: chave «nome|concelho»)
    fg = fa.with_name('factos_guia_lisboa.json')
    if fg.exists():
        A += [dict(a, q=a.get('q', '')) for a in json.load(open(fg, encoding='utf-8'))['lugares']]
        # o nome do Jardim da Estrela na lista principal vem da Wikidata
        A += [dict(a, q='Q10306236', nome='Jardim Guerra Junqueiro, também designado Jardim da Estrela') for a in A if a['nome'] == 'Jardim da Estrela']
    for a in A: n[a['q']] = n.get(a['q'], 0) + 1
    for a in A:
        k = a['q'] + '|' + a['nome'] if a['q'] else a['nome'] + '|' + a['concelho']
        arte[k] = [[x['t'], x['f']] for x in a.get('factos', [])], [[x['e'], x['f']] for x in a.get('estilos', [])]
    with open(raiz / 'factos.js', 'a', encoding='utf-8') as o:
        o.write('// Factos e estilos de arte (CC BY 4.0), escritos pelo De Caminho a partir dos livros de arte: [[[texto, obra]], [[estilos, obra]]].\n'
                'const FACTOS_ARTE = ' + json.dumps(arte, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(f), 'factos;', len(arte), 'locais com factos de arte')
