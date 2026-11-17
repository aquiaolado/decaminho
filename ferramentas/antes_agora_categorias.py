#!/usr/bin/env python3
"""«Antes e agora» (17 nov 2026), passo 1, corre na nuvem: categoria do Commons (Wikidata P373) de cada local com QID.
Saída: dados/ideias-2026-11-17/categorias.json {qid: categoria}. O passo 2 (fotos antigas) corre no portátil:
ferramentas/recolha_portatil_2026_11_17.py, porque a nuvem não chega à API do Commons."""
import json, re, sys, time, urllib.parse, urllib.request
src = open('locais.js', encoding='utf-8').read()
raw = json.loads(src[src.index('{'):src.rindex('}')+1])
qids = sorted({r[8] for r in raw['d'] if r[8] and re.match(r'^Q\d+$', r[8])})
out = {}
for i in range(0, len(qids), 300):
    v = ' '.join('wd:'+q for q in qids[i:i+300])
    q = 'SELECT ?i ?c WHERE { VALUES ?i {%s} ?i wdt:P373 ?c }' % v
    req = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': q, 'format': 'json'}).encode(),
                                 headers={'User-Agent': 'decaminho-recolha/1.0', 'Accept': 'application/sparql-results+json'})
    for t in range(4):
        try:
            res = json.load(urllib.request.urlopen(req, timeout=90)); break
        except Exception as e:
            print('repetir', e, file=sys.stderr); time.sleep(5 * (t + 1))
    for b in res['results']['bindings']:
        out[b['i']['value'].rsplit('/', 1)[1]] = b['c']['value']
    time.sleep(1)
json.dump(out, open('dados/ideias-2026-11-17/categorias.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
print(len(qids), 'QIDs,', len(out), 'com categoria')
