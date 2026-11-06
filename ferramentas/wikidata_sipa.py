#!/usr/bin/env python3
"""Descarrega da Wikidata os locais com número SIPA (P1700, monumentos.gov.pt) (6 nov 2026).

O monumentos.gov.pt não tem exportação de dados e não aceita robôs; a Wikidata guarda o número SIPA de cada ficha.
Para cada item com P1700 e coordenadas em Portugal guarda o número SIPA e, para os que ainda não estão no catálogo
(QID ou n.º DGPC/P1702), os mesmos campos que wikidata_ilhas.py.
Uso: python3 ferramentas/wikidata_sipa.py index.html saida.json
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wikidata_ilhas import sparql, q_id

CAIXAS = {'Continente': (36.8, 42.2, -9.6, -6.1), 'Açores': (36.7, 40.0, -31.6, -24.6), 'Madeira': (29.8, 33.3, -17.5, -15.7)}


def regiao(lat, lon):
    return next((r for r, (a, b, c, d) in CAIXAS.items() if a < lat < b and c < lon < d), None)


def main(html_path, saida):
    t = open(html_path, encoding='utf-8').read()
    i = t.index('const RAW = ') + len('const RAW = ')
    d = json.JSONDecoder().raw_decode(t[i:])[0]['d']
    qids = {r[8] for r in d if r[8]}
    dgpc = {str(r[9]) for r in d if r[9]}

    itens = {}
    for r in sparql('SELECT ?item ?sipa ?dgpc ?coord WHERE { ?item wdt:P1700 ?sipa . '
                    'OPTIONAL { ?item wdt:P1702 ?dgpc } OPTIONAL { ?item wdt:P625 ?coord } }'):
        v = itens.setdefault(q_id(r['item']), {'sipa': [], 'dgpc': []})
        if r['sipa'] not in v['sipa']:
            v['sipa'].append(r['sipa'])
        if r.get('dgpc') and r['dgpc'] not in v['dgpc']:
            v['dgpc'].append(r['dgpc'])
        if r.get('coord', '').startswith('Point(') and 'lat' not in v:
            lon, lat = r['coord'][6:-1].split()
            v['lat'], v['lon'] = float(lat), float(lon)
    for v in itens.values():
        v['sipa'].sort(key=lambda s: int(s) if s.isdigit() else 10**9)
        v['regiao'] = regiao(v['lat'], v['lon']) if 'lat' in v else None
        v['no_catalogo'] = None
    for q, v in itens.items():
        if q in qids:
            v['no_catalogo'] = 'qid'
        elif set(v['dgpc']) & dgpc:
            v['no_catalogo'] = 'dgpc'
    novos = sorted(q for q, v in itens.items() if not v['no_catalogo'] and v['regiao'])
    print(len(itens), 'itens com SIPA,', len(novos), 'novos com coordenadas em Portugal', file=sys.stderr)
    for i in range(0, len(novos), 150):
        vals = ' '.join('wd:' + q for q in novos[i:i + 150])
        campos = {
            'nome': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} OPTIONAL {{ ?item rdfs:label ?pt FILTER(lang(?pt)="pt") }} OPTIONAL {{ ?item rdfs:label ?en FILTER(lang(?en)="en") }} OPTIONAL {{ ?item rdfs:label ?mul FILTER(lang(?mul)="mul") }} BIND(COALESCE(?pt,?mul,?en) AS ?v) }}',
            'alt': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item skos:altLabel ?v FILTER(lang(?v)="pt") }}',
            'classif': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item p:P1435 ?s . ?s ps:P1435 ?h . FILTER NOT EXISTS {{ ?s pq:P582 [] }} ?h rdfs:label ?v FILTER(lang(?v)="pt") }}',
            'tipo': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P31 ?t . ?t rdfs:label ?v FILTER(lang(?v)="pt") }}',
            'img': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P18 ?v }}',
            'wp': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?v schema:about ?item ; schema:isPartOf <https://pt.wikipedia.org/> }}',
        }
        for campo, q in campos.items():
            for r in sparql(q):
                if r.get('v'):
                    lst = itens[q_id(r['item'])].setdefault(campo, [])
                    if r['v'] not in lst:
                        lst.append(r['v'])
            time.sleep(1)
        print(min(i + 150, len(novos)), '/', len(novos), file=sys.stderr)
    json.dump(itens, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])
