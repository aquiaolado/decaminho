#!/usr/bin/env python3
"""«Enquanto carrega» (17 nov 2026, ideia 1.3 do relatório): gera o carregadores.js com os postos de carregamento rápido
(50 kW ou mais, ou com tomada CCS/CHAdeMO quando a potência não está no mapa) a partir da recolha do OSM feita no portátil
(ferramentas/recolher_carregadores.py, ramo dados/carregadores).

    python3 ferramentas/carregadores_site.py dados/carregadores/carregadores_osm.json.gz

carregadores.js: const CARREGADORES = {v, c: [[lat, lon, kW (0 = não se sabe), operador, nome, tomadas]]}
Depois: python3 ferramentas/versao_locais.py. Dados do OpenStreetMap (ODbL).
"""
import gzip, json, pathlib, re, sys

raiz = pathlib.Path(__file__).resolve().parent.parent


def main(arq):
    D = json.load(gzip.open(arq, 'rt', encoding='utf-8'))
    out = []
    for e in D['elementos']:
        t = e['tags']
        if t.get('access') in ('private', 'no', 'customers') or t.get('motorcar') == 'no': continue
        kw = [float(x) for k, v in t.items() if k.endswith(':output') for x in re.findall(r'(\d+(?:[.,]\d+)?)\s*kW', v.replace(',', '.'), re.I)]
        p = max(kw) if kw else 0
        if p > 400: p = 0  # somas de vários carregadores mal etiquetadas: rápido, potência por saber
        rapid = t.get('socket:type2_combo') or t.get('socket:chademo')
        if p < 50 and not (p == 0 and rapid): continue
        tom = '/'.join(n for k, n in (('socket:type2_combo', 'CCS'), ('socket:chademo', 'CHAdeMO'), ('socket:type2', 'Tipo 2')) if t.get(k) and t.get(k) != 'no')
        op = (t.get('operator') or t.get('brand') or t.get('network') or '')[:30]
        nome = (t.get('name') or '')[:40]
        if re.match(r'^[A-Z]{3}-\d', nome): nome = ''  # códigos MOBI.E (VFX-00130…), não são nomes
        out.append([round(e['lat'], 5), round(e['lon'], 5), int(p), op, nome if nome != op else '', tom])
    # postos repetidos no mesmo sítio (um por carregador): fica o mais potente
    vis = {}
    for r in sorted(out, key=lambda r: -r[2]):
        k = (round(r[0], 3), round(r[1], 3))
        if k not in vis: vis[k] = r
    out = sorted(vis.values())
    txt = ('// Postos de carregamento rápido de carros elétricos («Enquanto carrega»). Gerado por ferramentas/carregadores_site.py a partir do OpenStreetMap (ODbL): não editar à mão.\n'
           'const CARREGADORES = ' + json.dumps({'v': D.get('data', ''), 'c': out}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (raiz / 'carregadores.js').write_text(txt, encoding='utf-8')
    print(f'carregadores.js: {len(out)} postos rápidos, {len(txt) // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(raiz / 'dados/carregadores/carregadores_osm.json.gz'))
