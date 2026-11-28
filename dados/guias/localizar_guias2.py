#!/usr/bin/env python3
"""Segunda volta (28/11/2026): para os nomes sem resultado certo, até 3 variantes por nome (sem «Matriz/Paroquial…»,
partes de nomes compostos, nome + concelho, palavras distintivas + concelho). Um pedido por segundo; retoma.
Saída: nominatim2.jsonl (chave, consulta, resultados em bruto). Uso: python localizar_guias2.py (na pasta dados/guias)"""
import csv, json, os, time, urllib.parse, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
UA = 'DeCaminho-localizar/1.0 (dados abertos de património; uma consulta por segundo)'
OUT = os.path.join(D, 'nominatim2.jsonl')
feitos = set()
if os.path.exists(OUT):
    for l in open(OUT, encoding='utf-8'):
        try: j = json.loads(l); feitos.add((j['chave'], j['q']))
        except Exception: pass
tarefas = [(r['chave'], q) for r in csv.DictReader(open(os.path.join(D, 'faltas2.csv'), encoding='utf-8'), delimiter=';')
           for q in r['consultas'].split('|') if (r['chave'], q) not in feitos]
print(len(feitos), 'já feitas;', len(tarefas), 'por fazer')
with open(OUT, 'a', encoding='utf-8') as fo:
    for i, (k, q) in enumerate(tarefas):
        url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'countrycodes': 'pt', 'limit': 8, 'addressdetails': 1, 'accept-language': 'pt'})
        res, erro = [], ''
        for tent in range(3):
            try:
                res = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30)); erro = ''; break
            except Exception as e:
                erro = str(e)[:100]; time.sleep(5 * (tent + 1))
        a = lambda x: x.get('address') or {}
        out = [{'lat': float(x['lat']), 'lon': float(x['lon']), 'c': x.get('category', ''), 't': x.get('type', ''),
                'osm': (x.get('osm_type', '') or ' ')[0] + str(x.get('osm_id', '')), 'nome': x.get('name', ''),
                'mun': a(x).get('municipality') or a(x).get('county') or a(x).get('city') or a(x).get('town') or '',
                'loc': a(x).get('village') or a(x).get('town') or a(x).get('city') or ''} for x in res]
        fo.write(json.dumps({'chave': k, 'q': q, 'r': out, 'erro': erro}, ensure_ascii=False) + '\n'); fo.flush()
        if i % 200 == 0: print(i, q, len(out))
        time.sleep(1.1)
print('feito')
