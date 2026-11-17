#!/usr/bin/env python3
"""Lote H dos esquemas «Ler um monumento» (17 nov 2026, «avança com tudo», Paulo): estação de metro, quiosque, império do
Espírito Santo, praia, miradouro, serra, lagoa, prisão antiga e biblioteca.

Junta-se aos lotes A–G (…_17.py, …_17b.py, …_17c.py) e corre o mesmo main(). Correr a partir de um comum/ limpo:
python3 ferramentas/esquemas_novos_2026_11_17d.py ../asfeiras
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import esquemas_novos_2026_11_17c  # noqa: E402,F401  (junta os lotes D–G)
import esquemas_novos_2026_11_17 as A  # noqa: E402

W = [
 # metro
 ('entrada-metro', 'Boca do metro', 'A entrada na rua, com o «M» e a escada a descer. Em Lisboa, algumas ainda têm os gradeamentos e candeeiros dos anos 1950.', [r'\bbocas? do metro'], 'popular', 1),
 ('escada-rolante', 'Escada rolante', 'A escada que anda sozinha. Nas estações mais fundas do metro são tão compridas que se veem do cimo como um túnel.', [r'escadas? rolantes?'], 'popular', 1),
 ('atrio', 'Átrio', 'A sala de entrada de uma estação ou de um edifício, onde se compra o bilhete e se escolhe o caminho.', [r'\batrios?\b'], 'popular', 1),
 ('cancelas', 'Cancelas', 'As portas baixas que só se abrem com o bilhete validado. Dividem a parte livre da estação da parte de quem viaja.', [], 'popular', 1),
 ('carruagem', 'Carruagem', 'Cada um dos carros de um comboio ou do metro, onde vão as pessoas.', [r'\bcarruagens?\b'], 'popular', 1),
 # quiosque
 ('quiosque', 'Quiosque', 'Uma pequena construção nas praças e jardins, para vender jornais, tabaco ou bebidas. Os de ferro e vidro, do fim do século XIX, voltaram a abrir em muitas cidades.', [r'\bquiosques?\b'], 'popular', 1),
 ('toldo', 'Toldo', 'A cobertura de lona que se estende para dar sombra a quem se senta à frente da loja ou do quiosque.', [r'\btoldos?\b'], 'popular', 1),
 ('esplanada', 'Esplanada', 'As mesas e cadeiras na rua, à frente do café ou do quiosque.', [r'\besplanadas?\b'], 'popular', 1),
 # imperio
 ('imperio', 'Império do Espírito Santo', 'Nos Açores, uma pequena casa colorida, de frontaria recortada, onde se guardam a coroa e a bandeira do Espírito Santo e se fazem as festas. Há mais de 500.', [r'imperios? (do|de|da) (divino )?espirito santo'], 'igreja', 1),
 ('coroa', 'Coroa', 'A coroa de prata do Espírito Santo, com a pomba no alto. Nas festas é levada em procissão e posta na cabeça de quem é coroado.', [r'\bcoroa(s|cao|cões)? do espirito'], 'igreja', 1),
 ('pomba', 'Pomba', 'A pomba de asas abertas é o sinal do Espírito Santo: aparece em coroas, bandeiras, tetos e retábulos.', [r'\bpombas?\b.*espirito|espirito santo.*\bpombas?\b'], 'iconografia', 1),
 ('cetro', 'Cetro', 'O bastão que acompanha a coroa, também de prata e com a pomba na ponta.', [r'\bcetros?\b'], 'igreja', 2),
 ('despensa', 'Despensa', 'A casa ao lado do império onde se guardam o pão, a carne e o vinho para dar a todos no dia da festa.', [], 'popular', 2),
 ('sopas', 'Sopas do Espírito Santo', 'A refeição dada a toda a gente nas festas: sopa de pão com carne e hortelã, e a massa sovada. Comer juntos é o centro da festa.', [r'sopas do espirito santo'], 'popular', 1),
 # praia
 ('passadico', 'Passadiço', 'O caminho de tábuas por cima das dunas, dos sapais ou ao longo dos rios, para andar sem pisar a natureza.', [r'\bpassadicos?\b'], 'natureza', 1),
 ('areal', 'Areal', 'A faixa de areia da praia, que muda de largura com as marés e as estações.', [r'\bareais?\b'], 'natureza', 1),
 ('mare', 'Maré', 'O mar sobe e desce duas vezes por dia, puxado pela Lua. Na maré baixa aparecem as rochas e as poças, cheias de vida.', [r'\bmares? (vivas?|baixa|cheia)'], 'natureza', 1),
 ('nadador-salvador', 'Nadador-salvador', 'Quem vigia a praia na época balnear, a partir de um posto alto com a bandeira à vista.', [r'nadador(es)?.salvador'], 'popular', 1),
 ('bandeira-praia', 'Bandeira da praia', 'Verde: pode tomar banho. Amarela: só na beira. Vermelha: proibido. Axadrezada: praia sem vigilância. A Bandeira Azul é outra coisa: um prémio à qualidade da água e da praia.', [r'bandeira azul'], 'popular', 1),
 # miradouro
 ('miradouro', 'Miradouro', 'Um lugar alto, arranjado para ver a paisagem, quase sempre com guarda, bancos e às vezes uma mesa de orientação.', [r'\bmiradouros?\b'], 'natureza', 1),
 ('mesa-orientacao', 'Mesa de orientação', 'Uma placa redonda ou inclinada, no miradouro, com o desenho do que se vê à volta e os nomes das serras, terras e rios.', [r'mesas? de orientacao'], 'natureza', 1),
 ('primeiro-plano', 'Primeiro plano', 'O que está mais perto de quem olha: árvores, telhados, o muro do miradouro. Ajuda a perceber o tamanho do resto.', [], 'natureza', 2),
 ('plano-medio', 'Plano médio', 'A meia distância: a vila, o rio, os campos. É onde costuma estar o que se veio ver.', [], 'natureza', 2),
 ('horizonte', 'Horizonte', 'A linha onde a terra ou o mar parecem tocar o céu. Num dia limpo, de uma serra, vê-se a mais de 100 km.', [], 'natureza', 1),
 # serra
 ('cume', 'Cume', 'O ponto mais alto de uma serra ou de um monte. Muitos têm uma capela, uma torre ou um marco.', [r'\bcumes?\b'], 'natureza', 1),
 ('marco-geodesico', 'Marco geodésico', 'O pequeno pilar branco no alto dos montes, que serviu para medir e desenhar o mapa do país. Do topo de um vê-se sempre outro.', [r'marcos? geodesic|\bvertices? geodesic'], 'natureza', 1),
 ('vertente', 'Vertente', 'A encosta de uma serra. As viradas a sul são mais quentes e secas, as viradas a norte mais verdes e frescas.', [], 'natureza', 2),
 ('portela', 'Portela', 'A passagem mais baixa entre dois montes, por onde sempre passaram os caminhos. Muitas terras chamam-se assim.', [], 'natureza', 2),
 ('vale', 'Vale', 'A terra baixa entre montes, por onde corre a água. É onde ficam os campos e as aldeias.', [], 'natureza', 1),
 ('socalcos', 'Socalcos', 'Degraus de terra seguros por muros de pedra seca, para cultivar nas encostas. No Douro sobem os montes inteiros.', [r'\bsocalcos?\b|\bgeios\b'], 'natureza', 1),
 # lagoa
 ('lagoa', 'Lagoa', 'Água parada, mais pequena e menos funda do que um lago, muitas vezes junto ao mar ou numa cratera, como nos Açores.', [r'\blagoas?\b'], 'natureza', 1),
 ('canicos', 'Caniços', 'As canas altas que crescem na beira da água. Dão abrigo e ninho a muitas aves e limpam a água.', [r'\bcanic(o|al|os)\b|\bcanicais\b'], 'natureza', 1),
 ('nenufar', 'Nenúfar', 'A planta de folhas redondas a boiar e flores brancas ou amarelas, com as raízes no fundo.', [r'\bnenufar'], 'natureza', 1),
 ('aves-aquaticas', 'Aves aquáticas', 'Garças, patos, galeirões, flamingos: as aves que vivem da água. Vêem-se melhor de manhã cedo e ao fim da tarde.', [r'aves aquaticas|\bflamingos?\b|\bgarcas?\b'], 'natureza', 1),
 ('observatorio-aves', 'Observatório de aves', 'Uma cabana de madeira com janelas estreitas, para ver as aves sem as assustar. Leva-se binóculos e fala-se baixo.', [r'observatorios? de aves'], 'natureza', 1),
 # prisao
 ('grades', 'Grades', 'As barras de ferro nas janelas e portas, para que ninguém saia. Nas cadeias antigas falava-se com os presos pelas grades da rua.', [], 'popular', 1),
 ('cela-prisao', 'Cela', 'O quarto pequeno e fechado onde fica o preso. Nas cadeias do século XIX cada preso tinha a sua, para pensar no que tinha feito.', [], 'historia', 1),
 ('panoptico', 'Panóptico', 'Uma prisão em estrela ou em círculo, com um guarda no centro que vê todas as celas sem ser visto. Lisboa tem uma, a de 1885.', [r'panoptic'], 'historia', 2),
 ('patio-recreio', 'Pátio', 'O recinto fechado de muros altos onde os presos saíam a apanhar ar, sempre à vista dos guardas.', [], 'historia', 1),
 # biblioteca
 ('biblioteca', 'Biblioteca', 'A casa dos livros. As dos conventos e universidades antigas, como a de Coimbra e a de Mafra, são das mais bonitas do mundo.', [r'\bbibliotecas?\b'], 'popular', 1),
 ('estante', 'Estante', 'O móvel de prateleiras para os livros. Nas bibliotecas antigas sobem até ao teto, em madeira trabalhada e dourada.', [r'\bestantes?\b'], 'popular', 1),
 ('galeria-livros', 'Galeria', 'A varanda estreita a meia altura, à volta da sala, para chegar às prateleiras de cima sem escadas de mão.', [], 'popular', 2),
 ('mesa-leitura', 'Mesa de leitura', 'A mesa larga e com boa luz onde se abrem os livros grandes. Nas bibliotecas antigas os livros raros só se leem ali.', [], 'popular', 1),
 ('globo', 'Globo', 'A esfera com o mapa da Terra (ou do céu) que quase todas as bibliotecas antigas tinham, para estudar geografia.', [r'\bglobos? (terrestre|celeste)'], 'popular', 1),
 ('livro-antigo', 'Livro antigo', 'Os livros feitos à mão, os pergaminhos e os primeiros impressos. Na Biblioteca de Mafra os morcegos ajudam a protegê-los, comendo os insetos.', [r'\bincunabul|\bmanuscritos? iluminad|\bpergaminhos?\b'], 'historia', 1),
]

E = [
 ('metro', 'Ler uma estação de metro', 'Já sei ler uma estação de metro',
  'O metro de Lisboa abriu em 1959 e cada estação foi decorada por um artista com azulejos. Ler uma estação é descer da boca até ao cais e olhar para as paredes.',
  r'estac(ao|oes) de metro|\bmetropolitano\b|\bmetro (do|de) (porto|lisboa)',
  ['entrada-metro', 'escada-rolante', 'atrio', 'cancelas', 'cais', 'carruagem', 'azulejo']),
 ('quiosque', 'Ler um quiosque', 'Já sei ler um quiosque',
  'Os quiosques de ferro, com a sua cúpula e os vidros, são pequenas joias das praças. Vendiam jornais, refrescos e tabaco, e muitos voltaram a abrir.',
  r'\bquiosques?\b', ['quiosque', 'cupula', 'ferro-forjado', 'balcao', 'toldo', 'esplanada']),
 ('imperio', 'Ler um império do Espírito Santo', 'Já sei ler um império',
  'Nos Açores, cada freguesia tem o seu império, pintado de cores vivas, para as festas do Espírito Santo: a coroa, a pomba e as sopas dadas a todos.',
  r'imperios? (do|de|da)|\bimperio\b.*espirito', ['imperio', 'platibanda', 'coroa', 'pomba', 'cetro', 'despensa', 'sopas']),
 ('praia', 'Ler uma praia', 'Já sei ler uma praia',
  'Uma praia não é só areia: há a arriba ou a duna atrás, o passadiço para não as pisar, a maré que sobe e desce e a bandeira que diz se se pode ir ao banho.',
  r'(^|\| )praias?\b|\bareal\b', ['arriba', 'duna', 'passadico', 'areal', 'mare', 'nadador-salvador', 'bandeira-praia']),
 ('miradouro', 'Ler um miradouro', 'Já sei ler um miradouro',
  'Num miradouro, a paisagem lê-se por planos: o que está perto, a meia distância e o horizonte. A mesa de orientação diz os nomes.',
  r'\bmiradouros?\b|vistas? panoramica', ['miradouro', 'guarda', 'mesa-orientacao', 'primeiro-plano', 'plano-medio', 'horizonte']),
 ('serra', 'Ler uma serra', 'Já sei ler uma serra',
  'Uma serra tem o cume com o marco geodésico, as vertentes, as portelas por onde passam os caminhos e os vales com as aldeias e os socalcos.',
  r'(^|\| )(serras?|montanhas?)\b|\bmacico\b', ['cume', 'marco-geodesico', 'vertente', 'portela', 'vale', 'socalcos']),
 ('lagoa', 'Ler uma lagoa', 'Já sei ler uma lagoa',
  'As lagoas e os pauis são das zonas mais ricas em vida: caniços, nenúfares e aves aquáticas. Vê-se melhor do observatório, em silêncio.',
  r'(^|\| )(lagoas?|pau(l|is))\b|zonas? humidas?', ['lagoa', 'canicos', 'nenufar', 'aves-aquaticas', 'observatorio-aves', 'passadico']),
 ('prisao', 'Ler uma prisão antiga', 'Já sei ler uma prisão antiga',
  'Das cadeias por baixo das câmaras às penitenciárias em estrela do século XIX, as prisões contam como mudou a ideia de castigo.',
  r'\b(prisao|prisoes|presidio|penitenciaria|calabouco)s?\b|estabelecimento prisional|\bcadeias? (comarca|civil|velha|antiga|publica)|antiga cadeia',
  ['cadeia', 'grades', 'cela-prisao', 'panoptico', 'patio-recreio', 'guarita']),
 ('biblioteca', 'Ler uma biblioteca', 'Já sei ler uma biblioteca',
  'As bibliotecas antigas, como a Joanina em Coimbra e a de Mafra, são salas de estantes até ao teto, com galerias, globos e livros escritos à mão.',
  r'\bbibliotecas?\b', ['biblioteca', 'estante', 'galeria-livros', 'mesa-leitura', 'globo', 'livro-antigo']),
]

A.W += W
A.E += E

if __name__ == '__main__':
    A.main()
