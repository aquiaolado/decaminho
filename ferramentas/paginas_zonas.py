#!/usr/bin/env python3
"""Temas por zona (24 nov 2026, estratégia de crescimento, bloco 10) e estações de comboio (bloco 11).

- zonas/<tema>-perto-de-<terra>/: «Castelos perto de Lisboa», «Antas perto de Évora»… para cada tema de feeds_site.TEMAS e cada
  terra de paginas_site.CIDADES, os sítios classificados até 50 km (60 no interior), dos melhores para os outros. Só se faz a página
  com 6 ou mais sítios, para não haver páginas magras.
- estacoes/<estação>/: «O que ver a pé desde a estação de X» (ferramentas/estacoes.json, Wikidata), só estações com 2 ou mais sítios
  a 20 minutos a pé (1,5 km). Ver estacoes_recolher.py.

Chamado por paginas_site.py (main), que junta os endereços ao sitemap. Não pede nada a ninguém.
"""
import json, math, re, shutil
from collections import defaultdict


def _km(a, b, c, d):
    return math.hypot((a - c) * 110.6, (b - d) * 111.3 * math.cos(math.radians((a + c) / 2)))


def _pontos(m, PQ):
    c = (m.get('classif') or '').lower()
    s = 12 if 'mundial' in c else 10 if 'monumento nacional' in c else 6 if 'interesse p' in c else 3 if 'municipal' in c else 0
    return s + (2 if m.get('img') else 0) + (3 if m.get('qid') in PQ else 0)


def _item(m, d, pre, e, PQ, nome, extra=''):
    ln = f'<a href="{pre}{m["url"]}">{e(nome(m))}</a>' if 'url' in m else f'<a href="{pre}#ponto={m["lat"]},{m["lon"]},{e(nome(m))}">{e(nome(m))}</a>'
    return (f'<li><b>{ln}</b> <span class="note">· {e(m["conc"])} · {e(m["classif"])} · {extra or ("a " + str(round(d)) + " km")}</span>'
            + (f'<br>{e(PQ[m["qid"]])}' if m.get('qid') in PQ else '') + '</li>')


def _unicos(L, chave):
    """Tira repetidos: o mesmo nome à vista no mesmo concelho, ou dois pontos a menos de 80 m."""
    vistos, out = set(), []
    for r in L:
        m = r[0]; k = (chave(m), m['conc'])
        if k in vistos or any(_km(m['lat'], m['lon'], o[0]['lat'], o[0]['lon']) < .08 for o in out): continue
        vistos.add(k); out.append(r)
    return out


def gerar(raiz, M, pagina, e, slug, norm, curto, SITE, PORQUE, CIDADES):
    from feeds_site import TEMAS, tema_de
    PQ, PN = PORQUE.get('q', {}), PORQUE.get('n', {})
    nome = lambda m: PN.get(m['qid']) or curto(m['nome'])
    urls = []
    # ---------- temas por zona ----------
    shutil.rmtree(raiz / 'zonas', ignore_errors=True)
    bons = [m for m in M if _pontos(m, PQ) >= 6]
    for m in bons: m['_t'] = tema_de(m)
    lista = defaultdict(list)
    for ts, tn, _ in TEMAS:
        T = [m for m in bons if ts in m['_t']]
        for cid, (la, lo) in sorted(CIDADES.items()):
            raio = 50 if lo < -8.3 else 60
            L = sorted(((m, _km(la, lo, m['lat'], m['lon'])) for m in T if abs(m['lat'] - la) < .6 and abs(m['lon'] - lo) < .8), key=lambda r: r[1])
            L = _unicos([r for r in L if r[1] <= raio], lambda m: norm(nome(m)))
            if len(L) < 6: continue
            L.sort(key=lambda r: (-_pontos(r[0], PQ) + r[1] / 15))
            L = L[:30]
            u = f'zonas/{ts}-perto-de-{slug(cid)}/'
            tit = f'{tn} perto de {cid}'
            de = 'do ' if cid == 'Porto' else 'de '
            dsc = f'{tn} a menos de {raio} km {de}{cid}: {len(L)} sítios, de {nome(L[0][0])} a {nome(L[-1][0])}, com porque vale a pena parar em cada um.'
            corpo = [f'<h2>{e(tit)}</h2>', f'<p class="lead">{len(L)} sítios a menos de {raio} km {de}{e(cid)}, dos que mais valem a viagem para os outros. Distâncias em linha reta a partir do centro.</p>',
                     f'<p><a class="btn" href="../../#ver={la},{lo}"><b>Abrir o mapa à volta {de}{e(cid)}</b></a></p>', '<ol>']
            corpo += [_item(m, d, '../../', e, PQ, nome) for m, d in L] + ['</ol>']
            outros = [(t2, n2) for t2, n2, _ in TEMAS if t2 != ts]
            corpo.append(f'<p class="note">Perto {de}{e(cid)} também: ' + ', '.join(f'<a href="../{t2}-perto-de-{slug(cid)}/">{e(n2.lower())}</a>' for t2, n2 in outros) +
                         f'. <a href="../../terras/{slug(cid)}/">O que ver em {e(cid)}</a> · <a href="../">Todos os temas por zona</a></p>')
            ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': tit, 'url': SITE + u,
                  'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': nome(m)} for i, (m, _) in enumerate(L)]}
            p = raiz / u; p.mkdir(parents=True, exist_ok=True)
            (p / 'index.html').write_text(pagina('../../', tit, dsc, '\n'.join(corpo), u, ld, next((m['img'] for m, _ in L if m.get('img')), None),
                                                 migalhas=[('Temas por zona', 'zonas/'), (tit, u)]), encoding='utf-8')
            urls.append(u); lista[cid].append((tn, u, len(L)))
    # os temas com menos de 6 sítios numa terra deixam ligações partidas no «também»: tiram-se
    feitos = set(urls)
    for u in urls:
        f = raiz / u / 'index.html'; s = f.read_text(encoding='utf-8')
        s2 = re.sub(r'<a href="\.\./([a-z0-9-]+-perto-de-[a-z0-9-]+)/">([^<]+)</a>(, )?', lambda mm: mm.group(0) if f'zonas/{mm.group(1)}/' in feitos else '', s)
        s2 = s2.replace(', . <a', '. <a').replace('também: . ', 'também: ')
        if s2 != s: f.write_text(s2, encoding='utf-8')
    if urls:
        corpo = ['<h2>Temas por zona</h2>', '<p class="lead">Castelos perto de Lisboa, antas perto de Évora, mosteiros perto do Porto: o que há de cada tema à volta das principais terras.</p>']
        for cid in sorted(lista, key=norm):
            corpo.append(f'<h3>Perto {"do" if cid == "Porto" else "de"} {e(cid)}</h3><p>' + ' · '.join(f'<a href="../{u[6:]}">{e(t)}</a> <span class="note">({n})</span>' for t, u, n in lista[cid]) + '</p>')
        (raiz / 'zonas').mkdir(exist_ok=True)
        (raiz / 'zonas' / 'index.html').write_text(pagina('../', 'Temas por zona', 'Castelos, mosteiros, antas, pontes e mais, à volta das principais terras de Portugal.', '\n'.join(corpo), 'zonas/'), encoding='utf-8')
        urls.insert(0, 'zonas/')
    print(f'Temas por zona: {len(urls) - 1 if urls else 0} páginas.')
    # ---------- estações (bloco 11) ----------
    urls += _estacoes(raiz, M, pagina, e, slug, norm, SITE, PQ, nome)
    return urls


def _estacoes(raiz, M, pagina, e, slug, norm, SITE, PQ, nome):
    f = raiz / 'ferramentas' / 'estacoes.json'
    shutil.rmtree(raiz / 'estacoes', ignore_errors=True)
    if not f.exists(): return []
    E = json.loads(f.read_text(encoding='utf-8'))['estacoes']
    grade = defaultdict(list)
    for m in M:
        if _pontos(m, PQ) >= 3: grade[(int(m['lat'] * 50), int(m['lon'] * 50))].append(m)
    urls, lista, usados = [], [], set()
    for est in E:
        la, lo = est['lat'], est['lon']; perto = []
        for a in range(-1, 2):
            for b in range(-1, 2):
                for m in grade.get((int(la * 50) + a, int(lo * 50) + b), []):
                    d = _km(la, lo, m['lat'], m['lon'])
                    if d <= 1.5: perto.append((m, d))
        perto = _unicos(sorted(perto, key=lambda r: r[1]), lambda m: norm(nome(m)))
        if len(perto) < 2: continue
        perto.sort(key=lambda r: (-_pontos(r[0], PQ) + r[1] * 3))
        perto = perto[:15]
        if sum(1 for m, _ in perto if _pontos(m, PQ) >= 6) < 1 and len(perto) < 4: continue
        s = slug(est['nome']); k = s; i = 2
        while k in usados: k, i = f'{s}-{i}', i + 1
        usados.add(k); u = f'estacoes/{k}/'
        conc = est.get('conc') or perto[0][0]['conc']
        tit = f'O que ver a pé desde a estação de {est["nome"]}'
        mins = lambda d: max(2, round(d * 1.3 / 4.5 * 60))
        dsc = f'Chegaste de comboio a {est["nome"]}? {len(perto)} sítios a menos de 20 minutos a pé da estação, de {nome(perto[0][0])} a {nome(perto[-1][0])}.'
        corpo = [f'<h2>{e(tit)}</h2>', f'<p class="lead">Sem carro: {len(perto)} sítios a menos de 20 minutos a pé da estação ({e(conc)}). Tempos a passo normal, pelas ruas.</p>',
                 f'<p><a class="btn" href="../../#pe={e(conc)};90"><b>Fazer um passeio a pé por aqui</b></a> <a class="btn" href="../../#ver={la},{lo}">Ver no mapa</a></p>', '<ol>']
        corpo += [_item(m, d, '../../', e, PQ, nome, f'{mins(d)} min a pé') for m, d in sorted(perto, key=lambda r: r[1])] + ['</ol>',
                  f'<p class="note">Estação: Wikidata ({e(est.get("qid", ""))}). Horários dos comboios: CP. <a href="../../terras/{slug(conc)}/">O que ver em {e(conc)}</a> · <a href="../">Outras estações</a></p>']
        ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': tit, 'url': SITE + u,
              'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': nome(m)} for i, (m, _) in enumerate(perto)]}
        p = raiz / u; p.mkdir(parents=True, exist_ok=True)
        (p / 'index.html').write_text(pagina('../../', tit, dsc, '\n'.join(corpo), u, ld, next((m['img'] for m, _ in perto if m.get('img')), None),
                                             migalhas=[('De comboio', 'estacoes/'), (est['nome'], u)]), encoding='utf-8')
        urls.append(u); lista.append((est['nome'], conc, u, len(perto)))
    if lista:
        corpo = ['<h2>De comboio: o que ver a pé desde a estação</h2>', '<p class="lead">Sem carro também se vai. Em cada estação, o património a menos de 20 minutos a pé.</p>', '<ul>'] + \
                [f'<li><a href="../{u[9:]}">{e(n)}</a> <span class="note">· {e(c)} · {k} sítios</span></li>' for n, c, u, k in sorted(lista, key=lambda r: norm(r[0]))] + ['</ul>']
        (raiz / 'estacoes').mkdir(exist_ok=True)
        (raiz / 'estacoes' / 'index.html').write_text(pagina('../', 'De comboio: o que ver a pé desde a estação', 'O património a menos de 20 minutos a pé de cada estação de comboio de Portugal.', '\n'.join(corpo), 'estacoes/'), encoding='utf-8')
        urls.insert(0, 'estacoes/')
    print(f'Estações: {len(lista)} páginas.')
    return urls
