#!/usr/bin/env python3
"""Recolha no portátil para «Doçaria e produtos da terra» do De Caminho (16 nov 2026).
A nuvem não chega ao Overpass nem aos sites da UE e da DGADR; este script corre no portátil (py recolher_produtos.py)
e grava ficheiros .json.gz na pasta saida/, que depois se empurram para o ramo dados/produtos do repositório decaminho.
1) OpenStreetMap (Overpass, ODbL): onde comprar e provar (pastelarias, queijarias, garrafeiras, adegas, lagares,
   produtores, lojas de produtos regionais, artesãos).
2) Registo europeu das indicações geográficas (eAmbrosia / GIview): os nomes portugueses registados (DOP, IGP, ETG,
   vinhos e bebidas espirituosas), só os factos: nome, tipo, categoria, estado, número do processo, ligação.
"""
import gzip, json, pathlib, time, urllib.parse, urllib.request

SAIDA = pathlib.Path(__file__).resolve().parent / 'saida'
SAIDA.mkdir(exist_ok=True)
UA = {'User-Agent': 'decaminho-recolha/1.0 (projeto pessoal, sem fins comerciais)'}
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
            'https://overpass.private.coffee/api/interpreter']

CORPO = '''
  nwr(area.pt)["shop"~"^(pastry|confectionery|chocolate|cheese|wine|deli|farm|honey|dairy|tea|coffee|craft|seafood|frozen_food)$"];
  nwr(area.pt)["shop"="bakery"]["name"];
  nwr(area.pt)["shop"="butcher"]["name"~"fumeiro|enchido|charcut|presunt|salsich",i];
  nwr(area.pt)["shop"~"^(gift|general|convenience|supermarket|alcohol|beverages)$"]["name"~"regiona|tradiciona|da terra|gourmet|delicat|conserv|fumeiro|queij|mel |azeite|vinhos|garrafeira|artesanato",i];
  nwr(area.pt)["craft"~"^(winery|beekeeper|oil_mill|cheese|confectionery|bakery|distillery|brewery|pottery|basket_maker|weaver|cooper|blacksmith|jeweller|embroiderer|tiler|stonemason|woodcarver|handicraft)$"];
  nwr(area.pt)["tourism"="wine_cellar"];
  nwr(area.pt)["man_made"="works"]["product"];
  nwr(area.pt)["name"~"^(lagar|adega cooperativa|quinta .*vinhos|fábrica de (doces|queijo|conservas|pastéis|enchidos)|casa dos? (ovos moles|pastéis|queijadas|travesseiros))",i];
  nwr(area.pt)["amenity"="marketplace"]["name"];
'''
Q = '[out:json][timeout:600];area["ISO3166-1"="PT"][admin_level=2]->.pt;(' + CORPO + ');out center tags;'


def overpass():
    for url in OVERPASS:
        try:
            print('Overpass:', url)
            req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': Q}).encode(), headers=UA)
            with urllib.request.urlopen(req, timeout=900) as r: dados = json.load(r)
            el = dados.get('elements', [])
            out = []
            for e in el:
                lat = e.get('lat') or (e.get('center') or {}).get('lat'); lon = e.get('lon') or (e.get('center') or {}).get('lon')
                if lat is None: continue
                out.append({'id': f"osm-{e['type'][0]}{e['id']}", 'lat': lat, 'lon': lon, 'tags': e.get('tags', {})})
            with gzip.open(SAIDA / 'produtos_osm.json.gz', 'wt', encoding='utf-8') as f:
                json.dump({'data': time.strftime('%Y-%m-%d'), 'fonte': 'OpenStreetMap (ODbL), via ' + url, 'elementos': out}, f, ensure_ascii=False)
            print('  ', len(out), 'elementos')
            return
        except Exception as ex:
            print('  falhou:', ex); time.sleep(20)
    print('Overpass: todos falharam')


def ue():
    tentativas = [
        'https://ec.europa.eu/agriculture/eambrosia/api/v1/geographical-indications?countryCode=PT',
        'https://ec.europa.eu/agriculture/eambrosia/api/geographical-indications?country=PT',
        'https://www.tmdn.org/giview/api/gi/search?countries=PT&pageSize=1000',
    ]
    for url in tentativas:
        try:
            req = urllib.request.Request(url, headers={**UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=120) as r: corpo = r.read()
            json.loads(corpo)
            (SAIDA / 'ue_ig_pt.json.gz').write_bytes(gzip.compress(corpo))
            print('UE: gravado de', url, len(corpo), 'bytes'); return
        except Exception as ex:
            print('UE falhou', url, ex)
    print('UE: nenhum endereço respondeu; ver à mão no navegador (GIview ou eAmbrosia) e exportar a lista de Portugal')


if __name__ == '__main__':
    ue()
    overpass()
