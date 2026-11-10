#!/usr/bin/env python3
"""Junta aos locais os horários de abertura do OpenStreetMap (10 nov 2026).

Entrada: o horarios-osm.json gravado por recolher_horarios_osm.py (corre no portátil do Paulo, porque o
Overpass não aceita ligações da sessão na nuvem). Cada local fica com o horário (coluna 15, r[14]) de:
1) o elemento do OSM com a mesma etiqueta wikidata que o QID do local; ou, se não houver,
2) o elemento mais perto, a menos de 60 m, cujo nome tem uma palavra importante em comum.
Regista em dados/horarios-<data>/horarios-juntados.csv. Dados © colaboradores do OpenStreetMap (ODbL).

Uso: python3 ferramentas/horarios_osm.py locais.js horarios-osm.json dados/horarios-2026-11-10
Depois: python3 ferramentas/versao_locais.py
"""
import csv, json, math, os, re, sys, unicodedata

NOME, LAT, LON, QID, HOR = 0, 1, 2, 8, 14
STOP = set('de da do das dos e a o em na no ao as os com igreja capela casa edificio predio sao santa santo nossa senhora rua largo praca antigo antiga museu'.split())


def sig(s):
    s = unicodedata.normalize('NFD', (s or '').lower()).encode('ascii', 'ignore').decode()
    return {w for w in re.split(r'[^a-z0-9]+', s) if len(w) > 2 and w not in STOP}


def km(a, b, c, d):
    return math.hypot((a - c) * 111.2, (b - d) * 111.2 * math.cos(math.radians(a)))


def main(src, osm, pasta):
    txt = open(src, encoding='utf-8').read()
    i, j = txt.index('{'), txt.rindex('}') + 1
    dados = json.loads(txt[i:j])
    els = [e for e in json.load(open(osm, encoding='utf-8'))['elementos'] if e.get('opening_hours')]
    porq = {}
    for e in els:
        if e.get('wikidata'):
            porq.setdefault(e['wikidata'], e)
    grelha = {}
    for e in els:
        grelha.setdefault((round(e['lat'], 2), round(e['lon'], 2)), []).append(e)
    reg, nq, nd = [], 0, 0
    orig = [len(r) for r in dados['d']]
    for r in dados['d']:
        while len(r) <= HOR:
            r.append('')
        e, como = porq.get(r[QID]), 'wikidata'
        if not e:
            como, melhor = 'perto', None
            for dx in (-0.01, 0, 0.01):
                for dy in (-0.01, 0, 0.01):
                    for c in grelha.get((round(r[LAT] + dx, 2), round(r[LON] + dy, 2)), []):
                        d = km(r[LAT], r[LON], c['lat'], c['lon'])
                        if d < 0.06 and sig(c.get('name')) & sig(r[NOME]) and (not melhor or d < melhor[0]):
                            melhor = (d, c)
            e = melhor[1] if melhor else None
        if e:
            r[HOR] = e['opening_hours'][:200]
            nq += como == 'wikidata'; nd += como == 'perto'
            reg.append([r[NOME], r[QID], como, e['osm'], e.get('name', ''), r[HOR]])
    # tira colunas vazias no fim, para o ficheiro não crescer à toa
    for r, n in zip(dados['d'], orig):
        while len(r) > n and r[-1] == '':
            r.pop()
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, 'horarios-juntados.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['nome', 'qid', 'como', 'osm', 'nome no osm', 'horário'])
        w.writerows(reg)
    open(src, 'w', encoding='utf-8').write(txt[:i] + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + txt[j:])
    print(f'{len(els)} elementos com horário no OSM; {nq + nd} locais com horário ({nq} pela Wikidata, {nd} por perto e pelo nome)')


if __name__ == '__main__':
    main(*sys.argv[1:4])
