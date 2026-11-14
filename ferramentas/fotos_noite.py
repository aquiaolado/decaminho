#!/usr/bin/env python3
"""Fotografias de noite dos locais do património (13 nov 2026, pedido do Paulo: separar fotos de dia e de noite).

Escreve o campo `imagem_noite` (nome de um ficheiro do Wikimedia Commons) no comum/lugares_patrimonio.json do
repositório asfeiras. Só acrescenta: o campo `imagem` (a fotografia principal) não muda.
Correr:
    python3 ferramentas/fotos_noite.py ../asfeiras/comum/lugares_patrimonio.json
e depois ferramentas/locais_site.py, ferramentas/versao_locais.py e ferramentas/paginas_site.py.

De onde vem a fotografia de noite, por esta ordem:
 1. a própria `imagem` já é de noite (o nome do ficheiro diz «noite», «night», «nocturna», «la nuit»…):
    `imagem_noite` fica igual a `imagem`, e o site sabe que não tem fotografia de dia;
 2. a Wikidata tem «vista noturna» (P3451);
 3. a categoria do local no Commons (P373, «X») tem uma subcategoria «X at night» na árvore
    «Category:Night in Portugal»: escolhe-se o primeiro ficheiro de imagem dessa subcategoria;
 4. há, diretamente na categoria do local, um ficheiro cuja página diz «night» ou «noite»
    (pesquisa do Commons, várias categorias de cada vez), confirmado pelo nome do ficheiro ou por uma categoria dele
    («… at night», «Blue hour…», iluminações). Com --cache=ficheiro, guarda as respostas e retoma se parar a meio. Pode haver enganos (ex.: um título «… night» que não é de noite); corrige-se pondo `imagem_noite_nao`
    com o nome do ficheiro errado no lugar, e o script deixa de o escolher.
Tudo por pedidos ao serviço de consultas da Wikidata (gratuito; o Commons chega-se pelo MWAPI desse serviço, porque
a rede da nuvem não deixa ir diretamente ao commons.wikimedia.org). No máximo um pedido por segundo.
Autor e licença não se guardam: o site lê-os do Commons quando mostra a fotografia (como para a `imagem`).
"""
import csv, io, json, re, sys, time, urllib.parse, urllib.request

UA = {'User-Agent': 'decaminho-bot/1.0 (projeto pessoal, sem fins comerciais)', 'Accept': 'text/csv',
      'Content-Type': 'application/x-www-form-urlencoded'}
NOITE_NO_NOME = re.compile(r'\bnoite\b|\bnight\b|nocturn|noturn|\bla nuit\b|\bnuit à\b|bei nacht|\bby night\b|'
                           r'ao anoitecer|iluminad[ao] de noite', re.I)
NAO_DESCER = re.compile(r'fireworks|nightlife|night sky|milky|light trails|neon|dawn|stars|moon|people|events', re.I)
IMAGEM = re.compile(r'\.(jpe?g|png|webp|tiff?)$', re.I)
_ult = [0.0]


_CACHE, _CACHE_F = {}, None


def abrir_cache(caminho):
    """--cache=ficheiro: guarda cada resposta, para retomar sem repetir pedidos se a corrida parar a meio."""
    global _CACHE_F
    try:
        for l in open(caminho, encoding='utf-8'):
            k, v = json.loads(l); _CACHE[k] = v
    except FileNotFoundError: pass
    _CACHE_F = open(caminho, 'a', encoding='utf-8')


def q(s):
    if s in _CACHE: return _CACHE[s]
    r = _q(s)
    if _CACHE_F: _CACHE_F.write(json.dumps([s, r], ensure_ascii=False) + '\n'); _CACHE_F.flush()
    return r


def _q(s):
    for t in range(8):
        espera = 1.0 - (time.time() - _ult[0])
        if espera > 0: time.sleep(espera)
        _ult[0] = time.time()
        try:
            dados = urllib.parse.urlencode({'query': s}).encode()
            r = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql', data=dados, headers=UA),
                                       timeout=60).read().decode()
            return list(csv.DictReader(io.StringIO(r)))
        except Exception as e:  # o serviço por vezes corta; tenta de novo com mais calma
            print('  (erro, tento de novo)', e, file=sys.stderr); time.sleep(15 * (t + 1))
    raise SystemExit('A Wikidata não respondeu; nada foi gravado.')


def membros(cat, tipo):
    c = cat.replace('\\', '\\\\').replace('"', '\\"')
    return [r['title'] for r in q(
        'SELECT ?title WHERE { SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint "commons.wikimedia.org"; '
        f'wikibase:api "Generator"; mwapi:generator "categorymembers"; mwapi:gcmtitle "{c}"; mwapi:gcmtype "{tipo}"; '
        'mwapi:gcmlimit "max". ?title wikibase:apiOutput mwapi:title. } }')]


def pesquisa(texto):
    t = texto.replace('\\', '\\\\').replace('"', '\\"')
    return [r['title'][5:] for r in q(
        'SELECT ?title WHERE { SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint "commons.wikimedia.org"; '
        f'wikibase:api "Search"; mwapi:srsearch "{t}"; mwapi:srnamespace "6"; mwapi:srlimit "max". '
        '?title wikibase:apiOutput mwapi:title. } }')]


PALAVRAS = 'night'  # a pesquisa do Commons também apanha «noite»; com OR e incategory juntos não devolve nada
NO_NOME = re.compile(r'night|noite|nocturn|noturn', re.I)


CAT_NOITE = re.compile(r'night|noite|nocturn|noturn|blue hour|hora azul|illuminat|iluminaç|christmas lights|luzes de natal', re.I)


def e_de_noite(f):
    """Confirma o ficheiro: o nome ou uma das suas categorias no Commons tem de dizer que é de noite
    (a pesquisa apanha também descrições que só falam da noite de passagem)."""
    if NO_NOME.search(f): return True
    t = ('File:' + f).replace('\\', '\\\\').replace('"', '\\"')
    cats = [r['title'] for r in q(
        'SELECT ?title WHERE { SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint "commons.wikimedia.org"; '
        f'wikibase:api "Generator"; mwapi:generator "categories"; mwapi:titles "{t}"; mwapi:gcllimit "max"; '
        'mwapi:gclshow "!hidden". ?title wikibase:apiOutput mwapi:title. } }')]
    return any(CAT_NOITE.search(c) for c in cats)


def ficheiros_de_noite_nas_categorias(cats, rejeitar):
    """{categoria: ficheiro} para as categorias com um ficheiro de noite, pesquisando várias de cada vez."""
    def junta(l): return 'incategory:' + '|'.join(c.replace(' ', '_') for c in l)
    lotes, lote = [], []
    for c in sorted(cats):
        if '|' in c or '"' in c: continue
        if lote and len(PALAVRAS) + len(junta(lote + [c])) > 280: lotes.append(lote); lote = []
        lote.append(c)
    if lote: lotes.append(lote)
    achados = {}
    for n, l in enumerate(lotes):
        if not [f for f in pesquisa(f'{PALAVRAS} {junta(l)}') if IMAGEM.search(f) and f not in rejeitar]: continue
        for c in l:
            fs = [f for f in pesquisa(f'{PALAVRAS} {junta([c])}') if IMAGEM.search(f) and f not in rejeitar]
            for f in sorted(fs, key=lambda f: (not NO_NOME.search(f), f))[:4]:
                if e_de_noite(f): achados[c] = f; break
        if n % 50 == 0: print(f'  pesquisa no Commons: lote {n + 1}/{len(lotes)}, {len(achados)} achados', file=sys.stderr)
    return achados


def categorias_de_noite():
    """Todas as subcategorias com «night» por baixo de «Category:Night in Portugal» (até 7 níveis)."""
    vistas, fila = set(), ['Category:Night in Portugal']
    while fila:
        c = fila.pop(0)
        if c in vistas: continue
        vistas.add(c)
        for s in membros(c, 'subcat'):
            if s not in vistas and re.search(r'night', s, re.I) and not NAO_DESCER.search(s):
                fila.append(s)
        if len(vistas) % 50 == 0: print(f'  {len(vistas)} categorias de noite vistas, {len(fila)} por ver', file=sys.stderr)
    return vistas


def base_da_categoria(c):
    """«Category:Exterior of Sé de Braga at night» → «Sé de Braga»."""
    m = re.match(r'Category:(?:Exterior of |Night views? of )?(.+?)(?: at night| by night| \(night\))$', c)
    return m.group(1) if m else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: raise SystemExit(__doc__)
    caminho = args[0]
    for a in sys.argv[1:]:
        if a.startswith('--cache='): abrir_cache(a[8:])
    texto = open(caminho, encoding='utf-8').read()
    base = json.loads(texto)
    lug = [x for x in base['lugares'] if x.get('tipo') == 'patrimonio']

    # P373 e P3451 dos locais com Wikidata
    qids = sorted({x['wikidata'] for x in lug if x.get('wikidata')})
    p373, p3451 = {}, {}
    for i in range(0, len(qids), 1000):
        v = ' '.join('wd:' + x for x in qids[i:i + 1000])
        for r in q(f'SELECT ?i ?c ?n WHERE {{ VALUES ?i {{ {v} }} OPTIONAL {{ ?i wdt:P373 ?c }} '
                   f'OPTIONAL {{ ?i wdt:P3451 ?n }} FILTER(BOUND(?c)||BOUND(?n)) }}'):
            k = r['i'].rsplit('/', 1)[1]
            if r['c']: p373.setdefault(k, r['c'])
            if r['n']: p3451.setdefault(k, urllib.parse.unquote(r['n'].rsplit('/', 1)[1]))
        print(f'  Wikidata: {min(i + 1000, len(qids))}/{len(qids)}', file=sys.stderr)

    # subcategorias «X at night» das categorias dos locais
    por_base = {}
    for c in categorias_de_noite():
        b = base_da_categoria(c)
        if b: por_base.setdefault(b, c)
    cats = {k: por_base[c] for k, c in p373.items() if c in por_base}
    print(f'  {len(cats)} locais com categoria de noite no Commons', file=sys.stderr)
    ficheiro_da_cat = {}
    for c in sorted(set(cats.values())):
        fs = [f[5:] for f in membros(c, 'file') if IMAGEM.search(f)]
        if fs: ficheiro_da_cat[c] = sorted(fs, key=lambda f: (bool(re.search(r'fireworks|fogo', f, re.I)), f))[0]

    # 4. ficheiros de noite diretamente na categoria de quem ainda não tem
    rejeitar = {x['imagem_noite_nao'] for x in lug if x.get('imagem_noite_nao')}
    tem = {x.get('wikidata') for x in lug if (x.get('imagem') and NOITE_NO_NOME.search(x['imagem']))} | set(p3451) | \
          {k for k, c in cats.items() if c in ficheiro_da_cat}
    resto = {p373[k] for k in p373 if k not in tem}
    na_cat = ficheiros_de_noite_nas_categorias(resto, rejeitar)

    conta = {'nome': 0, 'P3451': 0, 'categoria': 0, 'pesquisa': 0}
    for x in lug:
        k, img, nova = x.get('wikidata', ''), x.get('imagem', ''), ''
        if img and NOITE_NO_NOME.search(img): nova, o = img, 'nome'
        elif k in p3451 and p3451[k] != img: nova, o = p3451[k], 'P3451'
        elif k in cats and cats[k] in ficheiro_da_cat and ficheiro_da_cat[cats[k]] != img: nova, o = ficheiro_da_cat[cats[k]], 'categoria'
        elif k in p373 and na_cat.get(p373[k], img) != img: nova, o = na_cat[p373[k]], 'pesquisa'
        if nova and nova == x.get('imagem_noite_nao'): nova = ''
        if nova:
            x['imagem_noite'] = nova; conta[o] += 1
        else:
            x.pop('imagem_noite', None)
    if '--ver' in sys.argv:
        print(conta); return
    # grava no mesmo formato do ficheiro (um lugar por linha)
    linhas = ['{"versao":%s,"fonte":%s,"lugares":[' % (json.dumps(base['versao']), json.dumps(base['fonte'], ensure_ascii=False))]
    linhas.append(',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in base['lugares']))
    open(caminho, 'w', encoding='utf-8').write(linhas[0] + '\n' + linhas[1] + '\n]}\n')
    print(f'imagem_noite: {sum(conta.values())} locais ({conta["nome"]} já tinham a fotografia de noite, '
          f'{conta["P3451"]} pela Wikidata, {conta["categoria"] + conta["pesquisa"]} pelo Commons).')


if __name__ == '__main__':
    main()
