#!/usr/bin/env python3
"""Páginas estáticas para o Google (13 nov 2026, plano da v1, incremento 6).

Gera, a partir do locais.js (que vem da base comum) e do lendas.js:
  terras/<concelho>/index.html   uma página por concelho: o que ver, por importância, e o passeio a pé
  locais/<local>/index.html      uma página por monumento nacional, de interesse público ou património mundial
  terras/index.html               lista de todos os concelhos
  caminhos/<a>-<b>/index.html     «o que ver entre A e B» para as idas mais procuradas (14 nov 2026)
  paragens/…/index.html          «Portugal em 100 paragens», distritos em 30 e concelhos em 10/25/50 (17 nov 2026; precisa do anos.js)
  series/<série>/index.html       séries de monumentos (pelourinhos, Misericórdias…) e series/vilas/, o kit da vila medieval (15 nov 2026)
  sitemap.xml                     todas as páginas, com endereços https://decaminho.pt/...
Correr depois de mudar os locais:   python3 ferramentas/paginas_site.py
Até ao lançamento suave as páginas levam noindex (o robots.txt também fecha o site). No lançamento:
    python3 ferramentas/paginas_site.py --publico
"""
import html, json, pathlib, re, shutil, sys, unicodedata
from urllib.parse import quote
from collections import defaultdict

raiz = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://decaminho.pt/'
PUBLICO = '--publico' in sys.argv
GRUPOS = [  # como no mapa (CATS do index.html)
    ('Património mundial e monumentos nacionais', lambda c: 'mundial' in c or 'monumento nacional' in c or 'bem de interesse cultural' in c),
    ('Interesse público', lambda c: 'interesse publico' in c and 'vias' not in c),
    ('Interesse municipal', lambda c: ('municipal' in c or 'valor local' in c or 'valor regional' in c) and 'vias' not in c),
    ('Em vias de classificação, em estudo ou em sítio classificado', lambda c: 'vias' in c or 'estudo' in c or 'incluido' in c),
]
COM_PAGINA = 2  # os dois primeiros grupos têm página própria


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'


def grupo(m):
    c = norm(m['classif'])
    for i, (_, f) in enumerate(GRUPOS):
        if f(c): return i
    return None


def ler(js, chave):
    s = (raiz / js).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1]) if chave is None else json.loads(s[s.index('{'):s.rindex('}') + 1])[chave]


def curto(s):
    s = str(s or '')
    if len(s) <= 70: return s
    c = re.search(r',| incluindo| compreendendo| constituído', s)
    return s[:c.start()] if c and 15 < c.start() < 70 else re.sub(r'\s+\S*$', '', s[:67]) + '…'


e = lambda s: html.escape(str(s or ''), quote=True)


TEMPOS = [(r'mosteiro|convento|\bse\b|catedral|basilica|palacio|paco\b', '45 min por fora, 1h30 se entrares'),
          (r'castelo|fortaleza|forte\b|cidadela|muralha|torre de menagem', '30 a 45 min'),
          (r'centro historico|nucleo|aldeia|bairro|vila |zona historica', '1 a 2 h a pé'),
          (r'museu|jardim|parque|mata\b|quinta', 'cerca de 1 h'),
          (r'anta|dolmen|castro|citania|villa|ruinas|arqueolog|necropole|menir|cromeleque|gravuras', '20 a 30 min'),
          (r'igreja|matriz|santuario|misericordia', '15 min por fora, 30 se entrares'),
          (r'capela|ermida|alminhas|cruzeiro|pelourinho|fonte|chafariz|padrao|marco|cruz\b|nicho|estatua|monumento a', '5 a 10 min'),
          (r'ponte|aqueduto|casa|solar|edificio|teatro|estacao|mercado|moinho', '10 a 15 min')]


def tempo_visita(m):  # as mesmas regras de segue.js (24 nov 2026)
    t = norm((m.get('tipo') or '') + ' ' + m['nome'])
    return next((v for r, v in TEMPOS if re.search(r, t)), 'cerca de 15 min')


def thumb(img, w=640):
    return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + e(img.replace(' ', '_')) + f'?width={w}'


def pagina(prefixo, titulo, descricao, corpo, endereco, jsonld=None, imagem=None, indexar=True, migalhas=None):
    # indexar=False (24 nov 2026): páginas sem conteúdo próprio ficam fora do Google mesmo depois do lançamento
    # migalhas: [(nome, endereço), …] dá o caminho «Início › Terras › …» visível e em BreadcrumbList
    # imagem de partilha (19 nov 2026): a fotografia do sítio no WhatsApp e nas redes, em vez do logótipo genérico
    if not imagem and jsonld and isinstance(jsonld.get('image'), str): imagem = jsonld['image']
    if imagem and not imagem.startswith('http'): imagem = thumb(imagem, 1200).replace('&amp;', '&')
    elif imagem and 'Special:FilePath' in imagem and '?width=' not in imagem: imagem += '?width=1200'
    og_img = e(imagem) if imagem else SITE + 'marca/partilha.png'
    cartao = 'summary_large_image' if imagem else 'summary'
    robots = '' if (PUBLICO and indexar) else '<meta name="robots" content="noindex">\n'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ''
    if migalhas:
        mig = [('Início', '')] + list(migalhas)
        ld += '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(mig)]}, ensure_ascii=False) + '</script>\n'
        corpo = '<p class="note migalhas">' + ' › '.join(f'<a href="{prefixo}{u}">{e(n)}</a>' for n, u in mig[:-1]) + f' › {e(mig[-1][0])}</p>\n' + corpo
    return f'''<!doctype html>
<html lang="pt-PT">
<head>
{robots}<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1f">
<title>{e(titulo)} · De Caminho</title>
<meta name="description" content="{e(descricao)}">
<link rel="canonical" href="{SITE}{endereco}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(descricao)}"><meta property="og:locale" content="pt_PT">
<meta property="og:type" content="website"><meta property="og:site_name" content="De Caminho"><meta property="og:url" content="{SITE}{endereco}"><meta property="og:image" content="{og_img}"><meta name="twitter:card" content="{cartao}">
<link rel="icon" href="{prefixo}marca/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{prefixo}marca/icone-180.png">
<link href="{prefixo}fontes/fontes.css" rel="stylesheet">
<link rel="stylesheet" href="{prefixo}paginas.css">
{ld}</head>
<body>
<header>
  <a class="brand" href="{prefixo}">
    <img src="{prefixo}marca/simbolo.svg" width="34" height="34" alt="">
    <div><h1>De Caminho</h1><small>Aproveita cada ida.</small></div>
  </a>
  <nav><a class="casa" href="{prefixo}#inicio">Início</a><a href="{prefixo}#mapa">Mapa</a><a href="{prefixo}explorar/">Explorar</a><a href="{prefixo}caderno/">Caderno</a></nav>
</header>
<main>
{corpo}
</main>
<footer>Dados: Património Cultural, I.P. (Ulysses, SIPA, Atlas do Património, CC BY-NC 4.0), Wikidata (CC0), Wikipédia (CC BY-SA), Wikimedia Commons. · <a href="{prefixo}contribuir/">Contribuir com dados</a> · <a href="{prefixo}privacidade/">Privacidade</a></footer>
<script src="{prefixo}marca/lema.js"></script>
</body>
</html>
'''

# «O que ver entre A e B» (14 nov 2026): as idas mais procuradas. O corredor é a linha reta com 12 km para cada lado
# (20 km nas idas com mais de 150 km; a página não pede rotas a ninguém); no site, «Ver a ida no mapa» calcula o caminho pela estrada.
CIDADES = {'Lisboa': (38.7223, -9.1393), 'Porto': (41.1579, -8.6291), 'Coimbra': (40.2033, -8.4103), 'Braga': (41.5454, -8.4265),
           'Faro': (37.0194, -7.9304), 'Évora': (38.5714, -7.9135), 'Aveiro': (40.6405, -8.6538), 'Viseu': (40.6566, -7.9125),
           'Leiria': (39.7436, -8.8071), 'Setúbal': (38.5244, -8.8882), 'Guimarães': (41.4425, -8.2918), 'Viana do Castelo': (41.6932, -8.8329),
           'Vila Real': (41.3006, -7.7441), 'Bragança': (41.8061, -6.7567), 'Guarda': (40.5373, -7.2676), 'Castelo Branco': (39.8222, -7.4909),
           'Portalegre': (39.2967, -7.4285), 'Santarém': (39.2362, -8.6859), 'Beja': (38.0151, -7.8632), 'Tomar': (39.6036, -8.4153),
           'Sintra': (38.8029, -9.3817), 'Óbidos': (39.3606, -9.1571), 'Lagos': (37.1028, -8.6730), 'Elvas': (38.8809, -7.1628),
           'Chaves': (41.7406, -7.4689), 'Lamego': (41.0970, -7.8096), 'Peniche': (39.3558, -9.3811), 'Nazaré': (39.6012, -9.0701)}
IDAS = [('Lisboa', x) for x in ('Porto', 'Faro', 'Coimbra', 'Évora', 'Tomar', 'Óbidos', 'Nazaré', 'Leiria', 'Setúbal', 'Sintra', 'Santarém',
        'Elvas', 'Castelo Branco', 'Beja', 'Lagos', 'Peniche', 'Aveiro', 'Viseu', 'Guarda', 'Portalegre')] + \
       [('Porto', x) for x in ('Braga', 'Guimarães', 'Coimbra', 'Aveiro', 'Viseu', 'Vila Real', 'Bragança', 'Viana do Castelo', 'Lamego',
        'Chaves', 'Faro', 'Guarda')] + \
       [('Coimbra', 'Viseu'), ('Coimbra', 'Tomar'), ('Coimbra', 'Leiria'), ('Coimbra', 'Guarda'), ('Évora', 'Faro'), ('Évora', 'Beja'),
        ('Évora', 'Elvas'), ('Faro', 'Lagos'), ('Braga', 'Viana do Castelo')]

# idas alargadas (24 nov 2026, estratégia de crescimento, bloco 10): mais 22 terras e pares automáticos até 150 idas (300 páginas,
# nos dois sentidos). Coordenadas das terras novas: o centro do concelho no concelhos.js. Peso: Lisboa e Porto 5, capitais de distrito 3, outras 2;
# entre 35 e 320 km em linha reta; os pares com mais peso e menos distância primeiro. As 41 idas feitas à mão ficam primeiro.
MAIS_TERRAS = ['Figueira da Foz', 'Caldas da Rainha', 'Covilhã', 'Ponte de Lima', 'Tavira', 'Sines', 'Mértola', 'Mirandela', 'Amarante', 'Vila Nova de Foz Côa',
               'Batalha', 'Alcobaça', 'Marvão', 'Estremoz', 'Peso da Régua', 'Torres Vedras', 'Cascais', 'Mafra', 'Vila Viçosa', 'Ourém', 'Silves', 'Barcelos']
CAPITAIS = {'Coimbra', 'Braga', 'Faro', 'Évora', 'Aveiro', 'Viseu', 'Leiria', 'Setúbal', 'Viana do Castelo', 'Vila Real', 'Bragança', 'Guarda', 'Castelo Branco', 'Portalegre', 'Santarém', 'Beja'}
N_IDAS = 150


def _alargar_idas():
    import math
    try:
        s = (raiz / 'concelhos.js').read_text(encoding='utf-8'); C = json.loads(s[s.index('{'):s.rindex('}') + 1])['c']
    except (OSError, ValueError): return
    cen = {c[0]: (c[2], c[3]) for c in C}
    for t in MAIS_TERRAS:
        if t in cen and t not in CIDADES: CIDADES[t] = cen[t]
    w = lambda c: 5 if c in ('Lisboa', 'Porto') else 3 if c in CAPITAIS else 2
    km = lambda a, b: math.hypot((CIDADES[a][0] - CIDADES[b][0]) * 110.6, (CIDADES[a][1] - CIDADES[b][1]) * 85.5)
    feitas = {frozenset(p) for p in IDAS}; cand = []
    nomes = sorted(CIDADES)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            if frozenset((a, b)) in feitas: continue
            d = km(a, b)
            if 35 <= d <= 320: cand.append((-(w(a) + w(b)) + d / 120, a, b))
    cand.sort()
    for _, a, b in cand[:max(0, N_IDAS - len(IDAS))]:
        IDAS.append((a, b) if w(a) >= w(b) else (b, a))


_alargar_idas()

# passagens pelo meio, para o corredor seguir o caminho habitual
VIA = {('Lisboa', 'Porto'): ['Leiria', 'Coimbra', 'Aveiro'], ('Lisboa', 'Faro'): ['Setúbal', 'Beja'], ('Lisboa', 'Aveiro'): ['Leiria', 'Coimbra'],
       ('Lisboa', 'Viseu'): ['Santarém', 'Coimbra'], ('Lisboa', 'Guarda'): ['Santarém', 'Castelo Branco'], ('Porto', 'Faro'): ['Coimbra', 'Leiria', 'Santarém', 'Évora', 'Beja'],
       ('Lisboa', 'Lagos'): ['Setúbal'], ('Lisboa', 'Castelo Branco'): ['Santarém'], ('Porto', 'Guarda'): ['Viseu'], ('Lisboa', 'Coimbra'): ['Leiria']}


def caminhos(M, PORQUE):
    import math
    def xy(la, lo): return (lo * 111.32 * math.cos(math.radians(39.5)), la * 110.57)
    def km(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
    pq, nomes = PORQUE.get('q', {}), PORQUE.get('n', {})
    def pts(m):
        c = norm(m['classif']); s = 12 if 'mundial' in c else 10 if 'monumento nacional' in c else 6
        menos = 5 if re.match(r'(pelourinho|cruzeiro|padr[aã]o|marco|chafariz|fonte|lápide|lapide|casa |edif)', norm(m['nome'])) else 0
        return s + (2 if m['img'] else 0) + (2.5 if m['wp'] else 0) + (4 if pq.get(m['qid']) else 0) - menos
    cand = [m for m in M if m['g'] is not None and m['g'] < COM_PAGINA and (m['img'] or m['wp'])]
    for m in cand: m['_xy'] = xy(m['lat'], m['lon'])
    urls, lista = [], []
    for a, b in IDAS:
        P = [xy(*CIDADES[c]) for c in [a] + VIA.get((a, b), []) + [b]]; A, B = P[0], P[-1]
        L = sum(km(P[i], P[i + 1]) for i in range(len(P) - 1)); larg = 20 if L > 150 else 12
        perto = []
        for m in cand:
            best = None; acc = 0
            for i in range(len(P) - 1):
                p0, p1 = P[i], P[i + 1]; ls = km(p0, p1); ux, uy = (p1[0] - p0[0]) / ls, (p1[1] - p0[1]) / ls
                dx, dy = m['_xy'][0] - p0[0], m['_xy'][1] - p0[1]; t = dx * ux + dy * uy
                ok = (-3 if i == 0 else 0) < t < ls + (3 if i == len(P) - 2 else 0.001)
                d = abs(dx * uy - dy * ux)
                if ok and d <= larg and (best is None or d < best[0]): best = (d, acc + t)
                acc += ls
            if best: perto.append((best[1], m))
        # os melhores de cada troço, para não ficarem todos à porta das cidades
        tro = max(4, round(L / 40)); esc = []
        for i in range(tro):
            fat = sorted((x for x in perto if i * L / tro <= x[0] < (i + 1) * L / tro or (i == 0 and x[0] < 0) or (i == tro - 1 and x[0] >= L)), key=lambda x: -pts(x[1]))
            esc += fat[:max(2, 18 // tro)]
        esc = sorted({id(m): (t, m) for t, m in esc}.values(), key=lambda x: x[0])[:20]
        if len(esc) < 3: continue
        u = f'caminhos/{slug(a)}-{slug(b)}/'
        de = lambda c: ('do ' if c == 'Porto' else 'de ') + e(c)
        onde = lambda d, c: f'logo à saída {de(c)}' if d < 4 else f'a cerca de {round(d)} km {de(c)}'
        nome = lambda m: nomes.get(m['qid']) or curto(m['nome'])
        desc = f'O que ver entre {a} e {b}: {len(esc)} sítios classificados perto do caminho, de {nome(esc[0][1])} a {nome(esc[-1][1])}, com o desvio pela estrada no mapa.'
        corpo = [f'<h2>O que ver entre {e(a)} e {e(b)}</h2>',
                 f'<p class="lead">{len(esc)} sítios de património classificado perto do caminho, pela ordem em que os encontras. Cerca de {round(L)} km.</p>',
                 f'<p><a class="btn" href="../../#ida={quote(a)};{quote(b)};2"><b>Ver a ida no mapa, com o desvio pela estrada</b></a></p>', '<ol>']
        for t, m in esc:
            ln = f'<a href="../../{m["url"]}">{e(nome(m))}</a>' if 'url' in m else e(nome(m))
            corpo.append(f'<li><b>{ln}</b> <span class="note">· {e(m["conc"])} · {e(m["classif"])} · {onde(t, a)}</span>'
                         + (f'<br>{e(pq[m["qid"]])}' if pq.get(m['qid']) else '') + '</li>')
        corpo.append('</ol>')
        corpo.append(f'<p class="note">As distâncias são aproximadas; no mapa calculamos o caminho e o desvio pela estrada. No sentido contrário: <a href="../{slug(b)}-{slug(a)}/">de {e(b)} para {e(a)}</a>.</p>')
        corpo.append(f'<p><a href="../../terras/{slug(a)}/">O que ver em {e(a)}</a> · <a href="../../terras/{slug(b)}/">O que ver em {e(b)}</a> · <a href="../">Outros caminhos</a></p>')
        ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'O que ver entre {a} e {b}', 'url': SITE + u,
              'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': nome(m)} for i, (_, m) in enumerate(esc)]}
        for (x, y, ux_) in ((a, b, u), (b, a, f'caminhos/{slug(b)}-{slug(a)}/')):
            c2 = corpo if x == a else [c.replace(f'entre {e(a)} e {e(b)}', f'entre {e(b)} e {e(a)}') for c in corpo[:1]] + \
                 [f'<p class="lead">{len(esc)} sítios de património classificado perto do caminho, pela ordem em que os encontras. Cerca de {round(L)} km.</p>',
                  f'<p><a class="btn" href="../../#ida={quote(b)};{quote(a)};2"><b>Ver a ida no mapa, com o desvio pela estrada</b></a></p>', '<ol>'] + \
                 [f'<li><b>{(chr(60) + "a href=" + chr(34) + "../../" + m["url"] + chr(34) + chr(62) + e(nome(m)) + "</a>") if "url" in m else e(nome(m))}</b> <span class="note">· {e(m["conc"])} · {e(m["classif"])} · {onde(L - t, b)}</span>'
                  + (f'<br>{e(pq[m["qid"]])}' if pq.get(m['qid']) else '') + '</li>' for t, m in reversed(esc)] + ['</ol>',
                  f'<p class="note">As distâncias são aproximadas; no mapa calculamos o caminho e o desvio pela estrada. No sentido contrário: <a href="../{slug(a)}-{slug(b)}/">de {e(a)} para {e(b)}</a>.</p>', corpo[-1]]
            d2 = desc if x == a else f'O que ver entre {b} e {a}: {len(esc)} sítios classificados perto do caminho, de {nome(esc[-1][1])} a {nome(esc[0][1])}, com o desvio pela estrada no mapa.'
            ld2 = dict(ld, name=f'O que ver entre {x} e {y}', url=SITE + ux_)
            pth = raiz / ux_; pth.mkdir(parents=True, exist_ok=True)
            (pth / 'index.html').write_text(pagina('../../', f'O que ver entre {x} e {y}', d2, '\n'.join(c2), ux_, ld2, next((m['img'] for _, m in esc if m.get('img')), None)), encoding='utf-8')
            urls.append(ux_); lista.append((x, y, ux_, len(esc)))
    corpo = ['<h2>Caminhos</h2>', '<p class="lead">O que ver entre duas terras, pela ordem em que o encontras. Escolhe a tua ida ou abre o mapa e escreve de onde partes e para onde vais. Vais por autoestrada? Vê as <a href="../estradas/">estradas, saída a saída</a>. Queres um dia inteiro? Vê os <a href="../roteiros/">roteiros de um dia</a>.</p>', '<ul>'] + \
            [f'<li><a href="../{u}">{e(x)} → {e(y)}</a> <span class="note">· {n} sítios</span></li>' for x, y, u, n in sorted(lista, key=lambda r: (norm(r[0]), norm(r[1])))] + ['</ul>']
    (raiz / 'caminhos').mkdir(exist_ok=True)
    (raiz / 'caminhos' / 'index.html').write_text(pagina('../', 'Caminhos', 'O que ver entre duas terras de Portugal: património classificado perto do caminho, pela ordem em que o encontras.', '\n'.join(corpo), 'caminhos/'), encoding='utf-8')
    print(f'Caminhos: {len(lista)} páginas.')
    return urls


# Séries de monumentos e kit da vila medieval (15 nov 2026): a partir do series.js (ferramentas/series_site.py)
def series_paginas(M, PORQUE):
    try: S = ler('series.js', None)
    except (OSError, ValueError): return []
    num = lambda v: str(int(v)) if float(v).is_integer() else json.dumps(v)
    por = {num(m['lat']) + ',' + num(m['lon']): m for m in M}
    nomes = PORQUE.get('n', {})
    nome = lambda m: nomes.get(m['qid']) or curto(m['nome'])
    lig = lambda m: (f'<a href="../../{m["url"]}">{e(nome(m))}</a>' if 'url' in m else f'<a href="../../#ver={m["lat"]},{m["lon"]}">{e(nome(m))}</a>')
    shutil.rmtree(raiz / 'series', ignore_errors=True)
    urls, lista = [], []
    # concelho de um ponto do OSM: o do local do património mais perto (grelha de 0,1°)
    grelha = defaultdict(list)
    for m in M: grelha[(int(m['lat'] * 10), int(m['lon'] * 10))].append(m)
    def conc_de(la, lo):
        best, bd = '', 1e9
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for m in grelha.get((int(la * 10) + dx, int(lo * 10) + dy), ()):
                    d = (m['lat'] - la) ** 2 + ((m['lon'] - lo) * .78) ** 2
                    if d < bd: best, bd = m['conc'], d
        return best or 'Sem concelho'
    for sid, fam, tit, txt, sab, ordem, mem, um, varios, *resto in S['s']:
        osm = resto[0] if resto else []
        lig_of = resto[1] if len(resto) > 1 else None
        ms = []
        for x in mem:
            k, ex = (x[0], x[1]) if isinstance(x, list) else (x, None)
            if k in por: ms.append((por[k], ex))
        if not ms and not osm: continue
        u = f'series/{sid}/'
        if fam == 'igrejas': tit = f'{S["f"][fam]}: {tit}'  # «Curiosidades» sozinho não diz nada (19 nov 2026)
        tot = len(ms) + len(osm)
        desc = f'{tit}: {tot} {varios if tot != 1 else um} em Portugal, ' + ('pela ordem do caminho.' if ordem == 'caminho' else 'pela ordem dos acontecimentos.' if ordem == 'data' else 'de norte para sul.') + ' ' + txt[:160].rsplit(' ', 1)[0] + '…'
        corpo = [f'<h2>{e(tit)}</h2>', f'<p class="lead">{e(txt)}</p>']
        if sab: corpo.append(f'<div class="card"><p><b>Sabias que…</b> {e(sab)}</p></div>')
        if lig_of: corpo.append(f'<p>Proposto por {e(lig_of[1])}: <a href="{e(lig_of[0])}" rel="noopener nofollow">ver a rota no site oficial</a>.</p>')
        if ms: corpo.append(f'<p>{len(ms)} {e(varios if len(ms) != 1 else um)} no inventário do património, ' + ('pela ordem do caminho (km aproximado desde o início).' if ordem == 'caminho' else 'pela ordem dos acontecimentos.' if ordem == 'data' else 'de norte para sul.')
                     + ' Vais de um sítio a outro? No mapa, a <a href="../../#mapa">caderneta da ida</a> diz quantos tens pelo caminho.</p>')
        corpo.append('<ol>')
        for m, ex in ms:
            extra = f'km {ex} · ' if ordem == 'caminho' and ex is not None else (f'foral de {ex} · ' if sid == 'forais-manuelinos' and ex else (f'{ex} · ' if isinstance(ex, str) else ''))
            corpo.append(f'<li>{lig(m)} <span class="note">· {extra}{e(", ".join(x for x in (m["freg"], m["conc"]) if x))}</span></li>')
        corpo.append('</ol>')
        if osm:
            pc = defaultdict(list)
            for o in osm: pc[conc_de(o[0], o[1])].append(o)
            if fam == 'terra':
                corpo.append(f'<h3>No inventário geológico: mais {len(osm)}</h3><p class="note">Geossítios do Inventário Nacional de Património Geológico (LNEG, CC BY 4.0; ICNF, dados abertos), dos Açores (Governo dos Açores, CC BY 4.0), geomonumentos de Lisboa (Câmara Municipal de Lisboa, CC0) e formações do OpenStreetMap (ODbL), recolhidos a 16/11/2026. Não têm ficha; no mapa aparecem com o símbolo 🪨 e na caderneta da ida. Por concelho:</p><ul>')
            else:
                corpo.append(f'<h3>No OpenStreetMap: mais {len(osm)}</h3><p class="note">Mapeados por voluntários no OpenStreetMap (dados © contribuidores do OpenStreetMap, ODbL), recolhidos a 15/11/2026. Não têm ficha; no mapa aparecem na caderneta da ida. Por concelho:</p><ul>')
            for c in sorted(pc, key=lambda c: (-len(pc[c]), norm(c))):
                nomes_c = sorted({o[2] for o in pc[c] if len(o) > 2 and not re.match(r'^(moinho|azenha)s? de (vento|agua|água|mare|maré)$', norm(o[2]))})[:4]
                corpo.append(f'<li><b>{e(c)}</b> <span class="note">· {len(pc[c])}' + (f' · {e(", ".join(nomes_c))}' if nomes_c else '') + '</span></li>')
            corpo.append('</ul>')
        corpo.append('<p><a href="../">Todas as séries</a> · <a href="../vilas/">O kit da vila medieval</a></p>')
        ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': tit, 'url': SITE + u, 'numberOfItems': tot}
        p = raiz / u; p.mkdir(parents=True, exist_ok=True)
        (p / 'index.html').write_text(pagina('../../', tit, desc, '\n'.join(corpo), u, ld, next((m['img'] for m, _ in ms if m.get('img')), None)), encoding='utf-8')
        urls.append(u); lista.append((S['f'].get(fam, fam), tit, u, tot))
    # o kit da vila medieval: todas as vilas, por concelho
    P = [('foral', 'foral'), ('pelourinho', 'pelourinho'), ('camara', 'câmara e cadeia'), ('matriz', 'matriz'), ('misericordia', 'Misericórdia'), ('feira', 'rossio e feira')]
    k = S['k']
    corpo = [f'<h2>{e(k["titulo"])}</h2>', f'<p class="lead">{e(k["texto"])}</p>',
             f'<p>{len(S["v"])} vilas e antigos concelhos, com o que cada uma ainda tem. «·» quer dizer que não o encontrámos no inventário do património (pode existir). O foral vem do Pinho Leal (<i>Portugal Antigo e Moderno</i>, 1873–1890); onde ainda não o lemos, o pelourinho é o sinal de que houve foral.</p>']
    por_conc = defaultdict(list)
    for v in S['v']: por_conc[v[1]].append(v)
    for conc in sorted(por_conc, key=norm):
        corpo.append(f'<h3>{e(conc)}</h3><ul>')
        for nome_v, _, lat, lon, tem, q in sorted(por_conc[conc], key=lambda v: (-v[4], norm(v[0]))):
            pc = ', '.join(('✓ ' if q.get(c) else '· ') + t + (f' ({q["foral"][1]}, {q["foral"][2]})' if c == 'foral' and q.get('foral') and q['foral'][0] == 'sim' and q['foral'][2] else '') for c, t in P)
            corpo.append(f'<li><a href="../../#ver={lat},{lon}"><b>{e(nome_v)}</b></a> <span class="note">· {tem} de 6 · {e(pc)}{" · com castelo ou muralhas" if q.get("castelo") else ""}</span></li>')
        corpo.append('</ul>')
    corpo.append('<p><a href="../">Todas as séries</a></p>')
    p = raiz / 'series' / 'vilas'; p.mkdir(parents=True, exist_ok=True)
    seis = sum(1 for v in S['v'] if v[4] == 6)
    (p / 'index.html').write_text(pagina('../../', k['titulo'], f'Foral, pelourinho, câmara e cadeia, igreja matriz, Misericórdia, rossio e feira: o que ainda tem cada uma das {len(S["v"])} vilas medievais de Portugal ({seis} têm as seis peças).', '\n'.join(corpo), 'series/vilas/'), encoding='utf-8')
    urls.append('series/vilas/')
    corpo = ['<h2>Séries</h2>', '<p class="lead">Todas as terras com concelho tinham pelourinho; quase todas as vilas, uma Misericórdia. Estas regularidades dão séries que se seguem pelo país, como uma caderneta. No mapa, cada ficha diz de que séries faz parte, e cada ida conta as séries que tens pelo caminho.</p>',
             f'<p><a class="btn" href="vilas/"><b>{e(k["titulo"])}</b></a> <span class="note">· {len(S["v"])} vilas</span></p>']
    fam_ant = None
    for fam, tit, u, n in lista:
        if fam != fam_ant: corpo.append(('</ul>' if fam_ant else '') + f'<h3>{e(fam)}</h3><ul>'); fam_ant = fam
        corpo.append(f'<li><a href="../{u}">{e(tit)}</a> <span class="note">· {n}</span></li>')
    # caminhos laicos (15 nov 2026): página feita à mão em caminho-da-liberdade/, não gerada aqui
    corpo.append('</ul><h3>Caminhos laicos</h3><ul>')
    corpo.append('<li><a href="../caminho-da-liberdade/">Caminho da Liberdade</a> <span class="note">· Santarém → Largo do Carmo, 5 etapas a pé, com passaporte</span></li><li><a href="../caminhos-laicos/">Todos os caminhos a pé</a> <span class="note">· Geira, Resistência, Linhas de Torres, Atlântico, Jacinto, Fim do Mundo e Raia</span></li>')
    corpo.append('</ul><h3>Passaporte de coleções</h3><ul>')
    # passaporte de coleções (16 nov 2026): página feita à mão em passaporte/, dados em colecoes.js (ferramentas/colecoes_site.py)
    corpo.append('<li><a href="../passaporte/">Faróis, praias, castelos, antas e mais</a> <span class="note">· 18 coleções com percurso, carimbos e certificado</span></li>')
    corpo.append('</ul><h3>Palavras do caminho</h3><ul>')
    # palavras do caminho (16 nov 2026): página feita à mão em palavras/, dados em palavras.js (ferramentas/palavras_site.py)
    corpo.append('<li><a href="../palavras/">Palavras, esquemas «Ler um monumento» e cartas dos santos</a> <span class="note">· retábulo, ameia, mamoa… e o jogo «Quem é este santo?»</span></li>')
    corpo.append('</ul>')
    urls.append('caminho-da-liberdade/')
    # caminhos laicos gerados por ferramentas/caminhos_laicos.py (20 nov 2026)
    urls.append('caminhos-laicos/')
    urls.append('caminho-da-geira/')
    urls.append('caminho-da-resistencia/')
    urls.append('caminho-das-linhas-de-torres/')
    urls.append('caminho-do-atlantico/')
    urls.append('caminho-de-jacinto/')
    urls.append('caminho-do-fim-do-mundo/')
    urls.append('caminho-da-raia/')

    urls.append('passaporte/')
    urls.append('palavras/')
    (raiz / 'series' / 'index.html').write_text(pagina('../', 'Séries de monumentos', 'Pelourinhos, Misericórdias, castelos da raia, caminhos de Santiago e de Fátima, marcos miliários, pontes antigas, moinhos: séries para seguir pelo país.', '\n'.join(corpo), 'series/'), encoding='utf-8')
    print(f'Séries: {len(lista)} páginas e a das vilas.')
    return urls


# «Sair na próxima» (17 nov 2026): uma página por autoestrada ou via rápida, «A1, saída a saída», a partir do saidas.js
# (ferramentas/saidas_site.py). O valor de cada sítio é o mesmo do mapa (scoreOf do index.html); o tempo é uma estimativa:
# caminho 35 % mais longo do que a linha reta, a uns 45 km/h, e um minuto para sair (como no sair.js).
PESO_TIPO = {"igreja": 1.12, "capela": 1.13, "casa": 1.13, "muralha": 1.12, "convento": 1.16, "pelourinho": 1.03, "arqueo": 1.18, "ponte": 1.22, "cruzeiro": 1.17, "chafariz": 1.12}
TIPOS = [('pelourinho', r'pelourinho'), ('chafariz', r'chafariz|fonte|fontanario'), ('cruzeiro', r'cruzeiro|cruz '), ('muralha', r'muralha|cerca|torre|\bporta\b|castelo|fortaleza|baluarte'),
         ('convento', r'mosteiro|convento'), ('igreja', r'igreja|se |catedral|basilica|matriz'), ('capela', r'capela|ermida|santuario'), ('ponte', r'ponte|aqueduto'),
         ('casa', r'casa|edificio|predio|imovel|moradia|solar|palacete|palacio|habitacao'), ('arqueo', r'anta|dolmen|menir|castro|villa|romano|ruinas|necropole')]


def valor(m):
    c = norm(m['classif'])
    s = 12 if 'mundial' in c else 10 if 'monumento nacional' in c else 2.5 if 'vias' in c else 6 if 'interesse publico' in c else 4 if 'municipal' in c else 3
    if m['img']: s += 2
    if m['wp']: s += 2.5
    if re.match(r'(casa|edificio|predio|imovel|moradia|edificios)', norm(m['nome'])): s -= 1.5
    if m.get('idx'): s += .8 + .4 * min(m['idx'], 4)
    t = ' ' + norm(m['nome'] + ' ' + m['tipo']) + ' '
    for k, r in TIPOS:
        if re.search(r, t): s *= PESO_TIPO.get(k, 1); break
    return max(s, .5)


def estradas_paginas(M, PORQUE):
    import math
    try: S = ler('saidas.js', None)
    except (OSError, ValueError): return []
    shutil.rmtree(raiz / 'estradas', ignore_errors=True)
    pq, nomes = PORQUE.get('q', {}), PORQUE.get('n', {})
    nome = lambda m: nomes.get(m['qid']) or curto(m['nome'])
    def d(a, b, c, e_): return math.hypot((a - c) * 111.2, (b - e_) * 111.2 * math.cos(math.radians((a + c) / 2)))
    bons = [m for m in M if valor(m) >= 7]
    grade = defaultdict(list)
    for m in bons: grade[(int(m['lat'] * 10), int(m['lon'] * 10))].append(m)
    def sitios(la, lo, n=3):
        out = []
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for m in grade.get((int(la * 10) + a, int(lo * 10) + b), []):
                    x = d(la, lo, m['lat'], m['lon'])
                    if x <= 7: out.append((valor(m) - x * .7, x, m))
        out.sort(key=lambda r: -r[0]); return out[:n]
    minutos = lambda x: max(2, round(x * 1.35 / 45 * 60 + 1))
    por = defaultdict(dict)
    for e_, la, lo, ref, dest, ordem in S['s']:
        k = ref or dest or f'{la},{lo}'
        if k not in por[e_]: por[e_][k] = (ordem, ref, dest, la, lo)
    urls, lista = [], []
    for e_, (ref_e, hw) in enumerate(S['e']):
        if not re.match(r'(A|IC|IP|VR|VCI|CRIL|CREL)', ref_e): continue  # as estradas nacionais com um ou outro nó não têm página
        L = sorted(por[e_].values())
        linhas, n_bons, usados, subs = [], 0, set(), []
        for ordem, ref, dest, la, lo in L:
            st = sitios(la, lo)
            rot = (f'Saída {e(ref)}' + (f', {e(dest)}' if dest else '')) if ref else (f'Saída para {e(dest)}' if dest else 'Saída')
            if not st:
                linhas.append(f'<li class="note">{rot}</li>'); continue
            n_bons += 1
            itens = []
            for v, x, m in st:
                ln = f'<a href="../../{m["url"]}">{e(nome(m))}</a>' if 'url' in m else e(nome(m))
                itens.append(f'{ln} <span class="note">· {e(m["conc"])} · {e(m["classif"])} · a {f"{x:.1f}".replace(".", ",")} km da saída (uns {minutos(x)} min)</span>')
            m0 = st[0][2]
            # página própria da saída (bloco 10, 24 nov 2026): só com 2 ou mais sítios que valem o desvio
            if len(st) >= 2:
                ss = slug(f'saida-{ref}-{dest}' if ref else f'saida-{dest or ordem}')
                if ss not in usados:
                    usados.add(ss); subs.append((ss, ref, dest, la, lo)); rot = f'<a href="{ss}/">{rot}</a>'
            linhas.append(f'<li><b>{rot}</b><br>' + '<br>'.join(itens) + (f'<br><i>{e(pq[m0["qid"]])}</i>' if pq.get(m0['qid']) else '') + '</li>')
        if n_bons < 2: continue
        tipo = 'autoestrada' if ref_e.startswith('A') else 'via rápida'
        u = f'estradas/{slug(ref_e)}/'
        tit = f'{ref_e}, saída a saída'
        desc = f'O que ver em cada saída da {ref_e}: {n_bons} saídas com património classificado a poucos minutos, e quanto tempo se perde em cada paragem.'
        corpo = [f'<h2>{e(tit)}</h2>', f'<p class="lead">O que vale a pena a menos de 7 km de cada saída da {e(ref_e)} ({tipo}), e a quantos minutos fica. '
                 f'{n_bons} das {len(L)} saídas têm um sítio que merece o desvio.</p>', '<ol class="saidas">'] + linhas + ['</ol>',
                 '<p class="note">Tempos aproximados, pela estrada a partir da saída. Para uma paragem conte com ida e volta e uns 20 minutos lá. '
                 'No mapa, ao planear a ida, a caixa «Sair na próxima» mostra as saídas do seu caminho; de carro, com o GPS ligado, avisamos uns 4 km antes. '
                 'Saídas e números: OpenStreetMap (ODbL).</p>', '<p><a href="../">Outras estradas</a> · <a href="../../caminhos/">Caminhos</a> · <a href="../../">Abrir o mapa</a></p>']
        ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': tit, 'url': SITE + u}
        pth = raiz / u; pth.mkdir(parents=True, exist_ok=True)
        (pth / 'index.html').write_text(pagina('../../', tit, desc, '\n'.join(corpo), u, ld), encoding='utf-8')
        urls.append(u); lista.append((ref_e, u, n_bons, tipo))
        for ss, ref, dest, la, lo in subs:
            st = sitios(la, lo, 6); us = f'{u}{ss}/'
            nome_s = (f'Saída {ref} da {ref_e}' if ref else f'Saída da {ref_e}') + (f' ({dest})' if dest else '')
            itens = []
            for v, x, m in st:
                ln = f'<a href="../../../{m["url"]}">{e(nome(m))}</a>' if 'url' in m else e(nome(m))
                itens.append(f'<li><b>{ln}</b> <span class="note">· {e(m["conc"])} · {e(m["classif"])} · a {f"{x:.1f}".replace(".", ",")} km (uns {minutos(x)} min) · {e(tempo_visita(m))}</span>'
                             + (f'<br>{e(pq[m["qid"]])}' if pq.get(m['qid']) else '') + '</li>')
            dsc = f'{nome_s}: {len(st)} sítios que valem o desvio a menos de 7 km, de {nome(st[0][2])} a {nome(st[-1][2])}, e quanto tempo pede cada um.'
            cs = [f'<h2>{e(nome_s)}: o que ver perto</h2>', f'<p class="lead">Vale a pena sair aqui? A menos de 7 km desta saída da {e(ref_e)} há {len(st)} sítios que merecem a paragem.</p>', '<ol>'] + itens + ['</ol>',
                  f'<p><a class="btn" href="../../../#ver={la},{lo}"><b>Abrir no mapa, à volta da saída</b></a></p>',
                  f'<p class="note">Tempos aproximados pela estrada. Saídas: OpenStreetMap (ODbL).</p><p><a href="../">A {e(ref_e)}, saída a saída</a> · <a href="../../">Outras estradas</a></p>']
            pth = raiz / us; pth.mkdir(parents=True, exist_ok=True)
            (pth / 'index.html').write_text(pagina('../../../', f'{nome_s}: o que ver perto', dsc, '\n'.join(cs), us, {'@context': 'https://schema.org', '@type': 'ItemList', 'name': nome_s, 'url': SITE + us,
                'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': nome(m)} for i, (_, _, m) in enumerate(st)]}, next((m['img'] for _, _, m in st if m.get('img')), None),
                migalhas=[('Estradas', 'estradas/'), (ref_e, u), (nome_s, us)]), encoding='utf-8')
            urls.append(us)
    if not lista: return []
    ordem = lambda r: (r[0][:1] != 'A', re.sub(r'\d+', '', r[0]), int(re.sub(r'\D', '', r[0]) or 0))
    corpo = ['<h2>Estradas, saída a saída</h2>', '<p class="lead">Vai por autoestrada ou via rápida? Em cada saída, o que vale a pena a poucos minutos, e quanto tempo se perde. '
             'Para ver com calma em casa, ou para levar na viagem.</p>', '<ul>'] + \
            [f'<li><a href="../{u}">{e(r)}</a> <span class="note">· {t} · {n} saídas que valem a pena</span></li>' for r, u, n, t in sorted(lista, key=ordem)] + ['</ul>']
    (raiz / 'estradas').mkdir(exist_ok=True)
    (raiz / 'estradas' / 'index.html').write_text(pagina('../', 'Estradas, saída a saída', 'O que ver em cada saída das autoestradas e vias rápidas de Portugal: património classificado a poucos minutos de cada saída.', '\n'.join(corpo), 'estradas/'), encoding='utf-8')
    print(f'Estradas: {len(lista)} páginas.')
    return ['estradas/'] + urls



# «Portugal em 100 paragens» e «<concelho> em N paragens» (17 nov 2026, ideia 3.3 do relatório «ideias de outros mundos»):
# as paragens que contam a história do país, de cada distrito/região (30) e de cada concelho (10, 25 ou 50, conforme o
# património que tem), por ordem do tempo. Lista automática (classificação, fotografia, «porquê parar», variedade de tipos e
# épocas); afina-se à mão depois em PARAGENS_FIXAS. Anos: anos.js (Wikidata P571; «e» = estimado). Também gera o paragens.js,
# que a ficha do mapa usa para dizer «Paragem 3 de "Tomar em 25 paragens"» e o passaporte para os selos.
PARAGENS_FIXAS = {}  # slug -> [nomes por ordem], para afinar à mão (vazio: tudo automático)
ROMANOS = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI']


def _seculo(a):
    if a <= 0: return f'século {ROMANOS[min((-a) // 100 + 1, 21)]} a.C.' if a > -2100 else f'há uns {round((2026 - a) / 1000)} mil anos'
    return f'século {ROMANOS[min((a - 1) // 100 + 1, 21)]}'


def _quando(v):
    """texto da época: «1160», «século XII», «por volta do século XVI» (estimado)."""
    if v is None: return ''
    a, k = (v[0], v[1]) if isinstance(v, list) else (v, '')
    if k == 'e': return ('por volta do ' + _seculo(a)) if a > -2100 else _seculo(a)
    if k == 's': return _seculo(a)
    return str(a) if a > 0 else _seculo(a)


def _familia(m):
    t = ' ' + norm(m['nome'] + ' ' + m['tipo']) + ' '
    for k, r in TIPOS:
        if re.search(r, t): return k
    return norm(m['tipo']) or 'outro'


def paragens_paginas(M, PORQUE, terras_ok):
    import math
    try: ANOS = ler('anos.js', 'a')
    except (OSError, ValueError): return []
    shutil.rmtree(raiz / 'paragens', ignore_errors=True)
    pq, nomes = PORQUE.get('q', {}), PORQUE.get('n', {})
    nome = lambda m: nomes.get(m['qid']) or curto(m['nome'])
    try:  # distritos e regiões autónomas, como no passaporte do index.html
        s = (raiz / 'index.html').read_text(encoding='utf-8'); i = s.index('const DISTRITOS=') + len('const DISTRITOS=')
        DIST = {c: d for d, cs in json.JSONDecoder().raw_decode(s[i:])[0].items() for c in cs}
    except (OSError, ValueError): DIST = {}

    def ano(m):
        v = ANOS.get(m['qid']) if m['qid'] else None
        if v is not None: return (v[0] if isinstance(v, list) else v), v
        return 9999, None  # sem data: ficam no fim, «data por confirmar»

    def pontos(m):
        s = valor(m) + (1.2 if m['qid'] in pq else 0)
        v = ANOS.get(m['qid']) if m['qid'] else None
        if v is not None: s += .4 if isinstance(v, list) and v[1] == 'e' else 1
        if not m['img']: s -= 2.5
        return s

    def escolher(cands, n, por_conc=None, por_seculo=None):
        cands = sorted(cands, key=lambda m: -pontos(m))[:max(n * 8, 60)]
        esc_, fam, conc, sec = [], defaultdict(int), defaultdict(int), defaultdict(int)
        while len(esc_) < n and cands:
            def sc(m):
                a = ano(m)[0]; s = pontos(m) * (0.72 ** fam[_familia(m)])
                if por_seculo: s *= 0.8 ** max(0, sec[a // 100] - por_seculo)
                if a == 9999: s *= .6
                return s
            ok = [m for m in cands if not (por_conc and conc[m['conc']] >= por_conc)
                  and not any((abs(m['lat'] - x['lat']) < .0015 and abs(m['lon'] - x['lon']) < .002) or nome(m) == nome(x) for x in esc_)]
            if not ok: break
            m = max(ok, key=sc); cands.remove(m); esc_.append(m)
            fam[_familia(m)] += 1; conc[m['conc']] += 1; sec[ano(m)[0] // 100] += 1
        return sorted(esc_, key=lambda m: (ano(m)[0], -pontos(m)))

    listas = []  # (slug, título, terra, descrição, [m])
    bons = [m for m in M if m['g'] is not None and m['g'] < 3]
    # Portugal em 100: monumentos nacionais e património mundial com fotografia; no máximo 3 por concelho
    nac = [m for m in M if m['g'] == 0 and m['img'] and (ano(m)[1] is not None or 'mundial' in norm(m['classif']))]
    mundial = [m for m in nac if 'mundial' in norm(m['classif'])]
    sel = escolher(nac, 100, por_conc=3, por_seculo=10)
    for m in mundial:  # o património mundial entra sempre (troca pelo de menos pontos que não seja mundial)
        if m in sel or any(abs(m['lat'] - x['lat']) < .01 and abs(m['lon'] - x['lon']) < .01 for x in sel): continue
        fora = min((x for x in sel if 'mundial' not in norm(x['classif'])), key=pontos)
        sel.remove(fora); sel.append(m)
    sel.sort(key=lambda m: (ano(m)[0], -pontos(m)))
    listas.append(('portugal', 'Portugal em 100 paragens', 'Portugal', 'A história de Portugal contada por 100 sítios, do mais antigo ao mais recente: das antas aos edifícios do século XX.', sel))
    # distritos e regiões: 30, no máximo 3 por concelho
    por_d = defaultdict(list)
    for m in bons:
        d = DIST.get(m['conc'].lower())
        if d: por_d[d].append(m)
    for d, ms in sorted(por_d.items(), key=lambda kv: norm(kv[0])):
        t = 'A Madeira' if d == 'Madeira' else 'Os Açores' if d == 'Açores' else 'O distrito de ' + d
        sel = escolher(ms, 30, por_conc=3, por_seculo=6)
        if len(sel) >= 15:
            de = 'da Madeira' if d == 'Madeira' else 'dos Açores' if d == 'Açores' else 'do distrito de ' + d
            listas.append(('distrito-' + slug(d), f'{t} em {len(sel)} paragens', t,
                           f'A história {de} contada por {len(sel)} sítios, do mais antigo ao mais recente, com no máximo três por concelho.', sel))
    # concelhos: 10, 25 ou 50
    por_c = defaultdict(list)
    for m in bons: por_c[m['conc']].append(m)
    for c, ms in sorted(por_c.items(), key=lambda kv: norm(kv[0])):
        n = 50 if len(ms) >= 250 else 25 if len(ms) >= 80 else 10
        extra = [m for m in M if m['conc'] == c and m['g'] == 3] if len(ms) < n else []
        sel = escolher(ms + extra, n)
        if len(sel) < 5: continue
        listas.append((slug(c), f'{c} em {len(sel)} paragens', c, '', sel))
    # páginas
    urls, idx = [], {}
    def li(i, m):
        k = f'{m["nome"]}|{m["lat"]}'
        _, v = ano(m); q = _quando(v)
        ln = f'<a href="../../{m["url"]}">{e(nome(m))}</a>' if 'url' in m else f'<a href="../../#ponto={m["lat"]},{m["lon"]},{e(quote(nome(m)))}">{e(nome(m))}</a>'
        foto = f'<img src="{thumb(m["img"], 160)}" alt="" loading="lazy" width="72" height="72">' if m['img'] else '<span class="sf" aria-hidden="true"></span>'
        txt = pq.get(m['qid'], '') if m['qid'] else ''
        return (f'<li data-k="{e(k)}">{foto}<div><span class="pn">{i}</span> <span class="pq">{e(q) if q else "data por confirmar"}</span>'
                f'<br><b>{ln}</b> <span class="note">· {e(", ".join(dict.fromkeys(x for x in (m["freg"], m["conc"]) if x)))}</span>'
                f'{"<br>" + e(txt) if txt else ""}</div></li>')
    js_l, js_k = [], {}
    for li_i, (sl, tit, terra, desc, ms) in enumerate(listas):
        u = 'paragens/' + ('' if sl == 'portugal' else sl + '/')
        pre = '../' if sl == 'portugal' else '../../'
        anos_txt = [q for q in (_quando(ano(m)[1]) for m in ms) if q]
        lead = desc or f'A história de {terra} contada por {len(ms)} sítios, do mais antigo ao mais recente.'
        corpo = [f'<h2>{e(tit)}</h2>', f'<p class="lead">{e(lead)}</p>',
                 f'<p><button type="button" class="btn" id="pouvir">▶ Ouvir a história</button> <span class="note" id="pprog" aria-live="polite"></span></p>',
                 '<ol class="parag">' + ''.join(li(i + 1, m).replace('../../', pre) for i, m in enumerate(ms)) + '</ol>',
                 '<p class="note">Lista feita automaticamente a partir do património classificado (importância, fotografia, «porquê parar», variedade de tipos e de épocas) e afinada aos poucos. '
                 'Datas da Wikidata; «por volta do…» quer dizer que a data é estimada pelo estilo ou pelo texto. Marca cada sítio como visto no mapa (ou na ficha) e, com todos, ganhas o selo desta lista no passaporte. '
                 'Falta alguma paragem? <a href="mailto:estamos@decaminho.pt?subject=' + quote('Paragens: ' + tit) + '">Diz-nos</a>.</p>']
        if sl == 'portugal':
            ds = [x for x in listas if x[0].startswith('distrito-')]; cs = [x for x in listas if x[0] != 'portugal' and not x[0].startswith('distrito-')]
            corpo.append('<h3>Por distrito e região</h3><p>' + ' · '.join(f'<a href="{x[0]}/">{e(x[2][0].upper() + x[2][1:])}</a>' for x in ds) + '</p>')
            corpo.append('<h3>Por concelho</h3><p class="note">Escreve o nome da tua terra:</p><p><input id="pbusca" list="pcs" placeholder="Ex.: Freixo de Espada à Cinta" style="width:100%;padding:10px 14px;border:1px solid var(--line);border-radius:999px;font:inherit;background:var(--card);color:var(--ink)"></p>'
                         '<datalist id="pcs">' + ''.join(f'<option value="{e(x[2])}">' for x in cs) + '</datalist>'
                         '<details><summary>Ver todos os concelhos</summary><p>' + ' · '.join(f'<a href="{x[0]}/">{e(x[1])}</a>' for x in cs) + '</p></details>')
        else:
            mais = [f'<a href="../">Portugal em 100 paragens</a>']
            if not sl.startswith('distrito-'):
                d = DIST.get(terra.lower())
                if d and any(x[0] == 'distrito-' + slug(d) for x in listas): mais.append(f'<a href="../distrito-{slug(d)}/">{"A Madeira" if d == "Madeira" else "Os Açores" if d == "Açores" else "O distrito de " + e(d)} em 30</a>')
                if slug(terra) in terras_ok: mais.append(f'<a href="../../terras/{slug(terra)}/">Tudo o que ver em {e(terra)}</a>')
                mais.append(f'<a href="../../#pe={e(terra)};120">Passear a pé em {e(terra)}</a>')
            corpo.append('<p>' + ' · '.join(mais) + '</p>')
        corpo.append(f'<script>window.PARAGENS_LISTA={json.dumps({"s": sl, "t": tit}, ensure_ascii=False)};</script><script src="{pre}paragens/paragens.js"></script>')
        p = raiz / u; p.mkdir(parents=True, exist_ok=True)
        ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': tit, 'numberOfItems': len(ms),
              'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': nome(m)} for i, m in enumerate(ms)]}
        (p / 'index.html').write_text(pagina(pre, tit, lead, '\n'.join(corpo), u, ld, next((m['img'] for m in ms if m.get('img')), None)).replace('</head>', PARAGENS_CSS + '</head>'), encoding='utf-8')
        urls.append(u)
        js_l.append([sl, tit, len(ms)])
        for i, m in enumerate(ms): js_k.setdefault(f'{m["nome"]}|{m["lat"]}', []).append([li_i, i + 1])
    (raiz / 'paragens.js').write_text('// «Portugal em N paragens» (listas e posições). Gerado por ferramentas/paginas_site.py: não editar à mão.\n'
                                      'const PARAGENS = ' + json.dumps({'l': js_l, 'k': js_k}, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    (raiz / 'paragens' / 'paragens.js').write_text(PARAGENS_JS, encoding='utf-8')
    print(f'Paragens: {len(listas)} listas ({sum(len(x[4]) for x in listas)} paragens).')
    return urls, {x[0] for x in listas}


PARAGENS_CSS = '''<style>
.parag{list-style:none;padding:0}.parag li{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px solid var(--line)}
.parag img,.parag .sf{flex:none;width:72px;height:72px;border-radius:10px;object-fit:cover;background:var(--soft)}
.parag .pn{display:inline-block;min-width:26px;text-align:center;background:var(--acc);color:var(--on);border-radius:999px;font-weight:700;font-size:13px;padding:1px 7px}
.parag .pq{font-size:13px;color:var(--mut);text-transform:uppercase;letter-spacing:.03em}.parag li.ja .pn{background:#2f6b3f}.parag li.ja b::after{content:" ✓";color:#2f6b3f}
.parag li.agora{background:var(--soft);border-radius:10px}
</style>
'''
# o que as páginas das paragens fazem no aparelho: «já viste» (dc_known, do mapa), selo quando se veem todas (dc_paragens),
# ouvir a história com a voz do aparelho (voz.js, carregado só quando se carrega no botão), procurar o concelho
PARAGENS_JS = r'''// Páginas «… em N paragens» (17 nov 2026). Gerado por ferramentas/paginas_site.py. Tudo fica neste aparelho.
(function(){
  var L=window.PARAGENS_LISTA||{}, $=function(i){return document.getElementById(i);};
  var ler=function(k,d){ try{ var v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
  var vistos=new Set(ler('dc_known',[])), lis=[].slice.call(document.querySelectorAll('.parag li')), n=0;
  lis.forEach(function(li){ if(vistos.has(li.dataset.k)){ li.classList.add('ja'); n++; } });
  var P=ler('dc_paragens',{}), pr=$('pprog');
  if(n===lis.length&&lis.length&&!P[L.s]){ P[L.s]=new Date().toISOString().slice(0,10); try{ localStorage.setItem('dc_paragens',JSON.stringify(P)); }catch(e){} }
  if(pr) pr.textContent=P[L.s]?'🏅 Viste as '+lis.length+' paragens! O selo está no teu passaporte.':n?'Já viste '+n+' de '+lis.length+'.':'';
  var b=$('pbusca'); if(b) b.addEventListener('change',function(){ var o=[].slice.call(document.querySelectorAll('#pcs option')).filter(function(x){return x.value.toLowerCase()===b.value.trim().toLowerCase();})[0];
    if(o){ var s=b.value.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''); location.href=s+'/'; } });
  var bt=$('pouvir'); if(!bt||!('speechSynthesis' in window)){ if(bt) bt.hidden=true; return; }
  var a=false, i=0;
  function frase(li){ var t=li.querySelector('.pq').textContent, nm=li.querySelector('b a').textContent, d=li.querySelector('div').lastChild;
    var txt=d&&d.nodeType===3?d.textContent:''; return 'Paragem '+li.querySelector('.pn').textContent+'. '+(t==='data por confirmar'?'':t.charAt(0).toUpperCase()+t.slice(1)+'. ')+nm+'. '+txt; }
  function seguinte(){ lis.forEach(function(x){x.classList.remove('agora');}); if(!a||i>=lis.length){ a=false; bt.textContent='▶ Ouvir a história'; return; }
    var li=lis[i++]; li.classList.add('agora'); li.scrollIntoView({block:'center',behavior:'smooth'});
    window.Voz.falar(frase(li),{aoAcabar:function(){ setTimeout(seguinte,1400); }}); }
  bt.onclick=function(){ if(a){ a=false; window.Voz.calar(); seguinte(); return; }
    var go=function(){ a=true; bt.textContent='⏸ Parar'; window.Voz.acordar(); window.Voz.falar(L.t+'. Do mais antigo ao mais recente.',{aoAcabar:function(){ setTimeout(seguinte,900); }}); };
    if(window.Voz) return go(); var s=document.createElement('script'); s.src=bt.ownerDocument.querySelector('script[src$="paragens.js"]').src.replace(/paragens\/paragens\.js.*$/,'voz.js'); s.onload=go; document.head.appendChild(s); };
})();
'''


def main():
    R = ler('locais.js', 'd')
    try: LENDAS = ler('lendas.js', None)
    except (OSError, ValueError): LENDAS = {'l': [], 'q': {}}
    try: PORQUE = ler('porque.js', None)  # «Porquê parar» (14 nov 2026)
    except (OSError, ValueError): PORQUE = {'q': {}}
    try: GEN = ler('genericas.js', None)  # notas genéricas, «para que servia» (15 nov 2026)
    except (OSError, ValueError): GEN = None
    from genericas_site import detetar
    try: SABER = ler('saber.js', None)  # «Para saber mais» (16 nov 2026, ferramentas/bibliografia_site.py)
    except (OSError, ValueError): SABER = {'b': [], 't': {}}
    def ler_obj(js):  # lê o primeiro objeto JSON do ficheiro (alguns .js têm mais código a seguir)
        try:
            s = (raiz / js).read_text(encoding='utf-8'); return json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
        except (OSError, ValueError): return {}
    CONTOS, ARTIGOS = ler_obj('contos.js'), ler_obj('artigos.js')  # histórias e artigos por local (24 nov 2026: entram nas páginas)
    PQ = PORQUE.get('q', {})
    rico = lambda m: bool(m['qid'] and (m['qid'] in PQ or m['qid'] in CONTOS or m['qid'] in ARTIGOS))
    M = []
    for r in R:
        r = list(r) + [''] * (20 - len(r))
        M.append({'nome': r[0], 'lat': r[1], 'lon': r[2], 'tipo': r[3], 'conc': r[4], 'classif': r[5], 'img': r[6],
                  'wp': r[7], 'qid': r[8], 'code': r[9], 'freg': r[11], 'alt': r[12], 'hor': r[14],
                  'forn': r[17], 'lic': r[18], 'noite': r[19], 'idx': int(r[20] or 0) if len(r) > 20 and str(r[20]).isdigit() else 0})
    for d in ('terras', 'locais', 'caminhos'):
        shutil.rmtree(raiz / d, ignore_errors=True)
    por_conc = defaultdict(list)
    for m in M:
        m['g'] = grupo(m)
        if m['conc']: por_conc[m['conc']].append(m)
    # endereços dos locais com página (únicos)
    usados = set()
    for m in sorted(M, key=lambda x: (x['conc'], x['nome'])):
        if (m['g'] is not None and m['g'] < COM_PAGINA) or rico(m):  # 24 nov 2026: também os que têm história ou artigo
            b = slug(curto(m['nome'])) + '-' + slug(m['conc'])
            s, i = b, 2
            while s in usados: s, i = f'{b}-{i}', i + 1
            usados.add(s); m['url'] = f'locais/{s}/'
    urls = []
    terras_ok = {slug(c) for c, ms in por_conc.items() if any(m['g'] is not None for m in ms)}
    u_par, com_paragens = paragens_paginas(M, PORQUE, terras_ok) if (raiz / 'anos.js').exists() else ([], set())
    # páginas dos locais
    for m in M:
        if 'url' not in m: continue
        nome = PORQUE.get('n', {}).get(m['qid']) or curto(m['nome'])  # nome conhecido primeiro (14 nov 2026)
        lugar = ', '.join(x for x in (m['freg'], m['conc']) if x)
        desc = f'{nome}, {m["classif"].lower()}, em {lugar}. Onde fica, horário quando o há, e o que mais ver perto, no De Caminho.'
        perto = sorted((x for x in por_conc[m['conc']] if x is not m and x['g'] is not None and x['g'] < 3),
                       key=lambda x: (x['lat'] - m['lat']) ** 2 + ((x['lon'] - m['lon']) * 0.78) ** 2)[:6]
        pq = PORQUE.get('q', {}).get(m['qid'], '') if m['qid'] else ''
        if pq: desc = pq if len(pq) <= 300 else pq[:297].rsplit(' ', 1)[0] + '…'
        lendas = [LENDAS['l'][i] for i in LENDAS.get('q', {}).get(m['qid'], [])] if m['qid'] else []
        conto, artigo = CONTOS.get(m['qid']) if m['qid'] else None, ARTIGOS.get(m['qid']) if m['qid'] else None
        corpo = [f'<h2>{e(nome)}</h2>', f'<p class="lead">{e(m["classif"])} · {e(m["tipo"].capitalize()) if m["tipo"] else "Património"} · {e(lugar)}</p>']
        if nome != m['nome']: corpo.append(f'<p class="note">{e(m["nome"])}</p>')
        if m['alt']: corpo.append(f'<p>Também conhecido como {e(m["alt"])}.</p>')
        nv = ('Essencial', 'vale a viagem') if ('mundial' in norm(m['classif']) or ('monumento nacional' in norm(m['classif']) and rico(m))) else \
             ('Vale o desvio', 'vale parar se passares perto') if (m['g'] == 0 or 'interesse publico' in norm(m['classif']) or (rico(m) and m['img'])) else ('Se passares', 'para quem gosta de ver tudo')
        corpo.append(f'<p class="lead"><b>{nv[0]}</b>, {nv[1]} · ⏱ {tempo_visita(m)}</p>')  # cartão de promessa (24 nov 2026)
        if pq: corpo.append(f'<div class="card"><p><b>Porquê parar</b></p><p>{e(pq)}</p></div>')
        if GEN:  # notas genéricas: para que servia, estilo, santo e momento da história
            gd = detetar(GEN, m, pq)
            for fam, cab in (('tipo', 'Para que servia'), ('estilo', 'Estilo e época'), ('santo', 'Santos e devoções'), ('historia', 'Momentos da história')):
                for n, _ in gd.get(fam, [])[:1]:
                    corpo.append(f'<div class="card"><p><b>{cab}: {e(n[2])}</b></p><p>{e(n[3])}</p>' + (f'<p><b>Sabias que…</b> {e(n[4])}</p>' if n[4] else '') + '</div>')
        if conto:  # a história curta do monumento (texto próprio, CC BY 4.0)
            corpo.append(f'<div class="card"><p><b>{e(conto[0])}</b></p>' + ''.join(f'<p>{e(x)}</p>' for x in str(conto[1]).split('\n\n') if x.strip()) + '</div>')
        dia = m['img'] if m['img'] != m['noite'] else ''
        if dia: corpo.append(f'<p><img src="{thumb(dia)}" alt="Fotografia: {e(nome)}" loading="lazy" style="width:100%;height:auto;border-radius:12px"></p>')
        if m['noite']:  # fotografia de noite (13 nov 2026), com ligação para o autor e a licença no Commons
            corpo.append(f'<figure style="margin:0 0 1em"><img src="{thumb(m["noite"])}" alt="Fotografia de noite: {e(nome)}" loading="lazy" style="width:100%;height:auto;border-radius:12px">'
                         f'<figcaption class="note">De noite. <a href="https://commons.wikimedia.org/wiki/File:{e(m["noite"].replace(" ", "_"))}" target="_blank" rel="noopener">Autor e licença no Wikimedia Commons</a></figcaption></figure>')
        if m['hor'] and m['hor'] != 'off': corpo.append(f'<p><b>Horário</b> (OpenStreetMap ou fonte oficial; confirma antes de ir): {e(m["hor"])}</p>')
        for l in lendas[:2]:
            txt = ''.join(f'<p>{e(p)}</p>' for p in (l.get('x') or l['r']).split('\n\n'))  # texto completo (21 nov 2026)
            corpo.append(f'<div class="card"><p><b>Conta-se que…</b> {e(l["t"])}</p>{txt}<p class="note">Fonte: {e(l["f"])}</p></div>')
        if artigo:  # o artigo do local
            corpo.append('<h3>A história deste sítio</h3>' + ''.join(f'<p>{e(x)}</p>' for x in str(artigo[0]).split('\n\n') if x.strip()))
        corpo.append(f'<p><a class="btn" href="../../#ver={m["lat"]},{m["lon"]}"><b>Ver no mapa e o que há perto</b></a></p>')
        lig = []
        if m['code']: lig.append(f'<a href="https://imovel.patrimoniocultural.gov.pt/imovel/{e(m["code"])}" target="_blank" rel="noopener">Ficha oficial</a>')
        if m['wp']: lig.append(f'<a href="https://pt.wikipedia.org/wiki/{e(m["wp"])}" target="_blank" rel="noopener">Wikipédia</a>')
        if m['qid']: lig.append(f'<a href="https://www.wikidata.org/wiki/{e(m["qid"])}" target="_blank" rel="noopener">Wikidata</a>')
        if lig: corpo.append('<p>' + ' · '.join(lig) + '</p>')
        if m['forn']: corpo.append(f'<p class="note">Dados fornecidos por <b>{e(m["forn"])}</b>{" · " + e(m["lic"]) if m["lic"] else ""}.</p>')
        assunto = quote('Sugestão de correção: ' + nome)
        corpo_mail = quote(f'O que está mal (nome, sítio no mapa, horário, fechado ou em obras, fotografia, outra coisa):\n\n\nComo sabes:\n\n\n---\n{m["nome"]} ({lugar})\nWikidata: {m["qid"] or "—"}' + (f' · Património Cultural: {m["code"]}' if m['code'] else '') + f'\n{SITE}{m["url"]}')
        corpo.append(f'<p class="note">Está alguma coisa mal? <a href="mailto:estamos@decaminho.pt?subject={assunto}&amp;body={corpo_mail}">Sugerir correção</a>.</p>')
        if perto:
            corpo.append(f'<h3>Mais para ver em {e(m["conc"])}</h3><ul>' + ''.join(
                f'<li>{"<a href=" + chr(34) + "../../" + x["url"] + chr(34) + ">" + e(curto(x["nome"])) + "</a>" if "url" in x else e(curto(x["nome"]))} <span class="note">· {e(x["classif"])}</span></li>' for x in perto) + '</ul>')
        corpo.append(f'<p><a href="../../terras/{slug(m["conc"])}/">Tudo o que ver em {e(m["conc"])}</a> · <a href="../../#pe={e(m["conc"])};120">Passear a pé em {e(m["conc"])}</a></p>')
        ld = {'@context': 'https://schema.org', '@type': 'TouristAttraction', 'name': nome, 'description': pq or m['classif'],
              'geo': {'@type': 'GeoCoordinates', 'latitude': m['lat'], 'longitude': m['lon']},
              'address': {'@type': 'PostalAddress', 'addressLocality': m['conc'], 'addressCountry': 'PT'},
              'url': SITE + m['url']}
        if m['img']: ld['image'] = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + m['img'].replace(' ', '_')
        if m['qid']: ld['sameAs'] = ['https://www.wikidata.org/wiki/' + m['qid']]
        p = raiz / m['url']; p.mkdir(parents=True, exist_ok=True)
        ind = rico(m)  # só vai ao Google o que tem texto próprio (porquê parar, história ou artigo)
        tit = f'{nome}, {m["conc"]}: história e o que ver perto' if ind else f'{nome} ({m["conc"]})'
        (p / 'index.html').write_text(pagina('../../', tit, desc, '\n'.join(corpo), m['url'], ld, indexar=ind,
                                             migalhas=[('Terras', 'terras/'), (m['conc'], f'terras/{slug(m["conc"])}/'), (nome, m['url'])]), encoding='utf-8')
        if ind: urls.append(m['url'])
    # páginas das terras; com a montra de cada concelho e uma página por freguesia (22 nov 2026, ferramentas/montras_site.py)
    from montras_site import Montras
    MONT = Montras(e, slug, curto)
    if MONT.ok: MONT.urls_loc = MONT._urls_locais(M)
    lista = []
    nomes = {slug(c): c for c in MONT.concelhos()}
    nomes.update({slug(c): c for c in por_conc})  # o nome dos locais ganha quando só muda um acento
    for conc in sorted(nomes.values(), key=norm):
        ms = por_conc.get(conc, [])
        cls = [m for m in ms if m['g'] is not None]
        if not cls and not MONT.tem(conc): continue
        u = f'terras/{slug(conc)}/'
        cont = [sum(1 for m in cls if m['g'] == i) for i in range(len(GRUPOS))]
        resumo = ', '.join(f'{n} {t.lower()}' for n, (t, _) in zip(cont, GRUPOS) if n)
        desc = f'O que ver em {conc}: {len(cls)} sítios de património classificado ou em vias de classificação ({resumo}), passeios a pé e o que fica no caminho.'
        if not cls: desc = f'O que ver em {conc}: património, natureza, percursos e sabores da terra, freguesia a freguesia.'
        corpo = [f'<h2>O que ver em {e(conc)}</h2>',
                 f'<p class="lead">{len(cls)} sítios de património classificado ou em vias de classificação, por ordem de importância, e a montra de cada freguesia.</p>' if cls else
                 f'<p class="lead">O que ver em {e(conc)}, freguesia a freguesia.</p>',
                 f'<p><a class="btn" href="../../#pe={e(conc)};120"><b>Passear a pé em {e(conc)}</b></a> · <a href="../../#mapa">Abrir o mapa</a></p>']
        corpo.append(f'<p>📅 <a href="../../fim-de-semana/#{quote(conc)}">Este fim de semana em {e(conc)} e à volta</a>: feiras, mercados e festas.</p>')
        if slug(conc) in com_paragens:
            corpo.append(f'<p>📜 <a href="../../paragens/{slug(conc)}/">A história de {e(conc)} em poucas paragens</a>, do mais antigo ao mais recente.</p>')
        corpo.append(MONT.bloco_concelho(conc, parte='topo'))
        for i, (t, _) in enumerate(GRUPOS):
            g = sorted((m for m in cls if m['g'] == i), key=lambda m: (not m['img'], not m['wp'], norm(m['nome'])))
            if not g: continue
            corpo.append(f'<h3>{e(t)} ({len(g)})</h3><ul>')
            for m in g[:150]:
                nome = curto(m['nome'])
                ln = f'<a href="../../{m["url"]}">{e(nome)}</a>' if 'url' in m else e(nome)
                corpo.append(f'<li>{ln}{" <span class=" + chr(34) + "note" + chr(34) + ">· " + e(m["freg"]) + "</span>" if m["freg"] else ""}</li>')
            if len(g) > 150: corpo.append(f'<li class="note">e mais {len(g) - 150}, no mapa.</li>')
            corpo.append('</ul>')
        corpo.append(MONT.bloco_concelho(conc, parte='resto'))
        sab = [SABER['b'][i] for i in SABER['t'].get(conc, [])]
        if sab:
            corpo.append('<h3>Para saber mais</h3><p class="note">Obras de inventário desta terra (título, autor e ano). Procura-as na biblioteca municipal.</p><ul>' +
                         ''.join(f'<li><i>{e(b[0])}</i>{", " + e(b[1]) if b[1] else ""}{" (" + str(b[2]) + ")" if b[2] else ""}</li>' for b in sab) + '</ul>')
        ld = {'@context': 'https://schema.org', '@type': 'TouristDestination', 'name': conc, 'url': SITE + u,
              'containedInPlace': {'@type': 'Country', 'name': 'Portugal'}}
        p = raiz / u; p.mkdir(parents=True, exist_ok=True)
        (p / 'index.html').write_text(pagina('../../', f'O que visitar em {conc}', desc, '\n'.join(corpo), u, ld, migalhas=[('Terras', 'terras/'), (conc, u)], imagem=next((m['img'] for i in range(len(GRUPOS)) for m in cls if m['g'] == i and m['img']), None)), encoding='utf-8')
        urls.append(u); lista.append((conc, u, len(cls)))
    corpo = ['<h2>Terras</h2>', '<p class="lead">O que ver em cada concelho e freguesia de Portugal. Escolhe no mapa ou procura pelo nome. Vais de uma terra a outra? Vê os <a href="../caminhos/">caminhos</a>.</p>']
    if MONT.ok:  # mapa recortado pelos concelhos, pesquisa e quadradinhos (22 nov 2026, terras.js)
        cod = {}
        for c, fs in MONT.por_conc.items():
            u = f'terras/{slug(c)}/'; cc = MONT.cc[c]
            cod[fs[0]['cod'][:4]] = [c, u, len(cc['p']), cc['v']]
        (raiz / 'terras').mkdir(exist_ok=True)
        (raiz / 'terras' / 'freguesias.json').write_text(json.dumps(sorted(([g['nome'], g['c'], MONT.url_f(g)] for fs in MONT.por_conc.values() for g in fs), key=lambda x: norm(x[0])), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        corpo.append('''<style>.tq{width:100%;font:inherit;font-size:17px;padding:12px 16px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);margin:4px 0 6px}
.tm{position:relative;max-width:620px;margin:10px auto 6px}.tm svg{width:100%;height:auto;display:block}
.tm .cc{fill:color-mix(in srgb,var(--okc) calc(var(--v)*0.8%),var(--soft));stroke:var(--card);stroke-width:.7;transition:fill .15s}.tm a:hover .cc,.tm a:focus .cc{fill:var(--acc)}.tm a.on .cc{fill:var(--acc)}
.tm .cx{fill:none;stroke:var(--line);stroke-width:1.2}.tm .cn{font:600 13px Inter,sans-serif;fill:var(--mut)}
.tm .tip{position:absolute;pointer-events:none;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 9px;font-size:13px;box-shadow:var(--sh);max-width:170px}
.tl{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:14px 0}.tl a{display:block;border:1px solid var(--line);background:var(--card);border-radius:10px;padding:9px 11px;text-decoration:none;color:var(--ink);font-size:14.5px;line-height:1.25}
.tl a:hover{border-color:var(--acc)}.tl a[hidden]{display:none}.tl small{display:block;color:var(--mut);font-size:12px;margin-top:3px}.tl i{display:block;height:4px;border-radius:4px;background:var(--soft);margin-top:6px;overflow:hidden}.tl i b{display:block;height:100%;background:var(--okc)}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chips a{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:5px 11px;font-size:14px;text-decoration:none;color:var(--ink)}
.tlg{font-size:12.5px;color:var(--mut);text-align:center}</style>''')
        corpo.append('<label for="tq" class="note">Procurar concelho ou freguesia</label><input id="tq" class="tq" type="search" placeholder="Ex.: Almaceda, Tomar, Ponta Delgada" autocomplete="off"><div id="tres"></div>')
        corpo.append('<div class="tm" id="tmapa"></div><p class="tlg">Cor mais verde: montra mais completa. Toca num concelho para veres a montra e as freguesias.</p>')
        corpo.append(f'<script type="application/json" id="trd">{json.dumps({"c": cod}, ensure_ascii=False, separators=(",", ":"))}</script><script src="../concelhos.js"></script><script src="../terras.js?v=2" defer></script>')
        corpo.append('<div class="tl" id="tlista">' + ''.join(
            f'<a href="../terras/{slug(c)}/">{e(c)}<small>{len(MONT.cc[c]["p"])} sítios · {len(MONT.por_conc[c])} freguesias</small><i><b style="width:{MONT.cc[c]["v"] or 0}%"></b></i></a>'
            for c in sorted(MONT.por_conc, key=norm)) + '</div>')
    else:
        corpo += ['<ul>'] + [f'<li><a href="../{u}">{e(c)}</a> <span class="note">· {n}</span></li>' for c, u, n in lista] + ['</ul>']
    (raiz / 'terras' / 'index.html').write_text(pagina('../', 'Terras', 'O que ver em cada concelho de Portugal: património classificado, passeios a pé e o que fica no caminho.', '\n'.join(corpo), 'terras/'), encoding='utf-8')
    urls += MONT.paginas(M, pagina, raiz)
    urls += caminhos(M, PORQUE)
    urls += series_paginas(M, PORQUE)
    urls += estradas_paginas(M, PORQUE)
    urls += u_par
    import paginas_seo  # passeios «X em 2 horas», «O que é um…» e santos (24 nov 2026)
    urls += paginas_seo.gerar(raiz, M, pagina, e, slug, norm, curto, SITE)
    import paginas_zonas  # temas por zona e estações de comboio (24 nov 2026, blocos 10 e 11)
    urls += paginas_zonas.gerar(raiz, M, pagina, e, slug, norm, curto, SITE, PORQUE, CIDADES)
    try:  # roteiros de um dia a partir dos guias de viagem (ferramentas/roteiros_guias_site.py, 28 nov 2026)
        urls += (raiz / 'dados' / 'roteiros' / 'paginas.txt').read_text(encoding='utf-8').split()
    except OSError:
        pass
    try:  # «A tua rua», «As ruas de <concelho>», «A rua mais…» e as ruas com história (ferramentas/ruas_pais_site.py, 26 nov 2026)
        urls += (raiz / 'dados' / 'ruas' / 'paginas.txt').read_text(encoding='utf-8').split()
    except OSError:
        pass
    urls = ['', 'sobre/',  'contacto/', 'contribuir/', 'privacidade/', 'terras/', 'caminhos/', 'series/', 'fim-de-semana/', 'neste-dia/', 'tradicoes/'] + [x for x in ('estradas/', 'paragens/', 'zonas/', 'estacoes/') if x in urls] + sorted(set(urls) - {'caminhos/', 'series/', 'estradas/', 'paragens/', 'zonas/', 'estacoes/'})
    (raiz / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                      ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
    print(f'Páginas: {len(lista)} terras, {sum(len(v) for v in MONT.por_conc.values()) if MONT.ok else 0} freguesias, {sum(1 for m in M if "url" in m)} locais; sitemap com {len(urls)} endereços.' + ('' if PUBLICO else ' (com noindex)'))


if __name__ == '__main__':
    main()
