#!/usr/bin/env python3
"""Estações de comboio em funcionamento (24 nov 2026, estratégia de crescimento, bloco 11: «o que ver a pé desde a estação»).

Pergunta à Wikidata (gratuita; chega da nuvem) as estações ferroviárias em Portugal com estado de uso «em funcionamento»
(P5817 = Q55654238), sem as do metropolitano, e grava ferramentas/estacoes.json. Depois: python3 ferramentas/paginas_site.py
(paginas_zonas.py faz as páginas estacoes/<estação>/ das que têm 2 ou mais sítios a 20 min a pé).

    python3 ferramentas/estacoes_recolher.py
"""
import json, urllib.request, urllib.parse
from pathlib import Path

Q = '''SELECT ?s ?sLabel ?coord WHERE {
  ?s wdt:P31/wdt:P279* wd:Q55488; wdt:P17 wd:Q45; wdt:P625 ?coord; wdt:P5817 wd:Q55654238.
  FILTER NOT EXISTS { ?s wdt:P31 wd:Q928830 } FILTER NOT EXISTS { ?s wdt:P31 wd:Q14646407 } FILTER NOT EXISTS { ?s wdt:P576 ?fim }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "pt,en". } }'''
url = 'https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': Q, 'format': 'json'})
req = urllib.request.Request(url, headers={'User-Agent': 'DeCaminho/1.0 (projeto pessoal, sem fins comerciais)'})
B = json.load(urllib.request.urlopen(req, timeout=120))['results']['bindings']
vistos, out = set(), []
for b in B:
    q = b['s']['value'].rsplit('/', 1)[1]
    if q in vistos: continue
    vistos.add(q)
    lo, la = map(float, b['coord']['value'][6:-1].split()[:2])
    nome = b['sLabel']['value']
    if nome == q or not (29 < la < 43 and -32 < lo < -6): continue
    for pre in ('Estação Ferroviária de ', 'Estação ferroviária de ', 'Estação de ', 'Apeadeiro de ', 'Estação Ferroviária do ', 'Estação Ferroviária da ', 'Apeadeiro do ', 'Apeadeiro da ', 'Estação do ', 'Estação da ', 'Estação dos '):
        if nome.startswith(pre): nome = nome[len(pre):]; break
    out.append({'qid': q, 'nome': nome, 'lat': round(la, 5), 'lon': round(lo, 5)})
out.sort(key=lambda x: x['nome'])
f = Path(__file__).resolve().parent / 'estacoes.json'
f.write_text(json.dumps({'fonte': 'Wikidata (CC0), estações em funcionamento', 'estacoes': out}, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
print(len(out), 'estações em', f)
