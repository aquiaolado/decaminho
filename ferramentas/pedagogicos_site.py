#!/usr/bin/env python3
"""Gera o pedagogicos.js do site: textos «Para saber mais» para os locais sem história própria (pedido do Paulo, 20 nov 2026).

Cada tipo de monumento tem um banco de ângulos (aspetos históricos ou sociais diferentes: no pelourinho, a vergonha à vista,
os forais, os concelhos extintos, a eleição por pelouros…). Este script dá a cada local sem história (sem entrada em
contos.js) um ângulo do seu tipo (o tipo é o da nota «para que servia», detetado como em genericas_site.py), de forma que:
  - só recebe ângulos cuja condição casa com os dados do local (ex.: «sem-sede»: a terra já não é sede de concelho);
  - os vizinhos do mesmo tipo (até 25 km) não ficam com o mesmo ângulo, enquanto houver outros;
  - um ângulo ligado aos dados do local (com condição) é preferido aos gerais.
Nada é inventado sobre o local concreto: o texto só usa {sitio} (ex.: «de Rates») e {concelho}.
Fonte: comum/pedagogicos.json do asfeiras (cópia de trabalho em /mnt/project-files/historias/pedagogicas/pedagogicos.json).
Correr:
    python3 ferramentas/pedagogicos_site.py ../asfeiras/comum/pedagogicos.json
e depois python3 ferramentas/versao_locais.py.  Com --contar só mostra as contagens.
"""
import hashlib, json, math, pathlib, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from genericas_site import detetar, norm
from pedagogicos_familias import familia  # locais sem tipo: edifícios, sítios arqueológicos, lojas… (20 nov 2026)

raiz = pathlib.Path(__file__).resolve().parent.parent
RAIO = 25  # km


def ler_js(nome, chave=None):
    s = (raiz / nome).read_text(encoding='utf-8')
    if chave:  # const X = {...};
        i = s.index('const ' + chave + ' = ') + len('const ' + chave + ' = ')
        return json.loads(s[i:s.index(';\n', i)])
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


# terras que levam artigo («no Porto», «na Guarda»); as outras ficam com «em»
COM_O = {'Porto', 'Fundão', 'Cartaxo', 'Sabugal', 'Bombarral', 'Barreiro', 'Seixal', 'Montijo', 'Entroncamento', 'Funchal',
         'Crato', 'Gavião', 'Redondo', 'Alandroal', 'Cadaval', 'Marco de Canaveses', 'Corvo', 'Porto Santo', 'Porto Moniz',
         'Porto de Mós', 'Nordeste', 'Peso da Régua', 'Pico', 'Faial', 'Pinhão', 'Cacém', 'Estoril', 'Algarve', 'Couço'}
COM_A = {'Guarda', 'Lousã', 'Nazaré', 'Golegã', 'Batalha', 'Chamusca', 'Figueira da Foz', 'Figueira de Castelo Rodrigo',
         'Marinha Grande', 'Moita', 'Amadora', 'Horta', 'Ribeira Grande', 'Ribeira Brava', 'Lagoa', 'Mealhada', 'Covilhã',
         'Sertã', 'Trofa', 'Maia', 'Póvoa de Varzim', 'Póvoa de Lanhoso', 'Murtosa', 'Calheta', 'Madalena', 'Praia da Vitória',
         'Vidigueira', 'Lourinhã', 'Azambuja', 'Mêda', 'Pampilhosa da Serra', 'Ericeira', 'Parede', 'Amora', 'Brandoa'}


def em(t):
    return ('no ' if t in COM_O else 'na ' if t in COM_A else 'em ') + t


def sitio(nome, freg, conc, palavras, regras=()):
    """«de Rates», «do Folhadal»: o que vem depois do nome do tipo; senão a freguesia ou o concelho."""
    n = re.sub(r'\s*\(.*?\)\s*', ' ', nome).strip()
    m = re.match(r'^(' + palavras + r')\s+((?:de|do|da|dos|das|d\')\s*.+)$', n, re.I)
    if m and len(m.group(2)) < 50 and (not regras or any(r.search(norm(m.group(1))) for r in regras)) and not re.search(r'\b(rua|largo|pra[cç]a|avenida|travessa|beco|n\.|n[uú]mero|lote)\b', m.group(1), re.I):
        return m.group(2)
    t = freg if freg and not re.search(r'uni[aã]o|freguesias| e ', freg, re.I) else conc
    return em(t) if t else ''


def casa(cond, m):
    lat, lon = m['lat'], m['lon']
    nf, nc, nn = norm(m['freg']), norm(m['conc']), norm(m['nome'])
    sede = bool(nc) and (nc in nn or nf == nc or nf.startswith(nc + ' ') or nc in norm(m['sitio']))
    for c in cond:
        k, _, v = c.partition(':')
        if k == 'sem-sede' and (sede or not nc): return False
        if k == 'sede' and not sede: return False
        if k == 'ilhas' and lon > -12: return False
        if k == 'continente' and lon < -12: return False
        if k == 'norte' and not (lat > 40.15 and lon > -12): return False
        if k == 'sul' and not (lat < 39.3 and lon > -12): return False
        if k == 'nome' and not re.search(v, nn): return False
        if k == 'classif' and not re.search(v, norm(m['classif'])): return False
        if k == 'tipo' and not re.search(v, norm(m['tipo'])): return False
        if k == 'conc' and not re.search(v, nc): return False
    return True


# 20 nov 2026 (Paulo): textos «Para perceber» também nos sítios geológicos da camada 2 (extras.js); os bancos têm ids «geo-…».
# sítios geológicos (extras.js, tipos geossitio e geoparque): regex sobre «nome | info»; nas ilhas, quase tudo é vulcão
GEO = [
    ('geo-pegadas', r'pegada|icnofos|dinossa|rasto'),
    ('geo-fosseis', r'fossil|fosse|jazida|paleontolog|amonit|trilobit|lesleya|carbonif|flora|bivalv|recife'),
    ('ILHAS', ''),
    ('geo-mina', r'\bminas?\b|pedreira|extrativ|mineir|carvao|\blavra|cortas|escombr'),
    ('geo-glaciar', r'glaci|covao|moreia|errat|cantaro|\bcarris\b'),
    ('geo-gruta', r'gruta|algar|\blapa\b|furna|abismo|\bcova\b'),
    ('geo-carso', r'lapia|dolina|\bnave\b|polje|carso|carsic|depressao|\bolhos?\b'),
    ('geo-agua', r'terma|caldas|nascente|fonte|hidro|\bagua'),
    ('geo-vulcao', r'vulcan|basalt|chamine|vulcao|lava'),
    ('geo-costa', r'praia|arriba|ponta|cabo|baia|ilheu|duna|plataforma|litoral|costa|leixao|enseada|estuario|lagun|restinga|areal|sapal|ria\b|tombolo|foz'),
    ('geo-tectonica', r'falha|dobra|cavalgament|discordan|contacto|deformac|corte|seccao|tectonic|estratigraf|ofiolit|sinclin|anticlin|bacia|perfil|limite'),
    ('geo-granito', r'granit|penedo|fraga|pedra|penha|bolas|blocos|castelo|petrolog|rocha|mineralog|quartz|filao'),
    ('geo-rio', r'vale|garganta|canhao|cascata|marmita|meandro|portas|\bpego|ribeira|\brio\b|fluvial|terraco|queda'),
    ('geo-serra', r'serra|monte|pico|cabeco|planalto|\balto\b|morro|relevo|crista|geomorfolog|lomba|portela|chapada'),
]
GEO = [(i, re.compile(r)) for i, r in GEO]


def geo_tipo(x, por_tipo):
    s = norm(x['nome'] + ' | ' + x['tipo'])
    if x['t'] == 'geoparque': return 'geo-geoparque'
    for i, r in GEO:
        if i == 'ILHAS':
            if x['lon'] < -12: return 'geo-vulcao'
            continue
        if r.search(s) and i in por_tipo: return i
    return 'geo-geral'


def km(a, b):
    dx = (a['lon'] - b['lon']) * 111.3 * math.cos(math.radians(a['lat']))
    return math.hypot(dx, (a['lat'] - b['lat']) * 111.2)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: raise SystemExit(__doc__)
    banco = json.load(open(args[0], encoding='utf-8'))['angulos']
    G = ler_js('genericas.js')
    G['n'] = [n for n in G['n'] if n[1] == 'tipo']  # só interessa o tipo (e assim é rápido)
    titulo_tipo = {n[0]: n[2] for n in G['n'] if n[1] == 'tipo'}
    contos = ler_js('contos.js', 'CONTOS')
    PQ = ler_js('porque.js').get('q', {})
    d = ler_js('locais.js')['d']
    por_tipo = defaultdict(list)
    for i, a in enumerate(banco):
        for t in a['tipos']: por_tipo[t].append(i)
    # palavras do início do nome que são o próprio tipo (para {sitio}): do título da nota e das regras «nome»
    pal = {t: r'[\wÀ-ÿ\- ]{0,40}?' for t in por_tipo}  # qualquer prefixo curto antes de «de/do/da»
    regra_nome = {n[0]: [re.compile(x) for x in n[6].get('nome', [])] for n in G['n']}
    qids = Counter(r[8] for r in d if len(r) > 8 and r[8])
    locais, sem_tipo = [], 0
    for r in d:
        r = list(r) + [''] * 22
        m = dict(nome=r[0], lat=r[1], lon=r[2], tipo=r[3], conc=r[4], classif=r[5], qid=r[8], freg=r[11], alt=r[12])
        if m['qid'] and (m['qid'] in contos or (m['qid'] + '|' + m['nome']) in contos): continue
        g = detetar(G, m, PQ.get(m['qid'], ''))
        t = (g.get('tipo') or [(None, '')])[0][0]
        t = t and t[0]
        # o nome manda: «Chafariz da Praça» com tipo «fonte» nos dados vai para o banco do chafariz (menos «Monte da…»: há antas com esse nome)
        nn = norm(m['nome'])
        if not (t and any(x.search(nn) for x in regra_nome.get(t, ()))):
            t = next((u for u in por_tipo if u not in (t, 'tipo-monte') and any(x.search(nn) for x in regra_nome.get(u, ()))), t)
        fam = None
        if not t:  # sem nota «tipo»: família pelo nome e pelo tipo dos dados
            t = fam = familia(norm(m['tipo']), nn, norm(m['classif']))
        if not t or t not in por_tipo:
            sem_tipo += 1; continue
        m['t'], m['fam'] = t, fam
        m['sitio'] = sitio('', m['freg'], m['conc'], '') if fam else sitio(m['nome'], m['freg'], m['conc'], pal[t], regra_nome.get(t, ()))
        m['chave'] = m['qid'] if m['qid'] and qids[m['qid']] == 1 else m['nome'] + '|' + m['conc']
        locais.append(m)
    # sítios geológicos da camada 2 (extras.js): não têm concelho; usa-se o do local mais próximo de locais.js
    grelha = defaultdict(list)
    for r in d: grelha[(int(r[1] * 10), int(r[2] * 10))].append(r)
    def perto(la, lo):
        for raio in (1, 3, 8):
            c = [r for i in range(-raio, raio + 1) for j in range(-raio, raio + 1) for r in grelha.get((int(la * 10) + i, int(lo * 10) + j), ())]
            if c: return min(c, key=lambda r: (r[1] - la) ** 2 + ((r[2] - lo) * math.cos(math.radians(la))) ** 2)
        return None
    X = ler_js('extras.js', 'EXTRAS')
    n_geo = 0
    for r in X['d']:
        tx = X['t'][r[3]]
        if tx not in ('geossitio', 'geoparque'): continue
        p = perto(r[1], r[2]); conc = (p[4] if p else '') or ''
        m = dict(nome=r[0], lat=r[1], lon=r[2], tipo=r[6] if len(r) > 6 else '', conc=conc, classif='', qid='', freg='', alt='', t=tx)
        t = geo_tipo(m, por_tipo)
        if t not in por_tipo: continue
        lat = repr(r[1]); lat = lat[:-2] if lat.endswith('.0') else lat
        m.update(t=t, sitio=em(conc) if conc else '', chave='x:' + r[0] + '|' + lat)
        locais.append(m); n_geo += 1
    # atribuição: de norte para sul; cada local fica com o ângulo elegível menos usado pelos vizinhos do mesmo tipo
    locais.sort(key=lambda m: (-m['lat'], m['lon']))
    feitos = defaultdict(list)  # tipo -> [(m, ângulo)]
    usos = Counter()
    atrib, xatrib = {}, {}
    for m in locais:
        eleg = [i for i in por_tipo[m['t']] if casa(banco[i]['cond'], m)]
        if not eleg: continue
        viz = Counter(i for (o, i) in feitos[m['t']] if abs(o['lat'] - m['lat']) < 0.25 and km(o, m) <= RAIO)
        h = lambda i: hashlib.md5((m['chave'] + banco[i]['id']).encode()).hexdigest()
        # nas famílias sem tipo, entre os temas ainda livres na vizinhança, o ligado ao nome (a farmácia, o café, o clube) vem primeiro
        pref = lambda i: 0 if m.get('fam') and any(c.startswith('nome:') for c in banco[i]['cond']) else 1
        i = min(eleg, key=lambda i: (viz[i], pref(i), usos[i] * (0.5 if banco[i]['cond'] else 1), h(i)))
        feitos[m['t']].append((m, i)); usos[i] += 1
        (xatrib if m['chave'].startswith('x:') else atrib)[m['chave'].removeprefix('x:')] = [i, m['sitio']]
    if '--contar' in sys.argv:
        print(len(atrib), 'locais com texto;', len(xatrib), 'sítios geológicos;', sem_tipo, 'sem tipo com banco')
        print(Counter(m['t'] for m in locais if m['t'].startswith('geo-')).most_common())
        for i, a in enumerate(banco): print(f"  {a['id']}: {usos[i]}")
        return
    b = [[a['id'], a['titulo'], a['texto'], a['fontes'], 1 if a['cond'] else 0] for a in banco]
    t = {k: v for k, v in por_tipo.items()}
    js = ('// Textos pedagógicos «Para saber mais» dos locais sem história própria (20 nov 2026). Gerado por '
          'ferramentas/pedagogicos_site.py a partir de comum/pedagogicos.json (asfeiras): não editar à mão. '
          'Textos próprios, licença CC BY 4.0.\n// b: [id, título, texto, fontes, tem condição]; t: tipo -> ângulos; '
          'a: chave do local (qid ou nome|concelho) -> [ângulo atribuído, «de Rates»]; x: sítios geológicos de extras.js, '
           'chave nome|lat -> [ângulo, «em Alcanena»]\n'
          'const PEDAG = ' + json.dumps({'b': b, 't': t, 'a': atrib, 'x': xatrib}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (raiz / 'pedagogicos.js').write_text(js, encoding='utf-8')
    print(len(banco), 'ângulos,', len(atrib), 'locais,', len(xatrib), 'sítios geológicos,', len(js) // 1024, 'KB')


if __name__ == '__main__':
    main()
