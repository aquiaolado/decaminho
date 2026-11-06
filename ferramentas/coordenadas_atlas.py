#!/usr/bin/env python3
"""Passa para as coordenadas do Atlas do Património Cultural os locais listados por juntar_atlas.py (6 nov 2026).

Lê coordenadas-diferentes.csv (mesmo nome a menos de 2 km, ponto a mais de 150 m do do Atlas) e muda o ponto
da linha do catálogo para o do Atlas (média dos centróides dos polígonos oficiais). Se a linha não tiver código
(r[9]) e o Atlas ligar para a ficha, preenche-o. Decisão do Paulo, 6/11/2026.
Uso: python3 ferramentas/coordenadas_atlas.py index.html dados/atlas-AAAA-MM-DD/coordenadas-diferentes.csv
"""
import csv, json, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corrigir_locais import NOME, LAT, LON, CODE


def main(html_path, csv_path):
    linhas = open(html_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    raw = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))
    idx = {(r[NOME], r[LAT], r[LON]): r for r in raw['d']}
    feitos, codigos = 0, 0
    for c in csv.DictReader(open(csv_path, encoding='utf-8')):
        r = idx.get((c['nome_catalogo'], float(c['lat_catalogo']), float(c['lon_catalogo'])))
        if not r:
            print('não encontrado:', c['nome_catalogo'], file=sys.stderr); continue
        r[LAT], r[LON] = float(c['lat_atlas']), float(c['lon_atlas'])
        feitos += 1
        if not r[CODE] and c['codigo']:
            r[CODE] = c['codigo']; codigos += 1
    linhas[i_raw] = 'const RAW = ' + json.dumps(raw, ensure_ascii=False, separators=(',', ':')) + ';'
    open(html_path, 'w', encoding='utf-8').write('\n'.join(linhas))
    print(f'{feitos} pontos mudados, {codigos} códigos acrescentados')


if __name__ == '__main__':
    main(*sys.argv[1:3])
