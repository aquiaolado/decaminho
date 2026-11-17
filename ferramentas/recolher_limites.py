#!/usr/bin/env python3
"""Recolha no portátil para «Mapa por descobrir» e «Travle de concelhos» (17 nov 2026, ideias 2.1 e 2.2 do relatório).
A nuvem não chega ao Overpass; este script corre no portátil (py recolher_limites.py) e grava saida/limites_osm.json.gz,
que depois se empurra para o ramo dados/limites do repositório decaminho.
Do OpenStreetMap (ODbL), em Portugal: os limites dos concelhos (admin_level=7) e das freguesias (admin_level=8),
com o código DICOFRE (dicofre / ref:INE), já montados em anéis e simplificados (Douglas-Peucker, ~60 m e ~30 m),
e a lista dos vizinhos de cada um (os que partilham um troço da fronteira).
Sem dependências: só a biblioteca padrão do Python.
"""
import gzip, json, math, pathlib, time, urllib.parse, urllib.request
from collections import defaultdict

SAIDA = pathlib.Path(__file__).resolve().parent / 'saida'
SAIDA.mkdir(exist_ok=True)
UA = {'User-Agent': 'decaminho-recolha/1.0 (projeto pessoal, sem fins comerciais)'}
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
            'https://overpass.private.coffee/api/interpreter']


def pedir(q):
    for url in OVERPASS:
        for tent in range(2):
            try:
                print('Overpass:', url)
                req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers=UA)
                with urllib.request.urlopen(req, timeout=1200) as r:
                    d = json.load(r)
                print('  ', len(d.get('elements', [])), 'elementos')
                return d.get('elements', []), url
            except Exception as ex:
                print('  falhou:', ex); time.sleep(30)
    raise SystemExit('Overpass: todos os servidores falharam; tentar mais tarde.')


def dp(pts, tol):
    """Douglas-Peucker em graus (tol em km), iterativo."""
    if len(pts) < 4: return pts
    k = math.cos(math.radians(pts[0][0]))
    def d(p, a, b):
        ax, ay, bx, by, px, py = a[1] * k, a[0], b[1] * k, b[0], p[1] * k, p[0]
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
        t = 0 if not l2 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / l2))
        return math.hypot(px - ax - t * dx, py - ay - t * dy) * 111.2
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    pilha = [(0, len(pts) - 1)]
    while pilha:
        i, j = pilha.pop(); best, bi = 0, None
        for m in range(i + 1, j):
            x = d(pts[m], pts[i], pts[j])
            if x > best: best, bi = x, m
        if bi is not None and best > tol:
            keep[bi] = True; pilha += [(i, bi), (bi, j)]
    return [p for p, q in zip(pts, keep) if q]


def aneis(vias):
    """junta troços (listas de pontos) em anéis fechados"""
    vias = [list(v) for v in vias if len(v) >= 2]
    out = []
    while vias:
        anel = vias.pop()
        mudou = True
        while anel[0] != anel[-1] and mudou:
            mudou = False
            for i, v in enumerate(vias):
                if v[0] == anel[-1]: anel += v[1:]
                elif v[-1] == anel[-1]: anel += v[::-1][1:]
                elif v[-1] == anel[0]: anel = v[:-1] + anel
                elif v[0] == anel[0]: anel = v[::-1][:-1] + anel
                else: continue
                vias.pop(i); mudou = True; break
        if len(anel) >= 4: out.append(anel)
    return out


def nivel(lv, tol):
    q = f'[out:json][timeout:1100];area["ISO3166-1"="PT"][admin_level=2]->.pt;rel(area.pt)[boundary=administrative][admin_level={lv}];out geom;'
    el, url = pedir(q)
    uniao = defaultdict(set); res = []
    for r in el:
        if r.get('type') != 'relation': continue
        t = r.get('tags', {})
        fora, dentro = [], []
        for m in r.get('members', []):
            if m.get('type') != 'way' or not m.get('geometry'): continue
            g = [(round(p['lat'], 6), round(p['lon'], 6)) for p in m['geometry']]
            (dentro if m.get('role') == 'inner' else fora).append(g)
            uniao[m['ref']].add(r['id'])
        an = [dp(a, tol) for a in aneis(fora)]
        an = [[[round(la, 5), round(lo, 5)] for la, lo in a] for a in an if len(a) >= 4]
        if not an: continue
        res.append({'id': r['id'], 'nome': t.get('name', ''), 'dicofre': t.get('dicofre') or t.get('ref:INE') or t.get('ref:ine') or t.get('ref') or '',
                    'wikidata': t.get('wikidata', ''), 'aneis': an})
    viz = defaultdict(set)
    for w, rs in uniao.items():
        for a in rs:
            for b in rs:
                if a != b: viz[a].add(b)
    for x in res: x['vizinhos'] = sorted(viz.get(x['id'], []))
    print(f'  nível {lv}: {len(res)} limites')
    return res, url


def main():
    conc, u1 = nivel(7, 0.06)
    time.sleep(15)
    freg, u2 = nivel(8, 0.03)
    out = {'data': time.strftime('%Y-%m-%d'), 'fonte': 'OpenStreetMap (ODbL), via ' + u1, 'concelhos': conc, 'freguesias': freg}
    f = SAIDA / 'limites_osm.json.gz'
    with gzip.open(f, 'wt', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'Gravado {f}: {len(conc)} concelhos, {len(freg)} freguesias ({f.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    main()
