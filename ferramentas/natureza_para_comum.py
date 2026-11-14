#!/usr/bin/env python3
"""Natureza e percursos para a base comum (camada 2 do De Caminho, 13 nov 2026).

Lê a recolha feita no portátil (ferramentas/recolher_natureza.py → pasta natureza/) e grava
comum/lugares_natureza.json no repositório asfeiras. Uso:
    python3 ferramentas/natureza_para_comum.py <pasta natureza> ../asfeiras/comum/lugares_natureza.json

Regras (camada 2 só por regras, Paulo, 11 nov 2026):
  percurso            relações OSM route=hiking/foot com nome e sinalização de pequena ou grande rota homologada
                      (ref ou nome com PR/GR/PRC/PRM + número); ponto = início do traçado; comprimento calculado.
                      + Grandes Rotas do Turismo de Portugal (dados abertos, CC BY 4.0) que o OSM não tiver.
  area_protegida      polígonos OSM (boundary=protected_area / leisure=nature_reserve) cujo nome é de uma categoria da
                      Rede Nacional de Áreas Protegidas (DL 142/2008) ou das redes regionais dos Açores e da Madeira:
                      Parque Nacional, Parque Natural, Reserva Natural, Paisagem Protegida, Monumento Natural,
                      Área Protegida…, Parque Marinho, Reserva Marinha; mais os Geoparques. Fora: Rede Natura 2000.
  estrada_panoramica  vias OSM com scenic=yes, juntas por nome/número, com pelo menos 2 km.
  praia               praias com Bandeira Azul do Turismo de Portugal (CC BY 4.0, campo bandeira_azul) e praias e zonas
                      balneares com nome do OSM (natural=beach, leisure=bathing_place). As «Praia Fluvial…» já estão
                      no lugares_osm.json (praia_fluvial) e não se repetem.
  (áreas: a Rede Nacional de Áreas Protegidas do ICNF, CC BY 4.0, é a fonte no continente; do OSM só entram as que lá não estão)
Licenças: OSM ODbL (© contribuidores do OpenStreetMap); Turismo de Portugal e ICNF CC BY 4.0. Nada NC.
O asfeiras e a Lagenda não leem este ficheiro.
"""
import glob, json, math, os, re, sys

PR = re.compile(r'\b(PR|GR|PRC|PRM|GRP|PRL)\s*-?\s*\d', re.I)
AREA = re.compile(r'^(Parque Nacional|Parque Natural|Reserva Natural|Paisagem Protegida|Área de Paisagem Protegida|'
                  r'Monumento Natural|Área Protegida|Parque Marinho|Reserva Marinha|Geoparque|Reserva da Biosfera|'
                  r'Área Marinha Protegida|Reserva Natural Local|Paisagem Protegida Local|Parque Natural Local)', re.I)
# classe mostrada no site, pela ordem de importância
CLASSES = [('Parque Nacional', 'Parque nacional'), ('Parque Natural', 'Parque natural'), ('Reserva Natural', 'Reserva natural'),
           ('Paisagem Protegida', 'Paisagem protegida'), ('Área de Paisagem Protegida', 'Paisagem protegida'),
           ('Monumento Natural', 'Monumento natural'), ('Parque Marinho', 'Parque marinho'), ('Reserva Marinha', 'Reserva marinha'),
           ('Área Marinha Protegida', 'Área marinha protegida'), ('Geoparque', 'Geoparque'), ('Reserva da Biosfera', 'Reserva da biosfera'),
           ('Área Protegida', 'Área protegida')]


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def comp(line):
    return sum(hav(line[i - 1], line[i]) for i in range(1, len(line)))


def geom(w):
    return [(p['lat'], p['lon']) for p in w.get('geometry') or [] if p]


def ler(p):
    with open(p, encoding='utf-8') as f: return json.load(f)


def juntar_aneis(linhas):
    """Junta troços de via pelas pontas em anéis (ou linhas, se não fecharem)."""
    linhas = [list(l) for l in linhas if len(l) > 1]
    out = []
    while linhas:
        cur = linhas.pop(0)
        mudou = True
        while mudou and cur[0] != cur[-1]:
            mudou = False
            for i, l in enumerate(linhas):
                if l[0] == cur[-1]: cur += l[1:]
                elif l[-1] == cur[-1]: cur += l[::-1][1:]
                elif l[-1] == cur[0]: cur = l[:-1] + cur
                elif l[0] == cur[0]: cur = l[::-1][:-1] + cur
                else: continue
                linhas.pop(i); mudou = True; break
        out.append(cur)
    return out


def dp(pts, tol):
    """Douglas-Peucker em graus aproximados a km (tol em km)."""
    if len(pts) < 3: return pts
    kx = 111.32 * math.cos(math.radians(pts[0][0])); ky = 110.57
    P = [(p[1] * kx, p[0] * ky) for p in pts]
    keep = [False] * len(P); keep[0] = keep[-1] = True
    pilha = [(0, len(P) - 1)]
    while pilha:
        a, b = pilha.pop()
        (x1, y1), (x2, y2) = P[a], P[b]
        vx, vy = x2 - x1, y2 - y1; q = vx * vx + vy * vy
        md, mi = 0, -1
        for i in range(a + 1, b):
            x, y = P[i]
            t = max(0, min(1, ((x - x1) * vx + (y - y1) * vy) / q)) if q else 0
            d = math.hypot(x - x1 - t * vx, y - y1 - t * vy)
            if d > md: md, mi = d, i
        if md > tol: keep[mi] = True; pilha += [(a, mi), (mi, b)]
    return [pts[i] for i in range(len(pts)) if keep[i]]


def area_km2(ring):
    kx = 111.32 * math.cos(math.radians(ring[0][0])); ky = 110.57
    s = 0
    for i in range(len(ring)):
        (a1, o1), (a2, o2) = ring[i - 1], ring[i]
        s += o1 * kx * a2 * ky - o2 * kx * a1 * ky
    return abs(s) / 2


def dentro(p, ring):
    y, x = p; c = False
    for i in range(len(ring)):
        (y1, x1), (y2, x2) = ring[i - 1], ring[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def r5(v): return round(v, 5)


def percursos(pasta, out):
    f = os.path.join(pasta, 'osm_percursos.json')
    if not os.path.exists(f): print('sem osm_percursos.json'); return
    els = ler(f)['elements']
    W = {e['id']: geom(e) for e in els if e['type'] == 'way'}
    n = 0
    for r in els:
        if r['type'] != 'relation': continue
        t = r.get('tags', {})
        nome = t.get('name:pt') or t.get('name') or ''
        ref = t.get('ref', '')
        rede = t.get('network', '')
        # sinalizado: PR/GR homologado, ou rede regional/nacional/internacional (Rota Vicentina, Caminhos de Santiago, GR),
        # ou rede local com entidade responsável (câmara, associação: levadas da Madeira, trilhos municipais)
        if not nome or not (PR.search(ref) or PR.search(nome) or rede in ('rwn', 'nwn', 'iwn') or (rede == 'lwn' and t.get('operator'))): continue
        if t.get('state') in ('proposed', 'disused') or t.get('disused') == 'yes': continue
        segs = [W[m['ref']] for m in r.get('members', []) if m['type'] == 'way' and m['ref'] in W and len(W[m['ref']]) > 1]
        if not segs: continue
        km = sum(comp(s) for s in segs)
        if km < .5: continue
        # pontas com grau 1 são as pontas do percurso; o início é a primeira, pela ordem dos membros
        grau = {}
        for s in segs:
            for p in (s[0], s[-1]): grau[p] = grau.get(p, 0) + 1
        pontas = [p for s in segs for p in (s[0], s[-1]) if grau[p] == 1]
        circular = t.get('roundtrip') == 'yes' or not pontas or (len(pontas) == 2 and hav(pontas[0], pontas[1]) < .3)
        ini = pontas[0] if pontas else segs[0][0]
        if t.get('from') and len(pontas) >= 2: ini = pontas[0]
        lats = [p[0] for s in segs for p in s]; lons = [p[1] for s in segs for p in s]
        x = {'id': 'osm-r' + str(r['id']), 'tipo': 'natureza', 'tipo_lugar': 'percurso', 'nome': nome, 'lat': r5(ini[0]), 'lon': r5(ini[1]),
             'ref': ref, 'km': round(km, 1), 'circular': bool(circular), 'rede': t.get('network', ''),
             'caixa': [r5(min(lats)), r5(min(lons)), r5(max(lats)), r5(max(lons))],
             'wikidata': t.get('wikidata', ''), 'site': t.get('website', '') or t.get('url', ''), 'operador': t.get('operator', ''),
             'descricao': t.get('description:pt') or t.get('description', ''), 'fonte': 'osm'}
        out.append(x); n += 1
    print('percursos OSM:', n)


def tdp(pasta):
    """Camadas do Turismo de Portugal recolhidas (tdp_*.json)."""
    for f in sorted(glob.glob(os.path.join(pasta, 'tdp_*_*.json'))):
        yield os.path.basename(f)[4:-5], ler(f)


def ponto_arc(g):
    if not g: return None
    if 'x' in g: return (g['y'], g['x'])
    for k in ('paths', 'rings'):
        if g.get(k): return (g[k][0][0][1], g[k][0][0][0])
    if g.get('points'): return (g['points'][0][1], g['points'][0][0])
    return None


def attr(a, *nomes):
    low = {k.lower(): v for k, v in a.items()}
    for n in nomes:
        v = low.get(n.lower())
        if v not in (None, '', ' '): return str(v).strip()
    return ''


def grandes_rotas_tdp(pasta, out):
    ja = [x for x in out if x['tipo_lugar'] == 'percurso']
    n = 0
    for nome_c, c in tdp(pasta):
        if not re.search(r'(grandesrotas|outrasrotas|ecopistas)walking', nome_c.lower().replace('_', '')): continue
        for ft in c['features']:
            a, g = ft.get('attributes', {}), ft.get('geometry') or {}
            nome = re.sub(r'(\s*/\s*(Walking|Cycling))+\s*$', '', attr(a, 'denominaca', 'denominação', 'nome', 'name', 'designacao')).strip()
            if not nome or not g.get('paths') or re.match(r'rede de', nome, re.I) or re.search(r'estrada panor', nome, re.I): continue
            linhas = [[(p[1], p[0]) for p in path] for path in g['paths']]
            ini = linhas[0][0]; km = sum(comp(l) for l in linhas)
            if any(hav(ini, (x['lat'], x['lon'])) < 3 and (x['nome'].lower() in nome.lower() or nome.lower() in x['nome'].lower()) for x in ja): continue
            lats = [p[0] for l in linhas for p in l]; lons = [p[1] for l in linhas for p in l]
            out.append({'id': 'tdp-gr-' + str(attr(a, 'objectid', 'fid') or len(out)), 'tipo': 'natureza', 'tipo_lugar': 'percurso', 'nome': nome,
                        'lat': r5(ini[0]), 'lon': r5(ini[1]), 'ref': (re.match(r'(GR|PR)\s*\d+', nome) or [''])[0], 'km': round(km, 1),
                        'circular': hav(linhas[0][0], linhas[-1][-1]) < .3,
                        'caixa': [r5(min(lats)), r5(min(lons)), r5(max(lats)), r5(max(lons))],
                        'site': attr(a, 'website', 'url', 'link'), 'tipo_rota': attr(a, 'tipo'), 'fonte': 'turismo_de_portugal'})
            n += 1
    print('rotas pedestres do Turismo de Portugal que o OSM não tem:', n)


def classe_de(nome):
    c = next((v for k, v in CLASSES if nome.lower().startswith(k.lower())), 'Área protegida')
    return 'Área protegida privada' if nome.lower().startswith('área protegida privada') else c


def areas_icnf(pasta, out, contornos):
    """Rede Nacional de Áreas Protegidas do ICNF (dados.gov.pt, CC BY 4.0, WFS si.icnf.pt/wfs/rnap): a fonte oficial no continente."""
    fs = glob.glob(os.path.join(pasta, 'dadosgov_rnap*.geojson'))
    if not fs: print('sem RNAP do ICNF'); return []
    nomes = []
    for ft in ler(fs[0])['features']:
        a, g = ft.get('properties', {}), ft.get('geometry') or {}
        nome = (a.get('nome_ap') or a.get('NOME_AP') or '').strip()
        if not nome or not g: continue
        polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
        aneis = [[(p[1], p[0]) for p in poly[0]] for poly in polys if poly and len(poly[0]) > 3]
        if not aneis: continue
        km2 = (float(a['area_ha']) / 100) if a.get('area_ha') else sum(area_km2(r) for r in aneis)
        tol = .05 if km2 < 20 else .15 if km2 < 300 else .3
        simp = [r for r in (dp(r, tol) for r in aneis) if len(r) >= 4]
        maior = max(aneis, key=area_km2)
        c = (sum(p[0] for p in maior) / len(maior), sum(p[1] for p in maior) / len(maior))
        if not dentro(c, maior): c = maior[len(maior) // 2]
        classif = (a.get('classifica') or '').strip()
        x = {'id': 'icnf-' + re.sub(r'\W+', '-', (a.get('sigla') or nome).lower()).strip('-'), 'tipo': 'natureza', 'tipo_lugar': 'area_protegida',
             'nome': nome, 'lat': r5(c[0]), 'lon': r5(c[1]), 'classe': classe_de(classif or nome) if classif else classe_de(nome),
             'km2': round(km2, 1), 'ambito': a.get('jurisdicao', ''), 'diploma': a.get('publica1', ''), 'fonte': 'icnf'}
        x['classe'] = (classif.replace('Area ', 'Área ').capitalize() if classif else classe_de(nome)).replace('regional', 'regional').strip()
        out.append(x); contornos[x['id']] = [[[r5(p[0]), r5(p[1])] for p in r] for r in simp]
        nomes.append((x['nome'].lower(), c))  # o nome do ICNF vem sem a categoria (ex.: «Estuário do Sado»)
    print('áreas protegidas do ICNF:', len(nomes))
    return nomes


def areas(pasta, out, contornos):
    """Áreas protegidas do OSM que a RNAP do ICNF não tem (sobretudo as redes regionais dos Açores e da Madeira)."""
    icnf = areas_icnf(pasta, out, contornos)
    f = os.path.join(pasta, 'osm_areas.json')
    if not os.path.exists(f): print('sem osm_areas.json'); return
    els = ler(f)['elements']
    vistos = {}
    def nucleo(n): return re.sub(r'^(parque nacional|parque natural|reserva natural( local)?|paisagem protegida( local)?|área de paisagem protegida|monumento natural( local)?|área protegida( privada)?)( d[aeo]s?)? ', '', n.lower())
    for e in els:
        t = e.get('tags', {})
        nome = re.sub(r'protect_class=\S*', '', (t.get('name:pt') or t.get('name') or '')).strip()
        if not AREA.match(nome): continue
        nome = nome.split(' - ')[0].strip()  # «Parque Marinho Luiz Saldanha - Zona de Protecção Total» → um só parque
        if e['type'] == 'way': linhas = [geom(e)]
        else: linhas = [[(p['lat'], p['lon']) for p in m.get('geometry') or [] if p] for m in e.get('members', [])
                        if m['type'] == 'way' and m.get('role', 'outer') in ('outer', '')]
        aneis = [a for a in juntar_aneis([l for l in linhas if l]) if len(a) > 3 and a[0] == a[-1]]
        if not aneis: continue
        km2 = sum(area_km2(a) for a in aneis)
        if km2 < .05: continue
        tol = .05 if km2 < 20 else .15 if km2 < 300 else .3
        simp = [dp(a, tol) for a in aneis]
        simp = [a for a in simp if len(a) >= 4]
        maior = max(aneis, key=area_km2)
        # ponto: o centro, se cair dentro; senão um vértice do maior anel
        c = (sum(p[0] for p in maior) / len(maior), sum(p[1] for p in maior) / len(maior))
        if not dentro(c, maior): c = maior[len(maior) // 2]
        classe = classe_de(nome)
        # já está na RNAP do ICNF (mesmo nome, ou o núcleo do nome, a menos de 60 km)?
        if any((n == nome.lower() or n == nucleo(nome) or nucleo(n) == nucleo(nome)) and hav(c, ci) < 60 for n, ci in icnf): continue
        x = {'id': 'osm-' + e['type'][0] + str(e['id']), 'tipo': 'natureza', 'tipo_lugar': 'area_protegida', 'nome': nome,
             'lat': r5(c[0]), 'lon': r5(c[1]), 'classe': classe, 'km2': round(km2, 1),
             'wikidata': t.get('wikidata', ''), 'site': t.get('website', ''), 'gestor': t.get('operator', ''), 'fonte': 'osm'}
        # o mesmo nome em vários objetos (via e relação): fica o maior
        k = nome.lower()
        cont = [[[r5(p[0]), r5(p[1])] for p in a] for a in simp]
        if k in vistos:
            v = vistos[k]; v[1].extend(cont); v[0]['km2'] = round(v[0]['km2'] + km2, 1)
            if km2 > v[2]: v[0]['lat'], v[0]['lon'] = x['lat'], x['lon']
            vistos[k] = (v[0], v[1], max(v[2], km2)); continue
        vistos[k] = (x, cont, km2)
    for x, cont, _ in vistos.values():
        out.append(x); contornos[x['id']] = cont
    print('áreas protegidas do OSM que o ICNF não tem:', len(vistos))
    areas_wikidata(pasta, out, [(x['nome'].lower(), (x['lat'], x['lon'])) for x in out if x['tipo_lugar'] == 'area_protegida'])


def areas_wikidata(pasta, out, ja):
    """Açores e Madeira: áreas protegidas das redes regionais, da Wikidata (CC0), só como ponto (o OSM quase não as tem).
    Ficheiro wikidata_areas_ilhas.csv (consulta em docs: parque natural, reserva natural, paisagem protegida, monumento natural,
    parque nacional, geoparque, com longitude < -13). Fora: campos hidrotermais, montes submarinos e bancos no alto mar."""
    import csv
    f = os.path.join(pasta, 'wikidata_areas_ilhas.csv')
    if not os.path.exists(f): print('sem wikidata_areas_ilhas.csv'); return
    vistos, n = set(), 0
    for r in csv.DictReader(open(f, encoding='utf-8')):
        q = r['i'].rsplit('/', 1)[-1]; nome = r['iLabel'].strip()
        if q in vistos or re.search(r'hidrotermal|submarino|^banco ', nome, re.I): continue
        m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', r['c'])
        if not m: continue
        lon, lat = float(m.group(1)), float(m.group(2))
        if any(n_ == nome.lower() and hav((lat, lon), c) < 20 for n_, c in ja): continue
        vistos.add(q)
        cl = r['clsLabel'].capitalize()
        out.append({'id': 'wd-' + q, 'tipo': 'natureza', 'tipo_lugar': 'area_protegida', 'nome': nome, 'lat': r5(lat), 'lon': r5(lon),
                    'classe': cl, 'wikidata': q, 'fonte': 'wikidata'}); n += 1
    print('áreas protegidas dos Açores e da Madeira (Wikidata):', n)


def estradas(pasta, out):
    f = os.path.join(pasta, 'osm_estradas.json')
    if not os.path.exists(f): print('sem osm_estradas.json'); return
    grupos = {}
    for e in ler(f)['elements']:
        if e['type'] != 'way': continue
        t = e.get('tags', {}); g = geom(e)
        if len(g) < 2 or t.get('highway') in ('footway', 'path', 'steps', 'cycleway', 'bridleway', 'pedestrian'): continue
        k = t.get('ref') or t.get('name') or ''
        if not k: continue
        grupos.setdefault(k, []).append((t, g))
    n = 0
    for k, ws in grupos.items():
        # o mesmo número pode estar em várias partes do país: separar por proximidade (40 km)
        partes = []
        for t, g in ws:
            for p in partes:
                if min(hav(g[0], q[1][0]) for q in p) < 40: p.append((t, g)); break
            else: partes.append([(t, g)])
        for p in partes:
            km = sum(comp(g) for _, g in p)
            if km < 2: continue
            meio = max(p, key=lambda q: comp(q[1]))[1]; m = meio[len(meio) // 2]
            t0 = p[0][0]
            nome = t0.get('name') or ''
            ref = t0.get('ref') or ''
            pts = [pt for _, g in p for pt in g]
            out.append({'id': 'osm-esc-' + re.sub(r'\W+', '-', (ref or nome).lower()) + '-' + str(round(m[0], 2)),
                        'tipo': 'natureza', 'tipo_lugar': 'estrada_panoramica', 'nome': ' · '.join(v for v in (ref, nome) if v and not (v == nome and v == ref)),
                        'lat': r5(m[0]), 'lon': r5(m[1]), 'ref': ref, 'km': round(km, 1),
                        'caixa': [r5(min(q[0] for q in pts)), r5(min(q[1] for q in pts)), r5(max(q[0] for q in pts)), r5(max(q[1] for q in pts))],
                        'fonte': 'osm'})
            n += 1
    # rotas do Turismo de Portugal com «Estrada Panorâmica» no nome (CC BY 4.0)
    for nome_c, c in tdp(pasta):
        if 'rotas' not in nome_c.lower(): continue
        for ft in c['features']:
            a, g = ft.get('attributes', {}), ft.get('geometry') or {}
            nome = re.sub(r'(\s*/\s*(Walking|Cycling))+\s*$', '', attr(a, 'denominaca')).strip()
            if not re.search(r'estrada panor', nome, re.I) or not g.get('paths'): continue
            linhas = [[(p[1], p[0]) for p in path] for path in g['paths']]
            km = sum(comp(l) for l in linhas); m = max(linhas, key=len); m = m[len(m) // 2]
            nome = re.sub(r'^Estrada Panorâmica:\s*', 'Estrada panorâmica ', nome)
            if any(x['tipo_lugar'] == 'estrada_panoramica' and x['nome'] == nome for x in out): continue
            out.append({'id': 'tdp-esc-' + str(attr(a, 'objectid')), 'tipo': 'natureza', 'tipo_lugar': 'estrada_panoramica', 'nome': nome,
                        'lat': r5(m[0]), 'lon': r5(m[1]), 'km': round(km, 1), 'site': attr(a, 'website'), 'fonte': 'turismo_de_portugal'})
            n += 1
    print('estradas panorâmicas:', n)


def praias(pasta, out, fluviais):
    ba = []
    for nome_c, c in tdp(pasta):
        if 'praiasba' not in nome_c.lower().replace('_', ''): continue
        for ft in c['features']:
            a = ft.get('attributes', {}); p = ponto_arc(ft.get('geometry'))
            nome = attr(a, 'denominação', 'denominacao', 'nome', 'name', 'praia')
            if p and nome: ba.append({'nome': nome, 'p': p, 'conc': attr(a, 'concelho', 'municipio'), 'id': attr(a, 'objectid', 'fid'),
                                      'interior': attr(a, 'tipo').lower() == 'praia interior'})
    usados = set()
    f = os.path.join(pasta, 'osm_praias.json')
    els = ler(f)['elements'] if os.path.exists(f) else []
    n = 0
    for e in els:
        t = e.get('tags', {})
        nome = (t.get('name:pt') or t.get('name') or '').strip()
        if not nome or re.match(r'praia fluvial', nome, re.I): continue
        if t.get('access') in ('private', 'no'): continue
        lat = e.get('lat', e.get('center', {}).get('lat')); lon = e.get('lon', e.get('center', {}).get('lon'))
        if lat is None: continue
        if any(hav((lat, lon), q) < .3 for q in fluviais): continue
        x = {'id': 'osm-' + e['type'][0] + str(e['id']), 'tipo': 'natureza', 'tipo_lugar': 'praia', 'nome': nome, 'lat': r5(lat), 'lon': r5(lon),
             'wikidata': t.get('wikidata', ''), 'fonte': 'osm'}
        # bandeira azul: a praia do Turismo de Portugal mais perto, até 600 m (ou 1,5 km com o mesmo nome)
        best = None
        for i, b in enumerate(ba):
            d = hav((lat, lon), b['p'])
            mesmo = b['nome'].lower().replace('praia ', '') in nome.lower() or nome.lower().replace('praia ', '') in b['nome'].lower()
            if d < .6 or (mesmo and d < 1.5):
                if best is None or d < best[0]: best = (d, i)
        if best: x['bandeira_azul'] = True; usados.add(best[1])
        out.append(x); n += 1
    m = 0
    for i, b in enumerate(ba):
        if i in usados: continue
        if b['interior'] and any(hav(b['p'], q) < .4 for q in fluviais):
            continue  # fica na praia fluvial do lugares_osm.json; o site marca a bandeira azul pela proximidade
        nome = b['nome'] if re.match(r'praia', b['nome'], re.I) else ('Praia fluvial ' if b['interior'] else 'Praia ') + b['nome']
        out.append({'id': 'tdp-ba-' + (b['id'] or str(i)), 'tipo': 'natureza', 'tipo_lugar': 'praia', 'nome': nome, 'interior': b['interior'],
                    'lat': r5(b['p'][0]), 'lon': r5(b['p'][1]), 'bandeira_azul': True, 'fonte': 'turismo_de_portugal'})
        m += 1
    print(f'praias: {n} do OSM ({len(usados)} com Bandeira Azul) + {m} só do Turismo de Portugal; {len(ba)} praias com Bandeira Azul no total')
    return ba


def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    pasta, destino = sys.argv[1], sys.argv[2]
    osm = os.path.join(os.path.dirname(os.path.abspath(destino)), 'lugares_osm.json')
    fluviais = []
    if os.path.exists(osm):
        fluviais = [(l['lat'], l['lon']) for l in ler(osm)['lugares'] if l.get('tipo_lugar') == 'praia_fluvial']
    out, contornos = [], {}
    percursos(pasta, out); grandes_rotas_tdp(pasta, out); areas(pasta, out, contornos); estradas(pasta, out)
    ba = praias(pasta, out, fluviais)
    for x in out:
        x['sites'] = ['decaminho']
        if x['id'] in contornos: x['contorno'] = contornos[x['id']]
    out = [{k: v for k, v in x.items() if v not in ('', None, [])} for x in out]
    out.sort(key=lambda l: (l['tipo_lugar'], l['id']))
    corpo = ',\n'.join(json.dumps(l, ensure_ascii=False, separators=(',', ':')) for l in out)
    datas = sorted({ler(f).get('data', '') for f in glob.glob(os.path.join(pasta, 'osm_*.json'))} - {''})
    with open(destino, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{"versao":1,"fonte":"OpenStreetMap (Overpass), recolha de ' + (datas[-1] if datas else '') +
                '; Turismo de Portugal, dados abertos (Praias com Bandeira Azul, Grandes Rotas, Outras Rotas, Ecopistas); ICNF, Rede Nacional de Áreas Protegidas",'
                '"licenca":"OSM: ODbL 1.0, © contribuidores do OpenStreetMap; Turismo de Portugal e ICNF: CC BY 4.0",'
                '"bandeira_azul_fluviais":' + json.dumps([[r5(b['p'][0]), r5(b['p'][1])] for b in ba if b['interior']]) +
                ',"lugares":[\n' + corpo + '\n]}\n')
    from collections import Counter
    print(len(out), 'lugares em', destino, dict(Counter(l['tipo_lugar'] for l in out)))


if __name__ == '__main__':
    main()
