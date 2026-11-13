#!/usr/bin/env python3
"""Leva a recolha da camada 2 (dados/camada2_osm.json, feita no portátil com recolher_camada2_osm.py) para a base comum:
comum/lugares_osm.json no repositório asfeiras (13 nov 2026). Uso:
    python3 ferramentas/osm_para_comum.py dados/camada2_osm.json ../asfeiras/comum/lugares_osm.json
Formato: lugares da base comum com tipo «osm», tipo_lugar (miradouro, cascata, praia_fluvial, arvore_notavel, museu,
jardim, doce_conventual), ids «osm-<n|w|r><número>», sites ["decaminho"]. Licença ODbL (© contribuidores do OpenStreetMap):
a base derivada mantém a ODbL e a atribuição. O asfeiras e a Lagenda não leem este ficheiro.
"""
import json, sys

src = json.load(open(sys.argv[1], encoding='utf-8'))
out = []
for x in src['lugares']:
    l = {'id': 'osm-' + x['osm'], 'tipo': 'osm', 'tipo_lugar': x['tipo'], 'nome': x.get('name', ''), 'lat': x['lat'], 'lon': x['lon'],
         'wikidata': x.get('wikidata', ''), 'wikipedia': x.get('wikipedia', ''), 'horario': x.get('opening_hours', ''),
         'site': x.get('website', ''), 'especie': x.get('species:pt', '') or x.get('species', ''), 'sites': ['decaminho']}
    out.append({k: v for k, v in l.items() if v not in ('', None)})
out.sort(key=lambda l: l['id'])
corpo = ',\n'.join(json.dumps(l, ensure_ascii=False, separators=(',', ':')) for l in out)
with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
    f.write('{"versao":1,"fonte":"OpenStreetMap (Overpass), recolha de ' + src.get('data', '') +
            '","licenca":"ODbL 1.0, © contribuidores do OpenStreetMap","lugares":[\n' + corpo + '\n]}\n')
print(len(out), 'lugares em', sys.argv[2])
