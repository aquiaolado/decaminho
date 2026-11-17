#!/usr/bin/env python3
"""«Sair na próxima» (17 nov 2026, ideia 1.1 do relatório): gera o saidas.js a partir da recolha do OSM feita no portátil
(ferramentas/recolher_saidas.py, ramo dados/saidas: dados/saidas/saidas_osm.json.gz).

    python3 ferramentas/saidas_site.py dados/saidas/saidas_osm.json.gz

saidas.js:  const SAIDAS = {v, fonte, e: [[ref, hw]], s: [[estrada, lat, lon, saída, destino, ordem]], t: [[estrada, quadrículas]] (ver abaixo)}
Depois: python3 ferramentas/versao_locais.py e python3 ferramentas/paginas_site.py (páginas estradas/, «A1, saída a saída»).
Dados do OpenStreetMap (ODbL): a atribuição está no rodapé do site e nas páginas.
"""
import gzip, json, math, pathlib, re, sys
from collections import Counter, defaultdict

raiz = pathlib.Path(__file__).resolve().parent.parent


def dist(a, b):
    la = math.radians((a[0] + b[0]) / 2)
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(la))


def simplificar(pts, passo):
    if len(pts) < 3: return pts
    out = [pts[0]]
    for p in pts[1:-1]:
        if dist(out[-1], p) >= passo: out.append(p)
    out.append(pts[-1])
    return out


def ref1(r):
    r = (r or '').split(';')[0].strip().upper().replace(' ', '')
    return r if re.match(r'^(A|IC|IP|VR|VCI|CRIL|CREL|EN|N|ER|VE|VL)\d*[A-Z]?$', r) or r in ('VCI', 'CRIL', 'CREL') else ''


def limpa(s):
    s = re.sub(r'\s+', ' ', (s or '').replace(';', ' / ')).strip()
    return s[:44]


def destino(j):
    t = j['tags']
    for k in ('name', 'exit_to', 'destination'):
        if t.get(k): return limpa(t[k])
    for d in j['destinos']:
        for k in ('destination', 'destination:ref', 'exit_to', 'name'):
            if d.get(k):
                partes = [p.strip() for p in d[k].split(';') if p.strip()]
                return limpa(' / '.join(partes[:2]))
    return ''


def num(r):
    m = re.match(r'(\d+)([A-Z]?)', r or '')
    return (int(m.group(1)), m.group(2)) if m else None


def main(arq):
    D = json.load(gzip.open(arq, 'rt', encoding='utf-8'))
    estradas, idx = [], {}
    def ie(ref, hw):
        if ref not in idx: idx[ref] = len(estradas); estradas.append([ref, hw])
        elif hw == 'motorway': estradas[idx[ref]][1] = 'motorway'
        return idx[ref]
    saidas = []
    for j in D['saidas']:
        vias = [v for v in j['vias'] if v['hw'] in ('motorway', 'trunk') and ref1(v['ref'])]
        if not vias: continue
        c = Counter((ref1(v['ref']), v['hw']) for v in vias).most_common()
        c.sort(key=lambda x: (x[0][1] != 'motorway', -x[1]))
        ref, hw = c[0][0]
        saidas.append({'e': ie(ref, hw), 'lat': j['lat'], 'lon': j['lon'], 'ref': (j['tags'].get('ref') or '').split(';')[0].strip()[:6],
                       'dest': destino(j)})
    # traçado: as quadrículas de ~280 m por onde passa cada estrada (as duas faixas caem nas mesmas), para o telemóvel saber
    # em que estrada vai sem levar o desenho todo; id = linha * 10000 + coluna, ordenadas e em diferenças, em base 36
    QLAT, QLON = 0.0025, 0.0032
    cel = defaultdict(set)
    for w in D['tracado']:
        ref = ref1(w['ref'])
        if not ref or ref not in idx: continue  # só as estradas com saídas
        pts = w['pts']
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = max(1, int(dist((a, b), (c, d)) / 0.12))
            for k in range(n + 1):
                la, lo = a + (c - a) * k / n, b + (d - b) * k / n
                cel[idx[ref]].add(int(la / QLAT) * 10000 + int((lo + 32) / QLON))
    def b36(n):
        t = ''
        while True:
            n, r = divmod(n, 36); t = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + t
            if not n: return t
    tracado = []
    for e_, ids in sorted(cel.items()):
        ids = sorted(ids); prev = 0; out = []
        for i in ids: out.append(b36(i - prev)); prev = i
        tracado.append([e_, ','.join(out)])
    # ordem ao longo da estrada: pelo número da saída; as sem número, entre as vizinhas mais próximas
    por = defaultdict(list)
    for s in saidas: por[s['e']].append(s)
    for e, L in por.items():
        comn = [s for s in L if num(s['ref'])]
        for s in L:
            n = num(s['ref'])
            if n: s['ordem'] = n[0] + (ord(n[1]) - 64) / 30 if n[1] else n[0]
            elif comn:
                v = min(comn, key=lambda x: dist((s['lat'], s['lon']), (x['lat'], x['lon'])))
                s['ordem'] = v['ordem'] if 'ordem' in v else num(v['ref'])[0]
                s['ordem'] = s['ordem'] + 0.5
            else: s['ordem'] = 0
    out = {'v': D.get('data', ''), 'fonte': 'OpenStreetMap (ODbL)', 'e': estradas,
           's': [[s['e'], round(s['lat'], 5), round(s['lon'], 5), s['ref'], s['dest'], round(s['ordem'], 2)] for s in saidas],
           't': tracado}
    txt = ('// Saídas de autoestrada e via rápida («Sair na próxima»). Gerado por ferramentas/saidas_site.py a partir do OpenStreetMap (ODbL): não editar à mão.\n'
           'const SAIDAS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (raiz / 'saidas.js').write_text(txt, encoding='utf-8')
    print(f'saidas.js: {len(estradas)} estradas, {len(saidas)} saídas, {sum(len(v) for v in cel.values())} quadrículas, {len(txt) // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(raiz / 'dados/saidas/saidas_osm.json.gz'))
