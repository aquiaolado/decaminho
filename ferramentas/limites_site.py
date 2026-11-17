#!/usr/bin/env python3
"""Limites de concelhos e freguesias para «Mapa por descobrir» e «De concelho em concelho» (17 nov 2026, ideias 2.1 e 2.2).
A partir da recolha do OSM feita no portátil (ferramentas/recolher_limites.py, ramo dados/limites):

    python3 ferramentas/limites_site.py dados/limites/limites_osm.json.gz

Gera:
  concelhos.js   const CONCELHOS = {v, c: [[nome, dicofre, lat, lon, [vizinhos], [anéis codificados]]]}  (~300 m)
  freguesias.js  const FREGUESIAS = {v, f: [[nome, dicofre, índice do concelho, lat, lon, [anéis codificados]]]}  (~120 m)
Os anéis vão em «polyline» (precisão 1e-4, ~11 m), como no Google Maps; descodificar com decPoly() de descobrir/descobrir.js.
Os vizinhos são os concelhos que partilham um troço de fronteira no OSM (Travle de concelhos).
Dados do OpenStreetMap (ODbL).
"""
import gzip, json, math, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent


def dp(pts, tol):
    if len(pts) < 4: return pts
    k = math.cos(math.radians(pts[0][0]))
    def d(p, a, b):
        ax, ay, bx, by, px, py = a[1] * k, a[0], b[1] * k, b[0], p[1] * k, p[0]
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
        t = 0 if not l2 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / l2))
        return math.hypot(px - ax - t * dx, py - ay - t * dy) * 111.2
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    pilha = [(0, len(pts) - 1)]
    # anel fechado: parte em dois pelo ponto mais longe do início, para o DP não colapsar
    if pts[0] == pts[-1] and len(pts) > 4:
        far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
        keep[far] = True; pilha = [(0, far), (far, len(pts) - 1)]
    while pilha:
        i, j = pilha.pop(); best, bi = 0, None
        for m in range(i + 1, j):
            x = d(pts[m], pts[i], pts[j])
            if x > best: best, bi = x, m
        if bi is not None and best > tol:
            keep[bi] = True; pilha += [(i, bi), (bi, j)]
    return [p for p, q in zip(pts, keep) if q]


def enc(pts):
    out, pl, po = [], 0, 0
    for la, lo in pts:
        a, b = round(la * 1e4), round(lo * 1e4)
        for v in (a - pl, b - po):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1f)) + 63)); v >>= 5
            out.append(chr(v + 63))
        pl, po = a, b
    return ''.join(out)


def area(an):
    s = 0
    for (a, b), (c, d) in zip(an, an[1:]): s += b * c - a * d
    return abs(s) / 2


def centro(aneis):
    an = max(aneis, key=area)
    la = sum(p[0] for p in an) / len(an); lo = sum(p[1] for p in an) / len(an)
    return round(la, 4), round(lo, 4)


def dentro(p, an):
    x, y, c = p[1], p[0], False
    for (a, b), (cc, d) in zip(an, an[1:]):
        if (a > y) != (cc > y) and x < (d - b) * (y - a) / (cc - a) + b: c = not c
    return c


def main(arq):
    D = json.load(gzip.open(arq, 'rt', encoding='utf-8'))
    C = [c for c in D['concelhos'] if c['nome']]
    C.sort(key=lambda c: c['nome'])
    ix = {c['id']: i for i, c in enumerate(C)}
    conc = []
    for c in C:
        an = [dp([tuple(p) for p in a], 0.3) for a in c['aneis']]
        an = [a for a in an if len(a) >= 4 and area(a) > 1e-6]
        la, lo = centro(an or c['aneis'])
        conc.append([c['nome'], c.get('dicofre', ''), la, lo, sorted(ix[v] for v in c.get('vizinhos', []) if v in ix), [enc(a) for a in an]])
    txt = ('// Concelhos de Portugal (limites simplificados e vizinhos). Gerado por ferramentas/limites_site.py a partir do OpenStreetMap (ODbL): não editar à mão.\n'
           'const CONCELHOS = ' + json.dumps({'v': D.get('data', ''), 'c': conc}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (raiz / 'concelhos.js').write_text(txt, encoding='utf-8')
    print(f'concelhos.js: {len(conc)} concelhos, {len(txt) // 1024} KB')
    # freguesias: o concelho de cada uma pelo código (4 primeiros dígitos) ou, sem código, pelo ponto central
    cod = {c[1][:4]: i for i, c in enumerate(conc) if c[1]}
    grandes = [[tuple(p) for p in max(c['aneis'], key=len)] for c in C]
    freg = []
    for f in D['freguesias']:
        if not f['nome']: continue
        an = [dp([tuple(p) for p in a], 0.12) for a in f['aneis']]
        an = [a for a in an if len(a) >= 4 and area(a) > 1e-7]
        if not an: continue
        la, lo = centro(an)
        ci = cod.get((f.get('dicofre') or '')[:4])
        if ci is None:
            ci = next((i for i, g in enumerate(grandes) if dentro((la, lo), g)), -1)
        freg.append([f['nome'], f.get('dicofre', ''), ci, la, lo, [enc(a) for a in an]])
    freg.sort(key=lambda r: (r[2], r[0]))
    txt = ('// Freguesias de Portugal (limites simplificados). Gerado por ferramentas/limites_site.py a partir do OpenStreetMap (ODbL): não editar à mão.\n'
           'const FREGUESIAS = ' + json.dumps({'v': D.get('data', ''), 'f': freg}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (raiz / 'freguesias.js').write_text(txt, encoding='utf-8')
    print(f'freguesias.js: {len(freg)} freguesias ({sum(1 for r in freg if r[2] < 0)} sem concelho), {len(txt) // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(raiz / 'dados/limites/limites_osm.json.gz'))
