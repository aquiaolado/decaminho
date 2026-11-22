#!/usr/bin/env python3
"""Caminhos laicos do séc. XX (22 nov 2026): junta 6 caminhos ao ferramentas/caminhos_laicos.json.

Pedido do Paulo (22/11/2026, «avança com tudo»): peregrinações laicas com o séc. XX, o 25 de Abril e o que veio antes
e depois. Os caminhos da Liberdade e da Resistência já existiam; estes não os repetem:
  refugiados   Vilar Formoso → Casa do Passal   os refugiados de 1940 e Aristides de Sousa Mendes (7 etapas)
  republica    Necessidades → Terreiro do Paço  o 5 de Outubro de 1910, a pé por Lisboa (1 etapa)
  terra        Beja → Baleizão → Serpa          a revolta de Beja, Catarina Eufémia e a reforma agrária (2 etapas)
  abril-a-sul  Grândola → Setúbal               a terra da canção-senha e a cidade de José Afonso (3 etapas)
  mineiros     Minas de São Domingos → Pomarão  a mina e o caminho do minério até ao Guadiana (1 etapa)
  luz          Mourão → Aldeia da Luz           a aldeia que mudou de sítio por causa do Alqueva (1 etapa)
Os carimbos e os «locais à volta» usam os endereços das fichas (locais/), calculados aqui a partir da base comum,
como faz o caminhos_laicos.py. Km aproximados, a confirmar no terreno, como nos outros caminhos.
Uso: python3 ferramentas/caminhos_seculo_xx.py ../asfeiras   e depois   python3 ferramentas/caminhos_laicos.py
"""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
from caminhos_laicos import slug, curto  # noqa: E402

IDS = ['refugiados', 'republica', 'terra', 'abril-a-sul', 'mineiros', 'luz']


def caminhos(F):
    """F(id) devolve o endereço da ficha (slug) de um local da base comum."""
    return [
        {"id": "refugiados", "url": "caminho-dos-refugiados", "nome": "Caminho dos Refugiados", "de": "Vilar Formoso", "para": "Casa do Passal",
         "tema": "1940: a fuga para a paz e o cônsul que desobedeceu", "cor": "#2f4858", "cor2": "#33658a",
         "lead": "Em junho de 1940, com a França invadida pela Alemanha, o cônsul de Portugal em Bordéus, Aristides de Sousa Mendes, passou milhares de vistos a refugiados, contra as ordens do governo de Salazar. Muitos entraram em Portugal por Vilar Formoso e seguiram de comboio pela Linha da Beira Alta. Este caminho faz a pé o sentido dessa viagem, da fronteira até à casa do cônsul, em Cabanas de Viriato.",
         "como": "Cerca de 150 km em sete etapas, pela Beira Alta. Quase todas acabam perto de uma estação da Linha da Beira Alta, a mesma linha por onde passaram os refugiados: podes voltar ou avançar de comboio (confirma os horários).",
         "dia": "Junho, o mês de 1940 em que os vistos foram passados em Bordéus; ou 3 de abril, o dia em que Sousa Mendes morreu, em 1954.",
         "lema": "Prefiro estar com Deus contra os homens do que com os homens contra Deus.", "minimo": 5,
         "carimbos": [["vilarformoso", "Vilar Formoso, a partida", [40.60637, -6.83018], 400], ["mendo", "Castelo Mendo", F('pat-Q66813940'), 400],
                      ["guarda", "Guarda", F('pat-Q3487144'), 400], ["celorico", "Celorico da Beira", F('pat-Q5049769'), 400],
                      ["fornos", "Fornos de Algodres", F('pat-Q112066656'), 500], ["mangualde", "Mangualde", F('pat-Q66815494'), 400],
                      ["nelas", "Nelas", F('pat-Q136603865'), 500], ["passal", "Casa do Passal, a chegada", F('pat-Q66815437'), 400]],
         "etapas": [
             {"n": "Vilar Formoso → Castelo Mendo", "km": 20, "p": [[40.6064, -6.8302], [40.61, -6.86], [40.6, -6.91], [40.5929, -6.9494]],
              "dorme": "Castelo Mendo ou Almeida", "volta": "táxi ou autocarro até Vilar Formoso (confirma)",
              "h": "Partes do museu Fronteira da Paz, junto à estação e à antiga fronteira, que conta as histórias de quem chegou aqui em 1940: famílias inteiras, artistas, crianças, com pouco mais do que a roupa e um visto carimbado em Bordéus. Depois deixas a estrada e entras no planalto até Castelo Mendo, uma aldeia muralhada da raia.",
              "olha": "os nomes e as fotografias dos refugiados no museu: escolhe um e leva-o contigo no caminho.",
              "loc": [[F('pat-Q5474622'), "Estação de Vilar Formoso"], [F('pat-Q2968792'), "Castelo de Castelo Mendo"], [F('pat-Q66813940'), "Pelourinho de Castelo Mendo"]]},
             {"n": "Castelo Mendo → Guarda", "km": 24, "p": [[40.5929, -6.9494], [40.58, -7.03], [40.56, -7.14], [40.5384, -7.2694]],
              "dorme": "Guarda", "volta": "comboio na estação da Guarda",
              "h": "Sobes até à Guarda, a cidade mais alta do país, a mais de mil metros. Em 1940 os comboios dos refugiados paravam aqui; para muitos foi a primeira cidade portuguesa que viram. A Sé, de granito, parece uma fortaleza.",
              "olha": "as gárgulas da Sé, quase todas diferentes.",
              "loc": [[F('pat-Q3487144'), "Sé da Guarda"], [F('pat-guarda-torre-velha-guarda'), "Torre Velha"]]},
             {"n": "Guarda → Celorico da Beira", "km": 25, "p": [[40.5384, -7.2694], [40.57, -7.31], [40.61, -7.36], [40.637, -7.3922]],
              "dorme": "Celorico da Beira", "volta": "comboio na estação de Celorico da Beira",
              "h": "Desces da serra para o vale do Mondego. Celorico, com o castelo no alto, é terra de queijo da Serra e de feira de queijo. Imagina o comboio, devagar, cheio de gente que não sabia onde ia dormir nessa noite.",
              "olha": "do castelo, a Serra da Estrela a sul.",
              "loc": [[F('pat-Q5049769'), "Castelo de Celorico da Beira"]]},
             {"n": "Celorico da Beira → Fornos de Algodres", "km": 22, "p": [[40.637, -7.3922], [40.64, -7.45], [40.63, -7.5], [40.6225, -7.5386]],
              "dorme": "Fornos de Algodres", "volta": "comboio na estação de Fornos de Algodres",
              "h": "Um dia de aldeias de granito e pelourinhos. Fornos de Algodres fica num alto sobre o vale; a linha do comboio passa lá em baixo.",
              "olha": "os pelourinhos pelo caminho: cada um foi o sinal de um concelho.",
              "loc": [[F('pat-Q112066656'), "Igreja da Misericórdia de Fornos"], [F('pat-Q10348046'), "Pelourinho de Algodres"]]},
             {"n": "Fornos de Algodres → Mangualde", "km": 22, "p": [[40.6225, -7.5386], [40.62, -7.6], [40.61, -7.69], [40.6022, -7.7677]],
              "dorme": "Mangualde", "volta": "comboio na estação de Mangualde",
              "h": "Entras no Dão. Mangualde tem um dos grandes palácios barrocos da Beira, o dos Condes de Anadia, com azulejos e jardim.",
              "olha": "os azulejos do Palácio de Anadia.",
              "loc": [[F('pat-Q66815494'), "Palácio dos Condes de Anadia"], [F('pat-Q66815492'), "Igreja da Misericórdia"]]},
             {"n": "Mangualde → Nelas", "km": 18, "p": [[40.6022, -7.7677], [40.57, -7.8], [40.54, -7.84], [40.53, -7.8553]],
              "dorme": "Nelas", "volta": "comboio na estação de Nelas",
              "h": "Etapa curta, entre vinhas do Dão. Aproveita para ler sobre Sousa Mendes: depois de Bordéus foi chamado a Lisboa, castigado e afastado da carreira. Morreu pobre, em 1954.",
              "olha": "as vinhas e as quintas do Dão.",
              "loc": [[F('pat-Q136603865'), "Igreja Paroquial de Nelas"]]},
             {"n": "Nelas → Casa do Passal (Cabanas de Viriato)", "km": 20, "p": [[40.53, -7.8553], [40.51, -7.9], [40.49, -7.94], [40.4755, -7.9729]],
              "dorme": "Carregal do Sal", "volta": "comboio na estação de Carregal do Sal",
              "h": "Chegas a Cabanas de Viriato, a terra de Aristides de Sousa Mendes, e à Casa do Passal, onde viveu com a família. Esteve em ruína muitos anos e foi recuperada. Em 1966 Israel reconheceu-o como Justo entre as Nações e, em 2021, Portugal honrou-o no Panteão Nacional.",
              "olha": "a fachada da casa: durante décadas foi o retrato do esquecimento a que o cônsul foi votado.",
              "loc": [[F('pat-Q66815437'), "Casa do Passal"]]}],
         "antes": ["Na Beira Alta o inverno é frio e há neve na Guarda: escolhe a primavera ou o outono.", "Entre algumas aldeias há poucos cafés: leva água e comida.", "O museu de Vilar Formoso e a Casa do Passal têm horários: confirma antes de ir."],
         "liga": [["caminho-da-resistencia/", "Caminho da Resistência"], ["series/", "Séries de monumentos"]]},

        {"id": "republica", "url": "caminho-da-republica", "nome": "Caminho da República", "de": "Palácio das Necessidades", "para": "Terreiro do Paço",
         "tema": "O 5 de Outubro de 1910, a pé por Lisboa", "cor": "#1f5e3a", "cor2": "#b3261e",
         "lead": "A 4 e 5 de outubro de 1910, uma revolta de marinheiros, soldados e civis acabou com a monarquia em Portugal. Este caminho curto atravessa Lisboa pelos sítios da revolução: o palácio do rei bombardeado do rio, a Rotunda onde os revoltosos resistiram, a varanda da Câmara onde a República foi proclamada e o Terreiro do Paço, onde tudo tinha começado, dois anos antes, com o regicídio.",
         "como": "Cerca de 7 km numa manhã, sempre na cidade, com metro e elétricos por perto. Bom para fazer com crianças ou numa visita a Lisboa.",
         "dia": "5 de Outubro, o dia da implantação da República.", "lema": "Viva a República!", "minimo": 4,
         "carimbos": [["necessidades", "Necessidades, a partida", F('pat-Q11336481'), 300], ["rotunda", "A Rotunda", F('pat-Q113303779'), 400],
                      ["rossio", "Estação do Rossio", F('pat-Q431458'), 250], ["camara", "Paços do Concelho", F('pat-Q20059161'), 200],
                      ["terreiro", "Terreiro do Paço, a chegada", F('pat-Q999002'), 300]],
         "etapas": [
             {"n": "Necessidades → Rotunda → Câmara → Terreiro do Paço", "km": 7,
              "p": [[38.7068, -9.1696], [38.7203, -9.1543], [38.7253, -9.15], [38.7155, -9.1415], [38.7145, -9.1417], [38.7082, -9.1385], [38.7075, -9.1364]],
              "dorme": "Lisboa", "volta": "metro na Baixa-Chiado ou no Terreiro do Paço",
              "h": "No Palácio das Necessidades vivia o jovem rei D. Manuel II. Na tarde de 4 de outubro de 1910, os cruzadores «Adamastor» e «São Rafael» dispararam sobre o palácio a partir do Tejo e o rei fugiu para Mafra. Sobes até à Rotunda, hoje Praça Marquês de Pombal, onde os revoltosos do comissário naval Machado Santos aguentaram com canhões e barricadas. Desces a Avenida até ao Rossio: na estação, em 1918, foi morto o presidente Sidónio Pais. Na Praça do Município, a 5 de outubro de manhã, José Relvas proclamou a República da varanda da Câmara. Acabas no Terreiro do Paço, onde a 1 de fevereiro de 1908 o rei D. Carlos e o príncipe herdeiro foram mortos a tiro.",
              "olha": "a varanda dos Paços do Concelho e, no Terreiro do Paço, a esquina com a Rua do Arsenal, onde foi o regicídio.",
              "loc": [[F('pat-Q11336481'), "Palácio das Necessidades"], [F('pat-Q113303779'), "Parque Eduardo VII e Marquês"], [F('pat-Q431458'), "Estação do Rossio"], [F('pat-Q20059161'), "Paços do Concelho"], [F('pat-Q999002'), "Praça do Comércio"]]}],
         "antes": ["Lisboa tem subidas fortes: a do Rato à Rotunda é a pior.", "Na Avenida e na Baixa há muita gente: guarda bem a carteira."],
         "liga": [["caminho-da-liberdade/", "Caminho da Liberdade"], ["ruas/", "Ruas com história"]]},

        {"id": "terra", "url": "caminho-da-terra", "nome": "Caminho da Terra", "de": "Beja", "para": "Serpa",
         "tema": "A terra a quem a trabalha: Beja, Baleizão e a reforma agrária", "cor": "#8a5a00", "cor2": "#b5651d",
         "lead": "No Alentejo dos latifúndios, a terra era de poucos e o trabalho de muitos, à jorna. Este caminho atravessa a planície de Beja a Serpa, por Baleizão, a aldeia de Catarina Eufémia, a ceifeira morta em 1954 durante uma greve. Passa pelo quartel da revolta de Beja, de 1962, e por terras onde, em 1975, os trabalhadores ocuparam herdades e fizeram cooperativas: a reforma agrária.",
         "como": "Cerca de 40 km em duas etapas pela planície, com dormida em Baleizão ou de volta a Beja. Quase não há sombra: no verão anda de madrugada.",
         "dia": "19 de maio, o dia de 1954 em que Catarina Eufémia foi morta.", "lema": "A terra a quem a trabalha.", "minimo": 2,
         "carimbos": [["beja", "Beja, a partida", F('pat-Q5049757'), 400],
                      ["baleizao", "Baleizão", F('pat-beja-igreja-de-nossa-senhora-da-graca-matriz-de-baleizao'), 500], ["serpa", "Serpa, a chegada", F('pat-Q120454821'), 400]],
         "etapas": [
             {"n": "Beja → Baleizão", "km": 15, "p": [[38.0173, -7.865], [38.02, -7.8], [38.0235, -7.7227]],
              "dorme": "Baleizão ou Beja", "volta": "táxi ou autocarro para Beja (confirma)",
              "h": "Partes do castelo de Beja. Foi num quartel desta cidade, o do Regimento de Infantaria 3, que, na noite de passagem de ano de 1961 para 1962, civis e militares tentaram começar uma revolta contra a ditadura. Depois é a planície aberta até Baleizão. Aqui viveu Catarina Eufémia, ceifeira de 26 anos, morta a tiro por um tenente da GNR a 19 de maio de 1954, quando pedia, com outras mulheres, melhor jorna. Está sepultada no cemitério da aldeia.",
              "olha": "o horizonte: nos latifúndios, uma herdade podia ir até onde a vista alcança.",
              "loc": [[F('pat-Q5049757'), "Castelo de Beja"], [F('pat-Q10378875'), "Cine-Teatro Pax Julia"], [F('pat-beja-igreja-de-nossa-senhora-da-graca-matriz-de-baleizao'), "Igreja de Baleizão"]]},
             {"n": "Baleizão → Serpa", "km": 25, "p": [[38.0235, -7.7227], [38.0, -7.68], [37.97, -7.63], [37.9446, -7.6001]],
              "dorme": "Serpa", "volta": "autocarro para Beja (confirma)",
              "h": "Segues para leste, até ao Guadiana e a Serpa, vila branca dentro de muralhas. Em 1975, depois do 25 de Abril, os trabalhadores rurais do Alentejo ocuparam muitas herdades e organizaram-se em cooperativas e unidades coletivas de produção. Em Serpa, a Casa do Povo lembra como o Estado Novo organizava a vida do campo; e é terra de cante alentejano, o canto em coro dos trabalhadores, hoje Património Imaterial da Humanidade.",
              "olha": "o aqueduto e as muralhas de Serpa, ao chegar.",
              "loc": [[F('pat-Q120454821'), "Casa do Povo de Serpa"], [F('pat-Q4993712'), "Castelo de Serpa"], [F('pat-Q98426064'), "Muralhas de Serpa"]]}],
         "antes": ["No verão passa dos 40 °C: anda de madrugada e leva muita água.", "Há longos troços sem nada: leva comida para o dia."],
         "liga": [["caminho-de-abril-a-sul/", "Caminho de Abril a Sul"], ["da-terra/", "Da terra"]]},

        {"id": "abril-a-sul", "url": "caminho-de-abril-a-sul", "nome": "Caminho de Abril a Sul", "de": "Grândola", "para": "Setúbal",
         "tema": "Da terra da canção-senha à cidade de José Afonso", "cor": "#9b1d20", "cor2": "#c44536",
         "lead": "«Grândola, Vila Morena» foi a senha do 25 de Abril. José Afonso escreveu-a depois de cantar, em 1964, numa coletividade operária de Grândola. Este caminho parte daí, desce o Sado por Alcácer do Sal e pela costa da Comporta até Tróia, e atravessa o rio de barco até Setúbal, a cidade onde Zeca viveu os últimos anos e onde morreu, em 1987.",
         "como": "Cerca de 65 km em três etapas, a última acabada de barco entre Tróia e Setúbal (confirma os horários). Terreno plano, entre montado, arrozais e dunas.",
         "dia": "25 de Abril, ou 23 de fevereiro, o dia em que José Afonso morreu.", "lema": "O povo é quem mais ordena.", "minimo": 3,
         "carimbos": [["grandola", "Grândola, a partida", F('pat-Q123374486'), 400], ["alcacer", "Alcácer do Sal", F('pat-Q5049734'), 400],
                      ["comporta", "Comporta", F('pat-alcacer-do-sal-praia-da-comporta'), 800], ["troia", "Tróia", F('pat-Q10365480'), 600],
                      ["setubal", "Setúbal, a chegada", F('pat-Q98427576'), 400]],
         "etapas": [
             {"n": "Grândola → Alcácer do Sal", "km": 24, "p": [[38.1768, -8.569], [38.25, -8.55], [38.32, -8.53], [38.373, -8.5138]],
              "dorme": "Alcácer do Sal", "volta": "autocarro para Grândola (confirma)",
              "h": "Partes do centro de Grândola. Foi numa coletividade da vila, a Sociedade Musical Fraternidade Operária Grandolense, que José Afonso cantou em maio de 1964. A canção fala de uma terra de fraternidade, onde «o povo é quem mais ordena». À meia-noite e vinte de 25 de Abril de 1974 passou na Rádio Renascença e as tropas avançaram. Depois atravessas o montado de sobro até Alcácer do Sal, sobre o Sado.",
              "olha": "a sede da coletividade, que guarda a lembrança da noite de 1964.",
              "loc": [[F('pat-Q123374486'), "Câmara Municipal de Grândola"], [F('pat-Q66815049'), "Matriz de Grândola"], [F('pat-Q5049734'), "Castelo de Alcácer do Sal"]]},
             {"n": "Alcácer do Sal → Comporta", "km": 26, "p": [[38.373, -8.5138], [38.39, -8.6], [38.385, -8.7], [38.382, -8.8025]],
              "dorme": "Comporta ou Carrasqueira", "volta": "autocarro (confirma)",
              "h": "Pela margem do Sado, entre arrozais e salinas, até à Comporta. Nos anos 70 estas herdades também estiveram no centro da reforma agrária. Na Carrasqueira, os pescadores chegam aos barcos por cais de estacas de madeira.",
              "olha": "as cegonhas nos arrozais e o cais palafítico da Carrasqueira.",
              "loc": [[F('pat-alcacer-do-sal-praia-da-comporta'), "Praia da Comporta"]]},
             {"n": "Comporta → Tróia → (barco) → Setúbal", "km": 15, "p": [[38.382, -8.8025], [38.43, -8.84], [38.4863, -8.8848], [38.5244, -8.8882]],
              "dorme": "Setúbal", "volta": "comboio em Setúbal",
              "h": "Pela península até Tróia, com as ruínas de uma fábrica romana de salga de peixe à beira-rio. Atravessas o Sado de barco e chegas a Setúbal. José Afonso viveu nesta região nos últimos anos e morreu em Setúbal a 23 de fevereiro de 1987. O parque com o seu nome fica perto do centro.",
              "olha": "os golfinhos do Sado, se tiveres sorte, durante a travessia.",
              "loc": [[F('pat-Q10365480'), "Ruínas de Tróia"], [F('pat-Q98427576'), "Parque José Afonso"], [F('pat-Q9698256'), "Casa de Bocage"], [F('pat-Q61987420'), "Mercado do Livramento"]]}],
         "antes": ["Na península de Tróia há troços de areia: calçado confortável e água.", "Confirma o horário do barco Tróia–Setúbal."],
         "liga": [["caminho-da-liberdade/", "Caminho da Liberdade"], ["caminho-da-terra/", "Caminho da Terra"]]},

        {"id": "mineiros", "url": "caminho-dos-mineiros", "nome": "Caminho dos Mineiros", "de": "Minas de São Domingos", "para": "Pomarão",
         "tema": "A mina e o caminho do minério até ao Guadiana", "cor": "#6d3b2a", "cor2": "#a0522d",
         "lead": "Na Mina de São Domingos tirou-se cobre e enxofre desde os romanos, mas foi entre 1858 e 1966, com uma companhia inglesa, que nasceu ali uma vila mineira com milhares de pessoas. O minério descia de comboio até ao Pomarão, no Guadiana, e seguia de barco para o mar. Este caminho faz a pé o trajeto do minério.",
         "como": "Cerca de 17 km num dia, quase sempre a descer, pelo antigo traçado do caminho de ferro mineiro. Volta de táxi ou combina transporte.",
         "dia": "Qualquer dia de outono ou primavera; no verão faz muito calor.", "lema": "Da mina ao rio.", "minimo": 2,
         "carimbos": [["mina", "Minas de São Domingos, a partida", F('pat-Q1518830'), 500], ["escola", "Escola das Minas", F('pat-Q138790565'), 250],
                      ["pomarao", "Pomarão, a chegada", "?memoria-mertola-pomarao", 400]],
         "etapas": [
             {"n": "Minas de São Domingos → Pomarão", "km": 17, "p": [[37.6743, -7.5002], [37.64, -7.51], [37.6, -7.52], [37.5565, -7.5242]],
              "dorme": "Mértola ou Minas de São Domingos", "volta": "táxi para São Domingos ou Mértola",
              "h": "Partes da vila mineira: as casas dos mineiros em fila, a casa dos ingleses, o campo de futebol, a escola, os correios. Ao lado fica a corta, a enorme cratera da mina, hoje cheia de água de cores estranhas. Depois segues pelo traçado do antigo comboio mineiro, entre as ruínas das fábricas de enxofre, até ao Pomarão, o cais onde o minério embarcava no Guadiana.",
              "olha": "as cores da água da corta e das escombreiras: vermelho, laranja, verde, por causa do minério.",
              "loc": [[F('pat-Q1518830'), "Mina de São Domingos"], [F('pat-Q138790565'), "Escola Primária das Minas"], [F('pat-Q138790567'), "Correios das Minas"], [F('pat-Q138790560'), "Campo de futebol das Minas"]]}],
         "antes": ["Não bebas nem te banhes nas águas da mina: são ácidas.", "Há poucas sombras: leva água e chapéu."],
         "liga": [["series/", "Séries de monumentos"], ["natureza/", "Natureza e percursos"]]},

        {"id": "luz", "url": "caminho-da-luz", "nome": "Caminho da Luz", "de": "Mourão", "para": "Aldeia da Luz",
         "tema": "A aldeia que mudou de sítio por causa do Alqueva", "cor": "#1d4e89", "cor2": "#3a86c8",
         "lead": "Para encher a barragem do Alqueva, fechada em 2002, a velha aldeia da Luz ficou debaixo de água. Os habitantes foram mudados para uma aldeia nova, construída de raiz ali perto, com a mesma igreja refeita e o cemitério trasladado. Este caminho curto vai do castelo de Mourão, à beira do grande lago, até à Luz nova e ao museu que conta a mudança.",
         "como": "Cerca de 9 km numa manhã, pela margem do Alqueva. Junta-o à última etapa do Caminho da Geira, que passa pela barragem de Vilarinho das Furnas: são as duas aldeias que a água cobriu.",
         "dia": "Qualquer dia de primavera ou outono.", "lema": "A aldeia mudou, a gente ficou.", "minimo": 2,
         "carimbos": [["mourao", "Mourão, a partida", F('pat-Q5049802'), 400], ["luz", "Aldeia da Luz, a chegada", F('pat-mourao-nova-aldeia-da-luz-capela-da-nova-aldeia-da-luz-igreja-nova-da-senhora'), 500]],
         "etapas": [
             {"n": "Mourão → Aldeia da Luz", "km": 9, "p": [[38.3851, -7.3467], [38.37, -7.36], [38.3482, -7.3849]],
              "dorme": "Mourão ou Monsaraz", "volta": "táxi para Mourão",
              "h": "Do castelo de Mourão vês o maior lago artificial da Europa ocidental. Segues pela margem até à aldeia nova da Luz, com casas parecidas com as antigas, a igreja de Nossa Senhora da Luz refeita e o museu, que guarda objetos, fotografias e as vozes de quem teve de deixar a sua casa.",
              "olha": "do museu, a água: lá em baixo ficou a aldeia velha.",
              "loc": [[F('pat-Q5049802'), "Castelo de Mourão"], [F('pat-mourao-nova-aldeia-da-luz-capela-da-nova-aldeia-da-luz-igreja-nova-da-senhora'), "Aldeia da Luz e museu"], [F('pat-Q2165228'), "Barragem de Alqueva"]]}],
         "antes": ["No verão faz muito calor e há pouca sombra.", "Confirma o horário do Museu da Luz."],
         "liga": [["caminho-da-geira/", "Caminho da Geira"], ["natureza/", "Natureza e percursos"]]},
    ]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    asf = sys.argv[1]
    L = {x['id']: x for x in json.load(open(os.path.join(asf, 'comum', 'lugares_patrimonio.json'), encoding='utf-8'))['lugares']}
    falta = []

    def F(pid):
        x = L.get(pid)
        if not x: falta.append(pid); return pid
        sl = slug(curto(x['nome'])) + '-' + slug(x.get('concelho') or '')
        PONTO[sl] = [x['lat'], x['lon']]
        return sl

    PONTO = {}
    pags = set(os.listdir(os.path.join(RAIZ, 'locais')))
    novos = caminhos(F)
    for c in novos:  # só há ficha (locais/) para parte dos locais: carimbo sem ficha vai por coordenadas, «à volta» sem ficha sai
        for k in c['carimbos']:
            if isinstance(k[2], str) and k[2] in PONTO and k[2] not in pags: k[2] = PONTO[k[2]]
        for et in c['etapas']:
            et['loc'] = [l for l in et['loc'] if l[0] in pags]
    for c in novos:  # «?id» = local novo da base (lugar de memória): usa as coordenadas, a ficha pode ainda não existir
        for k in c['carimbos']:
            if isinstance(k[2], str) and k[2].startswith('?'):
                x = L.get(k[2][1:])
                if x: k[2] = [x['lat'], x['lon']]
                else: falta.append(k[2][1:])
        primeiro = L.get({'refugiados': 'pat-Q66815437', 'republica': 'pat-Q20059161', 'terra': 'pat-Q4993712', 'abril-a-sul': 'pat-Q10365480',
                          'mineiros': 'pat-Q1518830', 'luz': 'pat-Q5049802'}[c['id']], {})
        c['foto'] = primeiro.get('imagem') or ''
    if falta:
        raise SystemExit('Locais em falta na base comum: ' + ', '.join(sorted(set(falta))))
    f = os.path.join(RAIZ, 'ferramentas', 'caminhos_laicos.json')
    d = json.load(open(f, encoding='utf-8'))
    d['caminhos'] = [c for c in d['caminhos'] if c['id'] not in IDS] + novos
    open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    print(f'caminhos_laicos.json: {len(d["caminhos"])} caminhos ({len(novos)} do séc. XX)')


if __name__ == '__main__':
    main()
