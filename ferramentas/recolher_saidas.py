#!/usr/bin/env python3
"""Recolha no portátil para «Sair na próxima» do De Caminho (17 nov 2026, ideia 1.1 do relatório).
A nuvem não chega ao Overpass; este script corre no portátil (py recolher_saidas.py) e grava
saida/saidas_osm.json.gz, que depois se empurra para o ramo dados/saidas do repositório decaminho.
Do OpenStreetMap (ODbL), em Portugal:
 1) nós de saída de autoestrada e via rápida (highway=motorway_junction), com ref, nome e as vias a que pertencem;
 2) os ramos de saída (motorway_link/trunk_link) que começam nesses nós, com destination (para onde vai a saída);
 3) o traçado das autoestradas e vias rápidas com ref (simplificado a cerca de 150 m, para se saber em que estrada se vai);
 4) áreas de serviço e de descanso (highway=services/rest_area).
Sem dependências: só a biblioteca padrão do Python.
"""
import gzip, json, math, pathlib, time, urllib.parse, urllib.request

SAIDA = pathlib.Path(__file__).resolve().parent / 'saida'
SAIDA.mkdir(exist_ok=True)
UA = {'User-Agent': 'decaminho-recolha/1.0 (projeto pessoal, sem fins comerciais)'}
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
            'https://overpass.private.coffee/api/interpreter']
PT = 'area["ISO3166-1"="PT"][admin_level=2]->.pt;'
Q_SAIDAS = ('[out:json][timeout:600];' + PT +
            'node(area.pt)[highway=motorway_junction]->.j;.j out;'
            'way(bn.j)[highway~"^(motorway|trunk|motorway_link|trunk_link|primary)$"];out body;'
            '(nwr(area.pt)[highway~"^(services|rest_area)$"];);out center tags;')
Q_VIAS = ('[out:json][timeout:600];' + PT +
          'way(area.pt)[highway~"^(motorway|trunk)$"][ref];out tags geom;')


def pedir(q):
    for url in OVERPASS:
        for tent in range(2):
            try:
                print('Overpass:', url)
                req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers=UA)
                with urllib.request.urlopen(req, timeout=900) as r:
                    d = json.load(r)
                print('  ', len(d.get('elements', [])), 'elementos')
                return d.get('elements', []), url
            except Exception as ex:
                print('  falhou:', ex); time.sleep(30)
    raise SystemExit('Overpass: todos os servidores falharam; tentar mais tarde.')


def dist(a, b):
    la = math.radians((a[0] + b[0]) / 2)
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(la))


def simplificar(pts, passo=0.15):
    if len(pts) < 3: return pts
    out = [pts[0]]
    for p in pts[1:-1]:
        if dist(out[-1], p) >= passo: out.append(p)
    out.append(pts[-1])
    return out


def main():
    el, url1 = pedir(Q_SAIDAS)
    nos, vias, servicos = {}, [], []
    for e in el:
        t = e.get('tags', {})
        if e['type'] == 'node' and t.get('highway') == 'motorway_junction':
            nos[e['id']] = {'id': e['id'], 'lat': round(e['lat'], 6), 'lon': round(e['lon'], 6), 'tags': t, 'vias': [], 'destinos': []}
        elif t.get('highway') in ('services', 'rest_area'):
            lat = e.get('lat') or (e.get('center') or {}).get('lat'); lon = e.get('lon') or (e.get('center') or {}).get('lon')
            if lat is not None:
                servicos.append({'id': f"{e['type'][0]}{e['id']}", 'lat': round(lat, 6), 'lon': round(lon, 6), 'tags': t})
        elif e['type'] == 'way':
            vias.append(e)
    for w in vias:
        t = w.get('tags', {}); nd = w.get('nodes', [])
        hw = t.get('highway', '')
        for i, n in enumerate(nd):
            if n not in nos: continue
            j = nos[n]
            if hw in ('motorway', 'trunk', 'primary'):
                j['vias'].append({'hw': hw, 'ref': t.get('ref', ''), 'nome': t.get('name', ''), 'int_ref': t.get('int_ref', ''), 'oneway': t.get('oneway', '')})
            elif i == 0:  # ramo que começa na saída: para onde vai
                j['destinos'].append({k: v for k, v in t.items() if k.startswith(('destination', 'ref', 'name', 'exit_to', 'junction'))})
    time.sleep(10)
    el2, url2 = pedir(Q_VIAS)
    tracado = []
    for w in el2:
        g = [(round(p['lat'], 5), round(p['lon'], 5)) for p in w.get('geometry', [])]
        if len(g) < 2: continue
        t = w.get('tags', {})
        tracado.append({'id': w['id'], 'hw': t.get('highway'), 'ref': t.get('ref', ''), 'nome': t.get('name', ''),
                        'oneway': t.get('oneway', ''), 'maxspeed': t.get('maxspeed', ''), 'pts': simplificar(g)})
    out = {'data': time.strftime('%Y-%m-%d'), 'fonte': 'OpenStreetMap (ODbL), via ' + url1 + ' e ' + url2,
           'saidas': list(nos.values()), 'servicos': servicos, 'tracado': tracado}
    f = SAIDA / 'saidas_osm.json.gz'
    with gzip.open(f, 'wt', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'Gravado {f}: {len(nos)} saídas, {len(servicos)} áreas de serviço, {len(tracado)} troços ({f.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    main()
