#!/usr/bin/env python3
"""Gera o extras.js do site: a camada 2, o que vale uma paragem e não é património classificado (13 nov 2026).

Regras do Paulo (11 nov 2026): do OpenStreetMap só por regras: miradouros, cascatas, praias fluviais, árvores notáveis,
museus, jardins e parques conhecidos, e pastelarias com doces conventuais. A recolha corre no portátil
(ferramentas/recolher_camada2_osm.py, porque a nuvem não chega ao Overpass) e o resultado vai para a base comum
(comum/lugares_osm.json no asfeiras). Correr:
    python3 ferramentas/extras_site.py ../asfeiras/comum/lugares_osm.json
e depois python3 ferramentas/versao_locais.py.
Dados © contribuidores do OpenStreetMap, licença ODbL: a atribuição aparece no mapa e na privacidade.
"""
import json, math, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
TIPOS = ['miradouro', 'cascata', 'praia_fluvial', 'arvore_notavel', 'museu', 'jardim', 'doce_conventual']


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    src = json.load(open(sys.argv[1], encoding='utf-8'))
    lug = src['lugares']
    # o património oficial manda: um museu ou jardim que já é património classificado (a menos de 60 m, mesmo nome) fica de fora
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    M = json.loads(s[s.index('{'):s.rindex('}') + 1])['d']
    grelha = {}
    for r in M: grelha.setdefault((round(r[1], 2), round(r[2], 2)), []).append(r)
    def oficial(x):
        n = (x.get('nome') or x.get('name') or '').lower()
        for dl in (-.01, 0, .01):
            for dg in (-.01, 0, .01):
                for r in grelha.get((round(x['lat'] + dl, 2), round(x['lon'] + dg, 2)), []):
                    d = math.hypot((r[1] - x['lat']) * 111000, (r[2] - x['lon']) * 87000)
                    if d < 60 and (x.get('wikidata') and x.get('wikidata') == r[8] or n and (n in r[0].lower() or r[0].lower() in n)):
                        return True
        return False
    out, fora = [], 0
    for x in lug:
        t = x.get('tipo_lugar') or x.get('tipo')
        if t not in TIPOS: continue
        nome = x.get('nome') or x.get('name') or ''
        if not nome and t != 'arvore_notavel': continue
        if oficial(x): fora += 1; continue
        r = [nome, round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), x.get('horario') or x.get('opening_hours') or '', x.get('wikidata') or '']
        while len(r) > 4 and r[-1] == '': r.pop()
        out.append(r)
    out.sort(key=lambda r: (r[3], r[1], r[2]))
    corpo = json.dumps({'t': TIPOS, 'd': out, 'data': src.get('data', '')}, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'extras.js').write_text('// Camada 2 do De Caminho (OpenStreetMap por regras, ODbL). Gerado por ferramentas/extras_site.py a partir da base comum: não editar à mão.\nconst EXTRAS = ' + corpo + ';\n', encoding='utf-8')
    from collections import Counter
    c = Counter(TIPOS[r[3]] for r in out)
    print(f'extras.js: {len(out)} sítios ({", ".join(f"{k} {v}" for k, v in c.most_common())}); {fora} já eram património oficial.')


if __name__ == '__main__':
    main()
