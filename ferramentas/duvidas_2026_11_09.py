#!/usr/bin/env python3
"""Resolve as 24 dúvidas deixadas por rever_2026_11_09.py (9 nov 2026), vistas uma a uma na Wikidata
(nome, descrição, «parte de», nomes alternativos, coordenadas e código DGPC P1702 / SIPA P1700).

- FUNDIR: o mesmo sítio com dois nomes (a quinta e a casa da quinta, o solar e a torre do solar…).
- CÓPIA ERRADA: linhas antigas com o nome de um sítio mas os códigos de outro (ex.: «Casa Havaneza» com o QID,
  o código e o n.º SIPA da Tabacaria Mónaco, que já tem linha própria). Fundem-se no local certo sem levar
  os códigos, a imagem nem a classificação errados.
- RENOMEAR: duas linhas antigas que eram pelourinhos (código DGPC e SIPA do pelourinho) mas tinham ficado com o
  nome da casa ou igreja ao lado; voltam a chamar-se pelourinho e a casa/igreja fica na sua linha do SIPA.
- Coordenadas/concelho: duplicados com a coordenada errada fundem-se na linha boa; Barrosas passa a Felgueiras.
- MANTER (nada a mudar): pares que a Wikidata confirma serem sítios diferentes (registados em duvidas-resolvidas.csv).

Uso: python3 ferramentas/duvidas_2026_11_09.py locais.js dados/revisao-2026-11-09
"""
import csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rever_2026_11_09 import fundir, NOME, LAT, LON, TIPO, CONC, CLASSIF, IMG, WP, QID, CODE, ESTADO, FREG, ALT, SIPA

# (nome, QID) da linha que fica  <-  (nome, QID) da linha que sai
FUNDIR = [
    (('Menir de Luzim', 'Q10328699'), ('Necrópole megalítica de Luzim (Menir de Luzim - penedo com gravuras rupestres - e conjunto de sete mamoas)', 'Q66814755')),
    (('Casa da Quinta del Carmen e Capela de Nossa Senhora d\'El Carmen', 'Q108320736'), ('Quinta Del Carmen', 'Q108482664')),
    (('Capela de São Bento', ''), ('Quinta da Cela Velha e Capela de São Bento', 'Q114496640')),
    (('Edifício da Quinta de Nossa Senhora do Amparo', 'Q109659675'), ('Quinta de Nossa Senhora do Amparo', 'Q109665736')),
    (('Capela de Santo António', 'Q66813518'), ('Solar e Capela de Santo António', 'Q132225416')),
    (('Solar dos Metelos, também denominado Casa Metello de Nápoles', 'Q10373078'), ('Torre Solar dos Metelos', 'Q66813960')),
    (('Antigo Sanatório dos Ferroviários', 'Q28680070'), ('Antigo Sanatório dos Ferroviários', '')),
    (('Dólmen ou Mamoa 1 do Juncal', ''), ('Dólmen ou Mamoa 1 do Juncal', '')),  # fica a 1.ª (coordenada em Manhouce)
]
# linha certa  <-  cópia com os códigos de outro sítio
COPIAS = [
    (('Casa Havaneza', 'Q74473644'), ('Casa Havaneza, incluindo o património móvel integrado', 'Q74473919'), {CODE: '22497134'}),
    (('Unidade fabril Manuel Batista Grifo, Lda', 'Q96623218'), ('Manuel Grifo, Lda', 'Q96623222'), {}),
    (('Igreja de São João Baptista (Nossa Senhora da Vila)', 'Q100907813'), ('Igreja de São João Baptista', 'Q66813755'), {}),
]
RENOMEAR = [
    (('Casa da Comenda da Ordem de Malta', 'Q66815595'), 'Pelourinho de Sernancelhe'),
    (('Igreja de Nossa Senhora da Assunção, paroquial de Pedrógão Grande', 'Q66814175'), 'Pelourinho de Pedrógão Grande'),
]
ACERTOS = [
    (('Mosteiro do Bom Jesus de Barrosas', 'Q123911469'), {CONC: 'Felgueiras', FREG: 'Idães'}),  # Wikidata e Largo vizinho
]
MANTER = [
    ('Casa com Porta Manuelina na Rua do Penedo, n.º 4', 'Casa Manuelina na Rua do Penedo', 'duas casas diferentes (descrições diferentes, 44 m)'),
    ('Casa de Baixo', 'Casa de Baixo da Rua Nova', 'Casa de Baixo e Casa de Cima são duas casas'),
    ('Casa na Rua Almirante Cândido dos Reis, n.º 4 a 6', 'Casa na Rua Almirante Cândido dos Reis, n.º 2 e Praça da República, n.º 4 a 6', 'duas casas (azulejos / frontão)'),
    ('Casa na Rua Arco do Bispo, n.º 14', 'Casa do Arco do Bispo', 'Solar dos Cardosos e Casa do Arco do Bispo são edifícios diferentes'),
    ('Edifício da Alfândega do Funchal', 'Edifício na rua da Alfândega, n.º 154', 'edifícios diferentes a 61 m'),
    ('Edíficio de Serviços da Câmara Municipal de Benavente', 'Câmara Municipal de Benavente', 'edifício de serviços ao lado dos Paços do Concelho'),
    ('Escola Primária e Cantina Escolar de Salvaterra de Magos', 'Escola Primária de Salvaterra de Magos', 'duas escolas do Plano dos Centenários'),
    ('Igreja Paroquial de Póvoa do Varzim', 'Igreja matriz da Póvoa de Varzim', 'Igreja da Lapa e Igreja Matriz são igrejas diferentes'),
    ('Igreja da Misericórdia de Azurara', 'Igreja de Azurara', 'Misericórdia e Igreja de Santa Maria são igrejas diferentes'),
    ('Casa da Comenda da Ordem de Malta de Sernancelhe', 'Pelourinho de Sernancelhe', 'casa e pelourinho, depois de corrigido o nome do pelourinho'),
    ('Igreja de Nossa Senhora da Assunção', 'Pelourinho de Pedrógão Grande', 'igreja e pelourinho, depois de corrigido o nome do pelourinho'),
    ('Antas Grandes do Paço', 'Anta 1, 2 e 3 do Paço', 'conjunto e antas ficam todos; são pontos diferentes'),
]


def main(js_path, out_dir):
    linhas = open(js_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    d = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))['d']
    n0 = len(d)
    sai, reg = set(), []

    def acha(nome, qid, salta=()):
        ks = [k for k, r in enumerate(d) if r[NOME] == nome and r[QID] == qid and k not in sai and k not in salta]
        assert ks, f'não encontrei {nome} {qid}'
        return ks[0]

    for (nf, qf), (ns, qs) in FUNDIR:
        a = acha(nf, qf)
        b = acha(ns, qs, salta=(a,))
        reg.append(['fundir'] + fundir(a, b, d)[:4])
        sai.add(b)

    for (nf, qf), (ns, qs), extra in COPIAS:
        a, b = acha(nf, qf), acha(ns, qs)
        rb = d[b]
        for c in (QID, CODE, SIPA, IMG, WP, CLASSIF, ESTADO, TIPO):
            if c < len(rb):
                rb[c] = ''
        reg.append(['cópia com códigos de outro sítio'] + fundir(a, b, d)[:4])
        for c, v in extra.items():
            d[a][c] = v
        sai.add(b)

    for (n, q), novo in RENOMEAR:
        k = acha(n, q)
        r = d[k]
        reg.append(['renomear', n, '', novo, ''])
        r[NOME] = novo
        r[ALT] = '|'.join(x for x in r[ALT].split('|') if x and x != novo)
        r[ALT] = '' if r[ALT] == n else r[ALT]

    for (n, q), campos in ACERTOS:
        r = d[acha(n, q)]
        for c, v in campos.items():
            reg.append(['acerto', n, r[c], v, ''])
            r[c] = v

    final = [r for k, r in enumerate(d) if k not in sai]
    linhas[i_raw] = 'const RAW = ' + json.dumps({'d': final}, ensure_ascii=False, separators=(',', ':')) + ';'
    open(js_path, 'w', encoding='utf-8').write('\n'.join(linhas))

    with open(os.path.join(out_dir, 'duvidas-resolvidas.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['decisao', 'nome_que_ficava_ou_antes', 'nome_fundido', 'nome_final_ou_depois', 'metros'])
        w.writerows(reg)
        w.writerows([['manter os dois', a, b, motivo, ''] for a, b, motivo in MANTER])
    print(f'{n0} locais antes; {len(reg)} alterações; {len(MANTER)} pares mantidos; {len(final)} locais agora')


if __name__ == '__main__':
    main(*sys.argv[1:3])
