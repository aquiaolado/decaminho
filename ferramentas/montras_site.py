#!/usr/bin/env python3
"""Montras de cada concelho e de cada freguesia (22 nov 2026, pedido do Paulo: «avança com tudo»).

Como a montra das terras do asfeiras, mas com o património: cada câmara e cada junta tem uma página com o que já
se pode visitar, o que falta pôr no mapa e o que mostram as terras vizinhas (um empurrão positivo para completarem).

Dois passos:
 1. python3 ferramentas/montras_site.py ../asfeiras
    Põe cada local da base comum (património, natureza, geologia, praias, miradouros, onde provar…) na freguesia
    atual (CAOP 2025) pelo ponto, com os limites de freguesias.js, junta os sítios por localizar (pedidos às juntas,
    /mnt/project-files/juntas/unidades-por-junta.csv, ou o caminho dado em 2.º argumento) e grava
    dados/montras/montras.json.
 2. python3 ferramentas/paginas_site.py
    Lê esse ficheiro e gera terras/<concelho>/index.html (com a montra do concelho) e
    terras/<concelho>/<freguesia>/index.html (uma por freguesia), e põe-nas no sitemap.

Montra completa (0–100 %): 40 % sítios localizados (no mapa / no mapa + por localizar), 20 % com fotografia,
25 % com texto (história ou «porquê parar»), 15 % com horário. Tom sempre positivo: sem tabelas de últimos.
Os nomes por localizar com cara de erro de leitura (OCR) não aparecem na página: só contam no número.
"""
import csv, json, pathlib, re, sys, unicodedata
from collections import defaultdict

raiz = pathlib.Path(__file__).resolve().parent.parent
SAIDA = raiz / 'dados' / 'montras' / 'montras.json'
CAMARAS = raiz / 'dados' / 'montras' / 'camaras_ligacoes.json'  # cópia de asfeiras comum/camaras_ligacoes.json (23 nov 2026)


_RUAS = None


def _ruas_bloco(sl, conc, pre, e):
    """«As ruas de <concelho>» (26 nov 2026): dados/ruas/concelhos.json, de ferramentas/ruas_pais_site.py."""
    global _RUAS
    if _RUAS is None:
        try: _RUAS = {v['slug']: v for v in json.load(open(raiz / 'dados' / 'ruas' / 'concelhos.json', encoding='utf-8')).values()}
        except (OSError, ValueError): _RUAS = {}
    v = _RUAS.get(sl)
    if not v: return ''
    return (f'<h3>As ruas de {e(conc)}</h3><p>{v["ruas"]:,} ruas com nome, {v["km"]:,} km. Quem lhes dá o nome, para onde apontam, '.replace(',', ' ') +
            f'a mais comprida e as ruas onde o sol nasce mesmo ao fundo.</p><p><a class="btn sec" href="{pre}terras/{sl}/ruas/">As ruas de {e(conc)}</a> '
            f'<a class="btn sec" href="{pre}rua/?c={v["cod"]}">Procurar a tua rua</a></p>')


def copiar_camaras(asf):
    """Ligações oficiais das câmaras (turismo, agenda, webcams), recolhidas no portátil por
    asfeiras ferramentas/decaminho_ligacoes_camaras.py. Só endereços: nenhum texto copiado."""
    f = asf / 'comum' / 'camaras_ligacoes.json'
    if f.exists():
        CAMARAS.parent.mkdir(parents=True, exist_ok=True)
        CAMARAS.write_text(f.read_text(encoding='utf-8'), encoding='utf-8')
        print('ligações das câmaras:', len(json.loads(f.read_text(encoding='utf-8'))['concelhos']), 'concelhos')


TURISMO = raiz / 'dados' / 'montras' / 'turismo_oficial.json'  # de asfeiras comum/propostas_oficiais.json (28 nov 2026)


def copiar_turismo(asf):
    """«Turismo desta terra» (28 nov 2026): a região de turismo, o site da CIM e as páginas oficiais que passam pelo concelho.
    Só nomes e ligações, de asfeiras comum/propostas_oficiais.json (ferramentas/turismo_oficial/)."""
    f = asf / 'comum' / 'propostas_oficiais.json'
    if f.exists():
        d = json.loads(f.read_text(encoding='utf-8'))
        TURISMO.parent.mkdir(parents=True, exist_ok=True)
        TURISMO.write_text(json.dumps({'recolhido': d.get('recolhido', ''), 'entidades': {k: v['nome'] for k, v in d['entidades'].items()},
                                       'terras': d.get('terras', {})}, ensure_ascii=False), encoding='utf-8')
        print('turismo oficial:', len(d.get('terras', {})), 'concelhos')


def js(f):
    s = (raiz / f).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def poly(t):  # polyline codificada, precisão 1e-4 (ferramentas/limites_site.py) -> [(lat, lon)]
    pts, i, la, lo = [], 0, 0, 0
    while i < len(t):
        for k in (0, 1):
            r = sh = 0
            while True:
                b = ord(t[i]) - 63; i += 1
                r |= (b & 31) << sh; sh += 5
                if b < 32: break
            v = ~(r >> 1) if r & 1 else r >> 1
            if k == 0: la += v
            else: lo += v
        pts.append((la / 1e4, lo / 1e4))
    return pts


def dentro(lat, lon, p):
    ok, j = False, len(p) - 1
    for i in range(len(p)):
        (a, b), (c, d) = p[i], p[j]
        if (a > lat) != (c > lat) and lon < (d - b) * (lat - a) / (c - a) + b: ok = not ok
        j = i
    return ok


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower().strip()


# nomes por localizar que se podem mostrar: começam por um tipo conhecido e não têm sinais de OCR estragado
TIPOS_OK = set('''igreja capela ermida santuario convento mosteiro fonte chafariz fontanario cruzeiro calvario alminhas pelourinho
ponte moinho moinhos azenha forno fornos lagar lagares casa casas solar paco palacio quinta castelo torre muralha muralhas castro
anta antas mamoa mamoas dolmen menir citania villa ruinas vestigios estacao necropole sepultura sepulturas gravuras pinturas
cemiterio museu escola edificio tanque lavadouro poco pocos eira eiras espigueiro espigueiros pombal pombais nicho oratorio
cruz passos marco marcos padrao estatua busto chafarizes aqueduto calcada estrada via barragem açude acude mina minas
pedra penedo gruta lapa abrigo miradouro coreto teatro mercado celeiro relogio paços pacos cine capelas igrejas'''.split())


def nome_ok(n):
    if not n or len(n) < 6 or len(n) > 90: return False
    if re.search(r'[:;|\\/@#*_=<>{}\[\]~^]|\.\s|\s\.|\d{3,}|\b[a-zà-ú]\b(?!\s)', n): return False
    p = norm(n).split()
    if not p or p[0] not in TIPOS_OK: return False
    if len(p) == 1: return False
    if any(len(w) == 1 and w not in ('e', 'a', 'o') for w in p): return False
    if re.search(r'\b(Sr|Sra|Sto|Sta|Nª|N\.)\b', n): return False
    return True


def nome_d_ok(n):
    """Sítios só descritos (secção D): aceita uma palavra só («Cruzeiro»), com as mesmas regras contra o OCR."""
    if not n or len(n) < 4 or len(n) > 60: return False
    if re.search(r'[:;|\\/@#*_=<>{}\[\]~^]|\.\s|\s\.|\d{3,}', n): return False
    p = norm(n).split()
    return bool(p) and p[0] in TIPOS_OK and not any(len(w) == 1 and w not in ('e', 'a', 'o') for w in p)


# tipos dos pedidos às juntas, para contar os sítios cujo nome ainda não se mostra (singular, plural)
TIPO_PAL = {'cap': ('capela', 'capelas'), 'capela': ('capela', 'capelas'), 'casa': ('casa', 'casas'), 'igr': ('igreja', 'igrejas'), 'igreja': ('igreja', 'igrejas'),
            'cruz': ('cruzeiro', 'cruzeiros'), 'fonte': ('fonte', 'fontes'), 'arq': ('vestígio arqueológico', 'vestígios arqueológicos'),
            'arqueologia': ('vestígio arqueológico', 'vestígios arqueológicos'), 'moinho': ('moinho', 'moinhos'), 'ponte': ('ponte', 'pontes'),
            'mon': ('monumento', 'monumentos'), 'castelo': ('castelo', 'castelos'), 'torre': ('torre', 'torres'), 'conv': ('convento', 'conventos'),
            'pel': ('pelourinho', 'pelourinhos'), 'mus': ('museu', 'museus'), 'museu': ('museu', 'museus'), 'edif': ('edifício', 'edifícios'),
            'mir': ('miradouro', 'miradouros'), 'praia': ('praia', 'praias'), 'natureza': ('sítio natural', 'sítios naturais'), 'nat': ('sítio natural', 'sítios naturais'),
            'fortificação': ('fortificação', 'fortificações'), 'cem': ('cemitério', 'cemitérios'), 'arv': ('árvore', 'árvores'), 'jardim': ('jardim', 'jardins')}


def grau(c):
    """Importância pela classificação, como os grupos do mapa: 0 mundial/nacional, 1 interesse público, 2 municipal, 3 em vias, 4 o resto."""
    c = norm(c)
    if 'mundial' in c or 'monumento nacional' in c or 'bem de interesse cultural' in c: return 0
    if 'vias' in c or 'estudo' in c or 'incluido' in c: return 3
    if 'interesse publico' in c: return 1
    if 'municipal' in c or 'valor local' in c or 'valor regional' in c: return 2
    return 4


def calcular(asf, unid):
    F = js('freguesias.js')['f']
    C = js('concelhos.js')['c']
    CAOP = {r['dicofre']: r for r in csv.DictReader(open(asf / 'freguesias_caop2025.csv', encoding='utf-8-sig'), delimiter=';')}
    FR = []
    for f in F:
        ps = [poly(t) for t in f[5]]
        allp = [x for p in ps for x in p]
        FR.append((f[1], ps, min(a for a, _ in allp), max(a for a, _ in allp), min(b for _, b in allp), max(b for _, b in allp)))
    # vizinhas: freguesias que partilham pelo menos dois vértices da fronteira
    vert = defaultdict(set)
    for cod, ps, *_ in FR:
        for p in ps:
            for a, b in p: vert[(round(a, 3), round(b, 3))].add(cod)
    viz = defaultdict(lambda: defaultdict(int))
    for cods in vert.values():
        for a in cods:
            for b in cods:
                if a != b: viz[a][b] += 1
    grade = defaultdict(list)  # para encontrar a freguesia de um ponto depressa
    for fr in FR:
        for i in range(int(fr[2] * 10), int(fr[3] * 10) + 1):
            for j in range(int(fr[4] * 10) - 1, int(fr[5] * 10) + 1): grade[(i, j)].append(fr)

    def freg(lat, lon):
        for cod, ps, a0, a1, b0, b1 in grade.get((int(lat * 10), int(lon * 10)), ()):
            if a0 <= lat <= a1 and b0 <= lon <= b1 and any(dentro(lat, lon, p) for p in ps): return cod
        return None

    carrega = lambda n: json.load(open(asf / 'comum' / f'{n}.json', encoding='utf-8'))
    H = {h['lugar'] for h in carrega('historias_monumento')['historias']}
    PQ = {t['lugar'] for t in carrega('porque_parar')['textos']}
    out = {'v': '2026-11-22', 'f': {}, 'c': {}}
    FG = defaultdict(lambda: {'p': [], 'n': [], 'x': []})
    fora = 0
    # património: [nome, lat, lon, tipo, foto, texto, horário]
    for l in carrega('lugares_patrimonio')['lugares']:
        c = freg(l['lat'], l['lon'])
        if not c: fora += 1; continue
        FG[c]['p'].append([l['nome'], l['lat'], l['lon'], l.get('tipo_lugar') or '', int(bool(l.get('imagem'))),
                           int(l['id'] in H or l['id'] in PQ), int(bool(l.get('horario'))), l.get('imagem') or '', grau(l.get('classificacao'))])
    # natureza e paisagem: [nome, lat, lon, tipo]
    for n in ('lugares_natureza', 'lugares_geologia', 'lugares_osm'):
        for l in carrega(n)['lugares']:
            if not l.get('lat') or not l.get('nome'): continue
            if l.get('tipo_lugar') in ('percurso', 'doce_conventual'): continue  # percursos vêm do índice dos percursos
            c = freg(l['lat'], l['lon'])
            if c: FG[c]['n'].append([l['nome'], l['lat'], l['lon'], 'geossitio' if l.get('tipo') == 'geologia' else l.get('tipo_lugar', '')])
    # onde provar e comprar
    for l in carrega('lugares_produtos')['lugares']:
        if not l.get('lat') or not l.get('nome'): continue
        c = freg(l['lat'], l['lon'])
        if c: FG[c]['x'].append([l['nome'], l['lat'], l['lon'], l.get('tipo_lugar', '')])
    # percursos pedestres pelo ponto de partida
    perc = json.load(open(raiz / 'percursos' / 'indice.json', encoding='utf-8'))['d']
    for p in perc:
        c = freg(p[2], p[3])
        if c: FG[c].setdefault('r', []).append([p[1], p[2], p[3], p[4], p[0]])
    # por localizar (pedidos às juntas): contagem e nomes que se podem mostrar
    nome2cod = {(norm(r['concelho']), norm(r['nome_curto'])): k for k, r in CAOP.items()}
    nloc = defaultdict(int)
    if unid.exists():
        for r in csv.DictReader(open(unid, encoding='utf-8-sig'), delimiter=';'):
            c = nome2cod.get((norm(r['concelho']), norm(r['junta'])))
            if not c: continue
            nloc[c] += 1
            mostra = nome_ok(r['sítio']) if r['secção'] in ('A', 'B', 'C') else nome_d_ok(r['sítio'])
            if not mostra:  # o nome fica por confirmar: só conta, pelo tipo
                t = TIPO_PAL.get((r.get('tipo') or '').strip(), ('sítio', 'sítios'))[0]
                lx = FG[c].setdefault('lx', {}); lx[t] = lx.get(t, 0) + 1
            if mostra:
                la, lo = r.get('lat ponto') or '', r.get('lon ponto') or ''
                FG[c].setdefault('l', []).append([r['sítio'], r['secção']] + ([float(la), float(lo)] if r['secção'] == 'A' and la and lo else []))
    else:
        print('Aviso: sem', unid, '(os sítios por localizar ficam a zero)')
    for cod, r in CAOP.items():
        g = FG.get(cod, {'p': [], 'n': [], 'x': []})
        g['nome'], g['c'] = r['nome_curto'], r['concelho']
        g['u'] = nloc.get(cod, 0)
        g['viz'] = [b for b, k in sorted(viz[cod].items(), key=lambda kv: -kv[1]) if k >= 2 and b in CAOP]
        out['f'][cod] = g
    # concelhos: vizinhos e produtos da terra
    PROD = defaultdict(list)
    for p in carrega('produtos_terra')['produtos']:
        for c in p.get('concelhos', []): PROD[c].append([p['nome'], p.get('categoria', ''), p.get('selo', '')])
    for i, c in enumerate(C):
        out['c'][c[0]] = {'viz': [C[j][0] for j in c[4]], 'prod': PROD.get(c[0], [])}
    for r in CAOP.values():  # concelhos da CAOP que não estejam nos limites
        out['c'].setdefault(r['concelho'], {'viz': [], 'prod': PROD.get(r['concelho'], [])})
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    tot = sum(len(g['p']) for g in out['f'].values())
    print(f'{len(out["f"])} freguesias, {len(out["c"])} concelhos; {tot} locais de património postos numa freguesia ({fora} fora dos limites); '
          f'{sum(nloc.values())} por localizar, {sum(len(g.get("l", [])) for g in out["f"].values())} com nome que se mostra. -> {SAIDA.relative_to(raiz)}')


# ---------- páginas (chamado pelo paginas_site.py) ----------

def nota(p, u):
    """Montra completa, 0–100."""
    n = len(p)
    if n + u == 0: return None
    if not n: return 0
    return round(100 * (0.4 * n / (n + u) + 0.2 * sum(x[4] for x in p) / n + 0.25 * sum(x[5] for x in p) / n + 0.15 * sum(x[6] for x in p) / n))


def estado(v):
    if v is None: return 'por começar'
    return 'a começar' if v < 25 else 'a crescer' if v < 50 else 'bem composta' if v < 75 else 'quase completa' if v < 95 else 'completa'


ICO = {'igreja': '⛪', 'capela': '⛪', 'ermida': '⛪', 'santuário': '⛪', 'convento': '⛪', 'castelo': '🏰', 'forte': '🏰', 'torre': '🏰',
       'pelourinho': '🏛️', 'fonte': '⛲', 'chafariz': '⛲', 'ponte': '🌉', 'anta': '🪨', 'castro': '🪨', 'sítio arqueológico': '🏺', 'villa': '🏺',
       'museu': '🖼️', 'miradouro': '👀', 'praia_fluvial': '🏖️', 'praia': '🏖️', 'cascata': '💧', 'arvore_notavel': '🌳', 'árvore notável': '🌳',
       'jardim': '🌷', 'area_protegida': '🌿', 'geossitio': '🪨', 'estrada_panoramica': '🛣️', 'cruzeiro': '✝️', 'solar': '🏠', 'casa': '🏠', 'quinta': '🏡'}
NOME_T = {'praia_fluvial': 'praia fluvial', 'arvore_notavel': 'árvore notável', 'area_protegida': 'área protegida', 'geossitio': 'geologia',
          'estrada_panoramica': 'estrada panorâmica', 'loja_regional': 'loja regional', 'património cultural': 'património'}

CSS = '''<style>
.mt{margin:4px 0 18px}.mt b{font-family:'Familjen Grotesk',Inter,sans-serif}
.barra{height:10px;border-radius:9px;background:var(--soft);overflow:hidden;margin:10px 0 6px}.barra i{display:block;height:100%;background:var(--okc)}
.kk{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;text-align:center;font-size:12px;color:var(--mut)}.kk b{display:block;font-size:20px;color:var(--ink)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}.chips a{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:5px 11px;font-size:14px;text-decoration:none;color:var(--ink)}.chips a b{color:var(--okc)}
.ml{list-style:none;padding:0;margin:0 0 8px}.ml li{padding:7px 0;border-bottom:1px solid var(--line)}.ml small{color:var(--mut)}
.cr{font-size:13px;color:var(--mut);margin:0}.cr a{color:var(--mut)}
</style>'''


def _ico(t): return ICO.get(t, '📍')


def _barra(v, n, u, p):
    foto = sum(x[4] for x in p); hor = sum(x[6] for x in p)
    largura = 3 if v == 0 and (n or u) else (v or 0)
    return (f'<div class="barra" role="img" aria-label="Montra completa a {v or 0} %"><i style="width:{largura}%"></i></div>'
            f'<div class="kk"><div><b>{n}</b>no mapa</div><div><b>{u}</b>sem lugar exato</div><div><b>{foto}</b>com foto</div><div><b>{hor}</b>com horário</div></div>')


class Montras:
    def __init__(self, e, slug, curto):
        self.ok = SAIDA.exists()
        self.e, self.slug, self.curto = e, slug, curto
        if not self.ok: return
        self.D = json.loads(SAIDA.read_text(encoding='utf-8'))
        self.por_conc = defaultdict(list)
        for cod, g in self.D['f'].items():
            g['cod'] = cod; g['v'] = nota(g['p'], g['u'])
            self.por_conc[g['c']].append(g)
        usados = defaultdict(set)
        for c, fs in self.por_conc.items():
            for g in sorted(fs, key=lambda g: g['cod']):
                s, i = slug(g['nome']), 2
                while s in usados[c]: s = f'{slug(g["nome"])}-{i}'; i += 1
                usados[c].add(s); g['s'] = s
        self.cc = {}
        for c, fs in self.por_conc.items():
            p = [x for g in fs for x in g['p']]; u = sum(g['u'] for g in fs)
            self.cc[c] = {'p': p, 'u': u, 'v': nota(p, u)}
        self.por_slug = {slug(c): c for c in self.cc}
        self.anel = {f[1]: f[5] for f in js('freguesias.js')['f']}
        self.anel_c = {c[1]: c[5] for c in js('concelhos.js')['c']}
        try:
            cam = json.loads(CAMARAS.read_text(encoding='utf-8'))
            self.cam, self.cam_data = {self.slug(k): v for k, v in cam['concelhos'].items()}, cam.get('recolhido', '')
        except (OSError, ValueError):
            self.cam, self.cam_data = {}, ''
        try:
            self.tur = json.loads(TURISMO.read_text(encoding='utf-8'))
            self.tur['_s'] = {self.slug(k): v for k, v in self.tur['terras'].items()}
        except (OSError, ValueError):
            self.tur = {'entidades': {}, '_s': {}}
        try:
            self.ctx = json.loads((raiz / 'dados' / 'montras' / 'terra_contexto.json').read_text(encoding='utf-8'))  # ferramentas/contexto_site.py
        except (OSError, ValueError):
            self.ctx = {'concelhos': {}, 'freguesias': {}}
        self.ctx_c = {self.slug(k): v for k, v in self.ctx.get('concelhos', {}).items()}
        try:  # 28 nov 2026: «O que vês na paisagem», vegetação da região (ferramentas/paisagem_site.py)
            veg = json.loads((raiz / 'dados' / 'montras' / 'paisagem.json').read_text(encoding='utf-8'))
            self.veg = {self.slug(c): r for r in veg['regioes'] for c in r['concelhos']}
        except (OSError, ValueError, KeyError):
            self.veg = {}
        try:  # 26 nov 2026: «Aconteceu em …», datas da História de Portugal (ferramentas/datas_site.py)
            self.datas = json.loads((raiz / 'dados' / 'montras' / 'datas_historia.json').read_text(encoding='utf-8'))['factos']
        except (OSError, ValueError, KeyError):
            self.datas = []
        try:  # 28 nov 2026: «Tradições de …», Festividades Cíclicas (ferramentas/tradicoes_site.py)
            self.trad = json.loads((raiz / 'dados' / 'montras' / 'tradicoes.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            self.trad = None
        try:  # 28 nov 2026: «A casa desta terra», Inquérito à Arquitectura Popular (ferramentas/casa_site.py)
            self.casa = json.loads((raiz / 'dados' / 'montras' / 'casa.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            self.casa = None
        try:  # 28 nov 2026: «Quem nasceu / morreu em …» e «Aqui aconteceu» (ferramentas/quem_viveu_site.py)
            self.quem = json.loads((raiz / 'dados' / 'montras' / 'quem_viveu.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            self.quem = None
        self.pas = defaultdict(list)
        try:
            for x in json.loads((raiz / 'passeios' / 'indice.json').read_text(encoding='utf-8'))['d']: self.pas[x[8]].append(x)
        except (OSError, ValueError): pass

    def tem(self, conc):
        return self.ok and self.slug(conc) in self.por_slug

    GRAU = ['Monumento nacional', 'Interesse público', 'Interesse municipal', 'Em vias de classificação', '']

    def _top(self, ps, urls_loc, n=8):
        """Os mais importantes (com fotografia primeiro) para os postais; o resto vai como pontos no mapa."""
        orden = sorted(ps, key=lambda x: (x[8] + (0 if x[7] else 1.5), -x[5], norm(x[0])))
        top, cel = [], defaultdict(int)
        for x in orden:  # no máximo 3 postais no mesmo sítio (~2 km), para a montra mostrar a terra toda e não só o centro
            q = (round(x[1] * 50), round(x[2] * 40))
            if (x[8] <= 3 or x[7]) and cel[q] < 3 and len(top) < n: top.append(x); cel[q] += 1
        for x in orden:
            if len(top) >= n: break
            if (x[8] <= 3 or x[7]) and x not in top: top.append(x)
        ids = {id(x) for x in top}
        item = lambda x: {k: v for k, v in {'n': self.curto(x[0]), 'la': x[1], 'lo': x[2], 'img': x[7], 'c': self.GRAU[x[8]] or NOME_T.get(x[3], x[3]).capitalize(),
                                            'u': urls_loc.get((x[0], round(x[1], 4), round(x[2], 4)))}.items() if v not in (None, '')}
        return [item(x) for x in top], [item(x) for x in orden if id(x) not in ids][:500]

    def _nat(self, ns):
        return [{'n': x[0], 'la': x[1], 'lo': x[2], 'c': NOME_T.get(x[3], x[3].replace('_', ' ')).capitalize(), 'e': _ico(x[3])} for x in ns][:150]

    def ilustrada(self, conc=None, g=None, urls_loc=None, pre='../../'):
        """A montra ilustrada (opção D): mapa desenhado, postais dos mais importantes, outros sítios por cima. Desenhada pelo montra.js."""
        if not self.ok: return ''
        urls_loc = urls_loc or {}
        if g is None:
            conc = self.por_slug.get(self.slug(conc), conc)
            fs = self.por_conc.get(conc)
            if not fs: return ''
            anel = self.anel_c.get(fs[0]['cod'][:4]) or [t for f in fs for t in self.anel.get(f['cod'], [])]
            top, outros = self._top([x for f in fs for x in f['p']], urls_loc)
            D = {'nome': conc, 'u': self.cc[conc]['u'], 'c': anel, 'f': [{'n': f['nome'], 'u': f['s'] + '/', 'k': len(f['p']), 'r': self.anel.get(f['cod'], [])} for f in fs],
                 't': top, 'o': outros, 'n': self._nat([x for f in fs for x in f['n']])}
        else:
            F = self.D['f']
            top, outros = self._top(g['p'], urls_loc)
            nat = self._nat(g['n'])
            if len(top) < 6:  # freguesias com pouco património: a natureza e o que falta localizar também vão para os postais
                k = 6 - len(top); top += nat[:k]; nat = nat[k:]
                for x in g.get('l', [])[:max(0, 8 - len(top))]:
                    top.append({'n': x[0], 'f': 1, **({'la': x[2], 'lo': x[3]} if len(x) > 2 else {})})
            usados = {(t.get('la'), t.get('lo')) for t in top}
            D = {'nome': g['nome'], 'u': g['u'], 'c': self.anel.get(g['cod'], []), 't': top, 'o': outros, 'n': [x for x in nat if (x['la'], x['lo']) not in usados],
                 'v': [{'n': F[c]['nome'], 'u': self.url_f(F[c]), 'k': len(F[c]['p']), 'r': self.anel.get(c, [])} for c in g['viz'] if c in F]}
        if not D['c']: return ''
        dados = json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        return (f'<div class="mtl" id="montra" data-pre="{pre}"></div><script type="application/json" id="mtd">{dados}</script>'
                f'<script src="{pre}montra.js?v=2" defer></script>')

    def _plural(self, lx):
        pl = {v[0]: v[1] for v in TIPO_PAL.values()}; pl['sítio'] = 'sítios'
        return ', '.join(f'{n} {pl.get(t, t) if n > 1 else t}' for t, n in sorted(lx.items(), key=lambda kv: -kv[1]))

    def sem_lugar(self, conc=None, g=None, pre='../../'):
        """Logo a seguir ao mapa: o que existe mas ainda não está no mapa, à vista (o Paulo, 22 nov: «parece que desaparecem»)."""
        e = self.e
        if g is not None:
            if not g['u']: return ''
            l, lx = g.get('l', []), g.get('lx', {})
            o = [f'<div class="card" id="semlugar"><b>Património no mapa: {len(g["p"])} · Sem lugar exato: {g["u"]}</b>',
                 f'<p class="note" style="margin:4px 0 8px">Estes sítios existem em {e(g["nome"])}, mas ainda não sabemos onde ficam ao certo, por isso não aparecem no mapa.</p>']
            if l:
                o.append('<div class="chips">' + ''.join(f'<a href="#ajudar" style="border-style:dashed">{e(x[0])}{" (sem nome próprio)" if x[1] == "D" and len(x[0].split()) < 3 else ""}{" · aqui?" if len(x) > 2 else ""}</a>' for x in l[:80]) + '</div>')
                if len(l) > 80: o.append(f'<p class="note">E mais {len(l) - 80} na lista de baixo.</p>')
            if lx: o.append(f'<p class="note">{"E mais " if l else ""}{sum(lx.values())} com o nome por confirmar: {e(self._plural(lx))}.</p>')
            o.append('<p style="margin:6px 0 0"><a class="btn" href="#ajudar">Sabe onde fica? Ajude a pôr no mapa</a></p></div>')
            return '\n'.join(o)
        conc = self.por_slug.get(self.slug(conc), conc)
        fs = sorted((f for f in self.por_conc.get(conc, []) if f['u']), key=lambda f: -f['u'])
        if not fs: return ''
        c = self.cc[conc]
        return (f'<div class="card" id="semlugar"><b>Património no mapa: {len(c["p"])} · Sem lugar exato: {c["u"]}</b>'
                f'<p class="note" style="margin:4px 0 8px">Sítios que existem em {e(conc)} mas ainda não sabemos onde ficam ao certo, por isso não aparecem no mapa. Cada freguesia tem a sua lista:</p><div class="chips">'
                + ''.join(f'<a href="{f["s"]}/#semlugar" style="border-style:dashed">{e(f["nome"])} · {f["u"]}</a>' for f in fs) + '</div></div>')

    def passeio(self, conc, g=None, pre='../../'):
        """Sugestão de passeio logo a seguir à montra: passeio a pé pronto do concelho e percurso pedestre da freguesia."""
        e = self.e
        conc = self.por_slug.get(self.slug(conc), conc)
        pas = sorted(self.pas.get(conc, []), key=lambda x: x[4])
        per = (g.get('r', []) if g else [x for f in self.por_conc.get(conc, []) for x in f.get('r', [])])
        o = []
        if pas:
            x = pas[0]
            o.append(f'<a class="card" style="display:block;text-decoration:none;color:inherit" href="{pre}percurso/#pe-{e(x[0])}"><b>🚶 Passeio a pé sugerido{" em " + e(x[1]) if g else ""}</b><br>'
                     f'{e(x[1])}, {x[4] // 60} h · {str(x[6]).replace(".", ",")} km · {x[7]} paragens<br><span class="note">Passa por {e(x[9])}</span></a>')
        if per:
            x = per[0]
            o.append(f'<a class="card" style="display:block;text-decoration:none;color:inherit" href="{pre}percurso/#{e(x[4])}"><b>🥾 Percurso pedestre</b><br>{e(x[0])}{" · " + str(x[3]).replace(".", ",") + " km" if x[3] else ""}'
                     f'<br><span class="note">Com o traçado, GPS e voz, também sem rede.</span></a>')
        if not o: return ''
        return ('<h3>Para começar</h3>' + ''.join(o) +
                f'<p class="note"><a href="{pre}percurso/#cidade">Todos os passeios a pé</a> · <a href="{pre}percurso/">Percursos pedestres</a></p>')

    def concelhos(self):
        return sorted(self.por_conc) if self.ok else []

    def url_f(self, g):
        return f'terras/{self.slug(g["c"])}/{g["s"]}/'

    def _urls_locais(self, M):
        return {(m['nome'], round(m['lat'], 4), round(m['lon'], 4)): m['url'] for m in M if 'url' in m}

    def bloco_concelho(self, conc, pre='../../', parte='tudo'):
        """Montra do concelho: barra, freguesias, natureza, percursos, sabores, vizinhos e onde a ajuda faz diferença."""
        conc = self.por_slug.get(self.slug(conc), conc)  # «Castanheira de Pêra» nos locais, «Castanheira de Pera» na CAOP
        if not self.ok or conc not in self.cc: return ''
        e, c = self.e, self.cc[conc]
        fs = sorted(self.por_conc[conc], key=lambda g: norm(g['nome']))
        o = [CSS, f'<div class="card mt"><b>A montra de {e(conc)} está {estado(c["v"])}</b>', _barra(c['v'], len(c['p']), c['u'], c['p']),
             f'<p class="note" style="margin:10px 0 0">Quem vai de passagem escolhe onde parar pelo que vê no mapa. Cada sítio que a câmara, as juntas ou quem cá vive nos ajudarem a localizar passa a aparecer aqui e no caminho de quem passa.</p></div>']
        o.append(self.ilustrada(conc, urls_loc=getattr(self, 'urls_loc', {}), pre=pre))
        o.append(self.camara(conc))
        o.append(self.turismo(conc))
        o.append(self.terra(self.ctx_c.get(self.slug(conc)), conc))
        o.append(self.paisagem(self.veg.get(self.slug(conc)), pre))
        if self.datas:
            from datas_site import bloco_terra
            o.append(bloco_terra(conc, self.datas, pre=pre))
        if self.trad:
            from tradicoes_site import bloco_terra as bloco_trad
            o.append(bloco_trad(conc, self.trad, pre=pre))
        if self.casa:
            from casa_site import bloco_terra as bloco_casa
            o.append(bloco_casa(conc, self.casa, pre=pre))
        if self.quem:
            from quem_viveu_site import bloco_terra as bloco_quem
            o.append(bloco_quem(conc, self.quem, pre=pre))
        o.append(self.sem_lugar(conc, pre=pre))
        o.append(self.passeio(conc, pre=pre))
        if parte == 'topo': return '\n'.join(o)
        if parte == 'resto': o = []
        o.append(f'<h3>As freguesias de {e(conc)} ({len(fs)})</h3><div class="chips">' + ''.join(
            f'<a href="{g["s"]}/">{e(g["nome"])} · <b>{len(g["p"])}</b></a>' for g in fs) + '</div>')
        nat = [x for g in fs for x in g['n']]
        if nat:
            o.append(f'<h3>Natureza e paisagem ({len(nat)})</h3><ul class="ml">' + ''.join(
                f'<li>{_ico(x[3])} <a href="{pre}#ver={x[1]},{x[2]}">{e(x[0])}</a> <small>· {e(NOME_T.get(x[3], x[3].replace("_", " ")))}</small></li>' for x in sorted(nat, key=lambda x: norm(x[0]))[:30]) +
                (f'<li class="note">e mais {len(nat) - 30}, nas freguesias.</li>' if len(nat) > 30 else '') + '</ul>')
        per = [x for g in fs for x in g.get('r', [])]
        if per:
            o.append(f'<h3>Percursos pedestres ({len(per)})</h3><ul class="ml">' + ''.join(
                f'<li>🥾 <a href="{pre}{"percurso/#" + x[4] if len(x) > 4 else "#ver=" + str(x[1]) + "," + str(x[2])}">{e(x[0])}</a>{" <small>· " + str(x[3]).replace(".", ",") + " km</small>" if x[3] else ""}</li>' for x in per[:20]) + '</ul>')
        o.append(f'<p><a class="btn sec" href="{pre}#pe={e(conc)};60">Passear a pé em {e(conc)}</a></p>')
        o.append(self._sabores(conc, [x for g in fs for x in g['x']], pre))
        o.append(_ruas_bloco(self.slug(conc), conc, pre, e))
        viz = [v for v in self.D['c'].get(conc, {}).get('viz', []) if v in self.cc]
        if viz:
            o.append(f'<h3>Concelhos vizinhos</h3><p class="note" style="margin:0">Quantos sítios cada um já mostra no mapa.</p><div class="chips">' + ''.join(
                f'<a href="{pre}terras/{self.slug(v)}/">{e(v)} · <b>{len(self.cc[v]["p"])}</b></a>' for v in sorted(viz, key=lambda v: -len(self.cc[v]['p']))) + '</div>')
        ajuda = sorted((g for g in fs if g['u']), key=lambda g: -g['u'])[:6]
        if ajuda:
            o.append(f'<h3>Onde a ajuda faz mais diferença</h3><p class="note" style="margin:0">Sítios que sabemos que existem em {e(conc)}, mas ainda não sabemos onde ficam ao certo: {c["u"]} ao todo.</p><div class="chips">' + ''.join(
                f'<a href="{g["s"]}/#ajudar">{e(g["nome"])} · {g["u"]} por localizar</a>' for g in ajuda) + '</div>')
        return '\n'.join(x for x in o if x)

    def camara(self, conc):
        """«Da própria câmara»: as ligações oficiais de turismo, agenda e webcams (só endereços)."""
        d = self.cam.get(self.slug(conc))
        if not d: return ''
        e = self.e
        bt = []
        for k, ico, rot in (('turismo', '🧭', 'O que visitar'), ('agenda', '📅', 'Agenda')):
            if d.get(k): bt.append(f'<a class="btn sec" href="{e(d[k]["url"])}" target="_blank" rel="noopener">{ico} {rot}</a>')
        cams = d.get('webcams') or []
        if cams: bt.append(f'<a class="btn sec" href="{e(cams[0]["url"])}" target="_blank" rel="noopener">🎥 Webcam{"s" if len(cams) > 1 else ""} ao vivo</a>')
        if d.get('site'): bt.append(f'<a class="btn sec" href="{e(d["site"])}" target="_blank" rel="noopener">🏛️ Site da câmara</a>')
        if not bt: return ''
        mes = ''
        m = re.match(r'(\d{4})-(\d{2})', self.cam_data or '')
        if m: mes = f', verificadas em {["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"][int(m[2]) - 1]} de {m[1]}'
        return (f'<div class="card mt"><b>Da própria câmara</b><p class="note" style="margin:6px 0 10px">O que a Câmara Municipal de {e(conc)} '
                f'mostra a quem a visita: ligações para os sites oficiais{mes}.</p><div class="row" style="display:flex;flex-wrap:wrap;gap:8px">{"".join(bt)}</div></div>')

    def turismo(self, conc):
        """«Turismo desta terra»: o que propõem a região de turismo, a CIM e as redes oficiais (só nomes e ligações)."""
        t = self.tur['_s'].get(self.slug(conc))
        if not t: return ''
        e = self.e
        bt = [f'<a class="btn sec" href="{e(t["regiao"][1])}" target="_blank" rel="noopener">🧭 {e(t["regiao"][0])}</a>']
        if t.get('cim'): bt.append(f'<a class="btn sec" href="{e(t["cim"][1])}" target="_blank" rel="noopener">🗺️ {e(t["cim"][0])}</a>')
        T = {'rota': 'Rota', 'percurso': 'Percurso', 'roteiro': 'Roteiro', 'ficha': ''}
        li = ''.join(f'<li>{(T[x[1]] + ": ") if T[x[1]] else ""}<a href="{e(x[3])}" target="_blank" rel="noopener">{e(x[2])}</a>'
                     f' · {e(self.tur["entidades"].get(x[0], ""))}</li>' for x in t['propostas'][:8])
        lista = f'<p class="note" style="margin:12px 0 4px">O que os sites oficiais propõem aqui:</p><ul style="margin:0;padding-left:18px">{li}</ul>' if li else ''
        return (f'<div class="card mt"><b>Turismo desta terra</b><p class="note" style="margin:6px 0 10px">Quem conhece o território: '
                f'a região de turismo{" e a comunidade intermunicipal" if t.get("cim") else ""} de {e(conc)}.</p>'
                f'<div class="row" style="display:flex;flex-wrap:wrap;gap:8px">{"".join(bt)}</div>{lista}</div>')

    SOLO = [('floresta', 'Floresta', '#3f7d4a'), ('matos', 'Mato', '#8aa05a'), ('pastagem', 'Pastagens e campos abertos', '#c9b458'),
            ('agricola', 'Cultivo', '#e0a24a'), ('artificial', 'Cidade e casas', '#9a8f87'), ('agua_zonas_humidas', 'Água', '#4f8fbf'),
            ('solo_nu_rocha', 'Rocha e areia', '#cfc6b8')]

    def paisagem(self, r, pre):
        """«O que vês na paisagem»: a vegetação da região (A Vegetação de Portugal, Imprensa Nacional 2021; texto próprio)."""
        if not r: return ''
        e = self.e
        return (f'<div class="card mt"><b>O que vês na paisagem</b><p class="note" style="margin:6px 0 10px">{e(r["nome"])}</p>'
                f'<p style="margin:0 0 8px">{e(r["texto"])}</p><p class="note" style="margin:0">{e(", ".join(r["paisagens"]).capitalize())}.'
                f' {e(r["quando"])} <a href="{pre}paisagem/#r-{r["id"]}">Paisagem e plantas</a></p></div>')

    def terra(self, c, nome, freg=False):
        """«A terra por onde passas»: gente, chão, clima e trabalho (INE Censos 2021, Copernicus, ESA WorldCover, WorldClim)."""
        if not c: return ''
        e = self.e
        n = lambda x, d=0: f'{x:,.{d}f}'.replace(',', ' ').replace('.', ',') if isinstance(x, (int, float)) else '—'
        k = []
        if c.get('pop_2021'):
            v = c.get('pop_var_2011_2021_pct')
            k.append(('Gente', n(c['pop_2021']), (f'{"+" if v > 0 else ""}{n(v, 1)} % desde 2011' if v is not None else '')))
        if c.get('area_km2'):
            k.append(('Área', f'{n(c["area_km2"])} km²', f'{n(c["densidade_hab_km2"] if c.get("densidade_hab_km2") else (c["pop_2021"] / c["area_km2"] if c.get("pop_2021") else None))} pessoas por km²' if c.get('pop_2021') else ''))
        if c.get('alt_max_m') is not None:
            k.append(('Altitude', f'{n(max(0, c.get("alt_min_m") or 0))}–{n(c["alt_max_m"])} m', f'média {n(c.get("alt_media_m"))} m'))
        if c.get('temp_media_anual_c') is not None:
            k.append(('Clima', f'{n(c["temp_media_anual_c"], 1)} °C', f'{n(c.get("chuva_anual_mm"))} mm de chuva por ano'))
        if c.get('idade_media'):
            k.append(('Idade média', f'{n(c["idade_media"], 0)} anos', f'{n(c.get("pop_65_mais_pct"), 0)} % com 65 ou mais' if c.get('pop_65_mais_pct') is not None else ''))
        es = c.get('emprego_setor_pct') or {}
        if es:
            k.append(('Trabalho', f'{n(es.get("terciario"), 0)} % serviços', f'{n(es.get("secundario"), 0)} % indústria · {n(es.get("primario"), 0)} % terra e mar'))
        if not k: return ''
        us = c.get('uso_solo_pct') or {}
        barra = ''
        if us:
            barra = ('<div style="display:flex;height:12px;border-radius:6px;overflow:hidden;margin:12px 0 6px" aria-hidden="true">' +
                     ''.join(f'<span style="width:{us[a]}%;background:{cor}"></span>' for a, _, cor in self.SOLO if us.get(a, 0) >= 0.5) + '</div>' +
                     '<p class="note" style="margin:0">' + ' · '.join(f'<span style="color:{cor}">■</span> {r} {n(us[a], 0)} %' for a, r, cor in self.SOLO if us.get(a, 0) >= 1) + '</p>')
        return (f'<div class="card mt"><b>A terra por onde passas</b><p class="note" style="margin:6px 0 10px">Como é {e(nome)}: a gente, o chão e o clima.</p>'
                '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px">' +
                ''.join(f'<div><small class="note">{t}</small><div style="font-weight:700;font-size:1.1em">{v}</div><small class="note">{s}</small></div>' for t, v, s in k) +
                '</div>' + barra +
                '<p class="note" style="margin:10px 0 0;font-size:12px">Fontes: INE, Censos 2021 e poder de compra 2021; altitude Copernicus DEM; chão ESA WorldCover 2021 (CC BY 4.0); clima WorldClim 2.1 (médias 1970–2000). Área pelos limites do OpenStreetMap, aproximada.</p></div>')

    def _sabores(self, conc, sitios, pre):
        e = self.e
        prod = self.D['c'].get(conc, {}).get('prod', [])
        o = []
        if prod:
            o.append(f'<h3>Sabores da terra</h3><p>' + ' · '.join(e(p[0]) + (f' <small class="note">({e(p[2])})</small>' if p[2] else '') for p in prod[:16]) + f'</p>')
        if sitios:
            o.append(f'<p class="note">Onde provar ou comprar: ' + ', '.join(f'<a href="{pre}#ver={x[1]},{x[2]}">{e(x[0])}</a>' for x in sitios[:10]) + (f' e mais {len(sitios) - 10}' if len(sitios) > 10 else '') + f'. <a href="{pre}da-terra/">Mais sabores da terra</a></p>')
        return '\n'.join(o)

    def paginas(self, M, pagina, raiz_site):
        """Uma página por freguesia. Devolve os endereços."""
        if not self.ok: return []
        e, urls_loc, urls = self.e, self._urls_locais(M), []
        F = self.D['f']
        for conc, fs in self.por_conc.items():
            for g in fs:
                u = self.url_f(g); pre = '../../../'
                nome, n = g['nome'], len(g['p'])
                o = [CSS, f'<p class="cr"><a href="{pre}terras/">Terras</a> › <a href="../">{e(conc)}</a> › Freguesia</p>',
                     f'<h2>{e(nome)}</h2>', f'<p class="lead">O que ver e fazer na freguesia de {e(nome)}, concelho de {e(conc)}.</p>']
                o.append(f'<div class="card mt"><b>A montra de {e(nome)} está {estado(g["v"])}</b>' + _barra(g['v'], n, g['u'], g['p']) +
                         '<p class="note" style="margin:10px 0 0">Cada sítio que a junta ou quem cá vive nos ajudar a localizar passa a aparecer aqui e no caminho de quem passa.</p></div>')
                o.append(self.ilustrada(g=g, urls_loc=urls_loc, pre=pre))
                o.append(self.sem_lugar(g=g, pre=pre))
                o.append(self.passeio(conc, g, pre))
                o.append(self.terra(self.ctx.get('freguesias', {}).get(g['cod']), nome, freg=True))
                vis = sorted(g['p'], key=lambda x: (-x[4] - x[5], norm(x[0])))
                if vis:
                    o.append(f'<h3>Património ({n})</h3><ul class="ml">')
                    for x in vis[:80]:
                        lu = urls_loc.get((x[0], round(x[1], 4), round(x[2], 4)))
                        ln = f'<a href="{pre}{lu}">{e(self.curto(x[0]))}</a>' if lu else f'<a href="{pre}#ver={x[1]},{x[2]}">{e(self.curto(x[0]))}</a>'
                        extra = ' · '.join(t for t, k in (('com foto', x[4]), ('com história', x[5]), ('com horário', x[6])) if k)
                        o.append(f'<li>{_ico(x[3])} {ln}{" <small>· " + e(extra) + "</small>" if extra else ""}</li>')
                    if n > 80: o.append(f'<li class="note">e mais {n - 80}, no mapa.</li>')
                    o.append('</ul>')
                if g['n']:
                    o.append(f'<h3>Natureza e paisagem</h3><ul class="ml">' + ''.join(
                        f'<li>{_ico(x[3])} <a href="{pre}#ver={x[1]},{x[2]}">{e(x[0])}</a> <small>· {e(NOME_T.get(x[3], x[3].replace("_", " ")))}</small></li>' for x in g['n'][:30]) + '</ul>')
                if g.get('r'):
                    o.append(f'<h3>Percursos pedestres</h3><ul class="ml">' + ''.join(
                        f'<li>🥾 <a href="{pre}{"percurso/#" + x[4] if len(x) > 4 else "#ver=" + str(x[1]) + "," + str(x[2])}">{e(x[0])}</a>{" <small>· " + str(x[3]).replace(".", ",") + " km</small>" if x[3] else ""}</li>' for x in g['r'][:15]) + '</ul>')
                if not (vis or g['n'] or g.get('r')):
                    o.append(f'<p>Ainda não temos no mapa nenhum sítio de {e(nome)}. Conhece algum que valha a pena? <a href="mailto:estamos@decaminho.pt?subject={e("Património de " + nome + " (" + conc + ")")}">Diga-nos</a>.</p>')
                o.append(self._sabores(conc, g['x'], pre))
                o.append(self._ajudar(g, conc))
                vz = [F[c] for c in g['viz'] if c in F]
                if vz:
                    o.append('<h3>Na vizinhança</h3><p class="note" style="margin:0">Quantos sítios cada freguesia à volta já mostra no mapa.</p><div class="chips">' + ''.join(
                        f'<a href="{pre}{self.url_f(v)}">{e(v["nome"])}{" (" + e(v["c"]) + ")" if v["c"] != conc else ""} · <b>{len(v["p"])}</b></a>' for v in sorted(vz, key=lambda v: -len(v['p']))) + '</div>')
                o.append(f'<p style="margin-top:22px"><a href="../">Tudo o que ver em {e(conc)}</a> · <a href="{pre}#pe={e(conc)};60">Passear a pé</a> · <a href="{pre}#mapa">Abrir o mapa</a></p>')
                desc = (f'O que ver na freguesia de {nome} ({conc}): {n} sítios de património no mapa' + (f', {len(g["n"])} de natureza' if g['n'] else '') + '. Ajude a completar a montra.')
                p = raiz_site / u; p.mkdir(parents=True, exist_ok=True)
                ind = n + len(g['n']) + len(g.get('r') or []) >= 5  # 24 nov 2026: freguesias com pouco ficam fora do Google
                (p / 'index.html').write_text(pagina(pre, f'O que ver em {nome} ({conc})', desc, '\n'.join(x for x in o if x), u, indexar=ind, jsonld={
                    '@context': 'https://schema.org', '@type': 'TouristDestination', 'name': f'{nome}, {conc}',
                    'containedInPlace': {'@type': 'AdministrativeArea', 'name': conc}}), encoding='utf-8')
                if ind: urls.append(u)
        return urls

    def _ajudar(self, g, conc):
        if not g['u']: return ''
        e, nome, l = self.e, g['nome'], g.get('l', [])
        o = [f'<h3 id="ajudar">Ajude a pôr {e(nome)} no mapa</h3>',
             f'<p class="note" style="margin-top:0">Sabemos que existem {g["u"]} sítios de património em {e(nome)} que ainda não estão no mapa, porque não sabemos ao certo onde ficam' + (', se ainda existem ou como se chamam.' if g['u'] > len(l) else '.') + '</p>']
        if l:
            o.append('<ul class="ml">' + ''.join(f'<li>{e(x[0])} <small>· {"achamos que sabemos onde fica: está certo?" if x[1] == "A" else "ainda existe? onde fica?" if x[1] == "D" else "onde fica?"}</small></li>' for x in l[:200]) + '</ul>')
        if g.get('lx'): o.append(f'<p class="note">E mais {sum(g["lx"].values())} com o nome por confirmar ({e(self._plural(g["lx"]))}): a folha da junta traz a lista completa.</p>')
        assunto = f'Património de {nome} ({conc})'
        corpo = 'Nome do sítio | onde fica (morada, lugar ou ponto no mapa) | visita-se? quando? | fotografia (se puder)\n\n'
        from urllib.parse import quote
        o.append(f'<p><a class="btn" href="mailto:estamos@decaminho.pt?subject={quote(assunto)}&amp;body={quote(corpo)}">Indicar onde fica</a> '
                 f'<a class="btn sec" href="data:text/csv;charset=utf-8,{quote(self._csv(g, conc))}" download="{self.slug(conc)}-{g["s"]}.csv">Folha para preencher (Excel)</a></p>'
                 '<p class="note">É da junta ou da câmara? A folha traz a lista; preencha e devolva para estamos@decaminho.pt. Os dados enviados ficam com o vosso nome («Dados fornecidos pela Junta de Freguesia de…») e licença CC BY 4.0. <a href="../../../contribuir/">Como contribuir</a>.</p>')
        return '\n'.join(o)

    def _csv(self, g, conc):
        linhas = ['﻿sítio;freguesia;concelho;onde fica (morada ou lugar);latitude;longitude;visita-se? quando?;nota']
        for x in g.get('l', []): linhas.append(f'{x[0]};{g["nome"]};{conc};;;;;')
        linhas += [f';{g["nome"]};{conc};;;;;'] * 10
        return '\r\n'.join(linhas)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    asf = pathlib.Path(args[0] if args else '../asfeiras').resolve()
    unid = pathlib.Path(args[1] if len(args) > 1 else '/mnt/project-files/juntas/unidades-por-junta.csv')
    copiar_camaras(asf)
    copiar_turismo(asf)
    if '--so-camaras' not in sys.argv: calcular(asf, unid)
