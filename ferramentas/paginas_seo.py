#!/usr/bin/env python3
"""Páginas para pesquisas (24 nov 2026, estratégia de crescimento, frente 1).

- a-pe/<cidade>-em-<n>-horas/: uma página por passeio pronto (passeios/p/*.json), «Évora em 2 horas».
- palavras/<palavra>/: «O que é um pelourinho» (palavras.js, PALAVRAS.p), com onde ver exemplos.
- palavras/santos/<santo>/: como reconhecer um santo (PALAVRAS.s), com onde há capelas e igrejas dele.

Chamado por paginas_site.py (main), que junta os endereços ao sitemap. Não pede nada a ninguém.
"""
import json, re, shutil
from collections import defaultdict


def _obj(raiz, js):
    try:
        s = (raiz / js).read_text(encoding='utf-8'); return json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
    except (OSError, ValueError): return {}


def _horas(m):
    return {60: '1 hora', 90: 'hora e meia', 120: '2 horas', 180: '3 horas'}.get(m, f'{round(m / 60, 1):g} horas'.replace('.', ','))


def gerar(raiz, M, pagina, e, slug, norm, curto, SITE):
    urls = []
    # ---------- passeios a pé ----------
    shutil.rmtree(raiz / 'a-pe', ignore_errors=True)
    por_cid = defaultdict(list)
    for f in sorted((raiz / 'passeios' / 'p').glob('*.json')):
        try: P = json.loads(f.read_text(encoding='utf-8'))
        except ValueError: continue
        s = P.get('s') or []
        if len(s) < 3: continue
        dur = int(P.get('dur') or P.get('min') or 60)
        tema = P['n'] if P['id'].startswith('xx-') else ''
        cid = P.get('conc') or P['n']
        nome_p = re.sub(r'\s*\(.*?\)', '', P['n']).strip()
        u = f'a-pe/{slug(tema or nome_p)}-em-{dur // 60 if dur % 60 == 0 else dur}-{"horas" if dur > 60 and dur % 60 == 0 else "hora" if dur == 60 else "minutos"}/'
        if u in {x[0] for x in por_cid[cid]}: u = u[:-1] + '-' + slug(P['id']) + '/'
        tit = f'{tema} (passeio de {_horas(dur)})' if tema else f'{nome_p} em {_horas(dur)}: passeio a pé'
        desc = f'Passeio a pé de {_horas(dur)} em {cid}: {len(s)} paragens, {str(P.get("km", "")).replace(".", ",")} km, com a história de cada sítio e o percurso no mapa. Começa e acaba no mesmo sítio.'
        corpo = [f'<h2>{e(tit.split(":")[0])}</h2>',
                 f'<p class="lead">{len(s)} paragens · {str(P.get("km", "")).replace(".", ",")} km a pé · cerca de {_horas(dur)} · começa e acaba no mesmo sítio.</p>',
                 f'<p><a class="btn" href="../../percurso/#pe-{e(P["id"])}"><b>Começar este passeio</b></a> <span class="note">com mapa, GPS e voz; funciona sem rede</span></p>',
                 '<ol class="paragens">']
        itens = []
        for i, x in enumerate(s):
            h = x.get('h') or []
            txt = (h[1] if len(h) > 1 else '').split('\n\n')[0] if h else ''
            nome = curto(x.get('n', ''))
            corpo.append(f'<li><p><b>{e(nome)}</b>{" <span class=" + chr(34) + "note" + chr(34) + ">· " + e(x["c"]) + "</span>" if x.get("c") else ""}</p>'
                         + (f'<p><i>{e(h[0])}.</i> {e(txt)}</p>' if txt else '') + '</li>')
            itens.append({'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'TouristAttraction', 'name': nome,
                          'geo': {'@type': 'GeoCoordinates', 'latitude': x.get('la'), 'longitude': x.get('lo')}}})
        corpo.append('</ol>')
        corpo.append(f'<p><a href="../../terras/{slug(cid)}/">O que visitar em {e(cid)}</a> · <a href="../">Outros passeios a pé</a></p>')
        ld = {'@context': 'https://schema.org', '@type': 'TouristTrip', 'name': tit, 'description': desc, 'url': SITE + u,
              'itinerary': {'@type': 'ItemList', 'numberOfItems': len(s), 'itemListElement': itens}}
        img = next((m['img'] for x in s for m in [_local(M, x)] if m and m['img']), None)
        p = raiz / u; p.mkdir(parents=True, exist_ok=True)
        (p / 'index.html').write_text(pagina('../../', tit, desc, '\n'.join(corpo), u, ld, imagem=img,
                                             migalhas=[('A pé', 'a-pe/'), (tit.split(':')[0], u)]), encoding='utf-8')
        urls.append(u); por_cid[cid].append((u, tit, dur))
    corpo = ['<h2>Passeios a pé</h2>', f'<p class="lead">{sum(len(v) for v in por_cid.values())} passeios prontos em {len(por_cid)} cidades e vilas, de uma a três horas, com a história de cada paragem. Começam e acabam no mesmo sítio.</p>']
    for cid in sorted(por_cid, key=norm):
        corpo.append(f'<h3>{e(cid)}</h3><ul>' + ''.join(f'<li><a href="../{u}">{e(t.split(":")[0])}</a></li>' for u, t, _ in sorted(por_cid[cid], key=lambda x: x[2])) + '</ul>')
    (raiz / 'a-pe').mkdir(exist_ok=True)
    (raiz / 'a-pe' / 'index.html').write_text(pagina('../', 'Passeios a pé em Portugal', 'Passeios a pé de uma a três horas em cidades e vilas de Portugal, com a história de cada paragem, mapa, GPS e voz.',
                                                       '\n'.join(corpo), 'a-pe/', migalhas=[('A pé', 'a-pe/')]), encoding='utf-8')
    urls.append('a-pe/')
    # ---------- palavras e santos ----------
    PAL = _obj(raiz, 'palavras.js')
    for d in (raiz / 'palavras').glob('*/'):
        if d.is_dir(): shutil.rmtree(d, ignore_errors=True)
    com_url = [m for m in M if 'url' in m]
    def exemplos(rx, n=12):
        try: r = re.compile(rx)
        except re.error: return []
        out = [m for m in com_url if r.search(norm(m['nome']))]  # pelo nome: o tipo dá falsos exemplos
        out.sort(key=lambda m: (m['g'] if m['g'] is not None else 9, not m['img'], norm(m['nome'])))
        return out[:n]
    GRP = PAL.get('g', {})
    lista = []
    for p_ in PAL.get('p', []):
        pid, nome, defin, grp, _, _, rx = p_
        ex = exemplos(rx)
        u = f'palavras/{slug(nome)}/'
        if any(u == x[0] for x in lista): continue
        tit = f'{nome}: o que é e onde ver'
        desc = f'{nome}: {defin}'[:300]
        corpo = [f'<h2>{e(nome)}</h2>', f'<p class="lead">{e(defin)}</p>']
        if grp in GRP: corpo.append(f'<p class="note">Faz parte de «{e(GRP[grp])}» nas <a href="../">Palavras do caminho</a>.</p>')
        if ex:
            corpo.append(f'<h3>Onde ver</h3><ul>' + ''.join(f'<li><a href="../../{m["url"]}">{e(curto(m["nome"]))}</a> <span class="note">· {e(m["conc"])}</span></li>' for m in ex) + '</ul>')
            corpo.append('<p><a class="btn" href="../../#mapa"><b>Ver o que há perto de ti</b></a></p>')
        ind = len(ex) >= 3  # só vai ao Google se houver onde ver
        pg = raiz / u; pg.mkdir(parents=True, exist_ok=True)
        (pg / 'index.html').write_text(pagina('../../', tit, desc, '\n'.join(corpo), u,
                                              {'@context': 'https://schema.org', '@type': 'DefinedTerm', 'name': nome, 'description': defin,
                                               'inDefinedTermSet': SITE + 'palavras/'}, indexar=ind,
                                              migalhas=[('Palavras do caminho', 'palavras/'), (nome, u)]), encoding='utf-8')
        lista.append((u, nome))
        if ind: urls.append(u)
    for s_ in PAL.get('s', []):
        sid, nome, aspeto, _, protetor, festa, epoca, texto = s_[:8]
        u = f'palavras/santos/{slug(nome)}/'
        base = re.sub(r'^(São|Santa|Santo|Senhora( d[aoe])?|Nossa Senhora( d[aoe])?)\s+', '', nome)
        ex = exemplos(r'\b' + re.escape(norm(base)) + r'\b') if len(base) > 3 else []
        tit = f'{nome}: como reconhecer'
        desc = f'Como reconhecer {nome} nas igrejas e capelas: {aspeto.lower()}. Protetor {protetor}; festa a {festa}.'[:300]
        corpo = [f'<h2>{e(nome)}</h2>', f'<p class="lead">{e(aspeto)}.</p>', f'<p>{e(texto)}</p>',
                 f'<p><b>Protetor</b> {e(protetor)} · <b>Festa</b> {e(festa)} · <b>Época</b> {e(epoca)}</p>']
        if ex: corpo.append('<h3>Igrejas e capelas com o seu nome</h3><ul>' + ''.join(f'<li><a href="../../../{m["url"]}">{e(curto(m["nome"]))}</a> <span class="note">· {e(m["conc"])}</span></li>' for m in ex) + '</ul>')
        pg = raiz / u; pg.mkdir(parents=True, exist_ok=True)
        (pg / 'index.html').write_text(pagina('../../../', tit, desc, '\n'.join(corpo), u, None,
                                              migalhas=[('Palavras do caminho', 'palavras/'), (nome, u)]), encoding='utf-8')
        urls.append(u)
    print(f'Páginas para pesquisas: {sum(len(v) for v in por_cid.values())} passeios, {len(lista)} palavras ({sum(1 for u in urls if u.startswith("palavras/") and "/santos/" not in u)} no Google), {len(PAL.get("s", []))} santos.')
    return urls


_IDX = {}
def _local(M, x):
    if not _IDX:
        for m in M: _IDX[m['qid'] or id(m)] = m
    return _IDX.get(x.get('q'))
