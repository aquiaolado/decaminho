#!/usr/bin/env python3
"""Traçados dos percursos pedestres para o site (18 nov 2026): cada percurso passa a ter a sua ficha no De Caminho.

Antes, cada percurso era só um ponto no início com uma ligação para outro site. O Paulo (18 nov 2026): «aquilo não dá para
operacionalizar de nenhuma maneira, manda para outro site. É uma desgraça.» Agora cada percurso tem um ficheiro pequeno,
percursos/t/<id>.json, que o site só pede quando se abre o percurso:
  - o traçado simplificado (8 m), pela ordem do caminho;
  - distância, se é circular ou só de ida, duração e exigência estimadas (4 km/h; subida do OSM quando a há);
  - o que há ao longo do traçado: património (com o «porquê parar» e as lendas), miradouros, cascatas, árvores notáveis,
    património geológico que se visita e histórias do lugar, com a distância desde o início.
E um índice, percursos/indice.json, para a lista de percursos e para o mapa.

A seleção dos percursos é a mesma da base comum (ferramentas/natureza_para_comum.py), com os mesmos ids (osm-r…, tdp-gr-…).
Fontes: recolha do portátil no ramo dados/natureza (osm_percursos.json e tdp_*Walking*.json, descomprimidos numa pasta).
    python3 ferramentas/percursos_site.py <pasta natureza>
Depois, python3 ferramentas/versao_locais.py não é preciso (os ficheiros não têm versão; o sw.js guarda-os quando se abrem).
Licenças: OpenStreetMap ODbL (© contribuidores do OpenStreetMap); Turismo de Portugal CC BY 4.0.
Falta (portátil): altimetria (subida e descida) para todos; a nuvem não chega às APIs de altitude.
"""
import json, math, pathlib, re, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz / 'ferramentas'))
import natureza_para_comum as N  # noqa: E402

TOL = .008          # simplificação do traçado, km
PERTO_M = .2        # património a menos de 200 m do traçado
PERTO_X = .15       # natureza (miradouros, cascatas…) a menos de 150 m
MAX_AO_LONGO = 60


def js_obj(caminho, nome=None):
    s = (raiz / caminho).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def ordenar(segs, ini):
    """Junta os troços pelas pontas e põe primeiro a parte que começa (ou acaba) mais perto do início."""
    partes = N.juntar_aneis(segs)
    partes.sort(key=lambda l: -N.comp(l))
    melhor = min(range(len(partes)), key=lambda i: min(N.hav(ini, partes[i][0]), N.hav(ini, partes[i][-1])))
    p = partes.pop(melhor)
    if N.hav(ini, p[-1]) < N.hav(ini, p[0]): p = p[::-1]
    out = [p]
    # as restantes, por proximidade à ponta da anterior
    while partes:
        fim = out[-1][-1]
        j = min(range(len(partes)), key=lambda i: min(N.hav(fim, partes[i][0]), N.hav(fim, partes[i][-1])))
        q = partes.pop(j)
        if N.hav(fim, q[-1]) < N.hav(fim, q[0]): q = q[::-1]
        out.append(q)
    return out


def geometrias(pasta):
    """id do percurso → lista de partes [(lat, lon), …] (sem simplificar)."""
    G = {}
    els = N.ler(str(pathlib.Path(pasta) / 'osm_percursos.json'))['elements']
    W = {e['id']: N.geom(e) for e in els if e['type'] == 'way'}
    T = {}
    for r in els:
        if r['type'] != 'relation': continue
        G['osm-r' + str(r['id'])] = [W[m['ref']] for m in r.get('members', []) if m['type'] == 'way' and m['ref'] in W and len(W[m['ref']]) > 1]
        T['osm-r' + str(r['id'])] = r.get('tags', {})
    for nome_c, c in N.tdp(pasta):
        if not re.search(r'(grandesrotas|outrasrotas|ecopistas)walking', nome_c.lower().replace('_', '')): continue
        for ft in c['features']:
            a, g = ft.get('attributes', {}), ft.get('geometry') or {}
            if g.get('paths'):
                k = 'tdp-gr-' + str(N.attr(a, 'objectid', 'fid'))
                G.setdefault(k, [[(p[1], p[0]) for p in path] for path in g['paths']])
    return G, T


class Linha:
    """Traçado em km locais, para medir distâncias ao traçado e a posição ao longo dele."""
    def __init__(self, partes):
        self.lat0 = partes[0][0][0]
        self.kx = 111.32 * math.cos(math.radians(self.lat0)); self.ky = 110.57
        self.segs = []  # (x1, y1, x2, y2, km no início do segmento)
        acc = 0
        for p in partes:
            P = [(q[1] * self.kx, q[0] * self.ky) for q in p]
            for i in range(1, len(P)):
                (x1, y1), (x2, y2) = P[i - 1], P[i]
                self.segs.append((x1, y1, x2, y2, acc)); acc += math.hypot(x2 - x1, y2 - y1)
        self.total = acc

    def perto(self, lat, lon):
        x, y = lon * self.kx, lat * self.ky
        md, mk = 1e9, 0
        for x1, y1, x2, y2, a in self.segs:
            vx, vy = x2 - x1, y2 - y1; q = vx * vx + vy * vy
            t = max(0, min(1, ((x - x1) * vx + (y - y1) * vy) / q)) if q else 0
            d = math.hypot(x - x1 - t * vx, y - y1 - t * vy)
            if d < md: md, mk = d, a + t * math.sqrt(q)
        return md, mk


def num(v):
    m = re.search(r'\d+(?:[.,]\d+)?', str(v or ''))
    return float(m.group(0).replace(',', '.')) if m else None


def estimar(km, subida):
    """Duração a 4 km/h, mais 1 hora por cada 400 m de subida (regra dos guias de montanha); exigência pela distância e subida."""
    h = km / 4 + (subida or 0) / 400
    esf = km + (subida or 0) / 100  # km-esforço
    dif = 'fácil' if esf <= 8 else 'média' if esf <= 16 else 'exigente' if esf <= 30 else 'várias etapas'
    return round(h * 60 / 5) * 5, dif


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    pasta = sys.argv[1]
    lista = []
    N.percursos(pasta, lista)
    N.grandes_rotas_tdp(pasta, lista)
    G, T = geometrias(pasta)

    # o que pode haver ao longo do caminho
    M = js_obj('locais.js')['d']
    PQ = js_obj('porque.js')['q']
    LD = js_obj('lendas.js')
    EX = js_obj('extras.js')
    XT = EX['t']
    VAI = {'miradouro', 'cascata', 'arvore_notavel', 'praia_fluvial', 'geossitio', 'jardim', 'museu'}
    HI = js_obj('historias.js')['h']
    grelha = {}
    def pôr(chave, item, lat, lon): grelha.setdefault((chave, int(lat * 20), int(lon * 20)), []).append(item)
    for m in M: pôr('m', m, m[1], m[2])
    for x in EX['d']:
        if XT[x[3]] in VAI: pôr('x', x, x[1], x[2])
    for h in HI: pôr('h', h, h[2], h[3])
    def candidatos(chave, caixa):
        a, b, c, d = caixa
        for i in range(int(a * 20) - 1, int(c * 20) + 2):
            for j in range(int(b * 20) - 1, int(d * 20) + 2):
                yield from grelha.get((chave, i, j), [])

    out_dir = raiz / 'percursos' / 't'
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob('*.json'): f.unlink()
    indice, tot_pts, sem = [], 0, 0
    for x in lista:
        segs = [s for s in G.get(x['id'], []) if len(s) > 1]
        if not segs: sem += 1; continue
        ini = (x['lat'], x['lon'])
        partes = ordenar(segs, ini)
        simp = [[[N.r5(p[0]), N.r5(p[1])] for p in N.dp(p, TOL)] for p in partes]
        simp = [p for p in simp if len(p) > 1]
        tot_pts += sum(len(p) for p in simp)
        L = Linha(simp)
        t = T.get(x['id'], {})
        subida = num(t.get('ascent'))
        km = x['km']
        dur, dif = estimar(km, subida)
        caixa = x['caixa']
        ao = []
        vistos = set()
        for m in candidatos('m', caixa):
            d, k = L.perto(m[1], m[2])
            if d > PERTO_M: continue
            nome = m[0]
            if (nome, round(m[1], 3)) in vistos: continue
            vistos.add((nome, round(m[1], 3)))
            o = {'k': round(k, 2), 'g': 'm', 'n': nome, 'la': m[1], 'lo': m[2], 'c': m[5], 'd': round(d * 1000)}
            if m[6]: o['img'] = m[6]
            if m[8]:
                o['q'] = m[8]
                if m[8] in PQ: o['p'] = PQ[m[8]]
                if m[8] in LD['q']: o['lg'] = [[LD['l'][i]['t'], LD['l'][i]['r']] for i in LD['q'][m[8]][:2]]
            ao.append(o)
        for e in candidatos('x', caixa):
            d, k = L.perto(e[1], e[2])
            if d > PERTO_X: continue
            o = {'k': round(k, 2), 'g': 'x', 't': XT[e[3]], 'n': e[0], 'la': e[1], 'lo': e[2], 'd': round(d * 1000)}
            if len(e) > 6 and e[6]: o['i'] = e[6]
            ao.append(o)
        for h in candidatos('h', caixa):
            d, k = L.perto(h[2], h[3])
            if d > min(.4, (h[4] or 400) / 1000): continue
            ao.append({'k': round(k, 2), 'g': 'h', 'n': h[0], 'r': h[1], 'la': h[2], 'lo': h[3]})
        # o património classificado primeiro quando há demasiado; depois pela ordem do caminho
        if len(ao) > MAX_AO_LONGO:
            def peso(o):
                if o['g'] == 'm': return 0 if 'p' in o else 1 if not re.search(r'sem prote', o['c'] or '', re.I) else 3
                return 2
            ao = sorted(ao, key=peso)[:MAX_AO_LONGO]
        ao.sort(key=lambda o: o['k'])
        # onde começa: a freguesia e o concelho do património mais perto do início (até 8 km)
        onde, dm = '', 8
        for m in candidatos('m', [ini[0] - .07, ini[1] - .09, ini[0] + .07, ini[1] + .09]):
            d = N.hav(ini, (m[1], m[2]))
            if d < dm and m[4]: dm, onde = d, ', '.join(dict.fromkeys(v for v in (m[11], m[4]) if v))
        reg = {'id': x['id'], 'onde': onde, 'n': x['nome'], 'ref': x.get('ref', ''), 'km': km, 'c': x['circular'], 'dur': dur, 'dif': dif,
               'ini': [x['lat'], x['lon']], 'cx': caixa, 'l': simp, 'a': ao,
               'fonte': 'OpenStreetMap (ODbL)' if x['fonte'] == 'osm' else 'Turismo de Portugal (CC BY 4.0)'}
        if subida: reg['sub'] = round(subida)
        for k_out, k_in in (('op', 'operador'), ('site', 'site'), ('desc', 'descricao'), ('rede', 'rede'), ('tr', 'tipo_rota')):
            if x.get(k_in): reg[k_out] = x[k_in]
        if t.get('from') and t.get('to'): reg['de'] = [t['from'], t['to']]
        if x['id'].startswith('osm-r'): reg['osm'] = int(x['id'][5:])
        (out_dir / (x['id'] + '.json')).write_text(json.dumps(reg, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        indice.append([x['id'], x['nome'], x['lat'], x['lon'], km, 1 if x['circular'] else 0, dur, dif,
                       sum(1 for o in ao if o['g'] == 'm'), x.get('ref', ''), onde.split(', ')[-1]])
    indice.sort(key=lambda r: r[1].lower())
    (raiz / 'percursos' / 'indice.json').write_text(json.dumps({'data': N.ler(str(pathlib.Path(pasta) / 'osm_percursos.json')).get('data', ''),
        'campos': ['id', 'nome', 'lat', 'lon', 'km', 'circular', 'min', 'exigencia', 'patrimonio', 'ref', 'concelho'], 'd': indice},
        ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'{len(indice)} percursos com traçado ({tot_pts} pontos); {sem} sem geometria.')


if __name__ == '__main__':
    main()
