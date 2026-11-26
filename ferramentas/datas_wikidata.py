#!/usr/bin/env python3
"""«Neste dia» nos monumentos: datas com dia certo na Wikidata para os locais do património (26 nov 2026).
Uso: python3 ferramentas/datas_wikidata.py ../asfeiras/comum/lugares_patrimonio.json /mnt/project-files/neste-dia/wd_bruto.json
Depois: python3 ferramentas/datas_monumentos.py ../asfeiras /mnt/project-files/neste-dia/wd_bruto.json
Recolhe, para cada QID: P571 (fundação/início), P1619 (inauguração), P793+P585 (acontecimento importante),
P1435+P580 (classificação), e itens com P276/P131-local = este QID e P585/P580 com dia (batalhas, tratados, etc.),
P19/P20 (pessoas que nasceram/morreram no próprio monumento). Só precisão de dia (11)."""
import json, re, sys, time, urllib.request, urllib.parse
EP = 'https://query.wikidata.org/sparql'
UA = 'DeCaminho-NesteDia/1.0 (projeto pessoal, sem fins comerciais)'
def q(sparql):
    for t in range(5):
        try:
            r = urllib.request.Request(EP, data=urllib.parse.urlencode({'query': sparql, 'format': 'json'}).encode(),
                                       headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'})
            return json.load(urllib.request.urlopen(r, timeout=120))['results']['bindings']
        except Exception as e:
            print('erro', e, file=sys.stderr); time.sleep(10 * (t + 1))
    return []
V = lambda b, k: b[k]['value'] if k in b else ''
CONS = {
 'proprio': """SELECT ?s ?p ?d ?ev ?evL WHERE { VALUES ?s {%s}
  { ?s p:P571/psv:P571 [wikibase:timeValue ?d; wikibase:timePrecision 11]. BIND("P571" AS ?p) }
  UNION { ?s p:P1619/psv:P1619 [wikibase:timeValue ?d; wikibase:timePrecision 11]. BIND("P1619" AS ?p) }
  UNION { ?s p:P793 ?st. ?st ps:P793 ?ev; pqv:P585 [wikibase:timeValue ?d; wikibase:timePrecision 11]. BIND("P793" AS ?p) OPTIONAL { ?ev rdfs:label ?evL. FILTER(LANG(?evL)="pt") } }
  UNION { ?s p:P1435 ?st. ?st ps:P1435 ?ev; pqv:P580 [wikibase:timeValue ?d; wikibase:timePrecision 11]. BIND("P1435" AS ?p) OPTIONAL { ?ev rdfs:label ?evL. FILTER(LANG(?evL)="pt") } } }""",
 'aqui': """SELECT ?s ?p ?d ?ev ?evL ?evLb ?evD ?tipoL WHERE { VALUES ?s {%s}
  ?ev wdt:P276 ?s. BIND("P276" AS ?p)
  { ?ev p:P585/psv:P585 [wikibase:timeValue ?d; wikibase:timePrecision 11] } UNION { ?ev p:P580/psv:P580 [wikibase:timeValue ?d; wikibase:timePrecision 11] }
  OPTIONAL { ?ev rdfs:label ?evL. FILTER(LANG(?evL)="pt") } OPTIONAL { ?ev rdfs:label ?evLb. FILTER(LANG(?evLb)="pt-br") }
  OPTIONAL { ?ev schema:description ?evD. FILTER(LANG(?evD)="pt") }
  OPTIONAL { ?ev wdt:P31 ?tipo. ?tipo rdfs:label ?tipoL. FILTER(LANG(?tipoL)="pt") } }""",
 'pessoas': """SELECT ?s ?p ?d ?ev ?evL ?evLb ?evD WHERE { VALUES ?s {%s}
  { ?ev wdt:P19 ?s. ?ev p:P569/psv:P569 [wikibase:timeValue ?d; wikibase:timePrecision 11]. BIND("P19" AS ?p) }
  UNION { ?ev wdt:P20 ?s. ?ev p:P570/psv:P570 [wikibase:timeValue ?d; wikibase:timePrecision 11]. BIND("P20" AS ?p) }
  OPTIONAL { ?ev rdfs:label ?evL. FILTER(LANG(?evL)="pt") } OPTIONAL { ?ev rdfs:label ?evLb. FILTER(LANG(?evLb)="pt-br") }
  OPTIONAL { ?ev schema:description ?evD. FILTER(LANG(?evD)="pt") } }""",
}
def main():
    lug = json.load(open(sys.argv[1], encoding='utf-8'))['lugares']
    qs = sorted({l['wikidata'] for l in lug if re.fullmatch(r'Q\d+', l.get('wikidata') or '')})
    out = []
    for nome, mod in CONS.items():
        for i in range(0, len(qs), 300):
            b = q(mod % ' '.join('wd:' + x for x in qs[i:i + 300]))
            for r in b:
                out.append({k: V(r, k).rsplit('/', 1)[-1] if k in ('s', 'ev') else V(r, k) for k in r} | {'c': nome})
            print(nome, i, len(b), file=sys.stderr); time.sleep(1)
    json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(out), 'linhas')
main()
