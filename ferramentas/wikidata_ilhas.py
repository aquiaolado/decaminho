#!/usr/bin/env python3
"""Descarrega da Wikidata os locais patrimoniais dos Açores e da Madeira (5 nov 2026).

Itens com classificação patrimonial (P1435) e coordenadas (P625) dentro das caixas das duas regiões.
Escreve um JSON com os campos em bruto, para juntar_ilhas.py converter para o formato de RAW.d.
Uso: python3 ferramentas/wikidata_ilhas.py saida.json
"""
import csv, io, json, sys, time, urllib.parse, urllib.request

URL = 'https://query.wikidata.org/sparql'
UA = 'DeCaminho/0.1 (https://decaminho.pt)'
CAIXAS = {'Açores': ('-31.6 36.7', '-24.6 40.0'), 'Madeira': ('-17.5 29.8', '-15.7 33.3')}


def sparql(q):
    for t in range(5):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({'query': q}).encode(),
                                         headers={'User-Agent': UA, 'Accept': 'text/csv'})
            return list(csv.DictReader(io.StringIO(urllib.request.urlopen(req, timeout=120).read().decode())))
        except Exception as e:
            print('erro, nova tentativa:', e, file=sys.stderr); time.sleep(5 * (t + 1))
    raise SystemExit('a Wikidata não respondeu')


def q_id(u):
    return u.rsplit('/', 1)[-1] if u else ''


def main(saida):
    itens = {}
    for reg, (w, e) in CAIXAS.items():
        for r in sparql(f'''SELECT ?item ?coord WHERE {{
          SERVICE wikibase:box {{ ?item wdt:P625 ?coord .
            bd:serviceParam wikibase:cornerWest "Point({w})"^^geo:wktLiteral .
            bd:serviceParam wikibase:cornerEast "Point({e})"^^geo:wktLiteral . }}
          FILTER EXISTS {{ ?item wdt:P1435 [] }} }}'''):
            lon, lat = r['coord'][6:-1].split()
            itens.setdefault(q_id(r['item']), {'regiao': reg, 'lat': float(lat), 'lon': float(lon)})
    qs = sorted(itens)
    print(len(qs), 'itens', file=sys.stderr)
    for i in range(0, len(qs), 150):
        vals = ' '.join('wd:' + q for q in qs[i:i + 150])
        campos = {
            'nome': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} OPTIONAL {{ ?item rdfs:label ?pt FILTER(lang(?pt)="pt") }} OPTIONAL {{ ?item rdfs:label ?en FILTER(lang(?en)="en") }} OPTIONAL {{ ?item rdfs:label ?mul FILTER(lang(?mul)="mul") }} BIND(COALESCE(?pt,?mul,?en) AS ?v) }}',
            'alt': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item skos:altLabel ?v FILTER(lang(?v)="pt") }}',
            'classif': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item p:P1435 ?s . ?s ps:P1435 ?h . FILTER NOT EXISTS {{ ?s pq:P582 [] }} ?h rdfs:label ?v FILTER(lang(?v)="pt") }}',
            'tipo': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P31 ?t . ?t rdfs:label ?v FILTER(lang(?v)="pt") }}',
            'img': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P18 ?v }}',
            'wp': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?v schema:about ?item ; schema:isPartOf <https://pt.wikipedia.org/> }}',
            'conc': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P131* ?c . ?c wdt:P31 wd:Q13217644 . ?c rdfs:label ?v FILTER(lang(?v)="pt") }}',
            'freg': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P131* ?c . ?c wdt:P31 wd:Q13217683 . ?c rdfs:label ?v FILTER(lang(?v)="pt") }}',
            'parte': f'SELECT ?item ?v WHERE {{ VALUES ?item {{{vals}}} ?item wdt:P361 ?p . BIND(STRAFTER(STR(?p), "entity/") AS ?v) }}',
        }
        for campo, q in campos.items():
            for r in sparql(q):
                if r.get('v'):
                    itens[q_id(r['item'])].setdefault(campo, [])
                    if r['v'] not in itens[q_id(r['item'])][campo]:
                        itens[q_id(r['item'])][campo].append(r['v'])
            time.sleep(1)
        print(min(i + 150, len(qs)), '/', len(qs), file=sys.stderr)
    json.dump(itens, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1])
