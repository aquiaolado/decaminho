#!/usr/bin/env python3
"""Passeios temáticos do séc. XX (22 nov 2026): escreve ferramentas/passeios_temas.json.

Pedido do Paulo (22/11/2026, «avança com tudo»): passeios a pé na cidade sobre o séc. XX. São passeios fixos, de um
ponto a outro (não voltam ao início), com uma nota por paragem que conta o fio do passeio. O passeios_prontos.js lê
este ficheiro e grava-os com os outros (passeios/p/<id>.json), com os mesmos textos das fichas, o «ao passar», GPS e
voz na página percurso/.
Paragens: ids da base comum (asfeiras comum/lugares_patrimonio.json), ou [lat, lon, nome] para o que não está lá.
Uso: python3 ferramentas/passeios_seculo_xx.py ../asfeiras   e depois   node ferramentas/passeios_prontos.js
"""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# id, nome, concelho, minutos, introdução, paragens [(id ou [lat, lon, nome], nota)]
PASSEIOS = [
    ('xx-lisboa-25-de-abril', 'Lisboa do 25 de Abril', 'Lisboa', 120,
     'Da prisão do Aljube ao Largo do Carmo, pelos sítios onde a ditadura caiu, a 25 de Abril de 1974. Acaba no sítio onde Marcello Caetano se rendeu.',
     [('pat-Q17389986', 'A cadeia da polícia política, de 1928 a 1965. Hoje é o Museu do Aljube, Resistência e Liberdade.'),
      ('pat-Q999002', 'De manhã, a coluna de Salgueiro Maia ocupou o Terreiro do Paço. Os soldados mandados contra ela recusaram-se a disparar.'),
      ('memoria-lisboa-radio-renascenca', 'Daqui saiu, à meia-noite e vinte, «Grândola, Vila Morena»: a senha para as tropas avançarem.'),
      ('memoria-lisboa-sede-da-pide', 'A sede da PIDE. À noite, os agentes dispararam sobre a multidão: quatro mortos.'),
      ('memoria-lisboa-quartel-do-carmo', 'O fim: ao fim da tarde, Marcello Caetano rendeu-se neste quartel, com o largo cheio de gente.')]),
    ('xx-lisboa-alameda', 'Lisboa do Estado Novo: Arco do Cego, Alameda e Areeiro', 'Lisboa', 120,
     'Um bairro operário da Primeira República e as avenidas monumentais do Estado Novo, com a fonte, o técnico e a praça do Areeiro. Vês como a ditadura queria a cidade: larga, ordenada, solene.',
     [('pat-Q16142199', 'O Bairro do Arco do Cego, começado pela Primeira República para operários e acabado pelo Estado Novo: casas baixas e ruas sossegadas.'),
      ('pat-Q73770047', 'A escola primária do bairro.'),
      ('pat-Q1636837', 'O Instituto Superior Técnico, desenhado por Pardal Monteiro nos anos 30: um dos primeiros grandes edifícios modernos de Lisboa.'),
      ('pat-Q1435854', 'A Fonte Luminosa, de 1948, no topo da Alameda: água, estátuas e luz, ao gosto monumental do regime.'),
      ('pat-Q808731', 'A Igreja de São João de Deus, na Praça de Londres, dos anos 50.'),
      ('pat-Q2108123', 'A Praça do Areeiro, hoje Francisco Sá Carneiro, com os prédios simétricos e a torre: o «português suave» em toda a força.')]),
    ('xx-belem-1940', 'Belém da Exposição de 1940', 'Lisboa', 60,
     'Em 1940 o Estado Novo fez em Belém a Exposição do Mundo Português, para celebrar os centenários da fundação (1140) e da Restauração (1640). Ficaram o Padrão, o pavilhão da Arte Popular, a praça e a fonte.',
     [('pat-Q10275808', 'A estação fluvial, de 1940: muitos visitantes chegaram de barco.'),
      ('pat-Q1133712', 'O Padrão dos Descobrimentos: em 1940 era de madeira e gesso; o de pedra é de 1960.'),
      ('pat-Q10333771', 'Um dos pavilhões da exposição, que passou a Museu de Arte Popular.'),
      ('pat-Q73769896', 'A Praça do Império e a fonte luminosa, desenhadas para a exposição, em frente aos Jerónimos.'),
      ('pat-Q1054277', 'O Centro Cultural de Belém, de 1993, no terreno da antiga exposição: a democracia a construir no mesmo sítio.')]),
    ('xx-expo-98', 'Parque das Nações: a Expo 98', 'Lisboa', 60,
     'Uma zona de fábricas, depósitos de combustível e lixeiras, junto ao Tejo, passou a cidade nova com a Exposição Mundial de 1998, dedicada aos oceanos. Os pavilhões ficaram e o bairro cresceu à volta.',
     [('pat-Q801115', 'A Gare do Oriente, de Santiago Calatrava, com a cobertura como um bosque de palmeiras de aço e vidro.'),
      ('pat-Q1892495', 'O Pavilhão de Portugal, de Álvaro Siza, com a pala de betão que parece um lençol suspenso.'),
      ('pat-Q652806', 'O Oceanário, o pavilhão dos oceanos, ainda um dos mais visitados do país.'),
      ('pat-Q10346955', 'O Pavilhão do Conhecimento, hoje centro de ciência.'),
      ('pat-Q1463929', 'O antigo Pavilhão da Utopia, hoje sala de espetáculos.')]),
    ('xx-porto', 'Porto do séc. XX: Batalha, Aliados e Bouça', 'Porto', 120,
     'Do edifício onde foi a PIDE do Porto aos cinemas, cafés e à avenida dos Aliados, refeita no séc. XX, e a acabar num bairro do SAAL desenhado por Álvaro Siza.',
     [('pat-Q6940603', 'Aqui, na Rua do Heroísmo, ficava a PIDE do Porto. Hoje é o Museu Militar.'),
      ('pat-Q2982699', 'O Coliseu do Porto, de 1941, uma das grandes salas de espetáculos art déco do país.'),
      ('pat-Q5120699', 'O Cinema Batalha, de 1947: a censura mandou tapar as pinturas de Júlio Pomar.'),
      ('pat-Q3208239', 'O Café Majestic, dos anos 20, em plena Rua de Santa Catarina.'),
      ('pat-Q10328805', 'O Mercado do Bolhão, dos anos 1910, reaberto em 2022.'),
      ('pat-Q10262921', 'A Câmara Municipal, no topo dos Aliados: começada nos anos 20, só acabou nos anos 50.'),
      ('pat-Q54791537', 'O Bairro da Bouça, do programa SAAL, desenhado por Álvaro Siza depois de 1974 e só acabado em 2006.')]),
    ('xx-coimbra-1969', 'Coimbra: a Alta do Estado Novo e a crise de 1969', 'Coimbra', 60,
     'Nos anos 40 e 50, o Estado Novo deitou abaixo boa parte da Alta antiga de Coimbra para fazer uma cidade universitária monumental. Foi num destes edifícios novos que começou, em 1969, a maior contestação estudantil à ditadura.',
     [('pat-Q66942404', 'O Paço das Escolas, a universidade antiga, que o regime manteve como coração da Alta.'),
      ('pat-Q7895277', 'A Biblioteca Geral, um dos edifícios novos da Alta.'),
      ('pat-Q10279508', 'A Faculdade de Letras, de 1951, com as estátuas na fachada.'),
      ('pat-Q10279530', 'A Faculdade de Medicina.'),
      ('memoria-coimbra-crise-academica-1969', 'O edifício das Matemáticas: a 17 de abril de 1969, Alberto Martins pediu a palavra a Américo Tomás e começou a crise académica.')]),
    ('xx-peniche', 'Peniche: a fortaleza e os bairros', 'Peniche', 60,
     'A fortaleza foi prisão política de 1934 a 1974; à volta, a vila de pescadores cresceu com bairros e escolas construídos no séc. XX.',
     [('pat-Q3078430', 'A fortaleza, prisão política da ditadura, de onde Álvaro Cunhal e outros fugiram a 3 de janeiro de 1960. Hoje é museu nacional.'),
      ('pat-Q115452843', 'O Bairro Luís de Camões.'),
      ('pat-Q115458777', 'O edifício dos Correios, Telégrafos e Telefones.'),
      ('pat-Q98835461', 'A Escola Industrial e Comercial, de 1956.'),
      ('pat-Q115452760', 'O bairro de casas para pescadores, feito para as famílias da pesca.')]),
    ('xx-barreiro', 'Barreiro, a vila da CUF', 'Barreiro', 60,
     'A partir de 1908, a Companhia União Fabril, de Alfredo da Silva, fez do Barreiro uma das maiores zonas industriais do país, com fábricas, bairros, escolas e clubes para os operários.',
     [('pat-Q97441569-estacao-ferroviaria-e-fluvial-do-sul-e-s', 'A estação do Sul e Sueste, onde se juntavam o comboio do Alentejo e o barco para Lisboa.'),
      ('pat-Q111224554', 'A Escola Comercial e Industrial, de 1947, onde se formavam os técnicos das fábricas.'),
      ('pat-barreiro-sede-do-antigo-grupo-desportivo-da-cuf', 'A sede do Grupo Desportivo da CUF: a empresa tinha o seu próprio clube.'),
      ('pat-Q89422828', 'O conjunto da CUF: fábricas, bairro operário e obra social.'),
      ('pat-Q100604962', 'O Bairro Operário de Santa Bárbara.')]),
    ('xx-marinha-grande', 'Marinha Grande, o vidro e o 18 de Janeiro', 'Marinha Grande', 60,
     'Terra do vidro desde a Real Fábrica dos Stephens, no séc. XVIII. A 18 de janeiro de 1934, os vidreiros fizeram aqui uma greve revolucionária contra o fim dos sindicatos livres: tomaram o posto da GNR e foram presos e deportados.',
     [('pat-Q66814160', 'A casa dos irmãos Stephens, hoje Museu do Vidro.'),
      ('pat-Q108528250', 'O Cine-Teatro Stephens.'),
      ('pat-Q108528445', 'A antiga fábrica da resinagem: a resina do pinhal de Leiria era a outra indústria da terra.'),
      ('pat-Q109852936', 'A Casa do Vidreiro.'),
      ('pat-Q109855509', 'O Bairro da Praceta da Liberdade.')]),
]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    L = {x['id']: x for x in json.load(open(os.path.join(sys.argv[1], 'comum', 'lugares_patrimonio.json'), encoding='utf-8'))['lugares']}
    out, falta = [], []
    for pid, nome, conc, dur, intro, st in PASSEIOS:
        s = []
        for p, nota in st:
            if isinstance(p, list): s.append([p[0], p[1], p[2], nota]); continue
            x = L.get(p)
            if not x: falta.append(p); continue
            s.append([x['lat'], x['lon'], x['nome'], nota])
        out.append({'id': pid, 'n': nome, 'conc': conc, 'dur': dur, 'desc': intro, 's': s})
    if falta:
        raise SystemExit('Paragens em falta na base comum: ' + ', '.join(falta))
    f = os.path.join(RAIZ, 'ferramentas', 'passeios_temas.json')
    open(f, 'w', encoding='utf-8').write(json.dumps({'_nota': 'Passeios temáticos (séc. XX). Gerado por ferramentas/passeios_seculo_xx.py.', 'passeios': out}, ensure_ascii=False, indent=1) + '\n')
    print(f'passeios_temas.json: {len(out)} passeios, {sum(len(p["s"]) for p in out)} paragens')


if __name__ == '__main__':
    main()
