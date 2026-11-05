#!/usr/bin/env python3
"""Corrige os locais embutidos no index.html (const RAW) — passos 1 e 2 da revisão de 5 nov 2026.

Passo 1 (automático): concelho pelas coordenadas (limites CAOP), texto antigo que era freguesia passa para
freguesia quando esta está vazia; estado a partir da classificação; classificação com maiúsculas uniformes;
espaços a mais nos nomes; retira o «Megalitismo Alentejano» (conjunto temático com um só ponto).
Passo 2: funde duplicados claros (mesmo QID no mesmo sítio, ou nome igual a menos de 100 m sem QIDs
diferentes). A linha que fica recebe os campos em falta das outras e os outros nomes em r[12] (separados por |).

Uso: python3 ferramentas/corrigir_locais.py index.html municipalities.json dados/correcoes-AAAA-MM-DD
  municipalities.json = limites dos concelhos (CAOP 2020, pacote npm @cartography/pt, dist/municipalities.json).
Precisa de shapely (pip install shapely). Escreve o index.html no lugar e os registos CSV na pasta indicada.
"""
import csv, json, math, os, re, sys, unicodedata as U
from collections import Counter, defaultdict
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

# Campos de cada linha de RAW.d
NOME, LAT, LON, TIPO, CONC, CLASSIF, IMG, WP, QID, CODE, ESTADO, FREG, ALT = range(13)


def norm(s):
    return U.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower().replace('-', ' ').strip()


def toks(s):
    stop = {'de', 'do', 'da', 'dos', 'das', 'e', 'o', 'a', 'n', 'no', 'na', 'o'}
    return [t for t in re.sub(r'[^a-z0-9 ]', ' ', norm(s)).split() if t not in stop]


def km(a, b):
    return math.hypot((a[LAT] - b[LAT]) * 111.2, (a[LON] - b[LON]) * 111.2 * math.cos(math.radians(a[LAT])))


def nums(s):
    return frozenset(re.findall(r'\d+', s))


def frase(s):
    """Maiúscula só no início (e Unesco), para juntar «Monumento Nacional» a «Monumento nacional»."""
    s = s.strip()
    return (s[:1].upper() + s[1:].lower()).replace('unesco', 'Unesco') if s else s


def estado_de(c):
    n = norm(c)
    if not n:
        return ''
    if 'vias de' in n or n == 'em estudo':
        return 'Em Vias de Classificação'
    if n in ('sem proteccao legal', 'patrimonio industrial', 'patrimonio mundial provisorio'):
        return ''
    return 'Classificado'


def peso_classif(c):
    n = norm(c)
    return (5 if 'mundial' in n and 'provisorio' not in n else 4 if 'monumento nacional' in n else
            3 if 'interesse publico' in n and 'vias' not in n else 2 if 'municipal' in n and 'vias' not in n else
            1 if 'vias' in n else 0)


def main(html_path, geo_path, out_dir):
    linhas = open(html_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    d = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))['d']
    n0 = len(d)
    for r in d:
        while len(r) < 13:
            r.append('')
    os.makedirs(out_dir, exist_ok=True)
    reg = []  # registo de alterações: linha original, nome, campo, antes, depois

    # ---------- Passo 1 ----------
    g = json.load(open(geo_path))['features']
    geoms = [shape(f['geometry']) for f in g]
    nomes_caop = [f['properties']['name'] for f in g]
    tree = STRtree(geoms)
    # grafia: a mais usada nos dados quando bate com a CAOP; senão a da CAOP com «-o-», «-a-», «à» em minúscula
    usadas = Counter(r[CONC] for r in d)
    grafia = {}
    for n in nomes_caop:
        cands = [(c, k) for c, k in usadas.items() if norm(c) == norm(n)]
        grafia[n] = max(cands, key=lambda x: x[1])[0] if cands else re.sub(r'-(O|A|Do|Da|De)-', lambda m: '-' + m.group(1).lower() + '-', n).replace(' À ', ' à ')
    conc_norm = {norm(n) for n in nomes_caop}

    novos = []
    for idx, r in enumerate(d):
        if r[NOME] == 'Megalitismo Alentejano':
            reg.append([idx + 1, r[NOME], 'linha', 'existia', 'retirada (conjunto temático com um só ponto)'])
            continue
        nome = re.sub(r'\s+', ' ', r[NOME]).strip()
        if nome != r[NOME]:
            reg.append([idx + 1, r[NOME], 'nome', r[NOME], nome]); r[NOME] = nome
        p = Point(r[LON], r[LAT])
        dentro = [j for j in tree.query(p) if geoms[j].contains(p)]
        j = dentro[0] if dentro else tree.nearest(p)
        conc = grafia[nomes_caop[j]]
        if r[CONC] != conc:
            antigo = r[CONC]
            if antigo and norm(antigo) not in conc_norm and not r[FREG]:
                reg.append([idx + 1, r[NOME], 'freguesia', '', antigo]); r[FREG] = antigo
            reg.append([idx + 1, r[NOME], 'concelho', antigo, conc]); r[CONC] = conc
        c = frase(r[CLASSIF])
        if c != r[CLASSIF]:
            reg.append([idx + 1, r[NOME], 'classificacao', r[CLASSIF], c]); r[CLASSIF] = c
        if not r[ESTADO]:
            e = estado_de(r[CLASSIF])
            if e:
                reg.append([idx + 1, r[NOME], 'estado', '', e]); r[ESTADO] = e
        r.append(idx + 1)  # nº da linha original (tirado no fim)
        novos.append(r)
    d = novos

    # ---------- Passo 2 ----------
    pai = list(range(len(d)))

    def raiz(x):
        while pai[x] != x:
            pai[x] = pai[pai[x]]; x = pai[x]
        return x

    def junta(a, b):
        pai[raiz(a)] = raiz(b)

    porq = defaultdict(list)
    for i, r in enumerate(d):
        if r[QID]:
            porq[r[QID]].append(i)
    for v in porq.values():  # mesmo QID: só junta os que estão no mesmo sítio (<50 m) e sem números diferentes no nome
        for a in v:
            for b in v:
                if a < b and km(d[a], d[b]) < 0.05 and nums(d[a][NOME]) == nums(d[b][NOME]):
                    junta(a, b)
    grelha = defaultdict(list)
    for i, r in enumerate(d):
        grelha[(round(r[LAT] * 100), round(r[LON] * 100))].append(i)
    for i, r in enumerate(d):  # nome igual (normalizado) a menos de 100 m, sem dois QIDs diferentes
        gx, gy = round(r[LAT] * 100), round(r[LON] * 100)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grelha[(gx + dx, gy + dy)]:
                    s = d[j]
                    if j <= i or (r[QID] and s[QID] and r[QID] != s[QID]):
                        continue
                    if toks(r[NOME]) == toks(s[NOME]) and km(r, s) < 0.1:
                        junta(i, j)
    grupos = defaultdict(list)
    for i in range(len(d)):
        grupos[raiz(i)].append(i)

    def riqueza(r):
        return (bool(r[QID]), sum(1 for k in (TIPO, IMG, WP, CODE, FREG) if r[k]), len(r[NOME]) <= 120, len(r[NOME]))

    fus = []
    final = []
    for k, v in grupos.items():
        if len(v) == 1:
            final.append(d[v[0]]); continue
        rows = sorted((d[i] for i in v), key=riqueza, reverse=True)
        fica = rows[0]
        for o in rows[1:]:
            for campo in (TIPO, IMG, WP, QID, CODE, FREG):
                if not fica[campo] and o[campo]:
                    fica[campo] = o[campo]
            if peso_classif(o[CLASSIF]) > peso_classif(fica[CLASSIF]):
                fica[CLASSIF], fica[ESTADO] = o[CLASSIF], o[ESTADO] or estado_de(o[CLASSIF])
        alt = [x for x in (fica[ALT].split('|') if fica[ALT] else [])]
        for o in rows[1:]:
            if o[NOME] != fica[NOME] and o[NOME] not in alt:
                alt.append(o[NOME])
            fus.append([fica[-1], fica[NOME], o[-1], o[NOME], f'{km(fica, o) * 1000:.0f}', fica[QID] or o[QID]])
        fica[ALT] = '|'.join(alt)
        final.append(fica)
    final.sort(key=lambda r: r[-1])  # mantém a ordem original
    for r in final:
        r.pop()  # tira o nº da linha original
        if not r[ALT]:
            r.pop()  # sem nomes alternativos: a linha fica com 12 campos, como antes

    linhas[i_raw] = 'const RAW = ' + json.dumps({'d': final}, ensure_ascii=False, separators=(',', ':')) + ';'
    open(html_path, 'w', encoding='utf-8').write('\n'.join(linhas))

    def grava(nome, cab, rows):
        with open(os.path.join(out_dir, nome), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f, delimiter=';'); w.writerow(cab); w.writerows(rows)
    grava('alteracoes.csv', ['linha_original', 'nome', 'campo', 'antes', 'depois'], reg)
    grava('fusoes.csv', ['linha_que_fica', 'nome_que_fica', 'linha_fundida', 'nome_fundido', 'distancia_m', 'wikidata'], fus)
    print(f'{n0} -> {len(final)} locais; {len(fus)} fundidos; {len(reg)} alterações de campo')
    print(Counter(x[2] for x in reg))


if __name__ == '__main__':
    main(*sys.argv[1:4])
