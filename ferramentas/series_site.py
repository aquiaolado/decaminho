#!/usr/bin/env python3
"""Gera o series.js do site a partir da base comum (15 nov 2026): séries de monumentos e «kit da vila medieval».

A fonte é comum/series.json do repositório asfeiras (escrito por docs/decaminho/series/escrever_series.py; formato em
docs/decaminho/series.md). Cada local é indicado pelas coordenadas «lat,lon» exatamente como estão no locais.js (a
mesma chave rkey do index.html), por isso o series.js não depende da ordem dos locais. Correr:
    python3 ferramentas/series_site.py ../asfeiras
e depois python3 ferramentas/versao_locais.py e python3 ferramentas/paginas_site.py (páginas /series/).

Formato do series.js (const SERIES):
  f  famílias {id: título}
  k  o kit da vila {pecas, titulo, texto}
  s  [[id, família, título, texto, sabias, ordem, membros, um, vários]]; um/vários = como se conta («pelourinho»/«pelourinhos»); osm = [[lat, lon, nome?]] dos sítios do campo vindos do OpenStreetMap (ODbL) e, desde 16 nov 2026, dos sítios geológicos (comum/lugares_geologia.json); membro = "lat,lon" ou ["lat,lon", km ao longo do caminho | ano do foral | nota curta (texto)]
  v  [[nome, concelho, lat, lon, tem, peças]]; peças = {foral:[estado, rei, ano], pelourinho:["lat,lon"…], camara, matriz,
     misericordia, castelo, feira:[["lat,lon"…], ["Feira de … (regra)"…], ["Feira de 24 de fevereiro"…]]}
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
CAB = ('// Séries de monumentos e kit da vila medieval do De Caminho. Gerado por ferramentas/series_site.py a partir de '
       'comum/series.json (base comum): não editar à mão. Textos próprios, licença CC BY 4.0.\nconst SERIES = ')


def num(v):  # como o JavaScript escreve o número (40.0 -> «40»)
    return str(int(v)) if float(v).is_integer() else json.dumps(v)


def chave(x):
    return num(x['lat']) + ',' + num(x['lon'])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    asf = pathlib.Path(args[0])
    S = json.load(open(asf / 'comum' / 'series.json', encoding='utf-8'))
    L = {x['id']: x for x in json.load(open(asf / 'comum' / 'lugares_patrimonio.json', encoding='utf-8'))['lugares']}
    EV = {e['id']: e for e in json.load(open(asf / 'comum' / 'eventos_asfeiras.json', encoding='utf-8'))['eventos']}
    EH = {e['id']: e for e in json.load(open(asf / 'comum' / 'eventos_historicos.json', encoding='utf-8'))['eventos']}
    # confirma que as chaves batem com o locais.js
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    site = {num(r[1]) + ',' + num(r[2]) for r in json.loads(s[s.index('{'):s.rindex('}') + 1])['d']}
    falta = 0

    def k(pid):
        nonlocal falta
        x = L.get(pid)
        if not x: falta += 1; return None
        c = chave(x)
        if c not in site: falta += 1
        return c

    ser = []
    for x in S['series']:
        if x.get('estado') != 'escrito' or not x['membros']:
            continue
        mem, osm = [], []
        gen = (x.get('um') or '').capitalize()
        for m in x['membros']:
            if 'osm' in m or 'geo' in m:  # do campo (OpenStreetMap) ou da terra (lugares_geologia.json), fora do locais.js: coordenadas e, se não for o genérico, o nome
                o = [m['lat'], m['lon']]
                if m['nome'] != gen: o.append(m['nome'])
                osm.append(o); continue
            c = k(m['lugar'])
            if not c: continue
            extra = m.get('km', m.get('ano', m.get('nota')))  # nota: porque está na série (Igrejas fora do comum, 19 nov 2026)
            mem.append([c, extra] if extra is not None else c)
        ser.append([x['id'].replace('serie-', ''), x['familia'], x['titulo'], x['texto'], x.get('sabias') or '', x['ordem'], mem,
                    x.get('um', ''), x.get('varios', ''), osm] + ([x['ligacao']] if x.get('ligacao') else []))
    vil = []
    for v in S['vilas']:
        p, q = v['pecas'], {}
        if 'foral' in p:
            f = p['foral']; q['foral'] = [f['estado'], f.get('rei', ''), f.get('ano') or '']
        for c in ('pelourinho', 'camara', 'matriz', 'misericordia', 'castelo'):
            if p.get(c): q[c] = [k(i) for i in p[c] if k(i)]
        if 'feira' in p:
            fe = p['feira']
            lab = lambda e: e['nome'] + (f' ({e["regra"]["lab"]})' if e.get('regra', {}).get('lab') and e['regra']['lab'].lower() not in e['nome'].lower() else '')
            q['feira'] = [[k(i) for i in fe['lugares'] if k(i)], [lab(EV[i]) for i in fe['eventos'] if i in EV],
                          [EH[i]['nome'].split(' (')[0] for i in fe['historicas'] if i in EH]]
        vil.append([v['nome'], v['concelho'], v['lat'], v['lon'], v['tem'], q])
    out = {'f': S['familias'], 'k': S['kit'], 's': ser, 'v': vil}
    corpo = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'series.js').write_text(CAB + corpo + ';\n', encoding='utf-8')
    print(f'series.js: {len(ser)} séries, {sum(len(x[6]) for x in ser)} entradas do património e {sum(len(x[9]) for x in ser)} de fora do locais.js (OpenStreetMap e geologia), {len(vil)} vilas; {len(corpo) // 1024} KB.'
          + (f' ATENÇÃO: {falta} locais sem correspondência no locais.js (correr locais_site.py primeiro?)' if falta else ''))


if __name__ == '__main__':
    main()
