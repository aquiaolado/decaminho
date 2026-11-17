#!/usr/bin/env python3
"""Fotografias reais das imagens dos santos em igrejas portuguesas, para as cartas dos santos (17 nov 2026, pedido do Paulo:
«a parte dos santos tem que mostrar imagens reais dos mesmos, se possível tiradas pelas pessoas»).

Escreve, em cada carta da família «santo» de comum/notas_genericas.json (repositório asfeiras), os campos aditivos
  carta.wikidata  o item do santo na Wikidata (para quem quiser ir mais longe);
  carta.fotos     até 8 fotografias do Wikimedia Commons: [{"f": ficheiro, "onde": igreja ou museu, "tipo": estátua|…}].
Autor e licença não se guardam: o site lê-os do Commons quando mostra a fotografia (como nas fichas dos locais).
Um ficheiro errado tira-se pondo o nome dele em carta.fotos_nao: o script deixa de o escolher.
As fotografias enviadas por visitantes (página /contribuir/ do site) entram à mão, à frente das outras, como
  {"f": "fotos/santos/<ficheiro>.jpg", "onde": …, "tipo": …, "autor": "nome para o crédito", "licenca": "CC BY 4.0", "data": …}
com o ficheiro guardado nessa pasta do repositório decaminho; o script nunca as tira.

De onde vêm: as categorias do Commons «Statues of <santo> in Portugal», «Sculptures of…», «Reliefs of…»,
«Paintings of…», «Azulejos of…» (e as subcategorias, uma por igreja), achadas pela categoria do santo na Wikidata (P373)
e por nomes alternativos (SANTOS). São fotografias tiradas por pessoas e publicadas com licença livre; preferem-se
estátuas e imagens de vulto, ficheiros cujo nome diz o santo, e igrejas diferentes (no máximo duas do mesmo sítio).
Para os santos com menos de 3, pesquisa-se o nome português no título dos ficheiros, só com «estátua de…», «imagem de…»,
«altar de…» ou o altar-mor de uma igreja ou capela com o nome do santo, e confirmado em Portugal pelas categorias.
  carta.commons   a categoria «Statues of … in Portugal», para o botão «Publicar no Commons» das cartas.

Tudo por pedidos ao serviço de consultas da Wikidata (o Commons chega-se pelo MWAPI desse serviço, porque a rede da nuvem
não deixa ir diretamente ao commons.wikimedia.org). Uns 12 pedidos grandes; menos de 5 minutos (com --cache, repetir é instantâneo).
Correr:  python3 ferramentas/santos_fotos.py ../asfeiras [--cache=ficheiro]    e depois python3 ferramentas/palavras_site.py ../asfeiras
"""
import csv, io, json, pathlib, re, sys, time, urllib.parse, urllib.request

UA = {'User-Agent': 'decaminho-bot/1.0 (projeto pessoal, sem fins comerciais)', 'Accept': 'text/csv',
      'Content-Type': 'application/x-www-form-urlencoded'}

# o santo na Wikidata e nomes alternativos das categorias do Commons (quando a P373 não chega)
SANTOS = {
    'santo-sebastiao': ('Q183332', []), 'santo-roque': ('Q152457', []),
    'santo-conceicao': ('Q185606', ['Immaculata']), 'santo-rosario': ('Q54875', ['Madonna of the Rosary', 'Virgin of the Rosary']),
    'santo-assuncao-graca': ('Q10337564', ['Assumption of Mary', 'Assumption of the Virgin Mary']),
    'santo-carmo': ('Q1065053', []), 'santo-antonio': ('Q167477', ['Saint Anthony of Lisbon']),
    'santo-joao': ('Q40662', ['John the Baptist']), 'santo-pedro': ('Q33923', []),
    'santo-martinho': ('Q133704', ['Saint Martin of Tours', 'Saint Martin and the beggar']), 'santo-bras': ('Q151967', []),
    'santo-luzia': ('Q183240', []), 'santo-barbara': ('Q192816', []), 'santo-amaro': ('Q380345', ['Maurus']),
    'santo-tiago': ('Q43999', ['Saint James Moorslayer']), 'santo-espirito-santo': ('Q37302', ['Holy Ghost']),
    'santo-senhor-passos': ('Q10337647', ['Senhor dos Passos', 'Christ carrying the cross', 'Jesus carrying the cross']),
    'santo-miguel': ('Q45581', ['Saint Michael']), 'santo-vicente': ('Q318974', ['Saint Vincent']),
    'santo-mamede-antao': ('Q532019', ['Mammes']), 'santo-jorge': ('Q48438', ['Saint George and the Dragon']),
    'santo-lourenco-cristovao': ('Q193507', []), 'santo-bento': ('Q44265', ['Saint Benedict of Nurcia', 'Saint Benedict']),
    'santo-salvador': ('Q51625', ['Christ the Saviour']), 'santo-francisco': ('Q676555', []),
    'santo-piedade': ('Q109353933', ['Pietà', 'Our Lady of Sorrows']), 'santo-bartolomeu': ('Q43982', []),
    'santo-lourenco': ('Q17590', []), 'santo-ana': ('Q164294', ['Saint Anne and Mary']),
    'santo-catarina': ('Q179718', ['Saint Catherine of Alexandria']), 'santo-marinha': ('Q297742', ['Saint Margaret', 'Saint Marina']),
    'santo-neves': ('Q263827', []), 'santo-andre': ('Q43399', []), 'santo-domingos': ('Q44091', []),
    'santo-jose': ('Q128267', ['Saint Joseph and Jesus Christ as a baby']), 'santo-candeias': ('Q714169', []),
    'santo-clara': ('Q191107', []), 'santo-estevao': ('Q161775', ['Stephen the Martyr', 'Saint Stephen protomartyr']),
    'santo-antao': ('Q170547', []), 'santo-paulo': ('Q9200', []),
    # cartas novas (17 nov 2026)
    'santo-remedios-saude': ('', ['Our Lady of Remedies', 'Nossa Senhora dos Remédios']),
    'santo-boa-viagem': ('Q65069598', ['Our Lady of Good Voyage', 'Nossa Senhora da Boa Viagem']),
    'santo-nazare': ('Q2001641', ['Our Lady of Nazaré', 'Nossa Senhora da Nazaré']),
    'santo-fatima': ('Q719524', ['Our Lady of Fátima', 'Our Lady of Fatima']),
    'santo-o': ('Q3558021', ['Our Lady of the O', 'Our Lady of Expectation', 'Pregnant Virgin Mary']),
    'santo-goncalo': ('Q3776432', ['Gonçalo of Amarante', 'Saint Gonçalo of Amarante']),
    'santo-isabel': ('Q235857', ['Elizabeth of Portugal', 'Elizabeth of Aragon']),
    'santo-anunciacao': ('Q154326', ['Annunciation']), 'santo-eulalia': ('Q284323', ['Eulalia of Mérida']),
    'santo-eufemia': ('Q240610', ['Euphemia']), 'santo-quiteria': ('Q1236844', ['Quiteria']),
    'santo-mateus': ('Q43600', ['Matthew the Apostle']), 'santo-luz': ('Q97181101', ['Our Lady of Light']),
    'santo-silvestre': ('Q47149', ['Pope Sylvester I']), 'santo-tome': ('Q43669', ['Thomas the Apostle']),
    'santo-simao': ('', ['Simon the Zealot', 'Saint Simon']), 'santo-marcos': ('Q31966', ['Mark the Evangelist']),
    'santo-nicolau': ('Q44269', ['Nicholas of Myra']), 'santo-marta': ('Q232453', ['Martha of Bethany']),
    'santo-iria': ('Q440084', ['Irene of Tomar', 'Saint Irene']),
}
ARTE = re.compile(r'^Category:(Statues|Sculptures|Reliefs|Busts|Paintings|Azulejos|Images|Icons) of (.+) in Portugal$')
TIPO = {'Statues': 'estátua', 'Sculptures': 'escultura', 'Busts': 'escultura', 'Reliefs': 'relevo', 'Paintings': 'pintura',
        'Azulejos': 'azulejo', 'Images': 'imagem', 'Icons': 'imagem'}
ORDEM = ['Statues', 'Sculptures', 'Busts', 'Reliefs', 'Images', 'Paintings', 'Azulejos', 'Icons']
# títulos que não são o santo, embora a pesquisa os junte (cenas com outra figura principal)
NAO_E = re.compile(r'Marriage of the Virgin|Denial of Saint Peter|Education of Virgin Mary|Joachim|Holy Family|baptism of Jesus|'
                   r'Sebastian of Portugal|Conversion of Saint Paul', re.I)
IMAGEM = re.compile(r'\.(jpe?g|png|webp)$', re.I)
_ult = [0.0]


_CACHE, _CACHE_F = {}, None


def abrir_cache(caminho):
    """--cache=ficheiro: guarda cada resposta, para voltar a correr sem repetir pedidos."""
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
    for t in range(6):
        espera = 1.0 - (time.time() - _ult[0])
        if espera > 0: time.sleep(espera)
        _ult[0] = time.time()
        try:
            r = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql',
                                       data=urllib.parse.urlencode({'query': s}).encode(), headers=UA), timeout=180).read().decode()
            return list(csv.DictReader(io.StringIO(r)))
        except Exception as e:  # o serviço por vezes corta; tenta de novo com mais calma
            print('  (erro, tento de novo)', e, file=sys.stderr); time.sleep(15 * (t + 1))
    raise SystemExit('A Wikidata não respondeu; nada foi gravado.')


def lit(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def aos_bocados(l, n=40):
    for i in range(0, len(l), n): yield l[i:i + n]


def pesquisa_categorias(termos):
    """{termo: [categorias]} — pesquisa no espaço das categorias do Commons por «"termo" "in Portugal"»."""
    out = {}
    for b in aos_bocados(sorted(termos)):
        vals = ' '.join(lit(f'"{t}" "in Portugal"') for t in b)
        for r in q('SELECT ?s ?title WHERE { VALUES ?s { %s } SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint '
                   '"commons.wikimedia.org"; wikibase:api "Search"; mwapi:srsearch ?s; mwapi:srnamespace "14"; mwapi:srlimit "50". '
                   '?title wikibase:apiOutput mwapi:title. } }' % vals):
            out.setdefault(r['s'][1:].split('" "in Portugal"')[0], []).append(r['title'])
    return out


def membros(cats):
    """{categoria: [(título, ns)]} — ficheiros e subcategorias."""
    out = {}
    for b in aos_bocados(sorted(cats), 30):
        vals = ' '.join(lit(c) for c in b)
        for r in q('SELECT ?c ?title ?ns WHERE { VALUES ?c { %s } SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint '
                   '"commons.wikimedia.org"; wikibase:api "Generator"; mwapi:generator "categorymembers"; mwapi:gcmtitle ?c; '
                   'mwapi:gcmtype "file|subcat"; mwapi:gcmlimit "max". ?title wikibase:apiOutput mwapi:title. '
                   '?ns wikibase:apiOutput "@ns". } }' % vals):
            out.setdefault(r['c'], []).append((r['title'], r['ns']))
    return out


def categorias_de(ficheiros):
    out = {}
    for b in aos_bocados(sorted(ficheiros), 40):
        vals = ' '.join(lit(f) for f in b)
        for r in q('SELECT ?f ?title WHERE { VALUES ?f { %s } SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint '
                   '"commons.wikimedia.org"; wikibase:api "Generator"; mwapi:generator "categories"; mwapi:titles ?f; '
                   'mwapi:gcllimit "max"; mwapi:gclshow "!hidden". ?title wikibase:apiOutput mwapi:title. } }' % vals):
            out.setdefault(r['f'], []).append(r['title'][9:])
    return out


SITIO_PT = re.compile(r'\b(Igreja|Capela|Ermida|Sé|Mosteiro|Convento|Santuário|Basílica|Museu|Paço|Palácio|Misericórdia|'
                      r'Oratório|Recolhimento|Colegiada)\b')
SITIO_EN = re.compile(r'^(Church|Chapel|Cathedral|Monastery|Convent|Museum) (of|de|do|da|dos|das) ')


def limpa_sitio(c):
    """«Main altar of Basílica de X» → «Basílica de X»; «Nossa Senhora da Silva (Sé do Porto)» → «Sé do Porto».
    Só aceita nomes de igrejas, capelas, museus…; devolve '' se a categoria não for um sítio."""
    if ARTE.match('Category:' + c): return ''
    m = SITIO_PT.search(c)
    if m: c = c[m.start():]
    elif not SITIO_EN.match(c): return ''
    if c.endswith(')') and c.count(')') > c.count('('): c = c[:-1]
    c = re.sub(r'\s*\((?=[^)]*\d)[^)]*\)$', '', c)  # tira «(2019)» e afins, mantém «(Braga)»
    return re.sub(r'^Sé (Velha|Nova)? ?$', '', c).strip()


def sem_acentos(t):
    import unicodedata
    return ''.join(ch for ch in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(ch) != 'Mn')


BOA = re.compile(r'estatua|imagem|escultura|statue|sculpture|andor|retabulo|altar|talha|image\b')
FRACA = re.compile(r'interior|exterior|fachada|facade|cloister|claustro|portal|nave\b|ceiling|teto|panoram|vista|view|'
                   r'street|rua|square|praca|castle|castelo|garden|jardim|^\d{8}|^img|^dsc|^p\d{6}|^\d{4}[-_ ]\d{2}')
BRASIL = re.compile(r'brasil|brazil|bahia|minas gerais|goias|pernambuco|rio de janeiro|sao paulo|sabara|pirenopolis|'
                    r'\bbh\b|\b(rn|mg|ba|pe|rj|sp|go)\b|colombia|mexico|espana|spain|galicia|timor|goa\b|macau|angola|'
                    r'mocambique|cabo verde|aleijadinho|bernardelli|filipinas|philippines', re.I)


def chaves(nome, termos):
    """Palavras que, no nome do ficheiro, dizem que a fotografia é mesmo do santo."""
    k = sem_acentos(re.sub(r'^(São|Santo|Santa|Senhora d[aoe]s?|Senhor d[aoe]s?|Rainha Santa)\s+', '', nome))
    l = [k] + [sem_acentos(t.split()[-1]) for t in termos if len(t.split()[-1]) > 3]
    return [x for x in dict.fromkeys(l) if len(x) > 1]


def pontos(f, ch):
    n = sem_acentos(f)
    return 3 * any(re.search(r'\b' + re.escape(c) + r'\b', n) for c in ch) + bool(BOA.search(n)) - 2 * bool(FRACA.search(n))


def gravar(base, d):
    """Mesmo formato do ficheiro: cabeçalho indentado, uma nota por linha (diferenças pequenas no Git)."""
    cab = {k: v for k, v in d.items() if k != 'notas'}
    t = json.dumps(cab, ensure_ascii=False, indent=1)[:-2] + ',\n "notas":[\n'
    t += ',\n'.join(json.dumps(n, ensure_ascii=False, separators=(',', ':')) for n in d['notas']) + '\n]}\n'
    base.write_text(t, encoding='utf-8')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--cache=')]
    for a in sys.argv[1:]:
        if a.startswith('--cache='): abrir_cache(a[8:])
    base = pathlib.Path(args[0] if args else '../asfeiras') / 'comum' / 'notas_genericas.json'
    d = json.loads(base.read_text(encoding='utf-8'))
    cartas = {n['id']: n for n in d['notas'] if n['familia'] == 'santo' and n.get('carta')}
    falta = sorted(set(cartas) - set(SANTOS))
    if falta: print('Sem entrada em SANTOS (ficam sem fotografias):', ', '.join(falta))
    # 1. categoria de cada santo na Wikidata
    qs = sorted({v[0] for v in SANTOS.values() if v[0]})
    p373 = {r['i'].rsplit('/', 1)[1]: r['cat'] for r in q('SELECT ?i ?cat WHERE { VALUES ?i { %s } ?i wdt:P373 ?cat }'
                                                          % ' '.join('wd:' + x for x in qs))}
    termos = {}
    for sid in cartas:
        qid, alt = SANTOS.get(sid, ('', []))
        termos[sid] = [t for t in dict.fromkeys(([p373[qid]] if qid in p373 else []) + alt)]
    # 2. categorias de arte «… in Portugal»
    achadas = pesquisa_categorias({t for l in termos.values() for t in l})
    arte = {}
    for sid, l in termos.items():
        cs = []
        for t in l:
            for c in achadas.get(t, []):
                m = ARTE.match(c)
                if m and not NAO_E.search(c) and c not in cs: cs.append(c)
        cs.sort(key=lambda c: ORDEM.index(ARTE.match(c).group(1)))
        arte[sid] = cs[:6]
    # 3. ficheiros: diretamente e numa subcategoria (normalmente uma por igreja)
    m1 = membros({c for l in arte.values() for c in l})
    subs = {t for l in m1.values() for t, ns in l if ns == '14'}
    m2 = membros(subs) if subs else {}
    escolha = {}
    for sid, cs in arte.items():
        nao = set(cartas[sid]['carta'].get('fotos_nao', []))
        grupos = []  # cada grupo: (tipo, sítio sugerido, [ficheiros]) — um grupo por subcategoria ou categoria
        for c in cs:
            tipo = TIPO[ARTE.match(c).group(1)]
            diretos = [t[5:] for t, ns in m1.get(c, []) if ns == '6' and IMAGEM.search(t) and t[5:] not in nao]
            for f in diretos: grupos.append((tipo, '', [f]))
            for s, ns in m1.get(c, []):
                if ns != '14': continue
                fs = [t[5:] for t, n2 in m2.get(s, []) if n2 == '6' and IMAGEM.search(t) and t[5:] not in nao]
                if fs: grupos.append((tipo, s[9:], fs))
        # a melhor de cada grupo (igrejas diferentes): o nome do ficheiro diz o santo e «estátua», «imagem»…;
        # fora as vistas gerais (interior, fachada, claustro); estátuas primeiro. Ficam 14 candidatas, depois 8.
        ch, vistos, l = chaves(cartas[sid]['carta']['nome'], termos[sid]), set(), []
        for i, (tipo, sitio, fs) in enumerate(grupos):
            fs = [x for x in fs if x not in vistos]
            if not fs: continue
            f = max(sorted(fs), key=lambda x: pontos(x, ch))
            vistos.add(f); l.append({'f': f, 'onde': sitio, 'tipo': tipo, '_p': pontos(f, ch), '_i': i})
        l.sort(key=lambda x: (-x['_p'], x['_i']))
        escolha[sid] = l[:14]
    # 3b. santos sem categorias de arte (ou com poucas fotografias): pesquisa pelo nome português no título do ficheiro,
    # só fotografias de imagens (estátua, imagem, andor…) e confirmadas em Portugal pelas categorias do ficheiro
    concelhos = {sem_acentos(x['concelho']) for x in json.loads((base.parent / 'lugares_patrimonio.json').read_text(
        encoding='utf-8'))['lugares'] if x.get('concelho')}
    poucos = {sid: re.sub(r'^Senhora ', 'Nossa Senhora ', cartas[sid]['carta']['nome']) for sid in cartas if len(escolha.get(sid, [])) < 3}
    if poucos:
        procura = {}
        for b in aos_bocados(sorted(poucos.items()), 30):
            vals = ' '.join(lit(f'intitle:"{nome}" (imagem OR estátua OR estatua OR escultura OR andor OR statue OR altar)') for _, nome in b)
            for r in q('SELECT ?s ?title WHERE { VALUES ?s { %s } SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint '
                       '"commons.wikimedia.org"; wikibase:api "Search"; mwapi:srsearch ?s; mwapi:srnamespace "6"; mwapi:srlimit "50". '
                       '?title wikibase:apiOutput mwapi:title. } }' % vals):
                procura.setdefault(r['s'].split('"')[1], []).append(r['title'])
        cand = {}
        for sid, nome in poucos.items():
            nao = set(cartas[sid]['carta'].get('fotos_nao', []))
            nucleo = re.escape(sem_acentos(re.sub(r'^(Nossa |São |Santo |Santa |Rainha Santa )', '', nome)))
            santo = r'((papa|rainha|nosso|nossa|divino|santa|santo|sao|s)\W+)*' + nucleo + r'\b'
            # «Estátua de São Silvestre», «Imagem da Senhora do Rosário», «Altar em honra do Divino Espírito Santo»…
            r1 = re.compile(r'\b(estatua|imagem|escultura|andor|statue|altar|retabulo)\W+(em honra\W+)?(d[aoe]s?\W+|of\W+)?' + santo)
            # o altar-mor de uma igreja ou capela com o nome do santo (é lá que está a imagem do padroeiro)
            r2 = re.compile(r'\baltar([- ]mor)?\W+(d[aoe]s?\W+)?(igreja|capela|ermida)\W+(d[aoe]s?\W+)?' + santo +
                            r'|\b(igreja|capela|ermida)\W+(d[aoe]s?\W+)?' + santo + r'\W+altar[- ]mor')
            fs = []
            for t in procura.get(nome, []):
                n = sem_acentos(t[5:])
                if IMAGEM.search(t) and t[5:] not in nao and not BRASIL.search(n) and not re.search(r'teto|tecto|ceiling', n) \
                        and (r1.search(n) or r2.search(n)): fs.append(t)
            cand[sid] = fs[:25]
        cf = categorias_de([t for l in cand.values() for t in l])
        for sid, fs in cand.items():
            ja = {x['f'] for x in escolha.get(sid, [])}
            for t in fs:
                cs = [sem_acentos(c) for c in cf.get(t, [])]
                pt = any('portugal' in c or any(re.search(r'\b' + re.escape(cc) + r'\b', c) for cc in concelhos) for c in cs)
                if pt and not any(BRASIL.search(c) for c in cs) and t[5:] not in ja:
                    escolha.setdefault(sid, []).append({'f': t[5:], 'onde': '', '_p': 0, '_i': 99,
                                                        'tipo': 'altar' if 'altar' in sem_acentos(t) else 'imagem'}); ja.add(t[5:])
            escolha[sid] = escolha.get(sid, [])[:14]
    # 4. onde está: a categoria da igreja, do museu ou da capela do ficheiro
    cats = categorias_de(['File:' + x['f'] for l in escolha.values() for x in l])
    for sid, l in escolha.items():
        for x in l:
            cand = ([x['onde']] if x['onde'] else []) + cats.get('File:' + x['f'], [])
            x['onde'] = next((y for y in map(limpa_sitio, cand) if y), '')
        # no máximo duas do mesmo sítio, 8 ao todo
        por, fica = {}, []
        for x in l:
            k = x['onde'] or x['f']
            if por.get(k, 0) < (2 if x['onde'] else 1) and len(fica) < 8:
                por[k] = por.get(k, 0) + 1; fica.append(x)
        for x in fica:
            for c in ('_p', '_i'): x.pop(c, None)
            if not x['onde']: del x['onde']
        escolha[sid] = fica
    # 5. gravar (só acrescenta campos às cartas)
    n = 0
    for sid, n_ in cartas.items():
        qid = SANTOS.get(sid, ('', []))[0]
        if qid: n_['carta']['wikidata'] = qid
        # as fotografias enviadas por visitantes (têm «autor»; ficheiro em fotos/santos/ do site) ficam sempre, à frente
        vis = [x for x in n_['carta'].get('fotos', []) if x.get('autor')]
        escolha[sid] = vis + [x for x in escolha.get(sid, []) if x['f'] not in {v['f'] for v in vis}][:max(0, 8 - len(vis))]
        if escolha.get(sid): n_['carta']['fotos'] = escolha[sid]; n += 1
        else: n_['carta'].pop('fotos', None)
        est = [c for c in arte.get(sid, []) if ARTE.match(c).group(1) in ('Statues', 'Sculptures')]
        if est: n_['carta']['commons'] = est[0][9:]  # onde publicar mais fotografias (o botão «Publicar no Commons»)
        else: n_['carta'].pop('commons', None)
        print(f"{sid:28} {len(escolha.get(sid, [])):2} fotos  {', '.join(c[9:] for c in arte.get(sid, []))[:110]}")
    gravar(base, d)
    print(f'{n} de {len(cartas)} cartas com fotografias; {sum(len(l) for l in escolha.values())} fotografias.')


if __name__ == '__main__':
    main()
