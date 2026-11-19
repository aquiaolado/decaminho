#!/usr/bin/env python3
"""Plantas vistas de cima para o site (19 nov 2026), a partir de dados/plantas-osm/plantas_osm.json.

O JSON vem do portátil (redesenhos/plantas_osm_todas.py, sobre o portugal-latest.osm.pbf da Geofabrik): contornos dos
edifícios © contribuidores OpenStreetMap (ODbL), em metros, x para este e y para norte. Nada do SIPA.
Para o telemóvel não carregar 1,8 MB de uma vez, parte-se em 16 ficheiros plantas/N.json (N = número do QID % 16);
o monumento.js só vai buscar o ficheiro do local quando se abre o cartão «Planta vista de cima».

Correr:  python3 ferramentas/plantas_site.py   (depois: python3 ferramentas/versao_locais.py)
"""
import json, pathlib

raiz = pathlib.Path(__file__).resolve().parent.parent
d = json.loads((raiz / 'dados' / 'plantas-osm' / 'plantas_osm.json').read_text(encoding='utf-8'))
fonte = d.pop('_fonte', '© contribuidores OpenStreetMap (ODbL)')
partes = [{} for _ in range(16)]
for q, v in d.items():
    if q.startswith('Q') and q[1:].isdigit():
        partes[int(q[1:]) % 16][q] = v
pasta = raiz / 'plantas'
pasta.mkdir(exist_ok=True)
for i, p in enumerate(partes):
    p['_fonte'] = fonte
    (pasta / f'{i}.json').write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'plantas/: {len(d)} plantas em 16 ficheiros, {sum((pasta / f"{i}.json").stat().st_size for i in range(16)) // 1024} KB')
