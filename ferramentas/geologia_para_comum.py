#!/usr/bin/env python3
"""Património geológico para a base comum (camada geológica do De Caminho, 16 nov 2026).

Pedido do Paulo (16 nov 2026): «não nos podemos esquecer dos monumentos geológicos». Lê a recolha feita no portátil
(ferramentas/recolher_geologia.py → pasta geologia/, ramo dados/geologia) e grava comum/lugares_geologia.json no
repositório asfeiras. Uso:
    python3 ferramentas/geologia_para_comum.py <pasta geologia> ../asfeiras/comum/lugares_natureza.json \
        ../asfeiras/comum/lugares_geologia.json

Fontes e licenças (nada NC):
  LNEG   Inventário Nacional de Património Geológico (dados.gov.pt, CC BY 4.0): geossítios com relevância e ficha
  ICNF   Inventário Nacional do Património Geológico e Geossítios do Cadastro dos Valores Naturais (dados abertos do
         ICNF, com atribuição «ICNF, <camada>, <endereço>, <data>»): interesse científico, relevância, uso, área protegida
  Açores Geossítios da Região Autónoma dos Açores (dados.gov.pt, CC BY 4.0), se a recolha os tiver
  CML    Geomonumentos de Lisboa (dados.gov.pt, CC0)
  Wikidata  monumentos naturais (CC0) que nenhuma das anteriores tem
  OSM    sítios paleontológicos, formações vulcânicas e glaciárias, disjunção colunar, marmitas e grutas com nome e
         Wikidata (ODbL), longe dos anteriores
  Geoparques Mundiais da UNESCO em Portugal (lista da UNESCO, factos), ponto na terra-sede
Regras: o mesmo sítio vindo de várias fontes junta-se (a menos de 1,5 km com nome parecido, ou 150 m); manda o LNEG,
depois o ICNF. Cada sítio liga-se à área protegida onde está (contorno do ICNF em lugares_natureza.json) e aos
monumentos naturais dessa camada a menos de 1,5 km com nome parecido. O asfeiras e a Lagenda não leem este ficheiro.
"""
import csv, glob, gzip, json, math, os, re, sys, unicodedata

HOJE = '2026-11-16'


def ler(pasta, nome):
    p = os.path.join(pasta, nome)
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    if os.path.exists(p + '.gz'):
        return json.load(gzip.open(p + '.gz', 'rt', encoding='utf-8'))
    return None


def norm(s):
    s = unicodedata.normalize('NFKD', (s or '').lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


VAZIAS = set('de da do das dos e a o em na no nas nos geossitio geomonumento monumento natural regional local sitio '
             'afloramento afloramentos corte geologico jazida area gruta grutas lapa algar penedo pedra furna campo campos '
             'praia ponta serra monte vale cabo ilheu arriba arribas sao santa santo nossa senhora'.split())


def tokens(s):
    return {t for t in norm(s).split() if t not in VAZIAS and len(t) > 2}


def parecido(a, b):
    A, B = tokens(a), tokens(b)
    if not A or not B:
        return False
    return len(A & B) / min(len(A), len(B)) >= 0.5


def km(a, b, c, d):
    return math.hypot((a - c) * 111.2, (b - d) * 111.2 * math.cos(math.radians((a + c) / 2)))


def dentro(lat, lon, contorno):
    n = 0
    for r in contorno:
        k = False
        j = len(r) - 1
        for i in range(len(r)):
            (y1, x1), (y2, x2) = r[i], r[j]
            if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                k = not k
            j = i
        n += k
    return n % 2 == 1


def interesse(t):
    """Texto do ICNF («Tectónico, Petrológico») → lista arrumada de interesses."""
    out = []
    for p in re.split(r'[;,/]| e ', t or ''):
        p = p.strip().lower().replace('minerológico', 'mineralógico')
        if p and p not in out:
            out.append(p)
    return out


# OpenStreetMap: só o que é claramente geológico e de visita
OSM_GEO = {'palaeontological_site': 'paleontológico', 'volcanic_vent': 'vulcânico', 'volcanic_caldera_rim': 'vulcânico',
           'volcanic_lava_field': 'vulcânico', 'volcanic_lava_tube': 'vulcânico', 'volcanic_feature': 'vulcânico',
           'columnar_jointing': 'petrológico', 'giants_kettle': 'geomorfológico', 'tor': 'geomorfológico',
           'glacial_erratic': 'glaciário', 'glacial_cirque': 'glaciário', 'glacial_valley': 'glaciário',
           'moraine': 'glaciário', 'unconformity': 'estratigráfico', 'fault': 'tectónico', 'monocline': 'tectónico',
           'lapiaz': 'cársico', 'limestone_pavement': 'cársico', 'sinkhole': 'cársico', 'karst': 'cársico'}

# nomes do OSM que não são o sítio (escolas, mamoas, minas de água) ou são só o tipo
OSM_FORA = r'\b(escola|mamoa|mina|capela|igreja|rua|parque de estacionamento)\b|^(topo|falha geologica|falha|afloramento|gruta|algar|lapa)$'

# só se liga a um local do património que seja ele próprio geológico (gruta, penedo, jazida…)
PAT_GEO = (r'\b(gruta|grutas|caverna|lapa|algar|algarao|furna|matacao|afloramento|penedo|pedra|fraga|jazida|pegadas|icnofosseis|'
           r'geossitio|geologic|lapias|arriba|vale glaciario|dolina|canhao|garganta|caldeira|caldeirao|vulcao|nave)\b')
PAT_NAO = r'\b(farol|ermida|capela|igreja|santuario|eucalipto|artificia\w*|monte d[oa]|pedreiras de alabastro)\b'

GEOPARQUES = [  # Geoparques Mundiais da UNESCO em Portugal (ano de entrada na rede); ponto na terra-sede
    ('arouca', 'Arouca Geoparque Mundial da UNESCO', 2009, 40.9292, -8.2457, 'Arouca', 'Q106545527'),
    ('naturtejo', 'Geoparque Naturtejo da Meseta Meridional', 2006, 39.8222, -7.4931, 'Castelo Branco', 'Q10288919'),
    ('acores', 'Geoparque Açores', 2013, 38.5363, -28.6315, 'Horta', 'Q18559378'),
    ('terras-de-cavaleiros', 'Geoparque Terras de Cavaleiros', 2014, 41.5383, -6.9608, 'Macedo de Cavaleiros', ''),
    ('estrela', 'Estrela Geoparque Mundial da UNESCO', 2020, 40.4022, -7.5394, 'Manteigas', ''),
    ('oeste', 'Geoparque Oeste', 2024, 39.2419, -9.3128, 'Lourinhã', ''),
]

AP_NOME = {}  # sigla do ICNF (PNPG…) → id da área em lugares_natureza.json (preenchido em main)
SIGLAS = {'PNPG': 'Peneda-Gerês', 'PNSAC': "Serras de Aire e Candeeiros", 'PNM': 'Montesinho',
          'PNSACV': 'Sudoeste Alentejano', 'PNArr': 'Arrábida', 'PNSC': 'Sintra-Cascais', 'PNRF': 'Ria Formosa',
          'PPAFCC': 'Arriba Fóssil da Costa da Caparica'}


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    pasta, f_nat, f_out = sys.argv[1:4]
    nat = json.load(open(f_nat, encoding='utf-8'))['lugares']
    areas = [x for x in nat if x['tipo_lugar'] == 'area_protegida']
    for x in areas:
        for s, n in SIGLAS.items():
            if x.get('fonte') == 'icnf' and norm(n) in norm(x['nome']):
                AP_NOME.setdefault(s, x['id'])
    monumentos = [x for x in areas if 'monumento natural' in (x.get('classe') or '').lower()]

    sitios = []  # cada um: dict com os campos finais + 'fontes'

    def juntar(novo):
        for s in sitios:
            d = km(s['lat'], s['lon'], novo['lat'], novo['lon'])
            mesmo = norm(s['nome']) == norm(novo['nome'])
            if d < 0.15 and (parecido(s['nome'], novo['nome']) or novo['fonte'] in ('osm',)) or d < 1.5 and parecido(s['nome'], novo['nome']) \
               or d < 5 and mesmo:
                for k, v in novo.items():
                    if k == 'fontes':
                        s['fontes'] += [f for f in v if f not in s['fontes']]
                    elif k == 'interesse':
                        s['interesse'] += [i for i in v if i not in s['interesse']]
                    elif v not in (None, '', []) and not s.get(k):
                        s[k] = v
                return s
        novo.setdefault('interesse', [])
        sitios.append(novo)
        return novo

    # 1) LNEG: inventário nacional
    lneg = ler(pasta, 'lneg_geossitios.json')
    n_lneg = 0
    if lneg:
        for f in lneg['camadas']['0']['features']:
            a = f['attributes']
            if a.get('Y') is None:
                continue
            n_lneg += 1
            juntar({'id': f"geo-lneg-{a['ID']}", 'tipo_lugar': 'geossitio', 'nome': a['Denominacao'].strip(),
                    'lat': round(a['Y'], 5), 'lon': round(a['X'], 5), 'concelho': (a.get('Municipio') or '').strip(),
                    'relevancia': (a.get('Relevancia') or '').lower(), 'lneg': a['ID'],
                    'site': a.get('Link') or f"https://geoportal.lneg.pt/pt/bds/geossitios/#!/{a['ID']}",
                    'fonte': 'lneg', 'fontes': ['lneg']})
    # 2) ICNF: inventário nacional (UMinho/ICNF) e cadastro dos valores naturais nas áreas protegidas
    icnf = ler(pasta, 'icnf_geossitios.json')
    n_icnf = 0
    if icnf:
        for f in icnf['camadas']['0']['features']:
            a = f['attributes']
            n_icnf += 1
            juntar({'id': f"geo-icnf-{a['id']}", 'tipo_lugar': 'geossitio', 'nome': a['geossitios'].strip(),
                    'lat': round(a['y_coord'], 5), 'lon': round(a['x_coord'], 5), 'fonte': 'icnf', 'fontes': ['icnf']})
        for f in icnf['camadas']['1']['features']:
            a = f['attributes']
            n_icnf += 1
            juntar({'id': f"geo-icnfap-{a['id']}", 'tipo_lugar': 'geossitio', 'nome': a['geossitio'].strip(),
                    'lat': round(a['latitude'], 5), 'lon': round(a['longitude'], 5), 'concelho': (a.get('concelho') or '').strip(),
                    'interesse': interesse(a.get('i_cient')), 'relevancia': (a.get('i_territ') or '').lower(),
                    'uso': (a.get('i_uso') or '').strip(), 'vulnerabilidade': (a.get('vulnerab') or '').strip(),
                    'area_sigla': a.get('ap') or '', 'fonte': 'icnf', 'fontes': ['icnf']})
    # 3) Açores (dados.gov.pt, CC BY 4.0), se estiver na recolha: GeoJSON com pontos ou polígonos
    n_acores = 0
    for p in sorted(glob.glob(os.path.join(pasta, '*acores*.geojson*')) + glob.glob(os.path.join(pasta, '*raa*.geojson*'))):
        g = json.load(gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8'))
        for i, f in enumerate(g.get('features', [])):
            pr = {k.lower(): v for k, v in (f.get('properties') or {}).items()}
            nome = next((pr[k] for k in ('nome', 'designacao', 'denominacao', 'geossitio', 'name') if pr.get(k)), '')
            geo = f.get('geometry') or {}
            pts = []
            def andar(c):
                if c and isinstance(c[0], (int, float)): pts.append(c)
                else:
                    for e in c or []: andar(e)
            andar(geo.get('coordinates'))
            if not nome or not pts or str(pr.get('codigo') or '').lower().startswith('marinha'):
                continue  # os geossítios marinhos (canais, bancos, montes submarinos) não se visitam pelo caminho
            lon = sum(q[0] for q in pts) / len(pts); lat = sum(q[1] for q in pts) / len(pts)
            n_acores += 1
            cod = pr.get('codigo') or pr.get('unique_id') or pr.get('id') or i + 1
            juntar({'id': f"geo-raa-{norm(str(cod)).replace(' ', '-')}", 'tipo_lugar': 'geossitio', 'nome': str(nome).strip(),
                    'lat': round(lat, 5), 'lon': round(lon, 5), 'concelho': (pr.get('concelho') or pr.get('municipio') or ''),
                    'relevancia': str(pr.get('relevancia') or pr.get('valor') or '').lower(), 'uso': pr.get('usos') or '',
                    'descricao': (pr.get('descricao') or '').strip(), 'fonte': 'acores', 'fontes': ['acores']})
    # 4) Geomonumentos de Lisboa (CC0)
    cml = ler(pasta, 'cml_geomonumentos.json')
    n_cml = 0
    if cml:
        for c in cml['camadas'].values():
            if c.get('info', {}).get('name') != 'Geomonumentos':
                continue
            for f in c['features']:
                a, g = f['attributes'], f.get('geometry') or {}
                if 'y' not in g:
                    continue
                n_cml += 1
                juntar({'id': f"geo-lx-{a['Referencia']}", 'tipo_lugar': 'geomonumento', 'nome': a['Nome'].strip(),
                        'lat': round(g['y'], 5), 'lon': round(g['x'], 5), 'concelho': 'Lisboa', 'relevancia': 'local',
                        'fonte': 'cml', 'fontes': ['cml']})
    # 5) Wikidata: monumentos naturais (CC0) que ainda não estão nem como área protegida
    n_wd = 0
    p = os.path.join(pasta, 'wikidata_monumentos.csv')
    if os.path.exists(p):
        vistos = set()
        for r in csv.DictReader(open(p, encoding='utf-8')):
            q = r['i'].rsplit('/', 1)[-1]
            m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', r.get('coord') or '')
            if q in vistos or not m:
                continue
            vistos.add(q)
            lat, lon = float(m.group(2)), float(m.group(1))
            if any(x.get('wikidata') == q or km(x['lat'], x['lon'], lat, lon) < 1.5 and parecido(x['nome'], r['l']) for x in monumentos):
                continue
            n_wd += 1
            juntar({'id': f'geo-wd-{q}', 'tipo_lugar': 'geomonumento' if r['l'].startswith('Geomonumento') else 'geossitio',
                    'nome': r['l'], 'lat': round(lat, 5), 'lon': round(lon, 5), 'wikidata': q, 'fonte': 'wikidata', 'fontes': ['wikidata']})
    # 6) OpenStreetMap (ODbL): só tipos claramente geológicos, com nome; grutas só com Wikidata
    osm = ler(pasta, 'osm_geologia.json') or []
    n_osm = 0
    for e in osm:
        t = e.get('tags', {})
        nome = t.get('name:pt') or t.get('name') or ''
        g = t.get('geological')
        lat = e.get('lat') or (e.get('center') or {}).get('lat')
        lon = e.get('lon') or (e.get('center') or {}).get('lon')
        if not nome or lat is None or re.search(OSM_FORA, norm(nome)):
            continue
        if g in OSM_GEO:
            intr = OSM_GEO[g]
        elif t.get('natural') == 'volcano':
            intr = 'vulcânico'
        elif t.get('natural') == 'cave_entrance' and t.get('wikidata'):
            intr = 'cársico' if lat > 36.5 and lon > -10 else 'vulcânico'
        elif g == 'outcrop' and t.get('wikidata'):
            intr = 'geomorfológico'
        else:
            continue
        perto = [s for s in sitios if km(s['lat'], s['lon'], lat, lon) < 0.3]
        if perto and not any(parecido(s['nome'], nome) for s in perto):
            continue  # um afloramento sem nome parecido ao pé de um geossítio: é parte dele
        n_osm += 1
        tl = 'gruta' if t.get('natural') == 'cave_entrance' else 'geossitio'
        juntar({'id': f"geo-osm-{e['type'][0]}{e['id']}", 'tipo_lugar': tl, 'nome': nome, 'lat': round(lat, 5),
                'lon': round(lon, 5), 'interesse': [intr], 'wikidata': t.get('wikidata', ''), 'fonte': 'osm', 'fontes': ['osm']})
    # 7) Geoparques Mundiais da UNESCO
    for slug, nome, ano, lat, lon, terra, q in GEOPARQUES:
        sitios.append({'id': f'geoparque-{slug}', 'tipo_lugar': 'geoparque', 'nome': nome, 'lat': lat, 'lon': lon,
                       'concelho': terra, 'aprox': 'localidade', 'unesco_desde': ano, 'relevancia': 'internacional',
                       'wikidata': q, 'interesse': [], 'fonte': 'unesco', 'fontes': ['unesco'] + (['wikidata'] if q else [])})

    # ligações: área protegida onde está; monumentos naturais da camada de natureza
    for s in sitios:
        if s['tipo_lugar'] == 'geoparque':
            continue
        for a in areas:
            if a.get('contorno') and dentro(s['lat'], s['lon'], a['contorno']) or \
               not a.get('contorno') and km(a['lat'], a['lon'], s['lat'], s['lon']) < 1 and parecido(a['nome'], s['nome']):
                s.setdefault('areas', []).append(a['id'])
        sig = s.pop('area_sigla', '')
        if sig and AP_NOME.get(sig) and AP_NOME[sig] not in s.get('areas', []):
            s.setdefault('areas', []).append(AP_NOME[sig])
        mn = [m['id'] for m in monumentos if km(m['lat'], m['lon'], s['lat'], s['lon']) < 1.5 and parecido(m['nome'], s['nome'])]
        if mn:
            s['monumento_natural'] = mn[0]
            s['tipo_lugar'] = 'monumento_natural' if s['tipo_lugar'] == 'geossitio' else s['tipo_lugar']
    # património cultural (lugares_patrimonio.json, ao lado do ficheiro da natureza): o mesmo sítio também classificado
    f_pat = os.path.join(os.path.dirname(f_nat), 'lugares_patrimonio.json')
    if os.path.exists(f_pat):
        grelha = {}
        for x in json.load(open(f_pat, encoding='utf-8'))['lugares']:
            if x.get('lat') is not None:
                grelha.setdefault((round(x['lat'], 1), round(x['lon'], 1)), []).append(x)
        for s in sitios:
            melhor = None
            for dl in (-.1, 0, .1):
                for dg in (-.1, 0, .1):
                    for x in grelha.get((round(s['lat'] + dl, 1), round(s['lon'] + dg, 1)), []):
                        d = km(x['lat'], x['lon'], s['lat'], s['lon'])
                        nx = norm((x.get('tipo_lugar') or '') + ' ' + x['nome'])
                        geo = s['tipo_lugar'] != 'geoparque' and re.search(PAT_GEO, nx) and not re.search(PAT_NAO, nx)
                        if geo and d < 1.5 and parecido(x['nome'], s['nome']) and (not melhor or d < melhor[0]):
                            melhor = (d, x['id'])
            if melhor:
                s['patrimonio'] = melhor[1]
    # monumentos naturais que nenhuma fonte de geossítios tem: entram com o ponto da área (são geológicos ou quase)
    ja = {s.get('monumento_natural') for s in sitios}
    for m in monumentos:
        if m['id'] in ja:
            continue
        sitios.append({'id': 'geo-' + m['id'], 'tipo_lugar': 'monumento_natural', 'nome': m['nome'], 'lat': m['lat'],
                       'lon': m['lon'], 'monumento_natural': m['id'], 'areas': [m['id']], 'wikidata': m.get('wikidata', ''),
                       'interesse': [], 'relevancia': '', 'fonte': m.get('fonte', ''), 'fontes': [m.get('fonte') or 'icnf']})

    out = []
    for s in sorted(sitios, key=lambda s: s['id']):
        s['tipo'] = 'geologia'
        s['sites'] = ['decaminho']
        s['estado'] = 'a confirmar'
        r = {k: s[k] for k in ('id', 'tipo', 'tipo_lugar', 'nome', 'lat', 'lon') if k in s}
        r['nome'] = ' '.join(r['nome'].split())
        for k in ('concelho', 'relevancia', 'interesse', 'uso', 'vulnerabilidade', 'areas', 'monumento_natural', 'patrimonio',
                  'unesco_desde', 'aprox', 'descricao', 'wikidata', 'lneg', 'site', 'fonte', 'fontes', 'estado', 'sites'):
            if s.get(k) not in (None, '', []):
                r[k] = s[k]
        out.append(r)
    ids = [r['id'] for r in out]
    assert len(ids) == len(set(ids)), 'ids repetidos'
    doc = {'versao': 1, 'data': HOJE,
           'fonte': 'ferramentas/geologia_para_comum.py (repositório decaminho), recolha ferramentas/recolher_geologia.py',
           'licenca': {'lneg': 'LNEG, Inventário Nacional de Património Geológico, dados.gov.pt, CC BY 4.0',
                       'icnf': 'ICNF, Inventário Nacional do Património Geológico / Geossítios do Cadastro dos Valores Naturais, '
                               'https://sigservices.icnf.pt/server/rest/services/BDG/Geossitios/MapServer, ' + HOJE + ' (dados abertos, com atribuição)',
                       'acores': 'Governo dos Açores, Geossítios da Região Autónoma dos Açores, dados.gov.pt, CC BY 4.0',
                       'cml': 'Câmara Municipal de Lisboa, Geomonumentos, dados.gov.pt, CC0',
                       'wikidata': 'Wikidata, CC0', 'osm': '© contribuidores do OpenStreetMap, ODbL',
                       'unesco': 'UNESCO, lista dos Geoparques Mundiais (factos)'},
           'lugares': out}
    with open(f_out, 'w', encoding='utf-8') as h:
        h.write('{' + ',\n'.join(f'"{k}":{json.dumps(v, ensure_ascii=False)}' for k, v in doc.items() if k != 'lugares'))
        h.write(',\n"lugares":[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in out) + '\n]}\n')
    from collections import Counter
    print(f'lidos: LNEG {n_lneg}, ICNF {n_icnf}, Açores {n_acores}, Lisboa {n_cml}, Wikidata {n_wd}, OSM {n_osm}')
    print(f'{len(out)} sítios:', dict(Counter(r["tipo_lugar"] for r in out)))
    print('  por fonte principal:', dict(Counter(r.get("fonte") for r in out)))
    print('  com área protegida:', sum(1 for r in out if r.get('areas')), '· com interesse:', sum(1 for r in out if r.get('interesse')))


if __name__ == '__main__':
    main()
