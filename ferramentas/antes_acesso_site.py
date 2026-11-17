#!/usr/bin/env python3
"""«Antes e agora» e acessibilidade (17 nov 2026): gera antes.js e acesso.js a partir das recolhas do portátil
(dados/ideias-2026-11-17/fotos_antigas.json e acesso_osm.json, de ferramentas/recolha_portatil_2026_11_17.py).
Correr na raiz:  python3 ferramentas/antes_acesso_site.py   e depois  python3 ferramentas/versao_locais.py
Regras: só fotografias até 1960 com licença livre (domínio público, CC0, CC BY, CC BY-SA; nunca NC nem ND), sempre
com autor, licença e ligação ao Commons à vista; acessibilidade do OpenStreetMap (ODbL), ligada ao local pela
Wikidata ou, sem ela, a menos de 80 m com o nome parecido."""
import json, math, re, unicodedata, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
D = R / 'dados/ideias-2026-11-17'
src = (R / 'locais.js').read_text(encoding='utf-8')
L = json.loads(src[src.index('{'):src.rindex('}') + 1])['d']
LIVRE = re.compile(r'public domain|^pd|cc0|cc[ -]by(-sa)?[ -]\d|cc[ -]by(-sa)?$', re.I)
RETRATO = re.compile(r'retrato|portrait|serve sopa|visita (do|de) (rei|presidente)', re.I)  # fotografias de pessoas, não do sítio
NAO = re.compile(r'\bnc\b|\bnd\b|non-?commercial|no derivative', re.I)

def antes():
    f = D / 'fotos_antigas.json'
    if not f.exists(): return
    j = json.load(open(f, encoding='utf-8'))['fotos']
    qs = {r[8] for r in L if r[8]}
    out = {}
    for q, l in j.items():
        if q not in qs: continue
        l = [x for x in l if LIVRE.search(x['lic']) and not NAO.search(x['lic']) and x.get('u') and x.get('ano') and x['ano'] <= 1960]
        l = [x for x in l if not RETRATO.search(x['f'] + ' ' + x.get('desc', ''))]
        for x in l:
            if re.match(r'(unknown author|not stated|desconhecido|anonymous)', x['aut'], re.I): x['aut'] = 'autor desconhecido'
        if l: out[q] = [{k: x[k] for k in ('f', 'u', 'ano', 'aut', 'lic', 'licurl', 'desc') if x.get(k)} for x in l[:4]]
    (R / 'antes.js').write_text('// «Antes e agora» do De Caminho. Gerado por ferramentas/antes_acesso_site.py a partir de dados/ideias-2026-11-17/fotos_antigas.json: não editar à mão.\n'
        '// Fotografias antigas (até 1960) do Wikimedia Commons, só com licença livre; autor e licença de cada uma à vista na ficha.\n'
        'const ANTES = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print('antes.js:', len(out), 'locais com fotografia antiga')

def n(s): return re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def km(a, b, c, d):
    x, y = math.radians(c - a), math.radians(d - b)
    h = math.sin(x / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(y / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))
VAZIAS = set('de da do das dos e a o igreja capela ermida museu castelo torre casa paroquial matriz nossa senhora sao santa santo'.split())

def js(x):  # como o JavaScript escreve o número (39.0 -> 39)
    t = repr(float(x))
    return t[:-2] if t.endswith('.0') else t

def acesso():
    f = D / 'acesso_osm.json'
    if not f.exists(): return
    osm = [e for e in json.load(open(f, encoding='utf-8')) if e['cr'] in ('yes', 'limited', 'no')]
    porwd = {e['wd']: e for e in osm if e['wd']}
    grade = {}
    for e in osm: grade.setdefault((round(e['lat'], 2), round(e['lon'], 2)), []).append(e)
    out = {}
    for r in L:
        e = porwd.get(r[8]) if r[8] else None
        if not e:
            pal = set(n(r[0]).split()) - VAZIAS
            for dl in (-0.01, 0, 0.01):
                for dn in (-0.01, 0, 0.01):
                    for c in grade.get((round(r[1] + dl, 2), round(r[2] + dn, 2)), []):
                        if km(r[1], r[2], c['lat'], c['lon']) < 0.08 and pal and pal & (set(n(c['nome']).split()) - VAZIAS): e = c
        if e: out[js(r[1]) + ',' + js(r[2])] = [e['cr'], e['desc'][:160], e['wc'], e['id']]
    (R / 'acesso.js').write_text('// Acessibilidade em cadeira de rodas, do OpenStreetMap (© colaboradores do OpenStreetMap, ODbL). Gerado por ferramentas/antes_acesso_site.py: não editar à mão.\n'
        '// Chave «lat,lon» do local; valor [wheelchair, descrição, toilets:wheelchair, elemento OSM].\n'
        'const CADEIRA = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print('acesso.js:', len(out), 'locais com acessibilidade conhecida, de', len(osm), 'elementos do OSM')

antes(); acesso()
