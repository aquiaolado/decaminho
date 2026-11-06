#!/usr/bin/env python3
"""Junta ao index.html (const RAW) os locais com número SIPA descarregados por wikidata_sipa.py (6 nov 2026).

- Todos os locais que já estavam no catálogo (mesmo QID ou mesmo n.º DGPC) recebem o número SIPA em r[13].
- Os que faltavam entram com as mesmas regras de juntar_ilhas.py: concelho e freguesia pelas coordenadas (CAOP 2020,
  @cartography/pt), classificação mais alta em vigor na Wikidata, estado a partir dela (regras de corrigir_locais.py). Entram também os
  «Sem protecção legal» (património só inventariado), como nas ilhas.
- Ficam de fora os sem nome, os que ficam a mais de 5 km de Portugal (ex.: Olivença) e os de nome igual a menos de 100 m de um local que já lá esteja.
- Os que ficam a menos de 75 m de outro local com nome diferente entram, mas vão para a lista a rever.

r[12] passa a existir em todas as linhas que têm número SIPA (vazio quando não há outros nomes).
Uso: python3 ferramentas/juntar_sipa.py index.html sipa.json municipalities.json parishes.json dados/sipa-AAAA-MM-DD
"""
import csv, json, os, re, sys, urllib.parse
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corrigir_locais import norm, toks, km, estado_de, NOME, LAT, LON, QID, CODE, ALT
from juntar_ilhas import peso, classif_de, GENERICOS

SIPA = 13
AMBIGUOS = {'Calheta', 'Lagoa'}


def main(html_path, sipa_path, mun_path, par_path, out_dir):
    linhas = open(html_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    raw = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))
    d = raw['d']
    n0 = len(d)
    itens = json.load(open(sipa_path, encoding='utf-8'))

    # 1. número SIPA nos locais que já estão no catálogo
    por_qid, por_dgpc = {}, {}
    for q, v in itens.items():
        por_qid[q] = v['sipa'][0]
        for c in v['dgpc']:
            por_dgpc.setdefault(c, v['sipa'][0])
    marcados = 0
    for r in d:
        s = por_qid.get(r[QID]) if r[QID] else None
        s = s or (por_dgpc.get(str(r[CODE])) if r[CODE] else None)
        if s:
            while len(r) < SIPA:
                r.append('')
            r[SIPA:] = [s]
            marcados += 1

    # 2. locais novos
    par = json.load(open(par_path))['features']
    mun = json.load(open(mun_path))['features']
    pg = [shape(f['geometry']) for f in par]
    mg = [shape(f['geometry']) for f in mun]
    ptree, mtree = STRtree(pg), STRtree(mg)

    def onde(lat, lon, reg):
        p = Point(lon, lat)
        j = next((j for j in ptree.query(p) if pg[j].contains(p)), None)
        dist = 0 if j is not None else pg[int(ptree.nearest(p))].distance(p) * 111
        j = int(ptree.nearest(p)) if j is None else int(j)
        dic = par[j]['properties']['reference']
        c = pg[j].representative_point()
        m = next((k for k in mtree.query(c) if mg[k].contains(c)), None)
        conc = mun[int(m if m is not None else mtree.nearest(c))]['properties']['name']
        if conc in AMBIGUOS and reg != 'Continente':
            conc += f' ({reg})'
        conc = {'Calheta de São Jorge': 'Calheta (Açores)', 'Corvo (Vila do Corvo)': 'Corvo'}.get(conc, conc)
        return conc, par[j]['properties']['name'], dist, dic

    novos, fora = [], []
    for q, v in sorted(itens.items(), key=lambda kv: kv[1].get('nome', [''])[0]):
        if v['no_catalogo']:
            continue
        nome = re.sub(r'\s+', ' ', (v.get('nome') or [''])[0]).strip()
        if not v['regiao']:
            fora.append([q, v['sipa'][0], nome, 'sem coordenadas em Portugal']); continue
        if not nome or re.fullmatch(r'Q\d+', nome) or not re.search('[a-zà-ú]', nome, re.I):
            fora.append([q, v['sipa'][0], nome, 'sem nome']); continue
        nome = nome[:1].upper() + nome[1:]
        c = classif_de(max(v.get('classif') or ['Sem protecção legal'], key=peso))
        tipos = [t for t in v.get('tipo', []) if t not in GENERICOS] or v.get('tipo', [''])
        conc, freg, dist, dic = onde(v['lat'], v['lon'], v['regiao'])
        if dist > 5:
            fora.append([q, v['sipa'][0], nome, f'a {dist:.0f} km de Portugal']); continue
        img = urllib.parse.unquote(v['img'][0].rsplit('/', 1)[-1]) if v.get('img') else ''
        wp = v['wp'][0].split('/wiki/', 1)[1] if v.get('wp') else ''
        alt = '|'.join(a for a in v.get('alt', []) if norm(a) != norm(nome))
        r = [nome, round(v['lat'], 5), round(v['lon'], 5), tipos[0], conc, c, img, wp, q,
             v['dgpc'][0] if v['dgpc'] else '', estado_de(c), freg, alt, v['sipa'][0]]
        novos.append((r, dist, v['regiao'], dic))

    aceites, rever = [], []
    grelha = {}
    for s in d:
        grelha.setdefault((round(s[LAT], 2), round(s[LON], 2)), []).append(s)

    def vizinhos(r):
        la, lo = round(r[LAT], 2), round(r[LON], 2)
        for a in (-0.01, 0, 0.01):
            for o in (-0.01, 0, 0.01):
                yield from grelha.get((round(la + a, 2), round(lo + o, 2)), [])

    for r, dist, reg, dic in novos:
        perto = sorted(((km(s, r), s) for s in vizinhos(r)), key=lambda x: x[0])
        dup = next((s for k, s in perto if k < 0.1 and toks(s[NOME]) == toks(r[NOME])), None)
        if dup:
            fora.append([r[QID], r[SIPA], r[NOME], f'duplicado de {dup[NOME]} ({dup[QID]}) a menos de 100 m']); continue
        if perto and perto[0][0] < 0.075:
            k, s = perto[0]
            rever.append([r[QID], r[SIPA], r[NOME], r[4], round(k * 1000), s[NOME], s[QID], s[CODE]])
        aceites.append((r, dist, reg, dic))
        grelha.setdefault((round(r[LAT], 2), round(r[LON], 2)), []).append(r)

    d.extend(a[0] for a in aceites)
    linhas[i_raw] = 'const RAW = ' + json.dumps(raw, ensure_ascii=False, separators=(',', ':')) + ';'
    open(html_path, 'w', encoding='utf-8').write('\n'.join(linhas))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'locais-juntados.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['qid', 'sipa', 'nome', 'regiao', 'concelho', 'freguesia', 'dicofre', 'tipo', 'classificacao',
                    'estado', 'km_fora_de_terra', 'lat', 'lon'])
        for r, dist, reg, dic in aceites:
            w.writerow([r[QID], r[SIPA], r[NOME], reg, r[4], r[11], dic, r[3], r[5], r[10],
                        round(dist, 2) if dist else '', r[LAT], r[LON]])
    with open(os.path.join(out_dir, 'locais-a-rever.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['qid', 'sipa', 'nome', 'concelho', 'metros', 'local_perto', 'qid_perto', 'dgpc_perto'])
        w.writerows(rever)
    with open(os.path.join(out_dir, 'locais-de-fora.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['qid', 'sipa', 'nome', 'motivo'])
        w.writerows(fora)
    print(f'{n0} locais antes, {marcados} já existentes com n.º SIPA, {len(aceites)} juntados '
          f'({len(rever)} a rever), {len(fora)} de fora, {len(d)} agora')


if __name__ == '__main__':
    main(*sys.argv[1:6])
