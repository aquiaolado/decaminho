#!/usr/bin/env python3
"""Revisão dos locais por rever (9 nov 2026).

A. Os 2453 locais do SIPA que entraram a menos de 75 m de outro local com nome diferente
   (dados/sipa-2026-11-06/locais-a-rever.csv). Para cada par (local novo, local que já lá estava):
   - fundir: os nomes dizem o mesmo (todas as palavras do nome mais curto estão no outro, admitindo
     erros de escrita e «1.º» = «primeiro»), começam pela mesma palavra (Forte, Igreja, Casa…) e o
     vizinho não tem outro número SIPA. Ex.: «Forte do Picoto» e «Forte do Picoto, também denominado
     Reduto do Quadradinho / Obra n.º 50 (2.ª Linha Defensiva)».
   - manter os dois: nomes diferentes (capela ao lado de um palácio), números de porta diferentes,
     ou o SIPA tem fichas diferentes para cada um e os nomes não coincidem.
   - os restantes foram vistos um a um (listas FUNDIR_A_MAO, PARA_O_PAULO; o resto mantém-se:
     são partes de um conjunto, como «Túmulo de … na Igreja de …», ou coisas vizinhas).
B. Passo 3 da revisão de 5 nov (casos que tinham ficado para rever à mão), refeito sobre os dados atuais:
   - locais com o mesmo QID ou código DGPC: fundem-se os pares que são o mesmo sítio (a menos de 150 m,
     nomes que coincidem, sem números diferentes, ex.: «Anta da Serrinha» e «Serrinha 1 / Juntas da
     Ribeira»). Os outros são partes da mesma classificação (antas de um conjunto, pelourinho e castelo
     classificados juntos) e ficam como estão.
   - coordenadas com 2 casas decimais ou menos: passam para a coordenada da Wikidata quando esta é mais
     precisa e fica a menos de 2 km (dados/revisao-2026-11-09/wikidata-coordenadas.json).
   - espaços a mais nos nomes.

Na fusão fica a linha que já lá estava (código DGPC, classificação); o nome escolhido é o mais limpo
(sem « / », vírgulas ou parênteses, até 60 letras; entre esses o mais completo) e os outros nomes passam
para r[12], para a pesquisa os encontrar. Campos vazios (QID, imagem, Wikipédia, SIPA…) vêm da linha fundida;
a classificação fica a mais alta das duas.

Uso: python3 ferramentas/rever_2026_11_09.py locais.js dados/revisao-2026-11-09
"""
import csv, json, os, re, sys
from difflib import SequenceMatcher

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corrigir_locais import norm, toks, km, estado_de, peso_classif

NOME, LAT, LON, TIPO, CONC, CLASSIF, IMG, WP, QID, CODE, ESTADO, FREG, ALT, SIPA = range(14)
AQUI = os.path.dirname(os.path.abspath(__file__))
SIPA_REVER = os.path.join(AQUI, '..', 'dados', 'sipa-2026-11-06', 'locais-a-rever.csv')

# Vistos um a um: são o mesmo sítio com nomes diferentes (nome do local novo do SIPA).
FUNDIR_A_MAO = {
    'Barragem de Maranhão', 'Casa com Varanda Quinhentista na Travessa dos Surradores, n.º 26',
    'Casa na Rua Brites de Almeida, n.º 17', 'Castelo de Redondo', 'Central Diesel',
    'Edifício e Igreja da Santa Casa da Misericórdia de Santiago do Cacém',
    'Edifício e Igreja da Santa Casa da Misericórdia de Tentúgal', 'Estação Ferroviária de Porto — São Bento',
    'Forte de São Sebastião de Castro Marim',
    'Igreja do antigo Convento de Nossa Senhora da Conceição / Igreja da Misericórdia de Cantanhede',
    'Nabância', 'Paço Arquiepiscopal Bracarense', 'Tribunal de Comarca de Montemor-o-Velho', 'Palace Hotel da Curia',
    'Prédio na Avenida da Liberdade, 206-218', 'Igreja Paroquial de Ferreira do Alentejo',
    'Igreja de São Martinho Bispo', 'Casa da Vila do Mato', 'Bairro Operário da CUF', 'Torre do Relógio de Fronteira',
    'Chafariz de Montemor-o-Novo',
}
FUNDIR_A_MAO_PREFIXO = ('Edifícios do "Balneário Termal"',)
# Dúvidas reais: ficam como estão (os dois no mapa) até o Paulo decidir.
PARA_O_PAULO = {
    'Edifício da Alfândega do Funchal', 'Necrópole megalítica de Luzim', 'Quinta da Cela Velha e Capela de São Bento',
    'Solar e Capela de Santo António', 'Casa Havaneza', 'Casa com Porta Manuelina na Rua do Penedo, n.º 4',
    'Casa da Comenda da Ordem de Malta de Sernancelhe', 'Casa de Baixo',
    'Casa na Rua Almirante Cândido dos Reis, n.º 4 a 6', 'Casa na Rua Arco do Bispo, n.º 14',
    'Escola Primária e Cantina Escolar de Salvaterra de Magos', 'Igreja Paroquial de Póvoa do Varzim',
    'Igreja da Misericórdia de Azurara', 'Igreja de Nossa Senhora da Assunção',
    'Igreja de São João Baptista (Nossa Senhora da Vila)', 'Torre Solar dos Metelos',
    'Quinta de Nossa Senhora do Amparo', 'Quinta Del Carmen', 'Unidade fabril Manuel Batista Grifo, Lda',
    'Edíficio de Serviços da Câmara Municipal de Benavente',
}
PARA_O_PAULO_PREFIXO = ('Necrópole megalítica de Luzim',)

ORD = {'primeiro': '1', 'segundo': '2', 'terceiro': '3', 'quarto': '4', 'matriz': 'paroquial',
       '1o': '1', '2o': '2', '3o': '3', '4o': '4'}
ROMANOS = {'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}
# Família dos monumentos megalíticos: a mesma anta aparece como «Anta…», «Dólmen…», «Tholos…» ou só pelo sítio.
MEGALITOS = {'anta', 'dolmen', 'mamoa', 'tholos', 'menir', 'cromeleque', 'monumento', 'galeria', 'gravuras', 'necropole'}
VAZIAS = {'antigo', 'antiga', 'antigos', 'antigas', 'sitio', 'sita', 'sito', 'na', 'no', 'em', 'n', 'o', 'a'}


def palavras(s):
    """Palavras que contam de um nome, sem o resto da descrição legal («, também denominado…», « / Obra n.º…»)."""
    s = re.split(r'\s/\s|, também| também|, incluindo|, abrangendo|, com |, ou |, onde', s)[0]
    t = [ORD.get(x, x) for x in toks(s.replace('º', 'o').replace('ª', 'a'))]
    return [x for x in t if x not in VAZIAS]


def igual(a, b):
    return a == b or (len(a) >= 4 and len(b) >= 4 and SequenceMatcher(None, a, b).ratio() >= 0.8)


def contido(a, b):
    if not a or not b:
        return 0
    curto, longo = (a, b) if len(a) <= len(b) else (b, a)
    return sum(any(igual(x, y) for y in longo) for x in curto) / len(curto)


def numeros(s):
    """Números de um nome («Anta 3», «Coureleiros IV»); os romanos só contam no fim do nome."""
    t = re.sub(r'[^a-z0-9 ]', ' ', norm(s.split(' / ')[0])).split()
    n = {x for x in t if x.isdigit()}
    if len(t) > 1 and t[-1] in ROMANOS:
        n.add(ROMANOS[t[-1]])
    return n


def nome_limpo(n):
    """Ordena os nomes do melhor para o pior: curtos (até 60 letras), sem « / », vírgulas nem parênteses; depois o mais completo."""
    return (len(n) > 60, (' / ' in n) + (',' in n) + ('(' in n), -len(n))


def fundir(fica, sai, d):
    a, b = d[fica], d[sai]
    for r in (a, b):
        while len(r) <= SIPA:
            r.append('')
    nomes = [a[NOME], b[NOME]]
    melhor = min(nomes, key=nome_limpo)
    alt = []
    for x in nomes + a[ALT].split('|') + b[ALT].split('|'):
        x = x.strip()
        if x and x != melhor and x not in alt:
            alt.append(x)
    antes = list(a)
    a[NOME], a[ALT] = melhor, '|'.join(alt)
    for c in (TIPO, IMG, WP, QID, CODE, FREG, SIPA):
        if not a[c] and b[c]:
            a[c] = b[c]
    if peso_classif(b[CLASSIF]) > peso_classif(a[CLASSIF]):
        a[CLASSIF] = b[CLASSIF]
        a[ESTADO] = estado_de(b[CLASSIF])
    return [antes[NOME], b[NOME], a[NOME], round(km(antes, b) * 1000), antes[QID], b[QID], a[CODE], a[SIPA]]


def main(js_path, out_dir):
    linhas = open(js_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    d = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))['d']
    n0 = len(d)
    por_qid, por_nome = {}, {}
    for k, r in enumerate(d):
        if r[QID]:
            por_qid.setdefault(r[QID], []).append(k)
        por_nome.setdefault(r[NOME], []).append(k)

    sai, fusoes, mantidos, paulo = set(), [], [], []

    # A. SIPA
    for x in csv.DictReader(open(SIPA_REVER, encoding='utf-8')):
        ks = [k for k in por_qid.get(x['qid'], []) if len(d[k]) > SIPA and str(d[k][SIPA]) == x['sipa']]
        if not ks:
            continue
        kn = ks[0]
        r = d[kn]
        viz = [k for k in por_nome.get(x['local_perto'], []) if k != kn and km(d[k], r) < 0.1]
        if not viz:
            continue
        kv = viz[0]
        s = d[kv]
        a, b = palavras(r[NOME]), palavras(s[NOME])
        c = contido(a, b)
        mesmo_tipo = bool(a and b and igual(a[0], b[0]))
        sipa_viz = str(s[SIPA]) if len(s) > SIPA and s[SIPA] else ''
        outro_sipa = bool(sipa_viz) and sipa_viz != x['sipa']
        na, nb = set(re.findall(r'\d+', r[NOME])), set(re.findall(r'\d+', s[NOME]))
        nome = r[NOME]
        if nome in PARA_O_PAULO or nome.startswith(PARA_O_PAULO_PREFIXO):
            k = 'paulo'
        elif nome in FUNDIR_A_MAO or nome.startswith(FUNDIR_A_MAO_PREFIXO):
            k = 'fundir'
        elif na and nb and not (na & nb):
            k = 'manter'
        elif c == 1 and mesmo_tipo and not outro_sipa:
            k = 'fundir'
        else:
            k = 'manter'
        linha = [r[NOME], r[QID], x['sipa'], s[NOME], s[QID], s[CODE], sipa_viz, x['metros'], r[CONC]]
        if k == 'fundir' and kn not in sai and kv not in sai:
            fusoes.append(['SIPA'] + fundir(kv, kn, d))
            sai.add(kn)
        elif k == 'paulo':
            paulo.append(['SIPA: mesmo sítio?'] + linha)
        else:
            mantidos.append(linha)

    # B1. mesmo QID / código DGPC
    # palavras que abrem muitos nomes (Igreja, Capela, Casa, Prédio, Aqueduto…) contam como tipo de monumento
    contagem = {}
    for r in d:
        p = palavras(r[NOME])
        if p:
            contagem[p[0]] = contagem.get(p[0], 0) + 1
    TIPOS = {w for w, n in contagem.items() if n >= 8} | MEGALITOS
    grupos = {}
    for k, r in enumerate(d):
        if k in sai:
            continue
        if r[QID]:
            grupos.setdefault(('q', r[QID]), []).append(k)
        if r[CODE]:
            grupos.setdefault(('c', str(r[CODE])), []).append(k)
    vistos = set()
    for g in grupos.values():
        g = [k for k in g if k not in sai]
        if len(g) < 2 or tuple(g) in vistos:
            continue
        vistos.add(tuple(g))

        def par(i, j):
            ri, rj = d[i], d[j]
            if km(ri, rj) > 0.15:
                return False
            pi, pj = palavras(ri[NOME]), palavras(rj[NOME])
            ti, tj = (pi or [''])[0], (pj or [''])[0]
            # começam pela mesma palavra, são ambos megálitos, ou um deles é só o nome do sítio («Carapito 1»)
            so_sitio = lambda p: len([w for w in p if not w.isdigit() and w not in ROMANOS]) <= 2 and p[0] not in TIPOS
            if not (igual(ti, tj) or (ti in MEGALITOS and tj in MEGALITOS) or (pi and so_sitio(pi)) or (pj and so_sitio(pj))):
                return False
            ni, nj = numeros(ri[NOME]), numeros(rj[NOME])
            if ni and nj and ni != nj:
                return False
            nomes_i = [ri[NOME]] + [x for x in ri[NOME].split(' / ')[1:]]
            nomes_j = [rj[NOME]] + [x for x in rj[NOME].split(' / ')[1:]]
            sem_num = lambda n: [w for w in palavras(n) if not w.isdigit() and w not in ROMANOS]
            return any(contido(sem_num(p), sem_num(q)) == 1 for p in nomes_i for q in nomes_j)

        pares = [(i, j) for n, i in enumerate(g) for j in g[n + 1:] if par(i, j)]
        if not pares:
            continue
        juntos = sorted({k for p in pares for k in p})
        if len(pares) != len(juntos) * (len(juntos) - 1) // 2:
            paulo.append(['Mesmo código: quais são o mesmo sítio?'] +
                         [' | '.join(d[k][NOME] for k in g), d[g[0]][QID], '', '', '', d[g[0]][CODE], '', '', d[g[0]][CONC]])
            continue
        fica = juntos[0]
        for k in juntos[1:]:
            fusoes.append(['mesmo código'] + fundir(fica, k, d))
            sai.add(k)

    # B2. coordenadas pouco precisas
    coords = json.load(open(os.path.join(out_dir, 'wikidata-coordenadas.json'), encoding='utf-8'))
    def casas(v):
        s = repr(v)
        return len(s.split('.')[1]) if '.' in s else 0
    def redondo(v):
        return abs(v * 100 - round(v * 100)) < 0.002
    alteracoes = []
    for k, r in enumerate(d):
        if k in sai or min(casas(r[LAT]), casas(r[LON])) > 2 or r[QID] not in coords:
            continue
        for la, lo in coords[r[QID]]:
            if redondo(la) or redondo(lo):
                continue
            novo = [r[NOME], round(la, 5), round(lo, 5)]
            dist = km(r, novo)
            if 0.02 < dist < 2:
                alteracoes.append([r[NOME], 'coordenadas', f'{r[LAT]},{r[LON]}', f'{novo[1]},{novo[2]}', round(dist * 1000)])
                r[LAT], r[LON] = novo[1], novo[2]
                break

    # B3. espaços
    for k, r in enumerate(d):
        limpo = re.sub(r'\s+', ' ', r[NOME]).strip()
        if limpo != r[NOME] and k not in sai:
            alteracoes.append([limpo, 'nome', r[NOME], limpo, ''])
            r[NOME] = limpo

    # B4. concelho que não bate com as coordenadas e não é um marco de fronteira nem algo que atravessa concelhos
    for nome, msg in [('Dólmen ou Mamoa 1 do Juncal', 'Coordenada cai em Viseu, mas a freguesia (Manhouce) é de São Pedro do Sul'),
                      ('Antigo Sanatório dos Ferroviários', 'Coordenada cai em Manteigas; o sanatório é nas Penhas da Saúde (Covilhã)'),
                      ('Mosteiro do Bom Jesus de Barrosas', 'Coordenada cai em Felgueiras; está como Lousada')]:
        r = next((r for k, r in enumerate(d) if r[NOME] == nome and k not in sai), None)
        if r:
            paulo.append(['Coordenada ou concelho errado?', nome, r[QID], '', msg, '', r[CODE], '', '', r[CONC]])

    final = [r for k, r in enumerate(d) if k not in sai]
    linhas[i_raw] = 'const RAW = ' + json.dumps({'d': final}, ensure_ascii=False, separators=(',', ':')) + ';'
    open(js_path, 'w', encoding='utf-8').write('\n'.join(linhas))

    os.makedirs(out_dir, exist_ok=True)
    def grava(nome, cab, rows):
        with open(os.path.join(out_dir, nome), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f, delimiter=';'); w.writerow(cab); w.writerows(rows)
    grava('fusoes.csv', ['motivo', 'nome_que_ficava', 'nome_fundido', 'nome_final', 'metros', 'wikidata_que_fica',
                         'wikidata_fundido', 'codigo_dgpc', 'sipa'], fusoes)
    grava('sipa-mantidos.csv', ['nome_novo', 'wikidata_novo', 'sipa_novo', 'local_perto', 'wikidata_perto',
                                'dgpc_perto', 'sipa_perto', 'metros', 'concelho'], mantidos)
    grava('alteracoes.csv', ['nome', 'campo', 'antes', 'depois', 'metros'], alteracoes)
    grava('para-o-paulo.csv', ['pergunta', 'nome', 'wikidata', 'sipa', 'local_perto', 'wikidata_perto', 'dgpc_perto',
                               'sipa_perto', 'metros', 'concelho'], paulo)
    print(f'{n0} locais antes; {len(fusoes)} fusões; {len(mantidos)} pares do SIPA mantidos; '
          f'{len(alteracoes)} alterações; {len(paulo)} para o Paulo; {len(final)} locais agora')


if __name__ == '__main__':
    main(*sys.argv[1:3])
