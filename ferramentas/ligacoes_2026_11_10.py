#!/usr/bin/env python3
"""Corrige ligações à Wikidata que apontam para outro sítio (10 nov 2026).

Achado ao pôr a fonte de cada local na ficha (decaminho PR #22): em 16 linhas o nome e o código do Património
Cultural são de um sítio, mas o QID (e com ele a imagem, o artigo da Wikipédia e o n.º SIPA) é de outro sítio
perto, por exemplo «Igreja de São Domingos» (Vila Real) ligada ao Pelourinho de Vila Real, ou o Mosteiro de
Belém ligado às Estátuas lusitanas de Montalegre (erro da própria Wikidata, que dá a esse item o código 70632).
Encontradas comparando o nome de cada linha com o rótulo, os nomes alternativos e o artigo do QID na Wikidata
(sem nenhuma palavra em comum) e vistas uma a uma; os casos em que é o mesmo sítio com outro nome
(ex.: Igreja de Gândara = Igreja do Salvador de Cabeça Santa) ficam como estão.

- LIGACAO_ERRADA: fica o nome, as coordenadas, o código e a classificação; sai o QID, a imagem, a Wikipédia e
  o n.º SIPA, que eram do outro sítio.
- SEM_NOME: três linhas «(sem nome)» ganham o nome da Wikidata.
- n.º SIPA inválidos (endereços «genid» da Wikidata em vez de número) ficam vazios.

Uso: python3 ferramentas/ligacoes_2026_11_10.py locais.js dados/revisao-2026-11-10
Depois: python3 ferramentas/versao_locais.py
"""
import csv, json, os, re, sys

NOME, IMG, WP, QID, SIPA = 0, 6, 7, 8, 13

# (nome da linha, QID errado, rótulo do QID na Wikidata)
LIGACAO_ERRADA = [
    ('Igreja da Misericórdia e Capela de Nossa Senhora das Candeias', 'Q10348055', 'Pelourinho de Alvito'),
    ('Mosteiro de Belém, compreendendo os túmulos, designadamente os de D. Manuel, de D. João III, de D. Sebastião e do Cardeal D. Henrique', 'Q17390187', 'Estátuas lusitanas de Montalegre'),
    ('Igreja de São Martinho', 'Q66943482', 'Capela da Misericórdia de Montemor-o-Velho'),
    ('Igreja de São Domingos', 'Q10348223', 'Pelourinho de Vila Real'),
    ('Passo processional da Rua 31 de janeiro', 'Q66813671', 'Pelourinho de Borba'),
    ('Solar dos Salemas', 'Q66815023', 'Igreja da Misericórdia de Alcácer do Sal'),
    ('Capela do Leão', 'Q66813600', 'Centro histórico de Alpedrinha'),
    ('Casa Velha', 'Q10348057', 'Pelourinho de Angeja'),
    ('Igreja de Santiago', 'Q17117542', 'Convento de Nossa Senhora da Saudação'),
    ('Capela do Largo da Misericórdia', 'Q96639875', 'CTT de Elvas'),
    ('Igreja de Santa Marinha', 'Q5049798', 'Castelo de Moreira de Rei'),
    ('Casa do Álamo, incluindo os jardins', 'Q5049744', 'Castelo de Alter do Chão'),
    ('Igreja de Santiago', 'Q5049838', 'Castelo de Torres Vedras'),
    ('Solar dos Guedes', 'Q66815497', 'Antigo Convento Beneditino de Nossa Senhora da Purificação'),
    ('Capela de Santo Cristo', 'Q66813963', 'Igreja de Nossa Senhora da Graça'),
    ('Casa na Rua dos Clérigos, 7', 'Q66813983', 'Solar na Rua do Encontro'),
]
SEM_NOME = {'Q50804864': 'Anta de Pêra do Moço', 'Q67102307': 'Solar e Quinta de Carvalho de Arca', 'Q112010713': 'Quinta dos Álamos'}


def main(src, pasta):
    txt = open(src, encoding='utf-8').read()
    i, j = txt.index('{'), txt.rindex('}') + 1
    dados = json.loads(txt[i:j])
    reg = []
    alvo = {(n, q): r for n, q, r in LIGACAO_ERRADA}
    for r in dados['d']:
        k = (r[NOME], r[QID])
        if k in alvo:
            reg.append(['ligação errada', r[NOME], r[QID], alvo.pop(k), r[IMG], r[WP], r[SIPA] if len(r) > SIPA else ''])
            r[QID] = r[IMG] = r[WP] = ''
            if len(r) > SIPA: r[SIPA] = ''
        if r[NOME] == '(sem nome)' and r[QID] in SEM_NOME:
            r[NOME] = SEM_NOME[r[QID]]
            reg.append(['sem nome', r[NOME], r[QID], '', '', '', ''])
        if len(r) > SIPA and r[SIPA] and not re.fullmatch(r'\d+', str(r[SIPA])):
            reg.append(['SIPA inválido', r[NOME], r[QID], '', '', '', r[SIPA]])
            r[SIPA] = ''
    if alvo:
        sys.exit('não encontrei: %r' % list(alvo))
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, 'ligacoes-corrigidas.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['correção', 'nome', 'qid', 'rótulo do qid na wikidata', 'imagem tirada', 'wikipédia tirada', 'sipa tirado'])
        w.writerows(reg)
    novo = txt[:i] + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + txt[j:]
    open(src, 'w', encoding='utf-8').write(novo)
    print(len(reg), 'correções;', len(dados['d']), 'locais')


if __name__ == '__main__':
    main(*sys.argv[1:3])
