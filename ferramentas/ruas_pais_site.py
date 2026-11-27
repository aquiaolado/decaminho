#!/usr/bin/env python3
"""«A tua rua» e as ruas do país todo (26 nov 2026, pedido do Paulo: «avança com tudo»).

Leva ao site o estudo de todas as vias de Portugal (asfeiras docs/decaminho/ruas/estatisticas/, PR #1119):
  dados/ruas/<código do concelho>.json   as ruas de cada concelho com tudo o que se pode ler nelas (carregado a pedido)
  rua/index.html                         «A tua rua»: procurar (tolera erros) ou «onde estou», cartão, link, Caderno (rua/rua.js)
  rua/mais/index.html                    «A rua mais… do país» e o sol ao fundo da rua
  terras/<concelho>/ruas/index.html      «As ruas de <concelho>», 308 páginas com as curiosidades da terra
  ruas/<cidade>/<rua>/index.html         páginas fixas só para as ruas com história (ruas.js), com o resumo do cartão
Nada de uma página por rua para as 226 mil: o cartão faz-se no aparelho a partir do ficheiro do concelho.

Correr (os dados estão no projeto e no ramo dados/ruas-pais do asfeiras):
    python3 ferramentas/ruas_pais_site.py PASTA_ESTUDO PASTA_DADOS [PASTA_VOLTA2]
  PASTA_VOLTA2 (2.ª volta, 26 nov 2026): ruas_volta2.csv.gz e volta2.json de volta2.py (relevo, vida na rua, forma,
  nomes antigos, fama, distâncias); com ela o cartão ganha «Subir e descer», «A vida na rua», «Outros nomes» e nasce rua/estudo/.
  PASTA_ESTUDO: ruas_classificadas.csv.gz, wd_cache.json, estatisticas.json, resumo_concelhos.csv, concelhos.json
  PASTA_DADOS:  ruas_pt.csv.gz (preparar.py), vias_pt.csv.gz, cruzamentos_pt.csv.gz
e depois python3 ferramentas/paginas_temas.py (liga as ruas com história às páginas próprias) e
python3 ferramentas/paginas_site.py (põe as páginas novas no sitemap e o bloco das ruas na montra).
Fontes: © colaboradores do OpenStreetMap (ODbL); Wikidata (CC0).
"""
import csv, gzip, json, math, pathlib, re, sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from paginas_site import pagina, e, norm, slug, raiz  # noqa: E402

csv.field_size_limit(10 ** 8)
EST, DAD = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
V2D = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else None
SAI = raiz / 'dados' / 'ruas'
SAI.mkdir(parents=True, exist_ok=True)

CATS = ['cat_data', 'cat_nossa_senhora', 'cat_santo_ou_santa', 'cat_religiao_edificios_e', 'cat_agua', 'cat_arvores_e_plantas', 'cat_flores',
        'cat_animais', 'cat_cores', 'cat_oficios', 'cat_edificios_e_usos', 'cat_relevo_e_lugar', 'cat_pontos_cardeais_e_di', 'cat_valores_e_ideias',
        'cat_paises_e_terras_do_m']
CATN = ['Uma data', 'Nossa Senhora', 'Um santo ou santa', 'Religião', 'Água', 'Árvores e plantas', 'Flores', 'Animais', 'Cores', 'Ofícios',
        'Edifícios e usos', 'Relevo e lugar', 'Pontos cardeais', 'Valores e ideias', 'Países e terras do mundo']
PERS = ['per_Monarq', 'per_Libera', 'per_Repúbl', 'per_Estado', 'per_Abril ']
PERN = ['Monarquia', 'Liberalismo (séc. XIX)', '1.ª República', 'Estado Novo', 'Abril e democracia']


def dec(s):
    pts, i, la, lo = [], 0, 0, 0
    while i < len(s):
        for k in (0, 1):
            sh = r = 0
            while True:
                b = ord(s[i]) - 63; i += 1
                r |= (b & 0x1f) << sh; sh += 5
                if b < 0x20: break
            v = ~(r >> 1) if r & 1 else r >> 1
            if k == 0: la += v
            else: lo += v
        pts.append((la / 1e4, lo / 1e4))
    return pts


def enc(pts, f=1e5):
    out, pa, po = [], 0, 0
    for a, b in pts:
        ia, io = round(a * f), round(b * f)
        for v in (ia - pa, io - po):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1f)) + 63)); v >>= 5
            out.append(chr(v + 63))
        pa, po = ia, io
    return ''.join(out)


def num(x, f=float):
    try: return f(x)
    except (TypeError, ValueError): return None


def nk(s):  # chave de nome: sem acentos, sem pontuação
    return re.sub(r'[^a-z0-9]+', ' ', norm(s)).strip()


def mil(x):
    return f'{x:,}'.replace(',', ' ')


# ---------- concelhos ----------
CJ = json.load(open(EST / 'concelhos.json', encoding='utf-8'))['c']
CONC = {c[1]: {'nome': c[0], 'la': c[2], 'lo': c[3]} for c in CJ}
CCOD = {nk(c[0]): c[1] for c in CJ}
CC = {nk(c[0]): (c[2], c[3], c[0]) for c in CJ}
TERRAS = {}
for f in (raiz / 'terras').glob('*/index.html'):
    m = re.search(r'<title>O que (?:ver|visitar) em (.+?) · De Caminho', f.read_text(encoding='utf-8'))
    if m: TERRAS[nk(m.group(1).replace('&#x27;', "'"))] = f.parent.name


def terra_de(nome, cod):  # Lagoa e Calheta há duas: a página leva a região entre parênteses
    return TERRAS.get(nk(nome)) or TERRAS.get(nk(nome + ' ' + ('acores' if cod[:1] == '4' else 'madeira' if cod[:1] == '3' else 'algarve')), '')

# ---------- geometria e cruzamentos ----------
print('troços…')
VIA = {}
with gzip.open(DAD / 'vias_pt.csv.gz', 'rt', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        if r['nome'].strip():
            VIA[r['id']] = (float(r['lat1']), float(r['lon1']), float(r['lat']), float(r['lon']), float(r['lat2']), float(r['lon2']))
GEO = {}
with gzip.open(DAD / 'ruas_pt.csv.gz', 'rt', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        GEO[r['rua_id']] = (r['nome'], [VIA[t] for t in r['troço_ids'].split(';') if t in VIA])
del VIA

print('ruas…')
R = []
with gzip.open(EST / 'ruas_classificadas.csv.gz', 'rt', encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        R.append(r)
W = json.load(open(EST / 'wd_cache.json', encoding='utf-8'))
POR = defaultdict(list)
for r in R:
    r['cod'] = r['rua_id'].split('-')[0]
    r['k'] = nk(r['nome'])
    POR[r['cod']].append(r)
IG_P = Counter(r['k'] for r in R)
IG_C = Counter((r['cod'], r['k']) for r in R)
falha_geo = sum(1 for r in R if r['rua_id'] not in GEO or GEO[r['rua_id']][0] != r['nome'])
print('ruas', len(R), 'sem traçado certo', falha_geo)

# cruzamentos: cada nó com 2+ nomes vai para a rua com esse nome mais perto (no mesmo concelho ou no vizinho)
print('cruzamentos…')
PORNOME = defaultdict(list)
for r in R:
    PORNOME[r['k']].append(r)
CRUZ = defaultdict(set)


def perto(k, la, lo):
    best, bd = None, 1e9
    for r in PORNOME.get(k, ()):
        d = (float(r['lat']) - la) ** 2 + ((float(r['lon']) - lo) * 0.78) ** 2
        if d < bd: best, bd = r, d
    lim = (max(num(best['metros']) or 0, 300) / 111000 + 0.004) ** 2 if best else 0
    return best if best and bd < lim else None


with gzip.open(DAD / 'cruzamentos_pt.csv.gz', 'rt', encoding='utf-8') as fh:
    for c in csv.DictReader(fh):
        ns = [n.strip() for n in c['nomes'].split('|') if n.strip()]
        if len(ns) < 2: continue
        la, lo = float(c['lat']), float(c['lon'])
        rs = [(n, perto(nk(n), la, lo)) for n in ns]
        for n, r in rs:
            if not r: continue
            for n2, _ in rs:
                if nk(n2) != nk(n): CRUZ[r['rua_id']].add(n2)

# ---------- 2.ª volta: relevo, vida, forma, nomes antigos, fama, distâncias ----------
V2, V2S = {}, {}
NRP = Counter(r['pessoa'] for r in R if r['pessoa'])
if V2D:
    print('2.ª volta…')
    def _f(x, t=float):
        try: return t(float(x))
        except (TypeError, ValueError): return None
    with gzip.open(V2D / 'ruas_volta2.csv.gz', 'rt', encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            v = {}
            if r['alt_min'] != '': v['a'] = [int(r['alt_min']), int(r['alt_max'])]
            if r['declive'] != '': v['d'] = _f(r['declive'])
            if r['declive_max'] != '': v['dm'] = _f(r['declive_max'])
            if r['sobe_igreja']: v['ig'] = 1
            if r['cruz'] not in ('', '0'): v['c'] = [int(r['cruz']), _f(r['cruz_t'], int) or 0, _f(r['cruz_x'], int) or 0, _f(r['cruz_e'], int) or 0]
            if r['quarteirao']: v['q'] = int(r['quarteirao'])
            if r['centro_rank']: v['cr'] = int(r['centro_rank'])
            if r['mais_ligada']: v['ml'] = 1
            if r['km_povoacao'] != '': v['kp'] = _f(r['km_povoacao']); v['po'] = r['povoacao']
            if r['km_vizinha'] != '': v['kv'] = _f(r['km_vizinha'])
            if r['nomes_antigos']: v['na'] = r['nomes_antigos'].split(' | '); v['nf'] = r['fonte_nome']
            if r['ano_nome']: v['an'] = int(r['ano_nome'])
            if r['monumentos']: v['mo'] = int(r['monumentos'])
            if r['vida']: v['vi'] = {k: int(n) for k, n in (kv.split(':') for kv in r['vida'].split(';'))}
            if r['visitas'] != '': v['fv'] = int(r['visitas'])
            if r['linguas'] != '': v['fl'] = int(r['linguas'])
            V2[r['rua_id']] = v
    V2S = json.load(open(V2D / 'volta2.json', encoding='utf-8'))

# ---------- «aponta para a terra» ----------
def aponta(r, rumo):
    k = r['core']
    if rumo is None or k not in CC or nk(r['concelho']) == k: return None
    if r['tipo_via'] not in ('Estrada', 'Rua', 'Avenida', 'Caminho', 'Estrada municipal', 'Estrada nacional'): return None
    la, lo, nm = CC[k]
    rla, rlo = float(r['lat']), float(r['lon'])
    dx = (lo - rlo) * 111320 * math.cos(math.radians(rla)); dy = (la - rla) * 110540
    km = math.hypot(dx, dy) / 1000
    if km < 3 or km > 400: return None
    az = math.degrees(math.atan2(dx, dy)) % 360
    err = abs(az % 180 - rumo % 180); err = min(err, 180 - err)
    return [nm, round(km), round(err), round(az)]


# ---------- um ficheiro por concelho ----------
CAMPOS = ['n', 'nome', 'tipo', 'metros', 'ret', 'rumo', 'lat', 'lon', 'via', 'piso', 'flags', 'becos', 'q', 'gen', 'cats', 'per',
          'kmar', 'meio', 'lugar', 'igp', 'igc', 'cruz', 'aponta', 'geo', 'tit', 'v2']
RESUMO = {}  # para as páginas de concelho e para a montra
ID = {}      # (cod, nk nome) -> [ids]
for cod, rs in POR.items():
    P, linhas = {}, []
    for r in rs:
        n = int(r['rua_id'].split('-')[1])
        ID.setdefault((cod, r['k']), []).append(r['rua_id'])
        rumo = num(r['rumo'])
        ret = num(r['retidao'])
        q = r['pessoa'] or ''
        if q and q not in P:
            w = W.get(q, {})
            P[q] = [w.get('l') or q, w.get('d') or '', r['ocupacao'] or '', num(r['nasc'], int), num(r['morte'], int)]
            if V2:  # 2.ª volta: ruas no país, línguas na Wikipédia, visitas num ano na Wikipédia pt
                v2 = V2.get(r['rua_id'], {})
                P[q] += [NRP[q], v2.get('fl'), v2.get('fv')]
        fl = (1 if r['sentido_unico'] == 'yes' else 0) | (2 if r['ponta_mar'] == 'True' else 0) | (4 if r['ponta_rio'] == 'True' else 0) | \
             (8 if r['ponta_ribeira'] == 'True' else 0) | (16 if r['estrangeiro'] == 'True' else 0)
        cats = [i for i, c in enumerate(CATS) if r.get(c) == 'True']
        per = next((i for i, c in enumerate(PERS) if r.get(c) == 'True'), -1)
        g = GEO.get(r['rua_id'])
        geo = ' '.join(enc([(t[0], t[1]), (t[2], t[3]), (t[4], t[5])]) for t in g[1][:150]) if g and g[0] == r['nome'] else ''
        cruz = sorted(CRUZ.get(r['rua_id'], ()), key=norm)[:30]
        linhas.append([n, r['nome'], r['tipo_via'], int(num(r['metros']) or 0), round(ret * 100) if ret is not None else None,
                       round(rumo) if rumo is not None else None, float(r['lat']), float(r['lon']), r['highway'], r['piso'], fl,
                       int(num(r['becos']) or 0), q, (r['genero'] or '')[:1], cats, per, num(r['km_costa']), r['meio'], r['lugar'],
                       IG_P[r['k']], IG_C[(cod, r['k'])], cruz, aponta(r, rumo), geo, r['titulo'] or '', V2.get(r['rua_id']) or 0])
    linhas.sort(key=lambda x: norm(x[1]))
    nome = CONC.get(cod, {}).get('nome') or rs[0]['concelho']
    (SAI / f'{cod}.json').write_text(json.dumps({'c': nome, 'cod': cod, 't': terra_de(nome, cod), 'k': CAMPOS, 'p': P, 'r': linhas},
                                                ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    RESUMO[cod] = (nome, linhas, P)
(SAI / 'LEIA.md').write_text('# Ruas de cada concelho\n\nGerado por ferramentas/ruas_pais_site.py (não editar à mão). Um ficheiro por concelho '
                             '(código do concelho), lido por rua/rua.js. Campos em «k». © colaboradores do OpenStreetMap (ODbL); Wikidata (CC0).\n', encoding='utf-8')
print('ficheiros', len(RESUMO))

# índice leve para a página: concelho -> número de ruas (o resto vem do concelhos.js)
idx = {cod: len(v[1]) for cod, v in RESUMO.items()}
(raiz / 'rua').mkdir(exist_ok=True)
(raiz / 'rua' / 'indice.js').write_text('// Gerado por ferramentas/ruas_pais_site.py: número de ruas por concelho (dados/ruas/<código>.json).\n'
                                        'const RUAS_IDX = ' + json.dumps(idx, separators=(',', ':')) + ';\n', encoding='utf-8')

ST = json.load(open(EST / 'estatisticas.json', encoding='utf-8'))
RC = {}
with open(EST / 'resumo_concelhos.csv', encoding='utf-8') as fh:
    for r in csv.DictReader(fh): RC[nk(r['concelho'])] = r


FECHADAS = {'Praça', 'Largo', 'Rotunda', 'Praceta', 'Pátio', 'Rossio', 'Adro', 'Terreiro'}


def aberta(x):  # para «reta» e «torta» só contam ruas com princípio e fim
    return x[4] is not None and x[4] >= 12 and x[2] not in FECHADAS and not re.search(r'área de serviço|rotunda|parque', x[1], re.I)


def pc(v):
    return str(v).replace('.', ',')


def lig(cod, n, pre):
    return f'{pre}rua/#{cod}-{n}'


def onde(cod, k):
    ids = ID.get((cod, k))
    return ids[0] if ids else None


ESTILO = '''<style>
main{max-width:860px}
.resumo{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:14px 0}
.resumo div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 12px;text-align:center;font-size:14px;color:var(--mut)}
.resumo b{display:block;font:600 24px/1.1 Fraunces,serif;color:var(--acc)}
.it{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:10px 0}
.it h3{margin:0 0 6px;font:600 19px/1.3 Fraunces,serif}.it p{margin:6px 0}
ol.top{padding-left:22px;margin:6px 0}ol.top li{margin:4px 0}
.procura{display:flex;gap:8px;margin:12px 0}.procura input{flex:1;min-width:0;font:inherit;font-size:16px;padding:11px 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.procura button{font:inherit;padding:10px 16px;border-radius:999px;border:0;background:var(--acc);color:#fff}
.rosa{display:block;margin:6px auto;max-width:220px}
</style>'''


def rosa_svg(rumos, tam=200):
    b = [0.0] * 18
    for ru, m in rumos:
        b[int(ru % 180 // 10)] += m
    mx = max(b) or 1
    c, R0 = tam / 2, tam / 2 - 18
    pa = []
    for i, v in enumerate(b):
        for off in (0, 180):
            a1, a2 = math.radians(i * 10 + off), math.radians(i * 10 + 10 + off)
            rr = R0 * math.sqrt(v / mx)
            pa.append(f'M{c},{c}L{c + rr * math.sin(a1):.1f},{c - rr * math.cos(a1):.1f}A{rr:.1f},{rr:.1f} 0 0 1 {c + rr * math.sin(a2):.1f},{c - rr * math.cos(a2):.1f}Z')
    return (f'<svg class="rosa" viewBox="0 0 {tam} {tam}" role="img" aria-label="Para onde apontam as ruas"><circle cx="{c}" cy="{c}" r="{R0}" fill="none" stroke="currentColor" opacity=".2"/>'
            f'<path d="{"".join(pa)}" fill="var(--acc)" opacity=".85"/><text x="{c}" y="11" text-anchor="middle" font-size="11" fill="currentColor">N</text>'
            f'<text x="{tam - 6}" y="{c + 4}" text-anchor="end" font-size="11" fill="currentColor">E</text><text x="{c}" y="{tam - 2}" text-anchor="middle" font-size="11" fill="currentColor">S</text>'
            f'<text x="6" y="{c + 4}" font-size="11" fill="currentColor">O</text></svg>')


def escrever(rel, titulo, desc, corpo, pre, migalhas=None, indexar=True):
    d = raiz / rel
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(pagina(pre, titulo, desc, ESTILO + corpo, rel + '/', migalhas=migalhas, indexar=indexar), encoding='utf-8')


def procura_html(pre, cod=''):
    return (f'<form class="procura" action="{pre}rua/" onsubmit="location.href=this.action+\'?q=\'+encodeURIComponent(this.q.value)+\'{("&c=" + cod) if cod else ""}\';return false">'
            f'<input name="q" type="search" placeholder="Escreve o nome da tua rua…" aria-label="Nome da rua" autocomplete="off"><button>Procurar</button></form>')


# ---------- «As ruas de <concelho>» ----------
AZV = 58.8
def sol(lat, rumo, ret, m):
    if rumo is None or ret is None or ret < 97 or m < 200: return None
    az = lambda d: math.degrees(math.acos(math.sin(math.radians(d)) / math.cos(math.radians(lat))))
    v, i = az(23.44), az(-23.44)
    if abs(rumo % 180 - v) <= 1.5: return 'verao'
    if abs(rumo % 180 - i) <= 1.5: return 'inverno'
    return None


# 2.ª volta: o que entra nas listas («ruas a sério», sem trilhos nem estradas espanholas da fronteira)
URB = {'Rua', 'Travessa', 'Calçada', 'Largo', 'Avenida', 'Beco', 'Praça', 'Ladeira', 'Rampa', 'Praceta', 'Alameda', 'Quelha', 'Viela', 'Subida', 'Calçadinha', 'Escadinhas'}
TRILHO = {'path', 'footway', 'track', 'cycleway', 'steps', 'bridleway'}
def urb(x): return x[2] in URB and x[8] not in TRILHO
def vv(x, k, d=None): return x[25].get(k, d) if x[25] else d
def vida(x, *ks): vi = vv(x, 'vi') or {}; return sum(vi.get(k, 0) for k in ks)
LOJAS, CAFES = ('loja', 'mercearia', 'padaria'), ('cafe', 'bar', 'restaurante')
def dec(v): return f'{v:.1f}'.replace('.', ',').replace(',0', '')


def bloco_v2(cod, L, pre):
    if not V2: return ''
    o = []
    D = sorted(vv(x, 'd') for x in L if vv(x, 'd') is not None)
    if len(D) >= 20:
        med = D[len(D) // 2]; pm = V2S['relevo']['declive_med']
        ing = sorted([x for x in L if urb(x) and aberta(x) and x[3] >= 100 and vv(x, 'd') is not None and vv(x, 'd') < 40], key=lambda x: -vv(x, 'd'))[:3]
        al = [vv(x, 'a') for x in L if vv(x, 'a')]
        lo_, hi_ = min(a[0] for a in al), max(a[1] for a in al)
        ig = sorted([x for x in L if vv(x, 'ig') and urb(x) and x[3] >= 100], key=lambda x: -(vv(x, 'a')[1] - vv(x, 'a')[0]))[:3]
        o.append('<div class="it"><h3>Subir e descer</h3><p>' +
                 f'Uma rua típica de {e(RESUMO[cod][0])} sobe ou desce {dec(med)} metros em cada 100 (no país, {dec(pm)}): '
                 + ('terra de ladeiras.' if med >= pm * 1.6 else 'terra plana.' if med <= pm * 0.5 else 'perto do normal.')
                 + f' As ruas vão dos {mil(lo_)} aos {mil(hi_)} metros de altitude.</p>'
                 + ('<ul>' + ''.join(f'<li><span>Íngreme:</span> <a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>, {dec(vv(x, "d"))} % em {x[3]} m</li>' for x in ing)
                    + ''.join(f'<li><span>Sobe para a igreja:</span> <a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>, {vv(x, "a")[1] - vv(x, "a")[0]} m de subida</li>' for x in ig[:2]) + '</ul>' if ing else '')
                 + '</div>')
    t = sum((vv(x, 'c') or [0, 0])[1] for x in L); xx = sum((vv(x, 'c') or [0, 0, 0])[2] for x in L)
    Q = sorted(vv(x, 'q') for x in L if vv(x, 'q'))
    if t + xx >= 30:
        pc_ = round(100 * xx / (t + xx)); pp = V2S['forma']['pct_cruz_pais']
        lig_ = sorted([x for x in L if urb(x) and vv(x, 'c')], key=lambda x: -vv(x, 'c')[0])[:3]
        o.append('<div class="it"><h3>A forma da terra</h3><p>' + f'Em cada 100 esquinas, {pc_} são em cruz e as outras em T (no país, {pp} em cruz). '
                 + ('Muitas cruzes querem dizer ruas traçadas a régua, em quadrícula.' if pc_ >= pp * 1.6 else 'Poucas cruzes: as ruas foram nascendo umas das outras, ao sabor do terreno.' if pc_ <= pp * 0.6 else '')
                 + (f' Entre duas esquinas há tipicamente {Q[len(Q) // 2]} m (no país, {V2S["forma"]["quarteirao_med"]} m).' if len(Q) >= 20 else '') + '</p>'
                 + ('<p>Mais esquinas: ' + ', '.join(f'<a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> ({vv(x, "c")[0]})' for x in lig_) + '.</p>' if lig_ else '') + '</div>')
    vi = []
    for tit, ks in (('Mais lojas', LOJAS), ('Mais cafés e restaurantes', CAFES), ('Mais árvores', ('arvore',)), ('Mais bancos para sentar', ('banco_jardim',))):
        L2 = sorted([x for x in L if vida(x, *ks)], key=lambda x: -vida(x, *ks))[:3]
        if L2 and vida(L2[0], *ks) >= 3: vi.append(f'<li>{tit}: ' + ', '.join(f'<a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> ({vida(x, *ks)})' for x in L2) + '</li>')
    mo = sorted([x for x in L if vv(x, 'mo')], key=lambda x: -vv(x, 'mo'))[:3]
    if mo and vv(mo[0], 'mo') >= 2: vi.append('<li>Mais monumentos à porta: ' + ', '.join(f'<a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> ({vv(x, "mo")})' for x in mo) + '</li>')
    if vi: o.append('<div class="it"><h3>A vida na rua</h3><ul>' + ''.join(vi) + '</ul><p class="note">Contado a menos de 25 m da rua, no OpenStreetMap: onde o mapa está incompleto, a conta fica curta.</p></div>')
    na = [x for x in L if vv(x, 'na')]
    if na:
        o.append('<div class="it"><h3>Já se chamaram de outra maneira</h3><ul>' + ''.join(
            f'<li><b>{" e ".join("«" + e(a) + "»" for a in vv(x, "na")[:2])}</b>: hoje <a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>{f" (desde {vv(x, 'an')})" if vv(x, "an") else ""}</li>'
            for x in sorted(na, key=lambda x: -x[3])[:8]) + '</ul>' + (f'<p class="note">E mais {len(na) - 8}.</p>' if len(na) > 8 else '') + '</div>')
    return ''.join(o)


MENSAGEM_CONC = {}
pags_conc = []
for cod, (nome, L, P) in sorted(RESUMO.items(), key=lambda x: norm(x[1][0])):
    t = terra_de(nome, cod)
    if not t: continue
    pre = '../../../'
    rc = RC.get(nk(nome), {})
    km = sum(x[3] for x in L) / 1000
    mulheres = sum(1 for x in L if x[13] == 'f')
    homens = sum(1 for x in L if x[13] == 'm')
    pq = Counter(x[12] for x in L if x[12])
    comuns = Counter(x[1] for x in L).most_common(8)
    longas = sorted([x for x in L if x[2] not in ('Estrada', 'Estrada nacional', 'Estrada municipal', 'Estrada regional', 'Outro')], key=lambda x: -x[3])[:5]
    retas = sorted([x for x in L if aberta(x) and x[3] >= 300], key=lambda x: (-x[4], -x[3]))[:3]
    tortas = sorted([x for x in L if aberta(x) and x[3] >= 300], key=lambda x: x[4])[:3]
    agua = [x for x in L if x[10] & 6][:8]
    sois = [(x, sol(x[6], x[5], x[4], x[3])) for x in L]
    sois = [(x, s) for x, s in sois if s]
    apont, _v = [], set()
    for x in sorted([x for x in L if x[22] and x[22][2] <= 10 and x[3] >= 150], key=lambda x: -x[22][1]):
        if x[1] not in _v: _v.add(x[1]); apont.append(x)
    apont = apont[:6]
    becos = sum(1 for x in L if x[11])
    mf = [x for x in L if x[13] == 'f' and x[12]]
    MENSAGEM_CONC[cod] = {'nome': nome, 'cod': cod, 'slug': t, 'ruas': len(L), 'km': round(km), 'mulheres': mulheres, 'homens': homens}
    o = [f'<h2>As ruas de {e(nome)}</h2><p class="lead">{mil(len(L))} ruas, largos, travessas e caminhos com nome, {mil(round(km))} km ao todo. '
         f'O que os nomes contam e o que a forma mostra, rua a rua.</p>', procura_html(pre, cod),
         f'<p class="note">Escolhe uma rua para ver o cartão completo: quem lhe deu o nome, para onde aponta, se o sol nasce ao fundo dela, com quem se cruza.</p>',
         '<div class="resumo">' + f'<div><b>{mil(len(L))}</b>ruas com nome</div><div><b>{mil(round(km))}</b>km de ruas</div>'
         + (f'<div><b>{pc(rc.get("pct_pessoas", ""))} %</b>têm nome de pessoa</div>' if rc else '')
         + (f'<div><b>{mulheres}</b>com nome de mulher</div>' if mulheres else '')
         + (f'<div><b>{pc(rc.get("pct_becos", ""))} %</b>acabam num beco</div>' if rc else '') + '</div>']
    if comuns:
        o.append('<div class="it"><h3>Os nomes que mais se repetem</h3><ol class="top">' + ''.join(
            f'<li><a href="{lig(cod, next(y[0] for y in L if y[1] == n), pre)}">{e(n)}</a>{f" · {c} vezes" if c > 1 else ""}</li>' for n, c in comuns if c > 1 or comuns[0][1] == 1) + '</ol>'
            + (f'<p class="note">Há {mil(IG_P[nk(comuns[0][0])])} «{e(comuns[0][0])}» no país.</p>' if IG_P[nk(comuns[0][0])] > 1 else '') + '</div>')
    if pq:
        top = pq.most_common(8)
        o.append('<div class="it"><h3>Quem dá nome às ruas</h3><ol class="top">' + ''.join(
            f'<li><b>{e(P[q][0])}</b>{(" · " + e(P[q][1])) if P[q][1] else ""}{f" · {c} ruas" if c > 1 else ""}</li>' for q, c in top) + '</ol>'
            + (f'<p>Mulheres: {mulheres} ruas, homens: {homens}. ' + (f'Entre elas: ' + ', '.join(f'<a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>' for x in mf[:6]) + '.' if mf else '') + '</p>' if mulheres + homens else '')
            + '</div>')
    o.append('<div class="it"><h3>Para onde apontam as ruas</h3>' + rosa_svg([(x[5], x[3]) for x in L if x[5] is not None]) +
             '<p class="note">Cada pétala soma os metros de rua que seguem nessa direção. Uma rosa em cruz é traçado em grelha; uma rosa redonda é terra de ruas que seguem o terreno.</p></div>')
    if longas or retas:
        o.append('<div class="it"><h3>A mais comprida, a mais reta, a mais torta</h3><ul>'
                 + ''.join(f'<li>Comprida: <a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>, {x[3] / 1000:.1f} km'.replace('.', ',') + '</li>' for x in longas[:2])
                 + ''.join(f'<li>Reta: <a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> ({x[3]} m quase sem curvas)</li>' for x in retas[:1])
                 + ''.join(f'<li>Torta: <a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> (anda {x[3]} m para avançar {round(x[3] * x[4] / 100)} m)</li>' for x in tortas[:1]) + '</ul></div>')
    if sois:
        o.append('<div class="it"><h3>O sol ao fundo da rua</h3><p>Ruas retas onde o sol nasce ou se põe mesmo ao fundo num dos solstícios:</p><ul>' + ''.join(
            f'<li><a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>: ' + ('nasce ao fundo a 21 de junho e põe-se ao fundo, do outro lado, a 21 de dezembro' if s == 'verao' else 'nasce ao fundo a 21 de dezembro e põe-se ao fundo, do outro lado, a 21 de junho') + '</li>' for x, s in sois[:6]) + '</ul></div>')
    if agua:
        o.append('<div class="it"><h3>Ruas que acabam na água</h3><p>' + ', '.join(f'<a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> ({"no mar" if x[10] & 2 else "no rio"})' for x in agua) + '.</p></div>')
    if apont:
        o.append('<div class="it"><h3>Ruas que apontam mesmo para a terra do nome</h3><ul>' + ''.join(
            f'<li><a href="{lig(cod, x[0], pre)}">{e(x[1])}</a> aponta para {e(x[22][0])}, a {x[22][1]} km, com {x[22][2]}° de desvio</li>' for x in apont) + '</ul></div>')
    o.append(bloco_v2(cod, L, pre))
    if rc:
        o.append(f'<div class="it"><h3>{e(nome)} e o país</h3><ul>'
                 f'<li>{pc(rc["pct_santos"])} % das ruas têm nome de santo (no país, 5 %).</li>'
                 f'<li>{pc(rc["pct_abril"])} % lembram o 25 de Abril e a democracia, {pc(rc["pct_republica"])} % a República, {pc(rc["pct_estado_novo"])} % o Estado Novo.</li>'
                 f'<li>{pc(rc["pct_travessa"])} % são travessas, {pc(rc["pct_largo"])} % largos, {pc(rc["pct_avenida"])} % avenidas.</li>'
                 f'<li>Entre as ruas com nome de pessoa, {pc(rc["pct_mulheres_entre_pessoas"])} % têm nome de mulher (no país, 8 %).</li>'
                 f'<li>{pc(rc["ruas_por_1000_hab"])} ruas por cada mil habitantes.</li></ul></div>')
    o.append(f'<p><a class="btn" href="{pre}rua/?c={cod}">Procurar uma rua de {e(nome)}</a> · <a href="{pre}terras/{t}/">O que ver em {e(nome)}</a> · <a href="{pre}rua/mais/">A rua mais… do país</a> · <a href="{pre}rua/estudo/">O estudo das ruas</a></p>')
    o.append('<p class="note">Ruas, forma e chão: © colaboradores do OpenStreetMap (ODbL). Pessoas: Wikidata (CC0). O que o mapa ainda não tem, não conta: se faltar uma rua, ela pode ser acrescentada no OpenStreetMap.</p>')
    escrever(f'terras/{t}/ruas', f'As ruas de {nome}', f'As {mil(len(L))} ruas de {nome}: os nomes que se repetem, quem lhes dá nome, para onde apontam, a mais comprida e o sol ao fundo da rua.',
             ''.join(o), pre, migalhas=[('Terras', 'terras/'), (nome, f'terras/{t}/'), ('As ruas', f'terras/{t}/ruas/')])
    pags_conc.append(f'terras/{t}/ruas/')
json.dump(MENSAGEM_CONC, open(SAI / 'concelhos.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('páginas de concelho', len(pags_conc))

# ---------- «A rua mais… do país» ----------
pre = '../../'
TUDO = [(cod, x) for cod, (_, L, _) in RESUMO.items() for x in L]
NOME = {cod: v[0] for cod, v in RESUMO.items()}


def li(cod, x, extra=''):
    return f'<li><a href="{lig(cod, x[0], pre)}">{e(x[1])}</a>, {e(NOME[cod])}{extra}</li>'


ruas_a = [(c, x) for c, x in TUDO if x[2] not in ('Estrada', 'Estrada nacional', 'Estrada municipal', 'Estrada regional', 'Outro', 'Ponte', 'Rotunda')]
blocos = []
blocos.append(('A mais comprida', 'Só ruas, avenidas, travessas e caminhos (sem estradas).',
               ''.join(li(c, x, f' · {x[3] / 1000:.1f} km'.replace('.', ',')) for c, x in sorted(ruas_a, key=lambda y: -y[1][3])[:10])))
blocos.append(('A mais curta', 'Com nome e tudo, mas cabem numa sala.',
               ''.join(li(c, x, f' · {x[3]} m') for c, x in sorted([y for y in ruas_a if y[1][3] >= 5], key=lambda y: y[1][3])[:10])))
blocos.append(('A mais reta', 'Mais de 1 km sem se desviar.',
               ''.join(li(c, x, f' · {x[3] / 1000:.1f} km'.replace('.', ',')) for c, x in sorted([y for y in ruas_a if aberta(y[1]) and y[1][3] >= 1000], key=lambda y: (-y[1][4], -y[1][3]))[:10])))
blocos.append(('A mais torta', 'Anda muito para avançar pouco.',
               ''.join(li(c, x, f' · anda {x[3]} m para avançar {round(x[3] * x[4] / 100)} m') for c, x in sorted([y for y in ruas_a if aberta(y[1]) and y[1][3] >= 600], key=lambda y: y[1][4])[:10])))
nl = sorted(TUDO, key=lambda y: -len(y[1][1]))
blocos.append(('O nome mais comprido', '', ''.join(li(c, x, f' · {len(x[1])} letras') for c, x in [y for y in nl if not re.search(r' - |sentido|área de serviço', y[1][1], re.I)][:8])))
blocos.append(('O nome mais repetido', 'Quantas vezes o mesmo nome aparece no país.',
               ''.join(f'<li>{e(n)} · {mil(c)} vezes</li>' for n, c in list(ST['nomes_mais_comuns'].items())[:12])))
blocos.append(('Quem tem mais ruas', 'As pessoas com mais ruas no país.',
               ''.join(f'<li><b>{e(p["nome"])}</b> · {mil(p["ruas"])} ruas em {p["concelhos"]} concelhos{(" · " + e(p["desc"])) if p.get("desc") else ""}</li>' for p in ST['pessoas_mais_homenageadas'][:12])))
blocos.append(('A pessoa mais espalhada', 'De uma ponta à outra do país.',
               ''.join(f'<li><b>{e(p["nome"])}</b> · de {e(p["de"])} a {e(p["a"])}, {mil(p["km"])} km</li>' for p in ST['pessoa_mais_espalhada'][:6])))
sv = [(c, x) for c, x in TUDO if sol(x[6], x[5], x[4], x[3]) == 'verao']
si = [(c, x) for c, x in TUDO if sol(x[6], x[5], x[4], x[3]) == 'inverno']
blocos.append(('O sol ao fundo da rua', f'Há {mil(len(sv))} ruas retas onde o sol nasce ao fundo no dia mais comprido do ano (21 de junho) e se põe ao fundo, do outro lado, no mais curto (21 de dezembro). Ao contrário, só {len(si)}. As mais compridas:',
               ''.join(li(c, x, f' · {x[3]} m') for c, x in sorted(sv, key=lambda y: -y[1][3])[:8]) + '</ol><p class="note">E as do solstício de inverno:</p><ol class="top">'
               + ''.join(li(c, x, f' · {x[3]} m') for c, x in sorted(si, key=lambda y: -y[1][3])[:8])))
ap = [(c, x) for c, x in TUDO if x[22] and x[22][1] >= 50 and x[3] >= 300]
blocos.append(('Aponta mesmo para a terra do nome', 'A «Estrada de X» que, ao fim de tantos quilómetros, ainda aponta para X.',
               ''.join(li(c, x, f' · aponta para {e(x[22][0])}, a {x[22][1]} km, com {x[22][2]}° de desvio') for c, x in sorted(ap, key=lambda y: y[1][22][2])[:10])))
ac = [(c, x) for c, x in TUDO if x[22] and x[22][1] < 40 and x[3] >= 300]
blocos.append(('Ao contrário', 'Chama-se «de X», mas vira as costas a X.',
               ''.join(li(c, x, f' · {e(x[22][0])} fica a {x[22][1]} km, quase de lado') for c, x in sorted(ac, key=lambda y: -y[1][22][2])[:8])))
cc = ST.get('cruzamentos_curiosos', {})
blocos.append(('Encontros improváveis', 'Esquinas onde os nomes não se dariam bem.',
               ''.join(f'<li><b>{e(k)}</b> · {v["vezes"]} esquinas, como {e(v["exemplos"][0])}</li>' for k, v in cc.items() if v.get('exemplos'))))
if V2S:
    def liv(d, extra=''):
        c_, n_ = d['id'].split('-')
        return f'<li><a href="{lig(c_, int(n_), pre)}">{e(d["nome"])}</a>, {e(d["concelho"])}{extra}</li>'
    RL, FO, DI, NO, FA, VI = (V2S[k] for k in ('relevo', 'forma', 'distancia', 'nomes', 'fama', 'vida'))
    blocos.append(('A mais íngreme', 'Ruas com pelo menos 150 m, medidas no mapa de altitudes Copernicus (estimativa: em ruas estreitas os prédios podem enganar).',
                   ''.join(liv(d, f' · {dec(d["v"])} % ({d["desnivel"]} m de subida em {d["metros"]} m)') for d in RL['mais_ingremes'][:10])
                   + '</ol><p class="note">Nas ilhas:</p><ol class="top">' + ''.join(liv(d, f' · {dec(d["v"])} %') for d in RL['mais_ingremes_ilhas'][:5])))
    blocos.append(('A que mais sobe', 'Da ponta mais baixa à mais alta.', ''.join(liv(d, f' · {mil(d["v"])} m, dos {mil(d["alt_min"])} aos {mil(d["alt_max"])} m') for d in RL['maior_desnivel'][:8])))
    blocos.append(('A mais alta', 'As ruas com nome mais perto do céu.', ''.join(liv(d, f' · {mil(d["v"])} m de altitude') for d in RL['mais_altas'][:8])))
    blocos.append(('Sobe para a igreja', f'{mil(RL["sobe_igreja"])} ruas têm uma igreja ou capela lá em cima, na ponta mais alta. As maiores subidas:',
                   ''.join(liv(d, f' · {mil(d["v"])} m') for d in RL['sobe_igreja_ex'][:8])))
    blocos.append(('A que tem mais esquinas', 'Ruas que se cruzam com mais ruas.', ''.join(liv(d, f' · {d["v"]} cruzamentos') for d in FO['mais_cruzamentos'][:8])))
    blocos.append(('A mais sozinha', 'A rua com nome mais longe de outra rua com nome.', ''.join(liv(d, f' · {dec(d["v"])} km até à vizinha') for d in DI['mais_isoladas'][:8])))
    if VI.get('mais_lojas'):
        blocos.append(('A que tem mais lojas', '', ''.join(liv(d, f' · {d["v"]}') for d in VI['mais_lojas'][:8])))
        blocos.append(('A que tem mais cafés e restaurantes', '', ''.join(liv(d, f' · {d["v"]}') for d in VI['mais_cafes'][:8])))
        blocos.append(('A que tem mais árvores', 'Árvores marcadas uma a uma no mapa.', ''.join(liv(d, f' · {mil(d["v"])} árvores') for d in VI['mais_arvores'][:8])))
    blocos.append(('A que tem mais monumentos à porta', 'Locais do De Caminho a menos de 40 m.', ''.join(liv(d, f' · {d["v"]}') for d in VI['mais_monumentos'][:8])))
    if FA.get('esquecidos'):
        blocos.append(('Famosos com poucas ruas', 'Muito lidos na Wikipédia num ano, mas com uma, duas ou três ruas no país.',
                       ''.join(f'<li><b>{e(p["nome"])}</b> · {mil(p["visitas"])} visitas, {p["ruas"]} rua{"s" if p["ruas"] > 1 else ""}</li>' for p in FA['esquecidos'][:8])))
        blocos.append(('Muitas ruas, pouca fama', 'Com 15 ruas ou mais, mas pouco lidos hoje.',
                       ''.join(f'<li><b>{e(p["nome"])}</b> · {p["ruas"]} ruas, {mil(p["visitas"])} visitas num ano</li>' for p in FA['ruas_a_mais'][:8])))
    blocos.append(('Já se chamou…', 'Ruas que mudaram de nome (Lisboa e o que o mapa sabe).',
                   ''.join(liv(d, f' · antes {e(d["antes"].split(" | ")[0])}' + (f' (até {d["ano"]})' if d.get('ano') else '')) for d in NO['exemplos'][:10])))
o = ['<nav class="rtabs" aria-label="Ruas"><a href="../../rua/">A tua rua</a><a href="../../ruas/">Com história</a><a href="../../rua/mais/" aria-current="page">A rua mais…</a><a href="../../rua/estudo/">O estudo</a></nav><h2>A rua mais… do país</h2><p class="lead">226 mil ruas de Portugal medidas uma a uma: a mais comprida, a mais reta, a mais torta, '
     'o nome que mais se repete, quem tem mais ruas e onde o sol nasce mesmo ao fundo da rua.</p>', procura_html(pre)]
for t_, s_, h_ in blocos:
    if h_: o.append(f'<div class="it"><h3>{e(t_)}</h3>' + (f'<p>{e(s_)}</p>' if s_ else '') + f'<ol class="top">{h_}</ol></div>')
if V2S: o.append(f'<p><a class="btn" href="{pre}rua/estudo/">O estudo todo: as ruas de Portugal em números</a></p>')
o.append('<p class="note">Medidas feitas sobre o OpenStreetMap (ODbL), que ainda não tem todas as ruas e às vezes junta ou corta troços: são as do mapa, não as do cadastro. '
         'Pessoas: Wikidata (CC0). Sol: sem contar com montes e prédios, num dia limpo.</p>')
escrever('rua/mais', 'A rua mais… do país', 'A rua mais comprida, a mais reta, a mais torta, o nome mais repetido e as ruas onde o sol nasce ao fundo: as 226 mil ruas de Portugal medidas.', ''.join(o), pre)

# ---------- páginas fixas das ruas com história ----------
s = (raiz / 'ruas.js').read_text(encoding='utf-8')
RH = json.loads(s[s.index('{'):s.rindex('}') + 1])
TIPOS_RUA = {'ja-nao-existe': 'O que já não existe', 'nome': 'O nome', 'viveu': 'Quem viveu aqui', 'aconteceu': 'Aqui aconteceu',
             'oficio': 'Ofícios', 'lenda': 'Lenda', 'filme': 'Filmes', 'livro': 'Livros'}
pags_rua, LIGA = [], {}
vistos = set()
for r in RH['r']:
    cid = RH['c'][r[1]]
    cod = CCOD.get(nk(cid))
    k = nk(r[0])
    rid = None
    if cod and (cod, k) in ID:
        cands = [x for x in RESUMO[cod][1] if nk(x[1]) == k]
        try:
            pla, plo = r[5][0][0]
            cands.sort(key=lambda x: (x[6] - pla) ** 2 + (x[7] - plo) ** 2)
        except (IndexError, TypeError):
            pass
        rid = cands[0] if cands else None
    sl = f'{slug(cid)}/{slug(r[0])}'
    if sl in vistos: continue
    vistos.add(sl)
    pre = '../../../'
    tg = ''.join(f'<span class="tg">{e(TIPOS_RUA[t])}</span> ' for t in (r[4] or '').split() if t in TIPOS_RUA)
    o = [f'<h2>{e(r[0])}</h2><p class="lead">{e(cid)}</p>', tg, f'<div class="it">' + ''.join(f'<p>{e(p)}</p>' for p in r[3].split('\n\n')) + '</div>']
    if rid:
        x = rid
        P = RESUMO[cod][2]
        bits = []
        if x[3]: bits.append(f'Tem {x[3]} m' + (f' e segue de {e(eixo)}' if (eixo := {0: 'norte para sul', 1: 'nordeste para sudoeste', 2: 'leste para oeste', 3: 'sudeste para noroeste'}.get(round((x[5] or 0) / 45) % 4) if x[5] is not None else None) else '') + '.')
        if x[12] and x[12] in P: bits.append(f'O nome lembra {e(P[x[12]][0])}{(", " + e(P[x[12]][1])) if P[x[12]][1] else ""}.')
        if x[19] > 1: bits.append(f'Há {mil(x[19])} ruas com este nome no país.')
        if x[21]: bits.append('Cruza com ' + ', '.join(e(c) for c in x[21][:6]) + ('…' if len(x[21]) > 6 else '') + '.')
        sv_ = sol(x[6], x[5], x[4], x[3])
        if sv_: bits.append('O sol nasce mesmo ao fundo da rua num dos solstícios.')
        o.append('<div class="it"><h3>Outras formas de a ler</h3><p>' + ' '.join(bits) + f'</p><p><a class="btn" href="{pre}rua/#{cod}-{x[0]}">Ver o cartão completo</a></p></div>')
    pt = None
    try: pt = r[5][0][0]
    except (IndexError, TypeError): pass
    lk = [f'<a href="{pre}ruas/#{slug(cid)}">Mais ruas com história em {e(cid)}</a>']
    if pt: lk.insert(0, f'<a href="{pre}#ponto={pt[0]:.5f},{pt[1]:.5f},{e(r[0])}">Ver no mapa</a>')
    t = TERRAS.get(nk(cid))
    if t and (raiz / f'terras/{t}/ruas/index.html').exists(): lk.append(f'<a href="{pre}terras/{t}/ruas/">As ruas de {e(cid)}</a>')
    o.append('<p>' + ' · '.join(lk) + '</p>')
    o.append('<p class="note">Texto próprio (CC BY 4.0), alguns escritos a partir da Wikidata (CC0); traçado e medidas © colaboradores do OpenStreetMap (ODbL).</p>')
    desc = re.sub(r'\s+', ' ', r[3])[:155]
    escrever(f'ruas/{sl}', f'{r[0]}, {cid}', desc, ''.join(o), pre, migalhas=[('Ruas com história', 'ruas/'), (cid, f'ruas/#{slug(cid)}'), (r[0], f'ruas/{sl}/')])
    pags_rua.append(f'ruas/{sl}/')
    LIGA[f'{r[1]}|{r[0]}'] = sl
json.dump(LIGA, open(SAI / 'historia_paginas.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
(SAI / 'paginas.txt').write_text('\n'.join(['rua/', 'rua/mais/'] + pags_conc + pags_rua) + '\n', encoding='utf-8')
print('páginas de ruas com história', len(pags_rua))

# as ruas com história ficam ligadas no cartão (campo «h» do ficheiro do concelho: n -> endereço da página)
H = defaultdict(dict)
for r in RH['r']:
    cid = RH['c'][r[1]]; cod = CCOD.get(nk(cid)); sl = LIGA.get(f'{r[1]}|{r[0]}')
    if not cod or not sl or cod not in RESUMO: continue
    cands = [x for x in RESUMO[cod][1] if nk(x[1]) == nk(r[0])]
    try:
        pla, plo = r[5][0][0]; cands.sort(key=lambda x: (x[6] - pla) ** 2 + (x[7] - plo) ** 2)
    except (IndexError, TypeError): pass
    if cands: H[cod].setdefault(cands[0][0], sl)
for cod, h in H.items():
    f = SAI / f'{cod}.json'; d = json.loads(f.read_text(encoding='utf-8')); d['h'] = h
    f.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# números do país para as comparações do cartão
med = ST.get('comprimento_por_tipo_m', {})
pg = ST['genero']['total']
PAIS = {'med': med, 'pct_mulheres': round(100 * pg['feminino'] / (pg['feminino'] + pg['masculino'])), 'titulos': sum(ST['titulos'].values()),
        'mar': ST['agua']['acabam_no_mar'], 'sol_verao': ST['solsticios']['ruas_verao'], 'sol_inverno': ST['solsticios']['ruas_inverno'], 'total': ST['total']['ruas']}
(raiz / 'rua' / 'indice.js').write_text('// Gerado por ferramentas/ruas_pais_site.py: número de ruas por concelho (dados/ruas/<código>.json) e números do país.\n'
                                        'const RUAS_IDX = ' + json.dumps(idx, separators=(',', ':')) + ';\nconst RUAS_PAIS = ' + json.dumps(PAIS, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')

# ---------- a página «A tua rua» ----------
UI = '''<style>
main{max-width:760px}
.rua-busca{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px;margin:12px 0;position:relative}
.rua-busca label{display:block;font-size:13px;color:var(--mut);margin:8px 0 4px}
.rua-busca input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:11px 14px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
#ronde{font:inherit;font-weight:600;padding:11px 16px;border-radius:999px;border:0;background:var(--acc);color:#fff;width:100%}
#rest{font-size:14px;color:var(--mut);margin:8px 2px 0;min-height:1.2em}
#rsug{margin-top:8px;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--bg)}
#rsug button{display:flex;justify-content:space-between;gap:10px;width:100%;text-align:left;font:inherit;padding:10px 12px;border:0;border-bottom:1px solid var(--line);background:none;color:var(--ink)}
#rsug button small{color:var(--mut);white-space:nowrap}
.rua-c{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;margin:14px 0}
.rua-c h2{margin:2px 0 8px;font:600 26px/1.2 Fraunces,serif}.rua-tipo{margin:0;color:var(--mut);font-size:14px}
.rua-c h3{font:600 17px/1.3 Fraunces,serif;margin:14px 0 4px;color:var(--acc)}.rua-c section p{margin:5px 0}
.rua-des{display:block;width:100%;max-width:420px;height:auto;margin:6px auto;color:var(--ink)}
.rua-hist{background:var(--bg);border-radius:12px;padding:8px 12px}
.rua-acoes{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 6px}
.rua-acoes .b1,.rua-acoes .b2{font:inherit;font-size:15px;padding:9px 14px;border-radius:999px;text-decoration:none;cursor:pointer}
.rua-acoes .b1{background:var(--acc);color:#fff;border:0}.rua-acoes .b2{background:none;color:var(--ink);border:1px solid var(--line)}
</style>'''
corpo = (UI + '<nav class="rtabs" aria-label="Ruas"><a href="../rua/" aria-current="page">A tua rua</a><a href="../ruas/">Com história</a><a href="../rua/mais/">A rua mais…</a><a href="../rua/estudo/">O estudo</a></nav><h2>A tua rua</h2><p class="lead">Todas as ruas do país, lidas de outra maneira: quem lhes deu o nome, para onde apontam, '
         'se o sol nasce ao fundo delas, com quem se cruzam e quantas há iguais.</p>'
         '<div class="rua-busca"><button type="button" id="ronde">📍 Onde estou</button>'
         '<label for="rc">A terra (concelho)</label><input id="rc" type="search" placeholder="Por exemplo: Viseu" autocomplete="off">'
         '<label for="rq">A rua</label><input id="rq" type="search" placeholder="Por exemplo: Rua da Fonte" autocomplete="off">'
         '<div id="rsug" hidden></div><p id="rest" aria-live="polite"></p></div><div id="rcartao"></div>'
         f'<p class="note">{mil(ST["total"]["ruas"])} ruas em {len(RESUMO)} concelhos. A tua localização fica neste aparelho: serve só para encontrar a rua. '
         '<a href="mais/">A rua mais… do país</a> · <a href="estudo/">O estudo todo</a> · <a href="../ruas/">Ruas com história</a></p>'
         '<noscript><p>Esta página precisa de JavaScript para procurar as ruas.</p></noscript>'
         '<script src="../concelhos.js"></script><script src="indice.js"></script><script src="rua.js"></script>')
(raiz / 'rua' / 'index.html').write_text(pagina('../', 'A tua rua', 'Procura a tua rua e lê-a de outra maneira: quem lhe deu o nome, para onde aponta, '
                                                'se o sol nasce ao fundo dela e quantas há iguais no país.', corpo, 'rua/'), encoding='utf-8')
print('rua/ feito')

# ---------- o estudo todo: rua/estudo/ (2.ª volta, 26 nov 2026) ----------
if V2S:
    D_ = raiz / 'rua' / 'estudo'
    D_.mkdir(parents=True, exist_ok=True)
    (D_ / 'estudo1.json').write_text(json.dumps(ST, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (D_ / 'estudo2.json').write_text(json.dumps(V2S, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    corpo = ('<link rel="stylesheet" href="estudo.css"><nav class="rtabs" aria-label="Ruas"><a href="../../rua/">A tua rua</a><a href="../../ruas/">Com história</a><a href="../../rua/mais/">A rua mais…</a><a href="../../rua/estudo/" aria-current="page">O estudo</a></nav><div class="estudo">'
             '<header class="hero"><h1>As ruas de Portugal</h1><p>Todas as vias com nome do país, do mapa aberto OpenStreetMap: o que dizem os nomes, quem homenageiam, '
             'para onde apontam, onde acabam, de que é feito o chão, quanto sobem, como se cruzam, o que têm à porta e como se chamavam antes.</p>'
             f'<div class="kpis" id="kpis"></div></header>{procura_html("../../")}<div id="main"><p class="nota">A carregar os dados…</p></div>'
             '<footer><p class="note"><b>Como foi feito.</b> Extrato de Portugal do OpenStreetMap (Geofabrik, 26 nov. 2026, © contribuidores do OSM, ODbL). '
             'Troços com o mesmo nome, no mesmo concelho e ligados entre si (ou a menos de 150 m) contam como uma rua. Pessoas: etiqueta name:etymology:wikidata do OSM '
             'e nome igual a uma pessoa da Wikidata (CC0). Épocas fora de Lisboa são aproximações (data da morte do homenageado); as de Lisboa são as dos editais (toponímia da CML, CC0). '
             'Relevo: Copernicus GLO-30 (© DLR/Airbus, distribuído pela ESA, uso livre), um ponto a cada 30 m, medido no princípio, meio e fim de cada troço. '
             'Esquinas: em cada nó onde se tocam ruas com nomes diferentes, conta-se se cada rua passa (dois braços) ou acaba ali (um braço). '
             'Vida na rua: pontos do OSM a menos de 25 m da rua; monumentos: locais do De Caminho a menos de 40 m. Fama: visitas da Wikipédia em português (API Wikimedia) e línguas com artigo (Wikidata). '
             'O mapa aberto não está completo: o que lá não está, não conta.</p>'
             '<p class="note"><a href="../">A tua rua</a> · <a href="../mais/">A rua mais… do país</a> · <a href="../../ruas/">Ruas com história</a></p></footer></div>'
             '<div id="tip" role="tooltip"></div><script src="estudo.js"></script>')
    escrever('rua/estudo', 'As ruas de Portugal: o estudo', 'As 226 mil ruas de Portugal em números: nomes, pessoas, mulheres, regimes, orientação, água, chão, '
             'relevo, esquinas, lojas e árvores, nomes antigos e fama dos homenageados.', corpo, '../../',
             migalhas=[('A tua rua', 'rua/'), ('O estudo', 'rua/estudo/')])
    with open(SAI / 'paginas.txt', 'a', encoding='utf-8') as fh: fh.write('rua/estudo/\n')
    print('rua/estudo/ feito')
