#!/usr/bin/env python3
"""Gera o locais.js do site a partir da base comum (13 nov 2026, plano da v1, incremento 4).

Desde 13 nov 2026 a fonte única dos locais do património é o comum/lugares_patrimonio.json do repositório asfeiras
(decisão do Paulo: «um só catálogo de locais»). As correções de dados fazem-se lá; o site só gera o seu locais.js.
Correr:
    python3 ferramentas/locais_site.py ../asfeiras/comum/lugares_patrimonio.json
e depois python3 ferramentas/versao_locais.py.

Com --verificar, não grava: diz se o locais.js atual tem exatamente os mesmos locais que a base comum.

Colunas do locais.js (index.html, const M): 0 nome, 1 lat, 2 lon, 3 tipo, 4 concelho, 5 classificação, 6 imagem do
Commons, 7 Wikipédia, 8 Wikidata, 9 código do Património Cultural, 10 proteção, 11 freguesia, 12 nomes antigos,
13 n.º SIPA, 14 horário (opening_hours), 15 fonte do horário, 16 aviso, 17 dados fornecidos por (nome da entidade),
18 licença desses dados. As colunas 17 e 18 (13 nov 2026, convite «Contribuir com dados») vêm dos campos opcionais
fornecido_por_nome e licenca da base comum; só aparecem nos locais que vieram de uma entidade.
19 fotografia de noite do Commons (13 nov 2026; igual à 6 quando a única fotografia que há é de noite; ver
ferramentas/fotos_noite.py).
20 páginas do índice remissivo da coleção «Portugal Património» onde o local aparece (16 nov 2026; campo
indice_paginas da base comum; conta para a ordem das sugestões, ver scoreOf no index.html).
No index.html fica também a linha PESO_TIPO (escrita por este programa): os tipos (typeOf) em que a base está mais fraca face ao índice contam um pouco
mais nas sugestões (1,0 a 1,3); vem de asfeiras docs/decaminho/indice-remissivo/cobertura.json, se existir.
"""
import json, pathlib, re, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
CAB = ('// Locais do De Caminho. Gerado por ferramentas/locais_site.py a partir de comum/lugares_patrimonio.json (base comum): '
       'não editar à mão. Depois de mudar, correr ferramentas/versao_locais.py.\nconst RAW = ')
CAMPOS = ['nome', 'lat', 'lon', 'tipo_lugar', 'concelho', 'classificacao', 'imagem', 'wikipedia', 'wikidata',
          'codigo_patrimonio', 'protecao', 'freguesia', 'nomes_antigos', 'sipa', 'horario', 'horario_fonte', 'aviso',
          'fornecido_por_nome', 'licenca', 'imagem_noite', 'indice_paginas']


def linha(x):
    r = []
    for c in CAMPOS:
        v = x.get(c, '')
        if c == 'indice_paginas' and not v:
            v = ''
        if c == 'protecao' and v == 'Sem proteção legal':
            v = ''  # a base comum escreve-o por extenso; o site usa o vazio
        r.append(v)
    while len(r) > 12 and r[-1] in ('', None):  # o site espera pelo menos 12 colunas
        r.pop()
    return r


def ler_site():
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])['d']


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    lug = [x for x in json.load(open(args[0], encoding='utf-8'))['lugares'] if x.get('tipo') == 'patrimonio']
    d = [linha(x) for x in lug]
    if '--verificar' in sys.argv:
        def apara(r):  # as colunas vazias no fim não contam (o site lê r[i]||'')
            r = list(r)
            while len(r) > 12 and r[-1] in ('', None): r.pop()
            return r
        a = sorted(json.dumps(apara(r), ensure_ascii=False) for r in ler_site())
        b = sorted(json.dumps(r, ensure_ascii=False) for r in d)
        so_site, so_base = sorted(set(a) - set(b)), sorted(set(b) - set(a))
        print(f'locais.js: {len(a)}; base comum: {len(b)}; só no site: {len(so_site)}; só na base: {len(so_base)}')
        for t, l in (('só no site', so_site), ('só na base', so_base)):
            for r in l[:5]:
                print(' ', t, r[:160])
        raise SystemExit(0 if a == b else 1)
    corpo = json.dumps({'d': d}, ensure_ascii=False, separators=(',', ':'))
    peso = {}
    cob = pathlib.Path(args[0]).resolve().parent.parent / 'docs/decaminho/indice-remissivo/cobertura.json'
    if cob.exists():
        peso = json.load(open(cob, encoding='utf-8')).get('peso_por_tipo', {})
    (raiz / 'locais.js').write_text(CAB + corpo + ';\n', encoding='utf-8')
    h = (raiz / 'index.html').read_text(encoding='utf-8')
    h2 = re.sub(r'const PESO_TIPO=\{[^}]*\};', 'const PESO_TIPO=' + json.dumps(peso, ensure_ascii=False, separators=(',', ':')) + ';', h, count=1)
    if h2 != h:
        (raiz / 'index.html').write_text(h2, encoding='utf-8')
    print(f'locais.js: {len(d)} locais, gerados da base comum.')


if __name__ == '__main__':
    main()
