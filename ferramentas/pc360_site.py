#!/usr/bin/env python3
"""Escreve no index.html a lista das visitas virtuais do Património Cultural 360 (18 nov 2026).

Recolha feita no portátil (ramo dados/pc360-porto, 73 visitas de 72 espaços, 360.patrimoniocultural.gov.pt) e casada à mão
com a base comum: dados/pc360_site.json = {QID ou «nome|lat»: URL da visita}. 52 casadas; as outras 21 são sobretudo museus
que não estão na base de património (ficam para quando entrarem). Correr: python3 ferramentas/pc360_site.py
"""
import json, pathlib, re
raiz = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(raiz / 'dados/pc360_site.json', encoding='utf-8'))
h = (raiz / 'index.html').read_text(encoding='utf-8')
linha = 'const PC360=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';'
h2 = re.sub(r'const PC360=(new Set\(\[[^\]]*\]\)|\{[^\n]*?\});', lambda m: linha, h, count=1)
(raiz / 'index.html').write_text(h2, encoding='utf-8')
print(len(d), 'visitas virtuais no index.html', 'mudou' if h2 != h else 'igual')
