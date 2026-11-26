#!/usr/bin/env python3
"""Gera consegues/banco.js, o banco de matéria-prima do jogo «Consegues?» (26 nov 2026, pedido do Paulo).

O jogo não guarda perguntas feitas: guarda factos curtos e verificados, tirados dos ficheiros que o site já tem,
e o consegues.js monta as perguntas no telemóvel (com respostas erradas plausíveis do mesmo tipo e da mesma região).
Assim o mesmo banco serve para casa, carro, paragem, dois telemóveis e salas, e funciona sem rede.

Fontes (todas já no site): locais.js, anos.js, porque.js, contos.js, concelhos.js, datas.js, lendas.js, historias.js,
palavras.js, produtos.js, series.js, ruas.js, contexto.js.
Regra do Paulo (26 nov): sem perguntas de fé ou devoção; o património da Igreja entra como património (arte, arquitetura,
quem mandou fazer, quando, como se reconhece um santo pelos atributos na arte).

Correr na raiz do repositório:  python3 ferramentas/consegues_banco.py
"""
import json, re, pathlib, unicodedata

R = pathlib.Path(__file__).resolve().parent.parent

def carregar(f, nome=None):
    s = (R / f).read_text(encoding='utf-8')
    i = s.index('{', s.index('const ' + nome)) if nome else s.index('{')
    return json.JSONDecoder().raw_decode(s[i:])[0]

def sem_acentos(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()

def frases(t, n=2, maxc=260):
    p0 = re.split(r'(?<=[.!?])\s+', (t or '').strip())
    p = []
    for f in p0:  # não partir em «D. Dinis», «S. Pedro», «séc. XII»
        if p and re.search(r'(\b[A-ZÁÉÍÓÚ]|\bS[rt]a?|\bséc|\bn\.º|\bp)\.$', p[-1]): p[-1] += ' ' + f
        else: p.append(f)
    out = ''
    for f in p[:n]:
        if out and len(out) + len(f) > maxc: break
        out = (out + ' ' + f).strip()
    return out

DISTRITOS = {'01': 'Aveiro', '02': 'Beja', '03': 'Braga', '04': 'Bragança', '05': 'Castelo Branco', '06': 'Coimbra',
             '07': 'Évora', '08': 'Faro', '09': 'Guarda', '10': 'Leiria', '11': 'Lisboa', '12': 'Portalegre', '13': 'Porto',
             '14': 'Santarém', '15': 'Setúbal', '16': 'Viana do Castelo', '17': 'Vila Real', '18': 'Viseu',
             '31': 'Madeira', '32': 'Madeira'}
def distrito(cod):
    return DISTRITOS.get(cod[:2], 'Açores')

FE = re.compile(r'\b(milagr|devo[cç]|reza|ora[cç][aã]o|promessa|pecad|f[ée] crist|crente|graça divina|aparição|apareceu nossa senhora|santíssim|virgem maria|nossa senhora apareceu)', re.I)

RELIG = re.compile(r'\b(senhora|santo|santa|são|imagem|milagr|aparec|ermida|capela|igreja|frade|monge|freira)', re.I)

def main():
    LOC = carregar('locais.js')['d']
    ANOS = carregar('anos.js')['a']
    PQ = carregar('porque.js')
    PQq, PQn = PQ.get('q', {}), PQ.get('n', {})
    CONTOS = carregar('contos.js', 'CONTOS')
    CC = carregar('concelhos.js')['c']
    DT = carregar('datas.js')
    LG = carregar('lendas.js')
    HS = carregar('historias.js')['h']
    PL = carregar('palavras.js')
    PR = carregar('produtos.js')
    SE = carregar('series.js')
    RU = carregar('ruas.js')
    CT = carregar('contexto.js')

    # Concelhos: [nome, distrito, lat, lon]
    dnomes = sorted(set(distrito(c[1]) for c in CC))
    conc = [[c[0], dnomes.index(distrito(c[1])), c[2], c[3]] for c in CC]
    ci = {sem_acentos(c[0]): i for i, c in enumerate(conc)}
    def ci_de(nome):
        return ci.get(sem_acentos(nome or ''), -1)
    def ci_perto(lat, lon):
        return min(range(len(conc)), key=lambda i: (conc[i][2] - lat) ** 2 + ((conc[i][3] - lon) * 0.78) ** 2)

    # Locais com fama suficiente
    CLS = {'Monumento nacional': 3, 'Imóvel de interesse público': 2, 'Monumento de interesse público': 2,
           'Interesse municipal': 1, 'Imóvel de interesse municipal': 1, 'Sítio de interesse público': 2}
    tipos, ti = [], {}
    locais, li = [], {}
    for r in LOC:
        if len(r) < 9: continue
        q = r[8]
        f = CLS.get(r[5], 0) + (1 if r[7] else 0) + (1 if q in PQq else 0) + (1 if q in CONTOS else 0) + (1 if len(r) > 20 and r[20] else 0)
        a = ANOS.get(q)
        ano, exato = 0, 0
        if isinstance(a, int): ano, exato = a, 1
        elif isinstance(a, list) and a: ano = a[0]
        if f < 3 and not (f >= 2 and ano): continue
        c = ci_de(r[4])
        if c < 0: c = ci_perto(r[1], r[2])
        t = r[3] if r[3] not in ('', 'património cultural', 'edifício', 'monumento', 'sítio') else ''
        if t not in ti: ti[t] = len(tipos); tipos.append(t)
        nome = PQn.get(q) or r[0]
        img = r[6] if f >= 3 and r[6] else ''
        li[q] = len(locais)
        locais.append([nome, c, ti[t], ano, exato, min(f, 6), round(r[1], 4), round(r[2], 4), q or '', img])

    # «Ouve e adivinha»: texto do «porquê parar» sem o nome nem a terra
    ouve = []
    for q, t in PQq.items():
        if q not in li: continue
        L = locais[li[q]]
        if L[5] < 4 or FE.search(t): continue
        txt = frases(t, 2, 230)
        palavras = [w for w in re.split(r'\W+', L[0]) if len(w) > 4] + [conc[L[1]][0]]
        for w in sorted(set(palavras), key=len, reverse=True):
            txt = re.sub(re.escape(w), '…', txt, flags=re.I)
        if txt.count('…') > 2 or len(txt) < 70: continue
        ouve.append([li[q], txt])

    # Tempo: acontecimentos com ano (datas.e = com dia, nos monumentos; datas.f = factos do livro)
    tempo = []
    M = DT['m']
    CL = DT.get('cl', [])
    for e in DT['e']:
        mm = M[e[4]] if isinstance(e[4], int) and e[4] < len(M) else None
        onde = mm[2] if mm else ''
        if isinstance(e[2], int):
            if not mm or e[2] >= len(CL): continue
            txt = mm[1] + ' é classificado como ' + CL[e[2]].lower() + '.'
        else:
            txt = e[2]
        if FE.search(txt): continue
        tempo.append([e[1], txt, onde])
    for f in DT['f']:
        if isinstance(f[0], int) and f[2] and not FE.search(f[2]): tempo.append([f[0], f[2], ''])

    # Lendas: [título, resumo sem o nome da terra, concelho]
    lc = {}
    for q, ids in LG.get('q', {}).items():
        if q in li:
            for i in ids: lc.setdefault(i, locais[li[q]][1])
    for k, ids in LG.get('f', {}).items():
        c = ci_de(k.split('|')[-1])
        if c >= 0:
            for i in ids: lc.setdefault(i, c)
    lendas = []
    for i, l in enumerate(LG['l']):
        if i not in lc: continue
        r = frases(l.get('r', ''), 2, 240)
        if FE.search(r) or RELIG.search(l['t'] + ' ' + r): continue
        r = re.sub(re.escape(conc[lc[i]][0]), '…', r, flags=re.I)
        lendas.append([l['t'], r, lc[i]])

    # Histórias: [título, texto sem nome da terra, concelho, ano]
    hist = []
    for h in HS:
        if len(h) < 4 or FE.search(h[1]): continue
        c = ci_perto(h[2], h[3])
        txt = frases(h[1], 2, 240)
        txt = re.sub(re.escape(conc[c][0]), '…', txt, flags=re.I)
        hist.append([h[0], txt, c, h[8] if len(h) > 8 and isinstance(h[8], int) else 0])

    # Palavras (glossário) e abreviaturas das lápides; santos pelos atributos na arte (iconografia)
    gloss = [[p[1], frases(p[2], 1, 200), p[3]] for p in PL['p']
             if p[1] and p[2] and not FE.search(p[2]) and sem_acentos(p[1]).split()[0] not in sem_acentos(p[2])]
    abrev = [[a[0], a[1], a[2]] for a in PL.get('pd', [])]
    santos = [[s[1], s[2]] for s in PL.get('s', []) if s[1] and s[2]]

    # Produtos da terra: [nome, categoria, [concelhos]]
    pt = {}
    for terra, ids in PR['t'].items():
        c = ci_de(terra)
        if c < 0: continue
        for i in ids: pt.setdefault(i, []).append(c)
    cats = PR['c']
    prod = [[p[0], cats.get(p[1], p[1]), sorted(set(pt[i]))[:6]] for i, p in enumerate(PR['p']) if i in pt]

    # Forais (série das vilas): [vila, rei, ano, concelho]
    forais = []
    for v in SE['v']:
        fo = v[5].get('foral') if len(v) > 5 and isinstance(v[5], dict) else None
        if fo and fo[0] == 'sim' and fo[1] and fo[2]:
            c = ci_de(v[1]) if len(v) > 1 else -1
            if c < 0: c = ci_perto(v[2], v[3])
            forais.append([v[0], fo[1], fo[2], c])

    # Ruas com nome de pessoa: [rua, cidade, quem, descrição]
    ruas = []
    for r in RU['r']:
        m = re.match(r'Tem o nome d[eoa]s? (.+?) \(([^)]*)\),\s*(.+?)(?:\.|$)', r[3])
        if not m or len(m.group(3)) > 90: continue
        ruas.append([r[0], RU['c'][r[1]], m.group(1), m.group(3)])

    # Terra: habitantes por concelho (contexto.js, INE Censos 2021)
    terra = []
    for nome, t in CT.items():
        m = re.search(r'Vivem cá cerca de ([\d  ]+) pessoas', t)
        c = ci_de(nome)
        if m and c >= 0: terra.append([c, int(re.sub(r'\D', '', m.group(1)))])

    B = {'v': '2026-11-26', 'd': dnomes, 'c': conc, 't': tipos, 'l': locais, 'o': ouve, 'e': tempo, 'n': lendas,
         'h': hist, 'g': gloss, 'a': abrev, 's': santos, 'p': prod, 'f': forais, 'r': ruas, 'x': terra}
    out = R / 'consegues' / 'banco.js'
    out.parent.mkdir(exist_ok=True)
    js = json.dumps(B, ensure_ascii=False, separators=(',', ':'))
    out.write_text('// Banco do jogo «Consegues?». Gerado por ferramentas/consegues_banco.py a partir dos dados do site: não editar à mão.\n'
                   'const CONSEGUES = ' + js + ';\n', encoding='utf-8')
    # versões no consegues/index.html (o telemóvel guarda os ficheiros e só os volta a buscar quando a versão muda)
    import hashlib
    pag = R / 'consegues' / 'index.html'
    if pag.exists():
        h = pag.read_text(encoding='utf-8')
        for f in ('banco', 'consegues'):
            v = hashlib.sha1((R / 'consegues' / (f + '.js')).read_bytes()).hexdigest()[:10]
            h = re.sub(r'"' + f + r'\.js\?v=[0-9a-z]+"', '"' + f + '.js?v=' + v + '"', h)
        pag.write_text(h, encoding='utf-8')
    print(out, len(js) // 1024, 'KB', {k: len(v) for k, v in B.items() if isinstance(v, list)})

if __name__ == '__main__':
    main()
