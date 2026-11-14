#!/usr/bin/env python3
"""Páginas estáticas para o Google (13 nov 2026, plano da v1, incremento 6).

Gera, a partir do locais.js (que vem da base comum) e do lendas.js:
  terras/<concelho>/index.html   uma página por concelho: o que ver, por importância, e o passeio a pé
  locais/<local>/index.html      uma página por monumento nacional, de interesse público ou património mundial
  terras/index.html               lista de todos os concelhos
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


def thumb(img, w=640):
    return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + e(img.replace(' ', '_')) + f'?width={w}'


def pagina(prefixo, titulo, descricao, corpo, endereco, jsonld=None):
    robots = '' if PUBLICO else '<meta name="robots" content="noindex">\n'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ''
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
<meta property="og:type" content="website"><meta property="og:site_name" content="De Caminho"><meta property="og:url" content="{SITE}{endereco}"><meta property="og:image" content="{SITE}marca/partilha.png"><meta name="twitter:card" content="summary">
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
  <nav><a class="casa" href="{prefixo}">Mapa</a><a href="{prefixo}terras/">Terras</a><a href="{prefixo}sobre/">Sobre</a><a href="{prefixo}contacto/">Contacto</a></nav>
</header>
<main>
{corpo}
</main>
<footer>Dados: Património Cultural, I.P. (Ulysses, SIPA, Atlas do Património, CC BY-NC 4.0), Wikidata (CC0), Wikipédia (CC BY-SA), Wikimedia Commons. · <a href="{prefixo}contribuir/">Contribuir com dados</a> · <a href="{prefixo}privacidade/">Privacidade</a></footer>
<script src="{prefixo}marca/lema.js"></script>
</body>
</html>
'''


def main():
    R = ler('locais.js', 'd')
    try: LENDAS = ler('lendas.js', None)
    except (OSError, ValueError): LENDAS = {'l': [], 'q': {}}
    try: PORQUE = ler('porque.js', None)  # «Porquê parar» (14 nov 2026)
    except (OSError, ValueError): PORQUE = {'q': {}}
    M = []
    for r in R:
        r = list(r) + [''] * (20 - len(r))
        M.append({'nome': r[0], 'lat': r[1], 'lon': r[2], 'tipo': r[3], 'conc': r[4], 'classif': r[5], 'img': r[6],
                  'wp': r[7], 'qid': r[8], 'code': r[9], 'freg': r[11], 'alt': r[12], 'hor': r[14],
                  'forn': r[17], 'lic': r[18], 'noite': r[19]})
    for d in ('terras', 'locais'):
        shutil.rmtree(raiz / d, ignore_errors=True)
    por_conc = defaultdict(list)
    for m in M:
        m['g'] = grupo(m)
        if m['conc']: por_conc[m['conc']].append(m)
    # endereços dos locais com página (únicos)
    usados = set()
    for m in sorted(M, key=lambda x: (x['conc'], x['nome'])):
        if m['g'] is not None and m['g'] < COM_PAGINA:
            b = slug(curto(m['nome'])) + '-' + slug(m['conc'])
            s, i = b, 2
            while s in usados: s, i = f'{b}-{i}', i + 1
            usados.add(s); m['url'] = f'locais/{s}/'
    urls = []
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
        corpo = [f'<h2>{e(nome)}</h2>', f'<p class="lead">{e(m["classif"])} · {e(m["tipo"].capitalize()) if m["tipo"] else "Património"} · {e(lugar)}</p>']
        if nome != m['nome']: corpo.append(f'<p class="note">{e(m["nome"])}</p>')
        if m['alt']: corpo.append(f'<p>Também conhecido como {e(m["alt"])}.</p>')
        if pq: corpo.append(f'<div class="card"><p><b>Porquê parar</b></p><p>{e(pq)}</p></div>')
        dia = m['img'] if m['img'] != m['noite'] else ''
        if dia: corpo.append(f'<p><img src="{thumb(dia)}" alt="Fotografia: {e(nome)}" loading="lazy" style="width:100%;height:auto;border-radius:12px"></p>')
        if m['noite']:  # fotografia de noite (13 nov 2026), com ligação para o autor e a licença no Commons
            corpo.append(f'<figure style="margin:0 0 1em"><img src="{thumb(m["noite"])}" alt="Fotografia de noite: {e(nome)}" loading="lazy" style="width:100%;height:auto;border-radius:12px">'
                         f'<figcaption class="note">De noite. <a href="https://commons.wikimedia.org/wiki/File:{e(m["noite"].replace(" ", "_"))}" target="_blank" rel="noopener">Autor e licença no Wikimedia Commons</a></figcaption></figure>')
        if m['hor'] and m['hor'] != 'off': corpo.append(f'<p><b>Horário</b> (OpenStreetMap ou fonte oficial; confirma antes de ir): {e(m["hor"])}</p>')
        for l in lendas[:2]:
            corpo.append(f'<div class="card"><p><b>Conta-se que…</b> {e(l["t"])}</p><p>{e(l["r"])}</p><p class="note">Fonte: {e(l["f"])}</p></div>')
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
        (p / 'index.html').write_text(pagina('../../', f'{nome} ({m["conc"]})', desc, '\n'.join(corpo), m['url'], ld), encoding='utf-8')
        urls.append(m['url'])
    # páginas das terras
    lista = []
    for conc, ms in sorted(por_conc.items(), key=lambda kv: norm(kv[0])):
        cls = [m for m in ms if m['g'] is not None]
        if not cls: continue
        u = f'terras/{slug(conc)}/'
        cont = [sum(1 for m in cls if m['g'] == i) for i in range(len(GRUPOS))]
        resumo = ', '.join(f'{n} {t.lower()}' for n, (t, _) in zip(cont, GRUPOS) if n)
        desc = f'O que ver em {conc}: {len(cls)} sítios de património classificado ou em vias de classificação ({resumo}), passeios a pé e o que fica no caminho.'
        corpo = [f'<h2>O que ver em {e(conc)}</h2>',
                 f'<p class="lead">{len(cls)} sítios de património classificado ou em vias de classificação, por ordem de importância.</p>',
                 f'<p><a class="btn" href="../../#pe={e(conc)};120"><b>Passear a pé em {e(conc)}</b></a> · <a href="../../#mapa">Abrir o mapa</a></p>']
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
        ld = {'@context': 'https://schema.org', '@type': 'TouristDestination', 'name': conc, 'url': SITE + u,
              'containedInPlace': {'@type': 'Country', 'name': 'Portugal'}}
        p = raiz / u; p.mkdir(parents=True, exist_ok=True)
        (p / 'index.html').write_text(pagina('../../', f'O que ver em {conc}', desc, '\n'.join(corpo), u, ld), encoding='utf-8')
        urls.append(u); lista.append((conc, u, len(cls)))
    corpo = ['<h2>Terras</h2>', '<p class="lead">O património de cada concelho de Portugal, por ordem de importância.</p>', '<ul>'] + \
            [f'<li><a href="../{u}">{e(c)}</a> <span class="note">· {n}</span></li>' for c, u, n in lista] + ['</ul>']
    (raiz / 'terras' / 'index.html').write_text(pagina('../', 'Terras', 'O que ver em cada concelho de Portugal: património classificado, passeios a pé e o que fica no caminho.', '\n'.join(corpo), 'terras/'), encoding='utf-8')
    urls = ['', 'sobre/', 'contacto/', 'contribuir/', 'privacidade/', 'terras/'] + sorted(urls)
    (raiz / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                      ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
    print(f'Páginas: {len(lista)} terras, {sum(1 for m in M if "url" in m)} locais; sitemap com {len(urls)} endereços.' + ('' if PUBLICO else ' (com noindex)'))


if __name__ == '__main__':
    main()
