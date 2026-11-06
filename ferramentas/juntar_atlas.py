#!/usr/bin/env python3
"""Junta ao index.html os imóveis do Atlas do Património Cultural, I.P. que ainda faltam (6 nov 2026).

Fonte: «Atlas do património classificado e em vias de classificação» (ArcGIS, camada Património imóvel),
https://services8.arcgis.com/ITVSIrZ4rxt6SbBo/arcgis/rest/services/Atlas_Patrimonio/FeatureServer/1
Licença CC BY-NC 4.0, com citação obrigatória do Património Cultural, I.P. Uso não comercial: o Paulo decidiu a
6/11/2026 usá-lo enquanto o projeto for pessoal; se isso mudar, é preciso pedir autorização.

Um imóvel (NINV) já está no catálogo quando: o NINV ou o código da ficha coincide com r[9]; ou há um local a menos
de 150 m; ou há um local com o mesmo nome a menos de 2 km (o Atlas e a Wikidata às vezes diferem centenas de metros).
Ponto = média dos centróides dos polígonos do NINV. Concelho e freguesia os do Atlas (concelho pelas coordenadas, CAOP, quando o Atlas indica vários).
O código (r[9]) só se preenche quando o Atlas liga para a ficha (detalhes.php?code=…).
Uso: python3 ferramentas/juntar_atlas.py index.html municipalities.json dados/atlas-AAAA-MM-DD
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corrigir_locais import norm, toks, frase, estado_de, NOME, LAT, LON, CODE

URL = 'https://services8.arcgis.com/ITVSIrZ4rxt6SbBo/arcgis/rest/services/Atlas_Patrimonio/FeatureServer/1/query'
UA = 'DeCaminho/0.1 (https://decaminho.pt)'
CAMPOS = 'OBJECTID,NINV,Designacao,Outras_Des,Freguesia,Concelho,Situacao_A,Categoria,Descricao'
FORA = {'Megalitismo Alentejano'}  # conjunto temático com um só ponto, retirado na revisão de 5/11/2026


def atlas():
    feats, off = [], 0
    while True:
        q = urllib.parse.urlencode({'where': '1=1', 'outFields': CAMPOS, 'returnGeometry': 'false', 'returnCentroid': 'true',
                                    'outSR': 4326, 'resultOffset': off, 'resultRecordCount': 1000,
                                    'orderByFields': 'OBJECTID', 'f': 'json'})
        d = json.load(urllib.request.urlopen(urllib.request.Request(URL + '?' + q, headers={'User-Agent': UA}), timeout=120))
        feats += d['features']
        if not d.get('exceededTransferLimit') and len(d['features']) < 1000:
            return feats
        off += 1000
        time.sleep(2)


def metros(a, b):
    import math
    return math.hypot((a[0] - b[0]) * 111200, (a[1] - b[1]) * 111200 * math.cos(math.radians(a[0])))


def main(html_path, mun_path, out_dir):
    linhas = open(html_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    raw = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))
    d = raw['d']
    n0 = len(d)
    codes = {str(r[CODE]) for r in d if r[CODE]}
    grelha = {}
    for r in d:
        grelha.setdefault((round(r[LAT], 1), round(r[LON], 1)), []).append(r)

    mun = json.load(open(mun_path))['features']
    mg = [shape(f['geometry']) for f in mun]
    mtree = STRtree(mg)

    def concelho(lat, lon):
        p = Point(lon, lat)
        m = next((k for k in mtree.query(p) if mg[k].contains(p)), None)
        return mun[int(m if m is not None else mtree.nearest(p))]['properties']['name']

    por_ninv = {}
    for f in atlas():
        por_ninv.setdefault(str(f['attributes']['NINV']), []).append(f)

    novos, ja = [], []
    for ninv, fs in sorted(por_ninv.items(), key=lambda kv: int(kv[0])):
        a = fs[0]['attributes']
        nome = re.sub(r'\s+', ' ', a['Designacao'] or '').strip()
        code = (re.search(r'code=(\d+)', a['Descricao'] or '') or [None, ''])[1]
        cs = [f['centroid'] for f in fs if f.get('centroid')]
        if not cs or not nome or nome in FORA:
            continue
        p = (sum(c['y'] for c in cs) / len(cs), sum(c['x'] for c in cs) / len(cs))
        if ninv in codes or (code and code in codes):
            continue
        viz = [(metros(p, (r[LAT], r[LON])), r) for k in ((round(p[0], 1) + x / 10, round(p[1], 1) + y / 10)
               for x in (-1, 0, 1) for y in (-1, 0, 1)) for r in grelha.get((round(k[0], 1), round(k[1], 1)), [])]
        perto = min(viz, key=lambda x: x[0], default=None)
        if perto and perto[0] < 150:
            continue
        igual = next(((m, r) for m, r in sorted(viz, key=lambda x: x[0]) if m < 2000 and toks(r[NOME]) == toks(nome)), None)
        if igual:
            ja.append([ninv, code, nome, round(igual[0]), igual[1][NOME], round(p[0], 5), round(p[1], 5),
                       igual[1][LAT], igual[1][LON]]); continue
        c = frase(re.sub(r'^[A-Z]{2,3} - ', '', a['Categoria'] or '').strip())
        c = c.replace('interesse publico', 'interesse público')
        outros = a['Outras_Des'].strip() if (a['Outras_Des'] or '').strip() else ''
        conc = (a['Concelho'] or '').strip()
        conc = conc if conc and '/' not in conc else concelho(*p)
        r = [nome, round(p[0], 5), round(p[1], 5), '', conc, c, '', '', '', code,
             estado_de(c), (a['Freguesia'] or '').strip(), outros.replace(';', '|')]
        novos.append(r)
        grelha.setdefault((round(r[LAT], 1), round(r[LON], 1)), []).append(r)

    d.extend(novos)
    linhas[i_raw] = 'const RAW = ' + json.dumps(raw, ensure_ascii=False, separators=(',', ':')) + ';'
    open(html_path, 'w', encoding='utf-8').write('\n'.join(linhas))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'locais-juntados.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['nome', 'lat', 'lon', 'concelho', 'classificacao', 'codigo', 'estado', 'freguesia'])
        w.writerows([r[0], r[1], r[2], r[4], r[5], r[9], r[10], r[11]] for r in novos)
    with open(os.path.join(out_dir, 'coordenadas-diferentes.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['ninv', 'codigo', 'nome_atlas', 'metros', 'nome_catalogo', 'lat_atlas', 'lon_atlas', 'lat_catalogo', 'lon_catalogo'])
        w.writerows(ja)
    print(f'{len(por_ninv)} imóveis no Atlas; {n0} locais antes, {len(novos)} juntados, '
          f'{len(ja)} já cá estavam com o ponto a mais de 150 m, {len(d)} agora')


if __name__ == '__main__':
    main(*sys.argv[1:4])
