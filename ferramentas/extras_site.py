#!/usr/bin/env python3
"""Gera o extras.js do site: a camada 2, o que vale uma paragem e não é património classificado (13 nov 2026).

Regras do Paulo (11 nov 2026): do OpenStreetMap só por regras: miradouros, cascatas, praias fluviais, árvores notáveis,
museus, jardins e parques conhecidos, e pastelarias com doces conventuais. A recolha corre no portátil
(ferramentas/recolher_camada2_osm.py, porque a nuvem não chega ao Overpass) e o resultado vai para a base comum
(comum/lugares_osm.json no asfeiras). Correr:
    python3 ferramentas/extras_site.py ../asfeiras/comum/lugares_osm.json ../asfeiras/comum/lugares_natureza.json \
        ../asfeiras/comum/lugares_geologia.json ../asfeiras/comum/natural_pt.json ../asfeiras/comum/lugares_camaras.json ../asfeiras/comum/lugares_botanica.json \
        ../asfeiras/comum/lugares_guias.json
(o segundo ficheiro, natureza e percursos, desde 14 nov 2026: ferramentas/natureza_para_comum.py; o terceiro, património
geológico, desde 16 nov 2026: ferramentas/geologia_para_comum.py) e depois python3 ferramentas/versao_locais.py.
Dados © contribuidores do OpenStreetMap, licença ODbL: a atribuição aparece no mapa e na privacidade.
"""
import json, math, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
TIPOS = ['miradouro', 'cascata', 'praia_fluvial', 'arvore_notavel', 'museu', 'jardim', 'doce_conventual',
         'percurso', 'area_protegida', 'estrada_panoramica', 'praia', 'geossitio', 'geoparque', 'centro_interpretacao', 'sitio_camara', 'sitio_botanico', 'sitio_guia']
NATUREZA = TIPOS[7:11]
# património geológico (comum/lugares_geologia.json, 16 nov 2026: ferramentas/geologia_para_comum.py)
GEO_CLASSE = {'geossitio': 'Geossítio', 'monumento_natural': 'Monumento natural', 'geomonumento': 'Geomonumento',
              'gruta': 'Gruta', 'geoparque': 'Geoparque Mundial da UNESCO'}


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    src = json.load(open(sys.argv[1], encoding='utf-8'))
    lug = src['lugares']
    # o património oficial manda: um museu ou jardim que já é património classificado (a menos de 60 m, mesmo nome) fica de fora
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    M = json.loads(s[s.index('{'):s.rindex('}') + 1])['d']
    grelha = {}
    for r in M: grelha.setdefault((round(r[1], 2), round(r[2], 2)), []).append(r)
    def oficial(x):
        n = (x.get('nome') or x.get('name') or '').lower()
        for dl in (-.01, 0, .01):
            for dg in (-.01, 0, .01):
                for r in grelha.get((round(x['lat'] + dl, 2), round(x['lon'] + dg, 2)), []):
                    d = math.hypot((r[1] - x['lat']) * 111000, (r[2] - x['lon']) * 87000)
                    if d < 60 and (x.get('wikidata') and x.get('wikidata') == r[8] or n and (n in r[0].lower() or r[0].lower() in n)):
                        return True
        return False
    out, fora = [], 0
    for x in lug:
        t = x.get('tipo_lugar') or x.get('tipo')
        if t not in TIPOS: continue
        nome = x.get('nome') or x.get('name') or ''
        if not nome and t != 'arvore_notavel': continue
        if oficial(x): fora += 1; continue
        r = [nome, round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), x.get('horario') or x.get('opening_hours') or '', x.get('wikidata') or '']
        while len(r) > 4 and r[-1] == '': r.pop()
        out.append(r)
    # natureza e percursos (comum/lugares_natureza.json): info curta e ligação; áreas protegidas com o contorno simplificado
    contornos, ba_fluv = {}, []
    if len(sys.argv) > 2:
        nat = json.load(open(sys.argv[2], encoding='utf-8'))
        ba_fluv = nat.get('bandeira_azul_fluviais', [])
        for x in nat['lugares']:
            t = x['tipo_lugar']
            if t not in NATUREZA: continue
            info, url = [], x.get('site', '')
            if t == 'percurso':
                if x.get('ref') and x['ref'].lower() not in x['nome'].lower(): info.append(x['ref'])
                info.append(f"{x['km']:.1f} km".replace('.', ',')); info.append('circular' if x.get('circular') else 'linear')
                url = 'percurso/#' + x['id']  # ficha própria com o traçado (18 nov 2026, ferramentas/percursos_site.py)
            elif t == 'area_protegida':
                info.append(x.get('classe', 'Área protegida'))
                if x.get('km2'): info.append(f"{x['km2']:,.0f} km²".replace(',', ' ') if x['km2'] >= 10 else f"{x['km2']:.1f} km²".replace('.', ','))
                if not url and x.get('wikidata'): url = 'https://www.wikidata.org/wiki/' + x['wikidata']
            elif t == 'estrada_panoramica':
                info.append(f"{x['km']:.0f} km com vista")
            elif t == 'praia':
                if x.get('bandeira_azul'): info.append('Bandeira Azul')
            r = [x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), '', x.get('wikidata', ''), ' · '.join(info), url]
            while len(r) > 4 and r[-1] == '': r.pop()
            if t == 'area_protegida' and x.get('contorno'): contornos[id(r)] = x['contorno']
            out.append(r)
    # património geológico: geossítios, monumentos naturais, geomonumentos, grutas (tipo geossitio) e geoparques
    if len(sys.argv) > 3:
        geo = json.load(open(sys.argv[3], encoding='utf-8'))
        for x in geo['lugares']:
            tl = x['tipo_lugar']
            t = 'geoparque' if tl == 'geoparque' else 'geossitio'
            info = [GEO_CLASSE.get(tl, 'Geossítio')]
            if tl == 'geoparque' and x.get('unesco_desde'): info.append(f"desde {x['unesco_desde']}")
            elif x.get('relevancia') in ('internacional', 'nacional'): info.append('relevância ' + x['relevancia'])
            if x.get('interesse'): info.append(', '.join(x['interesse'][:2]))
            url = x.get('site') or ('https://www.wikidata.org/wiki/' + x['wikidata'] if x.get('wikidata') else '')
            if not url and x['id'].startswith('geo-osm-'):
                url = 'https://www.openstreetmap.org/' + {'n': 'node', 'w': 'way', 'r': 'relation'}[x['id'][8]] + '/' + x['id'][9:]
            r = [x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), '', x.get('wikidata', ''), ' · '.join(info), url]
            while len(r) > 4 and r[-1] == '': r.pop()
            out.append(r)
    # natural.pt e ICNF (comum/natural_pt.json, 23 nov 2026: asfeiras ferramentas/decaminho_natural_pt.py, no portátil): só os que ainda
    # não tínhamos («novo»), só factos e a ligação à origem (o natural.pt não tem licença aberta: nada de textos nem traçados copiados)
    if len(sys.argv) > 4:
        npt = json.load(open(sys.argv[4], encoding='utf-8'))
        def medida(v, f):
            try: return f.format(float(str(v).replace(',', '.'))) if v not in (None, '') else ''
            except ValueError: return str(v) if 'ano' in f and str(v)[:1].isdigit() else ''
        def jun(*a): return ' · '.join(str(x) for x in a if x)
        for x in npt.get('arvores', []):
            if not x.get('novo') or x.get('lat') is None: continue
            esp = (x.get('nome') or '').strip()
            nome = (esp[:1].upper() + esp[1:] if esp else 'Árvore') + (f" de {x['lugar']}" if x.get('lugar') else '')
            info = jun('Interesse público' if x.get('fonte') == 'icnf_aip' else 'Árvore monumental', x.get('nome_cientifico'),
                       medida(x.get('altura_m'), '{:.0f} m de altura'), medida(x.get('idade'), 'cerca de {:.0f} anos'))
            out.append([nome, round(x['lat'], 5), round(x['lon'], 5), TIPOS.index('arvore_notavel'), '', '', info, x.get('url', '')])
        for x in npt.get('miradouros', []):
            if not x.get('novo') or x.get('lat') is None: continue
            out.append([x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index('miradouro'), '', '', x.get('area_protegida') or '', x.get('url', '')])
        for x in npt.get('centros', []):
            if not x.get('novo') or x.get('lat') is None: continue
            t = {'centro_interpretacao': 'centro_interpretacao', 'centro_visitantes': 'centro_interpretacao', 'educacao_ambiental': 'centro_interpretacao',
                 'observatorio': 'centro_interpretacao', 'ecomuseu_museu': 'museu'}.get(x.get('tipo'))
            if not t: continue
            out.append([x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), '', '', jun(x.get('area_protegida'), (x.get('horario') or '')[:80]), x.get('site') or x.get('url', '')])
        for x in npt.get('percursos', []):
            if not x.get('novo') or x.get('lat') is None: continue
            out.append([x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index('percurso'), '', '',
                        jun(f"{x['extensao_km']:.1f} km".replace('.', ',') if x.get('extensao_km') else '', x.get('tipo') if x.get('tipo') in ('circular', 'linear') else ''), x.get('url', '')])
    # «A câmara recomenda» (comum/lugares_camaras.json, 24 nov 2026): sítios que as câmaras mostram e nos faltavam, localizados no OSM
    if len(sys.argv) > 5:
        for x in json.load(open(sys.argv[5], encoding='utf-8'))['lugares']:
            t = x['tipo_lugar'] if x['tipo_lugar'] in TIPOS else 'sitio_camara'
            osm = x.get('osm', '')
            url = ('https://www.openstreetmap.org/' + {'n': 'node', 'w': 'way', 'r': 'relation'}[osm[0]] + '/' + osm[1:]) if osm[:1] in 'nwr' and osm else ''
            out.append([x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), '', '', 'A câmara de ' + x['concelho'] + ' recomenda', url])
    # Sítios de interesse botânico (comum/lugares_botanica.json, 28 nov 2026: Imprensa Nacional, «Botânica em Português»); o ponto é
    # o de um lugar de referência no OSM. Info: melhor época e as plantas mais notáveis; a ligação abre a página Paisagem e plantas.
    if len(sys.argv) > 6:
        MES = ['jan.', 'fev.', 'mar.', 'abr.', 'mai.', 'jun.', 'jul.', 'ago.', 'set.', 'out.', 'nov.', 'dez.']
        for x in json.load(open(sys.argv[6], encoding='utf-8'))['lugares']:
            if not x.get('lat'): continue
            pl = [p['comum'] or p['cientifico'] for p in x.get('plantas', [])][:4]
            info = ' · '.join(i for i in ['melhor em ' + ', '.join(MES[m - 1] for m in sorted(x['epoca'])) if x.get('epoca') else '', ', '.join(pl), x.get('paisagem', '')] if i)
            out.append([x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index('sitio_botanico'), '', '', info, 'paisagem/#sitios'])
    # «Recomendado nos guias» (comum/lugares_guias.json, 28 nov 2026): sítios que os guias de viagem citam e nos faltavam, localizados no OSM
    if len(sys.argv) > 7:
        for x in json.load(open(sys.argv[7], encoding='utf-8'))['lugares']:
            if oficial(x): fora += 1; continue
            t = x['tipo_lugar'] if x['tipo_lugar'] in TIPOS else 'sitio_guia'
            osm = x.get('osm', '')
            url = ('https://www.openstreetmap.org/' + {'n': 'node', 'w': 'way', 'r': 'relation'}[osm[0]] + '/' + osm[1:]) if osm[:1] in 'nwr' and osm else ''
            info = ' · '.join(v for v in (x.get('tipo_nome') if t == 'sitio_guia' else '', 'Recomendado nos guias de viagem') if v)
            out.append([x['nome'], round(x['lat'], 5), round(x['lon'], 5), TIPOS.index(t), '', '', info, url])
    # praias fluviais com Bandeira Azul (Turismo de Portugal), pela proximidade (400 m)
    for r in out:
        if r[3] == TIPOS.index('praia_fluvial') and any(math.hypot((r[1] - a) * 111000, (r[2] - b) * 87000) < 400 for a, b in ba_fluv):
            while len(r) < 7: r.append('')
            r[6] = 'Bandeira Azul'
    out.sort(key=lambda r: (r[3], r[1], r[2]))
    areas = [[i, contornos[id(r)]] for i, r in enumerate(out) if id(r) in contornos]
    corpo = json.dumps({'t': TIPOS, 'd': out, 'a': areas, 'data': src.get('data', '')}, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'extras.js').write_text('// Camada 2 do De Caminho (por regras: OpenStreetMap ODbL; Turismo de Portugal, ICNF e LNEG CC BY 4.0; Açores CC BY 4.0; Lisboa CC0). Gerado por ferramentas/extras_site.py a partir da base comum: não editar à mão.\nconst EXTRAS = ' + corpo + ';\n', encoding='utf-8')
    from collections import Counter
    c = Counter(TIPOS[r[3]] for r in out)
    print(f'extras.js: {len(out)} sítios ({", ".join(f"{k} {v}" for k, v in c.most_common())}); {fora} já eram património oficial.')


if __name__ == '__main__':
    main()
