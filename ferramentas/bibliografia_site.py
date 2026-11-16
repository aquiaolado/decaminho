#!/usr/bin/env python3
"""Gera o saber.js do site: «Para saber mais» por terra (16 nov 2026, fio C da bibliografia).

Fonte: comum/bibliografia.json (repositório asfeiras), lista da bibliografia geral do vol. X de «Portugal Património»
(só título, autor e ano, que são factos). Entram as obras de inventário local revistas à mão (para_saber_mais).
    python3 ferramentas/bibliografia_site.py ../asfeiras
Depois: python3 ferramentas/paginas_site.py e python3 ferramentas/versao_locais.py.
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    B = json.load(open(pathlib.Path(sys.argv[1]) / 'comum' / 'bibliografia.json', encoding='utf-8'))
    ob = {o['id']: o for o in B['obras']}
    usados = sorted({i for l in B['para_saber_mais'].values() for i in l})
    idx = {i: n for n, i in enumerate(usados)}
    # mais local primeiro (obra de uma só terra antes da que cobre várias), depois a mais recente
    def chave(i): o = ob[i]; return (len(o.get('concelhos', [])), -(o.get('ano') or 0))
    out = {'b': [[ob[i]['titulo'], ob[i].get('autor', ''), ob[i].get('ano') or ''] for i in usados],
           't': {c: [idx[i] for i in sorted(l, key=chave)] for c, l in sorted(B['para_saber_mais'].items())}}
    (raiz / 'saber.js').write_text('// «Para saber mais» do De Caminho: obras de inventário de cada terra (título, autor, ano). Gerado por '
                                   'ferramentas/bibliografia_site.py a partir de comum/bibliografia.json: não editar à mão.\nconst SABER = '
                                   + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print(f'saber.js: {len(usados)} obras em {len(out["t"])} terras')


if __name__ == '__main__':
    main()
