#!/usr/bin/env python3
"""Gera o colecoes.js do Passaporte de coleções (16 nov 2026): faróis, praias, castelos, antas e o resto.

A fonte é comum/colecoes.json do repositório asfeiras (escrito por docs/decaminho/passaporte/escrever_colecoes.py;
regras em docs/decaminho/passaporte.md). Só a página passaporte/ carrega este ficheiro. Correr:
    python3 ferramentas/colecoes_site.py ../asfeiras

Formato (const COLECOES):
  f  famílias {id: título}
  c  [[id, família, título, texto, um, vários, raio_m, [bronze, prata, ouro, platina], entradas no índice remissivo,
       km do percurso, membros]]
  membro = [nome, lat, lon, concelho, zona (0 continente, 1 Açores, 2 Madeira), km desde a paragem anterior, marcas]
  marcas: «b» Bandeira Azul
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
CAB = ('// Coleções do Passaporte De Caminho. Gerado por ferramentas/colecoes_site.py a partir de comum/colecoes.json '
       '(base comum): não editar à mão. Dados: património (Património Cultural, I.P., Wikidata CC0), OpenStreetMap (ODbL), '
       'Turismo de Portugal (CC BY 4.0). Textos próprios, CC BY 4.0.\nconst COLECOES = ')
Z = {'continente': 0, 'acores': 1, 'madeira': 2}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: raise SystemExit(__doc__)
    S = json.load(open(pathlib.Path(args[0]) / 'comum' / 'colecoes.json', encoding='utf-8'))
    out = []
    for c in S['colecoes']:
        if c.get('estado') != 'escrito' or not c['membros']: continue
        n = c['niveis']
        mem = [[m['nome'], round(m['lat'], 5), round(m['lon'], 5), m.get('concelho', ''), Z[m['zona']], m['km'],
                'b' if m.get('bandeira_azul') else ''] for m in c['membros']]
        out.append([c['id'].replace('colecao-', ''), c['familia'], c['titulo'], c['texto'], c['um'], c['varios'], c['raio_m'],
                    [n['bronze'], n['prata'], n['ouro'], n['platina']], c.get('no_indice_remissivo', 0), c['km_percurso'], mem])
    corpo = json.dumps({'f': S['familias'], 'c': out}, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'colecoes.js').write_text(CAB + corpo + ';\n', encoding='utf-8')
    print(f'colecoes.js: {len(out)} coleções, {sum(len(x[10]) for x in out)} paragens, {len(corpo) // 1024} KB.')


if __name__ == '__main__':
    main()
