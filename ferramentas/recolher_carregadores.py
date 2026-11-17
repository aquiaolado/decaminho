#!/usr/bin/env python3
"""Recolha no portátil para «Enquanto carrega» (17 nov 2026, ideia 1.3 do relatório): os postos de carregamento de carros
elétricos em Portugal, do OpenStreetMap (ODbL), com operador, potência e tomadas. A nuvem não chega ao Overpass; correr no
portátil (py recolher_carregadores.py): grava saida/carregadores_osm.json.gz, para o ramo dados/carregadores do decaminho.
Sem dependências: só a biblioteca padrão do Python.
"""
import gzip, json, pathlib, time, urllib.parse, urllib.request

SAIDA = pathlib.Path(__file__).resolve().parent / 'saida'
SAIDA.mkdir(exist_ok=True)
UA = {'User-Agent': 'decaminho-recolha/1.0 (projeto pessoal, sem fins comerciais)'}
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
            'https://overpass.private.coffee/api/interpreter']
Q = ('[out:json][timeout:600];area["ISO3166-1"="PT"][admin_level=2]->.pt;'
     'nwr(area.pt)[amenity=charging_station];out center tags;')


def main():
    for url in OVERPASS:
        for tent in range(2):
            try:
                print('Overpass:', url)
                req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': Q}).encode(), headers=UA)
                with urllib.request.urlopen(req, timeout=900) as r:
                    el = json.load(r).get('elements', [])
                out = []
                for e in el:
                    lat = e.get('lat') or (e.get('center') or {}).get('lat'); lon = e.get('lon') or (e.get('center') or {}).get('lon')
                    if lat is None: continue
                    out.append({'id': f"{e['type'][0]}{e['id']}", 'lat': round(lat, 6), 'lon': round(lon, 6), 'tags': e.get('tags', {})})
                f = SAIDA / 'carregadores_osm.json.gz'
                with gzip.open(f, 'wt', encoding='utf-8') as fh:
                    json.dump({'data': time.strftime('%Y-%m-%d'), 'fonte': 'OpenStreetMap (ODbL), via ' + url, 'elementos': out}, fh, ensure_ascii=False, separators=(',', ':'))
                print(f'Gravado {f}: {len(out)} postos ({f.stat().st_size // 1024} KB)')
                return
            except Exception as ex:
                print('  falhou:', ex); time.sleep(30)
    raise SystemExit('Overpass: todos os servidores falharam; tentar mais tarde.')


if __name__ == '__main__':
    main()
