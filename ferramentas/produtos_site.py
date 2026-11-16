#!/usr/bin/env python3
"""Gera o produtos.js do site: doçaria e produtos da terra (16 nov 2026).

Fontes na base comum (repositório asfeiras): comum/produtos_terra.json (lista própria com selos do registo europeu e
ligação às feiras de comum/eventos_asfeiras.json) e comum/lugares_produtos.json (onde provar e comprar, do OpenStreetMap,
ODbL; ferramentas/produtos_osm_para_comum.py). Correr:
    python3 ferramentas/produtos_site.py ../asfeiras
e depois python3 ferramentas/versao_locais.py. O site mostra «Da terra» nas fichas e na voz, «Prove no caminho» na ida
e os sítios no mapa. Não nomeia outros sites: as feiras aparecem só com nome e data.
"""
import json, pathlib, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
TIPOS_O = ['doces', 'queijaria', 'adega', 'garrafeira', 'lagar', 'mel', 'loja_regional', 'conservas', 'bebidas', 'artesao', 'mercado']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
ORDEM = ['doce', 'queijo', 'enchido', 'vinho', 'pao', 'mel', 'azeite', 'fruta', 'carne', 'peixe', 'artesanato']


def norm(s):
    s = unicodedata.normalize('NFD', str(s or '').lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def quando(e):
    r = e.get('regra') or {}
    if r.get('lab'): return r['lab']
    if r.get('m'): return ', '.join(MESES[m - 1] for m in r['m'] if 1 <= m <= 12)
    return ''


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    asf = pathlib.Path(sys.argv[1])
    P = json.load(open(asf / 'comum' / 'produtos_terra.json', encoding='utf-8'))
    ev = {e['id']: e for e in json.load(open(asf / 'comum' / 'eventos_asfeiras.json', encoding='utf-8'))['eventos']}
    prods = [p for p in P['produtos'] if p.get('estado') == 'escrito']
    # mais próprio primeiro: o de poucas terras antes do de uma região inteira, a doçaria antes do resto, com selo antes de
    # sem selo e, no fim, a ordem da lista (em cada terra, o mais conhecido foi escrito primeiro)
    ordem = {p['id']: i for i, p in enumerate(prods)}
    prods.sort(key=lambda p: (len(p['concelhos']) > 8, ORDEM.index(p['categoria']), not p.get('selo_confirmado'), len(p['concelhos']), ordem[p['id']]))
    idx = {p['id']: i for i, p in enumerate(prods)}
    lista, terras = [], {}
    for i, p in enumerate(prods):
        url = next((r['url'] for r in p.get('registo_europeu', []) if r.get('url')), '')
        fs = []
        for fid in p.get('feiras', [])[:4]:
            e = ev.get(fid)
            if e: fs.append([e['nome'], quando(e), e.get('concelho', '')])
        r = [p['nome'], p['categoria'], p.get('selo', ''), p['texto'], url, fs]
        while r and not r[-1]: r.pop()
        lista.append(r)
        for c in p['concelhos']: terras.setdefault(c, []).append(i)
    O = json.load(open(asf / 'comum' / 'lugares_produtos.json', encoding='utf-8'))['lugares']
    sitios = []
    for x in O:
        r = [x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS_O.index(x['tipo_lugar']), x.get('horario', ''),
             [idx[i] for i in x.get('produtos', []) if i in idx][:3], x.get('site', '')]
        while len(r) > 4 and not r[-1]: r.pop()
        sitios.append(r)
    sitios.sort(key=lambda r: (r[3], r[1], r[2]))
    corpo = json.dumps({'c': P['categorias'], 'p': lista, 't': terras, 'ot': TIPOS_O, 'o': sitios}, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'produtos.js').write_text('// Doçaria e produtos da terra do De Caminho. Gerado por ferramentas/produtos_site.py a partir da base comum '
                                      '(comum/produtos_terra.json, textos próprios CC BY 4.0, selos do registo europeu eAmbrosia; '
                                      'comum/lugares_produtos.json, OpenStreetMap ODbL): não editar à mão.\nconst PRODUTOS = ' + corpo + ';\n', encoding='utf-8')
    print(f'produtos.js: {len(lista)} produtos em {len(terras)} terras, {len(sitios)} sítios onde provar e comprar; '
          f'{(raiz / "produtos.js").stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()
