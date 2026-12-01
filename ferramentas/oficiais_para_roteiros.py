#!/usr/bin/env python3
"""Idas prontas a partir das rotas e roteiros oficiais (1 dez 2026).

Pega nas rotas das entidades de turismo já escolhidas para as séries «Rotas oficiais» (asfeiras docs/decaminho/series/rotas_oficiais.py),
com 4+ sítios nossos, e junta-as aos roteiros de comum/roteiros_guias.json (ids «oficial-…»). Dos sites oficiais só vem QUE sítios
a rota junta, o nome e a ligação; a ordem (começa numa ponta e segue para o mais próximo), o texto e o traçado são nossos.
Correr DEPOIS de guias_para_comum.py (que reescreve o ficheiro):
    python3 ferramentas/oficiais_para_roteiros.py ../asfeiras
e depois python3 ferramentas/roteiros_guias_site.py ../asfeiras/comum/roteiros_guias.json
"""
import importlib.util, json, math, pathlib, re, sys, unicodedata

asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras')
spec = importlib.util.spec_from_file_location('rotas_oficiais', asf / 'docs/decaminho/series/rotas_oficiais.py')
RO = importlib.util.module_from_spec(spec); spec.loader.exec_module(RO)
d = json.load(open(asf / 'comum/propostas_oficiais.json', encoding='utf-8'))
L = {x['id']: x for x in json.load(open(asf / 'comum/lugares_patrimonio.json', encoding='utf-8'))['lugares']}
f = asf / 'comum/roteiros_guias.json'
doc = json.load(open(f, encoding='utf-8'))
doc['roteiros'] = [r for r in doc['roteiros'] if not r['id'].startswith('oficial-')]


def norm(s): return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
def km(a, b): return math.hypot((a['lat'] - b['lat']) * 110.57, (a['lon'] - b['lon']) * 111.32 * math.cos(math.radians(a['lat'])))
def regiao(la, lo):
    if lo < -24: return 'Açores'
    if lo < -15: return 'Madeira'
    return 'Norte' if la > 40.9 else 'Centro' if la > 39.9 else 'Lisboa e Tejo' if la > 38.5 else 'Alentejo' if la > 37.4 else 'Algarve'


vistos = set()
for chave, tit in RO.ESCOLHA:
    r = next((x for x in d['rotas'] if chave in x['url']), None)
    if not r or r['id'] in vistos: continue
    ps = [L[p] for p in dict.fromkeys(r['locais']) if p in L and L[p].get('lat')]
    if len(ps) < 4: continue
    vistos.add(r['id'])
    st = [max(ps, key=lambda x: x['lat'])]; resto = [p for p in ps if p is not st[0]]
    while resto:
        n = min(resto, key=lambda p: km(st[-1], p)); st.append(n); resto.remove(n)
    dist = sum(km(st[i], st[i + 1]) for i in range(len(st) - 1))
    pe = dist < 8
    concs = list(dict.fromkeys(p.get('concelho') or '' for p in st if p.get('concelho')))
    ent = d['entidades'][r['entidade']]['nome']
    tipo = 'roteiro' if r['tipo'] == 'roteiro' else 'rota'
    desc = (f'{len(st)} paragens a pé, cerca de {dist * 1.25:.1f} km'.replace('.', ',') if pe else f'{len(st)} paragens, cerca de {round(dist * 1.3)} km de carro') \
        + f', de {st[0]["nome"]} a {st[-1]["nome"]}. Inspirado {"no roteiro" if tipo == "roteiro" else "na rota"} «{tit}» de {ent}.'
    par = []
    for p in st:
        o = {'n': p['nome'], 'la': round(p['lat'], 5), 'lo': round(p['lon'], 5), 'c': p.get('concelho') or '', 'k': 'b', 'id': p['id']}
        if p.get('wikidata'): o['q'] = p['wikidata']
        if p.get('sipa'): o['s'] = str(p['sipa'])
        if p.get('classificacao'): o['cl'] = p['classificacao']
        if p.get('tipo_lugar'): o['t'] = p['tipo_lugar']
        par.append(o)
    doc['roteiros'].append({'id': 'oficial-' + re.sub(r'[^a-z0-9]+', '-', norm(tit)).strip('-')[:70], 'titulo': tit, 'desc': desc,
                            'modo': 'pe' if pe else 'carro', 'km': round(dist * (1.25 if pe else 1.3), 1), 'regiao': regiao(st[0]['lat'], st[0]['lon']),
                            'concelhos': concs, 'guias': [f'{ent}: «{tit}»'], 'url': r['url'], 'longo': dist > 120, 'paragens': par})
json.dump(doc, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
n = [r for r in doc['roteiros'] if r['id'].startswith('oficial-')]
print(f'roteiros_guias.json: {len(n)} idas prontas oficiais ({sum(len(r["paragens"]) for r in n)} paragens), {len(doc["roteiros"])} no total')
