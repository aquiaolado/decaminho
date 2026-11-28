#!/usr/bin/env python3
"""Gera o genericas.js do site a partir da base comum (15 nov 2026).

Notas genéricas que aparecem sozinhas em todos os locais de um tipo, estilo, santo, terra ou região («para que servia»,
estilos e épocas, santos e devoções, o nome da terra, paisagem e ofícios, momentos da história, à mesa, glossário).
A fonte é comum/notas_genericas.json do repositório asfeiras (formato em docs/decaminho/notas-genericas.md); os estilos
de cada local vêm do campo «estilo» de comum/lugares_patrimonio.json (Wikidata P149). Correr:
    python3 ferramentas/genericas_site.py ../asfeiras
e depois python3 ferramentas/versao_locais.py. Com --contar, diz quantos locais recebem notas de cada família.

A deteção está aqui (detetar) e, igual, no index.html (genDe): quem mudar uma, muda a outra.
"""
import csv, json, pathlib, re, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
CAB = ('// Notas genéricas do De Caminho («para que servia», estilos, santos, nome da terra, paisagem, história, mesa, glossário). '
       'Gerado por ferramentas/genericas_site.py a partir de comum/notas_genericas.json (base comum): não editar à mão. '
       'Textos próprios, licença CC BY 4.0.\nconst GENERICAS = ')
LIMITE = {'tipo': 1, 'estilo': 2, 'santo': 1, 'toponimo': 1, 'paisagem': 1, 'historia': 2, 'mesa': 2, 'glossario': 8, 'casa': 1}


def norm(s):
    s = unicodedata.normalize('NFD', str(s or '').lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def carregar(asf):
    asf = pathlib.Path(asf)
    src = json.load(open(asf / 'comum' / 'notas_genericas.json', encoding='utf-8'))
    dist = {}
    for r in csv.DictReader(open(asf / 'concelhos_populacao.csv', encoding='utf-8-sig'), delimiter=';'):
        dist.setdefault(r['distrito'], []).append(r['concelho'])
    dist.setdefault('Leiria', []).append('Castanheira de Pera')  # grafia da base comum
    notas = []
    for n in src['notas']:
        if n.get('estado') != 'escrito':
            continue
        r = dict(n['regras'])
        conc = list(r.pop('concelhos', []))
        for d in r.pop('distritos', []):
            conc += dist.get(d, [])
        if conc:
            r['concelhos'] = sorted(set(conc))
        if 'tipos' in r:
            r['tipos'] = [norm(t) for t in r['tipos']]
        notas.append([n['id'], n['familia'], n['titulo'], n['texto'], n.get('sabias', ''), n.get('prioridade', 0), r])
    estilos = {}
    for x in json.load(open(asf / 'comum' / 'lugares_patrimonio.json', encoding='utf-8'))['lugares']:
        if x.get('estilo') and x.get('wikidata'):
            estilos[x['wikidata']] = x['estilo']
    # 28 nov 2026: estilos lidos nos livros de arte (comum/factos_arte.json, escritos por nós) juntam-se aos da Wikidata
    fa = asf / 'comum' / 'factos_arte.json'
    if fa.exists():
        for a in json.load(open(fa, encoding='utf-8'))['lugares']:
            if a.get('q') and a.get('estilos'):
                e = ' | '.join(x['e'] for x in a['estilos'])
                estilos[a['q']] = (estilos[a['q']] + ' | ' + e) if a['q'] in estilos else e
    return {'f': src['familias'], 'n': notas, 'e': estilos}


def detetar(G, m, porque=''):
    """m: dict com nome, alt, tipo, classif, conc, freg, qid. Devolve {familia: [(nota, terra)]}."""
    nome = norm(m.get('nome', '') + ' | ' + m.get('alt', ''))
    tipo = norm(m.get('tipo', ''))
    est = norm(G['e'].get(m.get('qid', ''), '') + ' | ' + m.get('nome', '') + ' | ' + porque)
    tudo = norm(' | '.join([m.get('nome', ''), m.get('tipo', ''), m.get('classif', ''), porque]))
    terras = [t for t in (m.get('freg', ''), m.get('conc', '')) if t]
    achou = {}
    for nota in G['n']:
        fam, r = nota[1], nota[6]
        if any(re.search(x, est if fam == 'estilo' else nome) for x in r.get('exclui', [])):
            continue
        if 'requer' in r and not any(re.search(x, nome + ' | ' + tipo) for x in r['requer']):
            continue
        regiao = m.get('conc', '') in r['concelhos'] if 'concelhos' in r else None
        pos, terra, tem = None, '', False
        if 'tipos' in r:
            tem = True
            if tipo in r['tipos']: pos = -1
        for x in r.get('nome', []):
            tem = True
            mm = re.search(x, nome)
            if mm and (pos is None or mm.start() < pos): pos = mm.start()
        for x in r.get('estilo', []):
            tem = True
            if pos is None and re.search(x, est): pos = 0
        for x in r.get('termos', []):
            tem = True
            if pos is None and re.search(x, tudo): pos = 0
        for x in r.get('terra', []):
            tem = True
            for t in terras:
                if pos is None and re.search(x, norm(t)): pos, terra = 0, t
        if not tem:
            ok = bool(regiao)
            pos = 999
        elif r.get('ou'):
            ok = pos is not None or bool(regiao)
            if pos is None: pos = 999
        else:
            ok = pos is not None and regiao is not False
        if ok:
            achou.setdefault(fam, []).append((nota, terra, pos))
    out = {}
    for fam, l in achou.items():
        l.sort(key=lambda a: (-a[0][5], a[2]))  # prioridade maior primeiro; depois quem aparece mais cedo no nome
        out[fam] = [(a[0], a[1]) for a in l[:LIMITE.get(fam, 2)]]
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    G = carregar(args[0])
    if '--contar' in sys.argv:
        s = (raiz / 'locais.js').read_text(encoding='utf-8')
        d = json.loads(s[s.index('{'):s.rindex('}') + 1])['d']
        p = (raiz / 'porque.js').read_text(encoding='utf-8')
        PQ = json.loads(p[p.index('{'):p.rindex('}') + 1])['q']
        from collections import Counter
        c, cn = Counter(), Counter()
        for r in d:
            r = list(r) + [''] * 20
            m = dict(nome=r[0], tipo=r[3], conc=r[4], classif=r[5], qid=r[8], freg=r[11], alt=r[12])
            g = detetar(G, m, PQ.get(m['qid'], ''))
            for fam, l in g.items():
                c[fam] += 1
                for n, _ in l: cn[n[0]] += 1
        print(len(d), 'locais;', dict(c))
        print('tipo, mais usados:', [(k, v) for k, v in cn.most_common() if k.startswith('tipo-')][:40])
        print('notas sem nenhum local:', [n[0] for n in G['n'] if not cn[n[0]]])
        return
    corpo = json.dumps(G, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'genericas.js').write_text(CAB + corpo + ';\n', encoding='utf-8')
    print(f'genericas.js: {len(G["n"])} notas, {len(G["e"])} locais com estilo (Wikidata + livros de arte).')


if __name__ == '__main__':
    main()
