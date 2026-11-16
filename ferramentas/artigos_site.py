#!/usr/bin/env python3
"""Gera o artigos.js do site a partir da base comum (15 nov 2026).

A base é o comum/artigos.json do repositório asfeiras (formato em docs/decaminho/artigos-por-local.md).
Só entram os artigos com estado «escrito». Correr:
    python3 ferramentas/artigos_site.py ../asfeiras/comum/artigos.json
e depois python3 ferramentas/versao_locais.py.
"""
import json, pathlib, re, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))['artigos']
Q = {}
primeiro = {}
for a in src:
    m = re.match(r'pat-(Q\d+)(?:-[a-z0-9-]+)?$', a.get('lugar', ''))
    if m and a.get('estado') == 'escrito' and a.get('texto'):
        v = [a['texto'], a.get('fontes', [])]
        # Dois locais com o mesmo número Q (ex.: Convento de Mafra e Pelourinho de Mafra, 16/11/2026):
        # o primeiro artigo fica em Q e cada um fica também em «Q|nome», que o site procura primeiro.
        if m.group(1) in Q:
            Q[m.group(1) + '|' + a['nome']] = v
            Q.setdefault(m.group(1) + '|' + primeiro[m.group(1)], Q[m.group(1)])
        else:
            Q[m.group(1)] = v
            primeiro[m.group(1)] = a['nome']
out = ('// Artigos por local do De Caminho. Gerado por ferramentas/artigos_site.py a partir de comum/artigos.json (asfeiras): '
       'não editar à mão. Textos próprios, licença CC BY 4.0.\nconst ARTIGOS = ' + json.dumps(Q, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'artigos.js').write_text(out, encoding='utf-8')
print(len(primeiro), 'locais com artigo,', len(Q), 'chaves')
