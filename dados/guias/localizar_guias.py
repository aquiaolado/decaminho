#!/usr/bin/env python3
"""Programa 5 (guias, 28/11/2026). Corre no portátil (a nuvem não chega ao Nominatim).
Para cada nome de faltas.csv pergunta ao Nominatim (OSM, ODbL) uma vez, um pedido por segundo, e guarda os resultados
em bruto em nominatim.jsonl (a verificação do nome, do concelho e da proximidade à base faz-se depois, na nuvem).
Retoma onde ficou. Uso:  python localizar_guias.py   (na pasta dados/guias)
"""
import csv, json, os, time, urllib.parse, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
UA = 'DeCaminho-localizar/1.0 (dados abertos de património; uma consulta por segundo)'
OUT = os.path.join(D, 'nominatim.jsonl')
feitos = set()
if os.path.exists(OUT):
    for l in open(OUT, encoding='utf-8'):
        try: feitos.add(json.loads(l)['chave'])
        except Exception: pass
lin = [r for r in csv.DictReader(open(os.path.join(D, 'faltas.csv'), encoding='utf-8'), delimiter=';') if r['chave'] not in feitos]
print(len(feitos), 'já feitos;', len(lin), 'por fazer')
with open(OUT, 'a', encoding='utf-8') as fo:
    for i, r in enumerate(lin):
        q = urllib.parse.urlencode({'q': r['nome'], 'format': 'jsonv2', 'countrycodes': 'pt', 'limit': 8, 'addressdetails': 1, 'accept-language': 'pt'})
        res, erro = [], ''
        for tent in range(3):
            try:
                req = urllib.request.Request('https://nominatim.openstreetmap.org/search?' + q, headers={'User-Agent': UA})
                res = json.load(urllib.request.urlopen(req, timeout=30)); erro = ''; break
            except Exception as e:
                erro = str(e)[:100]; time.sleep(5 * (tent + 1))
        out = [{'lat': float(x['lat']), 'lon': float(x['lon']), 'c': x.get('category', ''), 't': x.get('type', ''),
                'osm': (x.get('osm_type', '') or ' ')[0] + str(x.get('osm_id', '')), 'nome': x.get('name', ''),
                'mun': (x.get('address') or {}).get('municipality') or (x.get('address') or {}).get('county') or (x.get('address') or {}).get('city') or (x.get('address') or {}).get('town') or '',
                'loc': (x.get('address') or {}).get('village') or (x.get('address') or {}).get('town') or (x.get('address') or {}).get('city') or ''} for x in res]
        fo.write(json.dumps({'chave': r['chave'], 'r': out, 'erro': erro}, ensure_ascii=False) + '\n'); fo.flush()
        if i % 100 == 0: print(i, r['nome'], len(out))
        time.sleep(1.1)
print('feito')
