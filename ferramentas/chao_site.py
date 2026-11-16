#!/usr/bin/env python3
"""Gera o chao.js do site: «O chão que pisas» (16 nov 2026, fio C da bibliografia).

Lê dados/litologia/litologia.geojson.gz (Carta Litológica do Atlas do Ambiente, APA, 1:1 000 000, só o continente;
ferramentas/recolher_litologia.py, corre no portátil) e comum/chao_que_pisas.json (repositório asfeiras: textos e
correspondência classe → grupo). Faz uma grelha de 0,01° (cerca de 1 km) com o grupo de cada quadrado, comprimida por
linhas; o site vê o grupo pela posição do local (ou da pessoa, no telemóvel, sem nada sair dele).
    pip install shapely
    python3 ferramentas/chao_site.py ../asfeiras
Depois: python3 ferramentas/versao_locais.py
"""
import gzip, json, pathlib, sys
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

raiz = pathlib.Path(__file__).resolve().parent.parent
LAT0, LAT1, LON0, LON1, PASSO = 36.95, 42.16, -9.52, -6.18, 0.01


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    C = json.load(open(pathlib.Path(sys.argv[1]) / 'comum' / 'chao_que_pisas.json', encoding='utf-8'))
    G = json.load(gzip.open(raiz / 'dados' / 'litologia' / 'litologia.geojson.gz'))
    grupos = list(C['grupos'])
    letra = {g: chr(97 + i) for i, g in enumerate(grupos)}  # a, b, c… ; «_» = sem classe (mar, Espanha)
    geoms, cod, falta, vaz = [], [], set(), []
    for f in G['features']:
        d = (f['properties'].get('designa') or '').strip()
        g = C['classes'].get(d)
        if not g:
            falta.add(d)
            if not d: vaz.append(shape(f['geometry']))  # polígonos sem classe (sobretudo cidades): ficam com a rocha vizinha
            continue
        geoms.append(shape(f['geometry'])); cod.append(letra[g])
    if falta - {''}: print('Classes sem grupo (ver comum/chao_que_pisas.json):', sorted(falta - {''}))
    arv, arv_v = STRtree(geoms), STRtree(vaz)
    nl, nc = round((LAT1 - LAT0) / PASSO), round((LON1 - LON0) / PASSO)
    linhas, conta = [], {}
    for i in range(nl):
        la = LAT0 + (i + .5) * PASSO; s = []
        for j in range(nc):
            p = Point(LON0 + (j + .5) * PASSO, la); c = '_'
            for k in arv.query(p, predicate='intersects'):
                c = cod[k]; break
            if c == '_' and len(arv_v.query(p, predicate='intersects')): c = '?'
            s.append(c)
        linhas.append(s)
    # quadrados sem classe dentro do país: a classe do quadrado classificado mais perto (até 10 km)
    for i in range(nl):
        for j in range(nc):
            if linhas[i][j] != '?': continue
            c = '_'
            for r in range(1, 11):
                viz = [linhas[a][b] for a in range(max(0, i - r), min(nl, i + r + 1)) for b in range(max(0, j - r), min(nc, j + r + 1))
                       if linhas[a][b] not in '?_']
                if viz: c = max(set(viz), key=viz.count); break
            linhas[i][j] = c
    feitas = []
    for s in linhas:
        for c in s: conta[c] = conta.get(c, 0) + 1
        r, k = [], 0  # comprime: letra + repetições (só quando > 1)
        while k < nc:
            m = k
            while m < nc and s[m] == s[k]: m += 1
            r.append(s[k] + (str(m - k) if m - k > 1 else '')); k = m
        feitas.append(''.join(r))
    linhas = feitas
    out = {'o': [LAT0, LON0, PASSO, nl, nc], 'k': grupos,
           'g': {g: [v['titulo'], v['texto'], v['repara']] for g, v in C['grupos'].items()},
           'r': linhas, 'f': 'Carta Litológica do Atlas do Ambiente, APA (1:1 000 000)'}
    (raiz / 'chao.js').write_text('// «O chão que pisas» do De Caminho. Gerado por ferramentas/chao_site.py a partir de dados/litologia (Atlas do Ambiente, '
                                  'Carta Litológica, APA: indicar a fonte) e comum/chao_que_pisas.json (textos CC BY 4.0): não editar à mão.\nconst CHAO = '
                                  + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print('chao.js:', nl, 'x', nc, {grupos[ord(c) - 97] if c != '_' else 'fora': n for c, n in sorted(conta.items())})


if __name__ == '__main__':
    main()
