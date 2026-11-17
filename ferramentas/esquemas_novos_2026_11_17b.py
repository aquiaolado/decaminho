#!/usr/bin/env python3
"""Lotes D, E e F dos esquemas «Ler um monumento» (17 nov 2026, «avança com tudo e mais se puderes», Paulo).

D: tipos de local que ainda não tinham esquema (quinta, centro histórico, museu, monumento comemorativo, barragem, correios,
fábrica, termas). E: pormenores que aparecem em centenas de monumentos (ordens das colunas, abóbada, túmulo, talha, teto,
mosaico, torre sineira, ponte de ferro). F: lagar de azeite, forno comunitário, fonte de mergulho, praça de touros, casa de
brasileiro, arte nova, padrão, cemitério.

Junta-se aos lotes A–C de esquemas_novos_2026_11_17.py e corre o mesmo main(), que pode correr outra vez sem duplicar.
Correr: python3 ferramentas/esquemas_novos_2026_11_17b.py ../asfeiras
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import esquemas_novos_2026_11_17 as A  # noqa: E402

W = [
 # quinta
 ('portao', 'Portão', 'A entrada larga de uma quinta, de um solar ou de um cemitério, muitas vezes com pilares de pedra, brasão ou cruz no alto e as grades de ferro trabalhado.', [r'\bportao (brasonado|da quinta|de ferro)|\bportoes\b'], 'popular', 1),
 ('adega', 'Adega', 'A casa fresca e escura onde se faz e guarda o vinho, nas pipas e tonéis, quase sempre virada a norte e meio enterrada.', [r'\badegas?\b'], 'popular', 1),
 # centro histórico
 ('igreja-matriz', 'Igreja matriz', 'A igreja principal da freguesia, a «mãe» das capelas à volta. Quase sempre no sítio mais antigo da terra.', [r'\bigrejas? matriz(es)?\b'], 'igreja', 1),
 ('rossio', 'Rossio', 'O largo grande, de uso de todos, onde se fazia a feira e se juntava o povo. Ficava muitas vezes fora das muralhas, junto a uma porta.', [r'\brossio\b'], 'historia', 1),
 ('rua-direita', 'Rua Direita', 'A rua principal das vilas antigas, que ligava as portas da muralha à praça. «Direita» quer dizer que ia direita ao destino, não que era a direito.', [r'\brua direita\b'], 'historia', 1),
 # museu
 ('sala-exposicao', 'Sala de exposição', 'A sala onde as peças se mostram ao público, com luz pensada para não as estragar e um percurso para as ver por ordem.', [r'salas? de exposic'], 'popular', 1),
 ('vitrina', 'Vitrina', 'O armário de vidro que protege as peças do pó, das mãos e das mudanças de humidade, sem as esconder.', [r'\bvitrin'], 'popular', 1),
 ('legenda-peca', 'Legenda', 'A pequena placa ao lado de cada peça com o nome, a data, o material e de onde veio. Lê-se antes de olhar outra vez.', [], 'popular', 1),
 ('reserva', 'Reserva', 'O armazém do museu, fechado ao público, onde fica a maior parte das peças. Em muitos museus só se mostra uma pequena parte do que se tem.', [r'\breservas? (do museu|museologic)'], 'popular', 2),
 ('percurso', 'Percurso', 'A ordem pensada para ver um museu ou um monumento, sala a sala, para a história fazer sentido.', [r'\bpercurso (expositivo|museologico)'], 'popular', 2),
 ('restauro', 'Restauro', 'O trabalho de limpar, consolidar e proteger uma peça ou um edifício estragado, mostrando o que é antigo e o que é novo.', [r'\brestauro'], 'classificacao', 1),
 # monumento comemorativo
 ('pedestal', 'Pedestal', 'A base alta onde assenta uma estátua, com o nome, a data e muitas vezes cenas em relevo.', [r'\bpedesta(l|is)\b'], 'fachada', 1),
 ('baixo-relevo', 'Baixo-relevo', 'Escultura que sai pouco da superfície da pedra ou do bronze, como uma imagem em camadas. Conta uma cena da vida de quem se homenageia.', [r'baixos?[- ]relevos?|\balto[- ]relevo'], 'fachada', 2),
 ('alegoria', 'Alegoria', 'Uma figura que representa uma ideia: uma mulher com coroa de muralhas é a cidade, com louros a vitória, com balança a justiça.', [r'\balegori'], 'iconografia', 2),
 # barragem
 ('albufeira', 'Albufeira', 'O lago que se forma atrás da barragem. Muitas aldeias ficaram debaixo de água, como Vilarinho da Furna e a velha Aldeia da Luz.', [r'\balbufeiras?\b'], 'engenhos', 1),
 ('paredao', 'Paredão', 'O muro gigante de betão que segura a água. Pode ser em arco, a empurrar a água para as margens de rocha, ou de gravidade, segura pelo próprio peso.', [r'\bparedao\b'], 'engenhos', 1),
 ('coroamento', 'Coroamento', 'O alto do paredão, muitas vezes com estrada por cima, de onde se vê de um lado a albufeira e do outro o vale.', [r'\bcoroamento'], 'engenhos', 2),
 ('descarregador', 'Descarregador', 'A rampa ou o túnel por onde sai a água a mais nas cheias, para a barragem nunca transbordar por cima.', [r'\bdescarregador'], 'engenhos', 2),
 ('comporta', 'Comporta', 'A porta de ferro que abre e fecha a passagem da água. Também há comportas nos canais de rega e nas salinas.', [r'\bcomportas?\b'], 'engenhos', 2),
 ('central', 'Central', 'O edifício, ao pé da barragem ou dentro da rocha, onde a água a cair faz girar as turbinas que dão eletricidade.', [r'\bcentra(l|is) hidroeletric|\bcentra(l|is) eletric'], 'engenhos', 1),
 ('escada-peixe', 'Escada para peixes', 'Uma sequência de pequenos tanques em degraus, ao lado da barragem, para os peixes como o sável e a lampreia conseguirem subir o rio.', [r'escadas? de peixe|passagens? para peixes'], 'natureza', 2),
 # correios
 ('marco-correio', 'Marco do correio', 'A caixa vermelha onde se deitam as cartas. Os primeiros, de ferro, chegaram no fim do século XIX e alguns ainda lá estão.', [r'marcos? (do )?correio|marcos postais'], 'historia', 1),
 ('letreiro', 'Letreiro', 'As letras na fachada que dizem o que é o edifício: CORREIOS, TELÉGRAFOS, MERCADO, ESCOLA. Muitas foram feitas em ferro ou em pedra e ficaram mesmo quando o uso mudou.', [r'\bletreiros?\b'], 'fachada', 1),
 ('balcao', 'Balcão', 'O móvel comprido onde se atende o público, com guichés para cada serviço: selos, encomendas, telegramas, vales.', [r'\bbalcao\b'], 'popular', 1),
 ('apartados', 'Apartados', 'As caixinhas de correio numeradas, com chave, onde quem morava longe ia buscar as cartas à estação.', [r'\bapartados?\b'], 'historia', 2),
 ('telegrafo', 'Telégrafo', 'A máquina que mandava mensagens por fio, em código Morse, antes do telefone. Os telegramas eram cobrados por palavra, por isso escrevia-se curto.', [r'\btelegraf'], 'historia', 1),
 # fábrica
 ('chamine-fabrica', 'Chaminé da fábrica', 'A chaminé alta de tijolo, redonda ou com oito lados, que tirava o fumo das caldeiras. Muitas ficaram de pé quando a fábrica fechou, como um marco da terra.', [r'chamines? (industria|de tijolo|da fabrica)'], 'engenhos', 1),
 ('shed', 'Telhado em serra', 'Telhado aos dentes, com um lado de vidro virado a norte, para entrar luz certa nas salas das máquinas sem o sol direto.', [r'\bshed\b|dentes de serra'], 'engenhos', 2),
 ('casa-maquinas', 'Casa das máquinas', 'A sala da máquina a vapor ou do motor que, por correias e eixos, fazia andar todas as outras máquinas da fábrica.', [r'casas? das maquinas'], 'engenhos', 2),
 ('caldeira-vapor', 'Caldeira', 'O grande depósito de ferro onde se fervia água com carvão ou lenha para fazer o vapor que movia as máquinas.', [r'caldeiras? (a|de) vapor'], 'engenhos', 2),
 ('armazem', 'Armazém', 'O edifício grande onde se guardava a matéria-prima e o que se produzia, à espera do comboio ou do barco.', [r'\barmaze(m|ns)\b'], 'engenhos', 1),
 ('bairro-operario', 'Bairro operário', 'As casas iguais, em fila, feitas pela fábrica para os trabalhadores, às vezes com escola, creche e balneário.', [r'bairros? (operario|social|fabril)'], 'historia', 1),
 # termas
 ('nascente', 'Nascente', 'O sítio onde a água sai da terra. Nas termas a água vem de muito fundo, quente ou com minerais, e cada nascente tinha fama de curar uma doença.', [r'\bnascentes?\b'], 'natureza', 1),
 ('buvete', 'Buvete', 'O pequeno pavilhão onde se bebe a água termal, ao copo, a horas certas, como receitava o médico.', [r'\bbuvete'], 'popular', 2),
 ('balneario-termal', 'Balneário', 'O edifício dos banhos, com banheiras, duches e salas de vapor, onde se faziam os tratamentos.', [r'\bbalneario'], 'popular', 1),
 ('grande-hotel', 'Grande Hotel', 'O hotel das termas e das praias do princípio do século XX, com salão de baile, sala de jogo e terraço, onde as famílias passavam semanas.', [r'grande hotel'], 'popular', 1),
 ('parque-termal', 'Parque', 'O jardim à volta das termas, com alamedas à sombra, lago e coreto, para o passeio entre tratamentos.', [r'parques? termal|parques? das termas'], 'natureza', 1),
 # ordens das colunas
 ('base-coluna', 'Base', 'A parte de baixo da coluna, mais larga, que reparte o peso pelo chão.', [], 'fachada', 2),
 ('dorica', 'Dórica', 'A ordem mais simples e mais forte: capitel liso, como uma almofada achatada, e coluna grossa.', [r'\bdoric'], 'estilo', 2),
 ('jonica', 'Jónica', 'A ordem com o capitel de duas volutas enroladas, como os cantos de um pergaminho. É mais esguia do que a dórica.', [r'\bjonic'], 'estilo', 2),
 ('corintia', 'Coríntia', 'A ordem mais rica, com o capitel cheio de folhas de acanto. É a do Templo de Évora.', [r'\bcorinti'], 'estilo', 2),
 ('entablamento', 'Entablamento', 'Tudo o que fica por cima das colunas: arquitrave, friso e cornija, como se fosse uma grande viga de pedra.', [r'\bentablamento'], 'fachada', 3),
 ('arquitrave', 'Arquitrave', 'A trave de pedra que assenta diretamente sobre os capitéis, a parte de baixo do entablamento.', [r'\barquitrave'], 'fachada', 3),
 ('friso', 'Friso', 'A faixa do meio do entablamento, lisa ou com relevos, entre a arquitrave e a cornija. Nos azulejos, é a faixa que corre a toda a volta.', [r'\bfrisos?\b'], 'fachada', 2),
 # abóbada
 ('berco', 'Abóbada de berço', 'A abóbada mais simples, em meio cilindro, como um túnel. Pesa muito e pede paredes grossas: é a do românico.', [r'abobadas? de berco'], 'igreja', 2),
 ('aresta', 'Abóbada de aresta', 'Duas abóbadas de berço que se cruzam e formam quatro arestas em X. Já deixa abrir janelas dos lados.', [r'abobadas? de aresta'], 'igreja', 3),
 ('misula', 'Mísula', 'A pedra saliente na parede de onde nasce uma nervura, um arco ou uma estátua, muitas vezes esculpida com uma cabeça ou folhas.', [r'\bmisulas?\b'], 'igreja', 3),
 ('tramo', 'Tramo', 'Cada pedaço de abóbada entre dois arcos, repetido ao longo da nave. Contar os tramos é contar o comprimento da igreja.', [r'\btramos?\b'], 'igreja', 3),
 # túmulo
 ('arca', 'Arca tumular', 'A caixa de pedra do túmulo, com os lados esculpidos: brasões, cenas da vida de Cristo ou do morto, santos e anjos.', [r'arcas? tumula'], 'igreja', 2),
 ('animal-pes', 'Animal aos pés', 'O animal deitado aos pés da figura do túmulo: o cão quer dizer fidelidade, o leão força e coragem.', [], 'iconografia', 2),
 ('epitafio', 'Epitáfio', 'O texto gravado numa sepultura, com o nome, as datas e às vezes uma frase sobre quem lá está.', [r'\bepitafio'], 'igreja', 2),
 # talha
 ('folha-ouro', 'Folha de ouro', 'Ouro batido até ficar mais fino do que papel, colado sobre a madeira esculpida. Grande parte veio do ouro do Brasil, no século XVIII.', [r'folhas? de ouro|\bdourad[oa]s?\b'], 'igreja', 1),
 ('parras', 'Parras e cachos', 'Folhas de videira e cachos de uvas na talha e nas colunas: lembram o vinho da missa, o sangue de Cristo.', [r'\bparras\b|cachos de uvas'], 'iconografia', 2),
 ('putti', 'Anjinhos', 'Os meninos nus e gorduchos, com ou sem asas, que seguram coroas e grinaldas na talha e nas pinturas barrocas.', [r'\bputti\b|\banjinhos\b|\bquerubins?\b'], 'iconografia', 1),
 ('dossel', 'Dossel', 'Um teto pequeno, de madeira ou de tecido, por cima de um altar, de um trono ou de uma estátua, para a pôr em destaque.', [r'\bdossel'], 'igreja', 2),
 ('sanefa', 'Sanefa', 'A faixa de talha recortada no alto de um arco ou de uma janela, como um pano drapeado esculpido em madeira.', [r'\bsanefas?\b'], 'igreja', 3),
 # teto
 ('masseira', 'Teto de masseira', 'Teto de madeira com a forma de uma masseira de pão virada ao contrário: plano ao meio e inclinado dos lados. É muito português.', [r'\bmasseira\b'], 'igreja', 2),
 ('sanca', 'Sanca', 'A moldura curva entre a parede e o teto, que esconde a junta e faz a passagem suave de uma para o outro.', [r'\bsancas?\b'], 'fachada', 2),
 ('quadratura', 'Pintura de perspetiva', 'Pintura de teto que finge arquitetura, colunas e céu aberto, para parecer que o teto é mais alto ou que não existe. É barroca.', [r'\bquadratura|pintura de perspectiva|perspetiva ilusionista'], 'igreja', 3),
 # mosaico
 ('emblema', 'Emblema', 'O quadro central do mosaico, com a cena mais rica: um deus, um mito, uma caçada ou as estações do ano.', [r'\bemblema'], 'romano', 2),
 ('orla', 'Orla', 'A moldura que contorna o mosaico ou o tapete, com ondas, gregas ou folhas.', [r'\borlas?\b'], 'romano', 2),
 ('entrancado', 'Entrançado', 'A trança de duas ou mais fitas que se cruzam, o desenho mais comum nas molduras dos mosaicos romanos.', [r'\bentrancad|\bguilloche'], 'romano', 2),
 ('no-salomao', 'Nó de Salomão', 'Dois laços entrelaçados que não têm princípio nem fim. Nos mosaicos queria dizer eternidade e dava sorte.', [r'no de salomao|nos de salomao'], 'romano', 2),
 # torre sineira
 ('corucheu', 'Coruchéu', 'O remate pontiagudo, em pirâmide ou cone, no alto de uma torre.', [r'\bcorucheu'], 'fachada', 2),
 ('ventana', 'Ventana', 'Cada uma das aberturas em arco no alto da torre, onde estão pendurados os sinos.', [r'\bventanas?\b'], 'fachada', 2),
 ('sino', 'Sino', 'Os sinos davam as horas, chamavam à missa e avisavam de fogos e tempestades. Cada toque tinha um sentido que toda a gente conhecia.', [r'\bsinos?\b'], 'igreja', 1),
 ('badalo', 'Badalo', 'A peça de ferro pendurada dentro do sino que bate nele e o faz soar.', [r'\bbadalos?\b'], 'igreja', 1),
 ('escada-caracol', 'Escada de caracol', 'A escada em espiral, à volta de um eixo de pedra, que sobe dentro das torres sem ocupar espaço.', [r'escadas? (de caracol|em caracol|helicoidal)'], 'fachada', 1),
 # ponte de ferro
 ('arco-metalico', 'Arco metálico', 'O grande arco de ferro que vence o vale de uma só vez, como na Ponte D. Maria Pia, de Eiffel, sobre o Douro (1877).', [r'arcos? metalicos?'], 'engenhos', 2),
 ('trelica', 'Treliça', 'Barras de ferro em triângulos, presas umas às outras, que fazem uma estrutura leve e muito forte.', [r'\btrelica'], 'engenhos', 2),
 ('rebites', 'Rebites', 'Os pregos de ferro, postos em brasa e batidos dos dois lados, que prendiam as peças das pontes e das estruturas antes da soldadura.', [r'\brebit'], 'engenhos', 2),
 ('encontro', 'Encontro', 'Os maciços de pedra nas margens onde a ponte começa e acaba e onde se apoiam os arcos.', [r'\bencontros? (da ponte|de pedra)'], 'engenhos', 3),
 # lagar
 ('pio', 'Pio', 'A bacia redonda de pedra do lagar de azeite, onde as galgas esmagam a azeitona.', [], 'popular', 2),
 ('galgas', 'Galgas', 'As mós de pedra de pé, em forma de roda, que andam à volta no pio puxadas por um animal ou por uma máquina.', [r'\bgalgas?\b'], 'popular', 2),
 ('capachos', 'Capachos', 'As seiras redondas de esparto onde se põe a massa de azeitona, empilhadas na prensa para escorrer o azeite.', [r'\bcapachos?\b|\bseiras?\b'], 'popular', 2),
 ('prensa', 'Prensa', 'A máquina que aperta os capachos para tirar o azeite ou o vinho. As antigas eram de vara; depois vieram as de parafuso e as hidráulicas.', [r'\bprensas?\b'], 'popular', 1),
 ('vara-lagar', 'Vara', 'A trave enorme de madeira dos lagares antigos, presa numa ponta e com um peso de pedra na outra, que apertava a prensa.', [r'lagar(es)? de vara|\bvara do lagar'], 'popular', 3),
 ('tarefas', 'Tarefas', 'Os tanques onde o azeite e a água ficam a descansar: o azeite, mais leve, sobe e tira-se por cima.', [r'\btarefas\b'], 'popular', 3),
 ('fornalha', 'Fornalha', 'O lume onde se aquecia a água para escaldar a massa e o azeite sair melhor.', [r'\bfornalhas?\b'], 'popular', 2),
 # forno
 ('forno-comunitario', 'Forno comunitário', 'O forno de lenha da aldeia, de todos, onde cada família cozia o pão por turnos. Era também sítio de conversa e de calor no inverno.', [r'fornos? (comunitari|do povo|publico)'], 'popular', 1),
 ('boca-forno', 'Boca do forno', 'A abertura do forno, fechada com uma porta de ferro ou uma pedra enquanto o pão coze.', [r'boca do forno'], 'popular', 1),
 ('pa-forno', 'Pá', 'A pá de madeira comprida para meter e tirar o pão do forno quente.', [], 'popular', 1),
 ('amassadeira', 'Amassadeira', 'A caixa de madeira onde se amassava a farinha, a água e o fermento e se deixava a massa levedar, tapada.', [r'\bamassadeira'], 'popular', 2),
 # fonte de mergulho
 ('fonte-mergulho', 'Fonte de mergulho', 'Fonte antiga em que a água fica num tanque coberto por uma abóbada e se desce uns degraus para mergulhar o cântaro. Muitas são medievais.', [r'fontes? de mergulho'], 'popular', 1),
 # praça de touros
 ('arena', 'Arena', 'O círculo de areia no meio da praça, onde se lida o touro. A palavra quer mesmo dizer areia, em latim.', [r'\barena\b'], 'popular', 1),
 ('barreira', 'Barreira', 'O muro de tábuas à volta da arena, com abrigos onde os toureiros se protegem.', [], 'popular', 2),
 ('trincheira', 'Trincheira', 'O corredor estreito entre a barreira e a bancada, por onde andam os toureiros, os forcados e os ajudantes.', [], 'popular', 2),
 ('bancadas', 'Bancadas', 'Os degraus onde se senta o público, à sombra ou ao sol, com preços diferentes.', [r'\bbancadas?\b'], 'popular', 1),
 ('presidencia', 'Camarote da presidência', 'O camarote de onde quem preside à corrida dá as ordens com lenços, ao som dos clarins.', [], 'popular', 2),
 ('toril', 'Toril', 'A porta e o curral escuro de onde o touro sai para a arena.', [r'\btoril\b'], 'popular', 2),
 ('curros', 'Curros', 'Os currais por trás da praça onde os touros esperam a corrida.', [r'\bcurros\b'], 'popular', 3),
 # casa de brasileiro
 ('torna-viagem', 'Brasileiro de torna-viagem', 'O emigrante que foi novo para o Brasil, enriqueceu e voltou à terra no século XIX, onde fez uma casa vistosa, uma escola ou um hospital.', [r'torna[- ]viagem|casas? de brasileiro'], 'historia', 1),
 ('mirante', 'Mirante', 'A torre ou o andar mais alto da casa, com janelas para todos os lados, de onde se vê a terra e o mar.', [r'\bmirantes?\b'], 'fachada', 1),
 ('palmeira', 'Palmeira', 'A palmeira no jardim era a assinatura do brasileiro de torna-viagem: dizia a todos que o dono tinha estado nas terras quentes.', [r'\bpalmeiras?\b'], 'natureza', 1),
 # arte nova
 ('arte-nova', 'Arte Nova', 'O estilo de cerca de 1900 a 1920, com linhas curvas, flores, mulheres de cabelos longos e ferro trabalhado. Em Aveiro há ruas inteiras.', [r'arte nova'], 'estilo', 1),
 ('linha-curva', 'Linha em chicote', 'A curva que se enrola e se solta, como uma planta a crescer ou um chicote no ar. É a marca da Arte Nova.', [], 'estilo', 2),
 ('ferro-forjado', 'Ferro forjado', 'Ferro trabalhado à mão, a quente, na bigorna: varandas, portões e grades com flores, folhas e espirais.', [r'ferro forjado'], 'fachada', 1),
 # padrão
 ('padrao', 'Padrão', 'Coluna de pedra com cruz e brasão que marcava um lugar: os navegadores deixavam-nos nas costas de África para dizer que Portugal ali chegara; noutros, lembram uma batalha.', [r'\bpadr(ao|oes)\b'], 'historia', 1),
 # cemitério
 ('cipreste', 'Cipreste', 'A árvore alta e escura dos cemitérios: aponta para o céu e está sempre verde, por isso lembra a vida eterna.', [r'\bciprestes?\b'], 'natureza', 1),
 ('jazigo', 'Jazigo', 'A pequena capela de família no cemitério, com porta e altar, onde ficam os caixões. Os do século XIX parecem ruas de casinhas.', [r'\bjazigos?\b'], 'igreja', 1),
 ('campa', 'Campa', 'A sepultura no chão, com uma laje e o nome.', [r'\bcampas?\b'], 'igreja', 1),
 ('capela-cemiterio', 'Capela do cemitério', 'A capela no meio ou à entrada do cemitério, onde se reza pelos mortos antes do enterro.', [], 'igreja', 1),
 ('ossario', 'Ossário', 'O lugar onde se guardam os ossos tirados das sepulturas antigas, para dar lugar a outras. Às vezes, como em Évora, os ossos forram as paredes.', [r'\bossarios?\b|capela dos ossos'], 'igreja', 2),
]

E = [
 # lote D
 ('quinta', 'Ler uma quinta', 'Já sei ler uma quinta',
  'A quinta era uma casa de lavoura com tudo à volta: a casa dos donos, a capela, a adega e o lagar, a eira e o pombal, as vinhas e os pomares, fechada por um muro com um portão brasonado.',
  r'\bquintas?\b|\badegas?\b|\bceleiros?\b', ['solar', 'capela-privativa', 'portao', 'adega', 'lagar', 'eira', 'pombal']),
 ('centro', 'Ler um centro histórico', 'Já sei ler uma vila antiga',
  'Quase todas as vilas antigas têm o mesmo esqueleto: a cerca com as portas, a Rua Direita até à praça, a matriz, a Misericórdia, a câmara com o pelourinho e, às vezes, a judiaria.',
  r'\b(centros? historicos?|conjuntos? urbanos?|nucleos? (historico|urbano|antigo)|bairros?|zonas? historicas?|vila (velha|medieval))\b',
  ['cerca', 'porta-vila', 'rua-direita', 'rossio', 'igreja-matriz', 'misericordia', 'paços-concelho', 'pelourinho', 'judiaria']),
 ('museu', 'Ler um museu', 'Já sei ler um museu',
  'Um museu é mais do que as salas: há a reserva, onde fica quase tudo, a oficina de restauro e quem estuda as peças. Vale a pena seguir o percurso e ler as legendas.',
  r'\bmuseus?\b|nucleos? museologic|casa-museu', ['bilheteira', 'percurso', 'sala-exposicao', 'vitrina', 'legenda-peca', 'reserva', 'restauro']),
 ('estatua', 'Ler um monumento comemorativo', 'Já sei ler uma estátua',
  'Nas praças estão estátuas de reis, poetas, benfeitores e mortos da guerra. O pedestal conta a história em relevos e letras, e as figuras à volta são ideias em forma de pessoa.',
  r'\b(monumentos? (a|ao|aos|as|comemorativ|evocativ|aos mortos)|estatuas?|bustos?|memoria(l|is))\b', ['estatua', 'alegoria', 'pedestal', 'baixo-relevo', 'epigrafe', 'gradeamento']),
 ('barragem', 'Ler uma barragem', 'Já sei ler uma barragem',
  'As grandes barragens portuguesas, quase todas do século XX, guardam água para regar e para fazer eletricidade. Algumas deixaram aldeias inteiras debaixo de água.',
  r'\bbarrage(m|ns)\b|aproveitamentos? hidro', ['albufeira', 'paredao', 'coroamento', 'descarregador', 'comporta', 'central', 'escada-peixe']),
 ('correios', 'Ler uma estação dos correios', 'Já sei ler uns correios',
  'Antes do telefone e da internet, os correios eram a ligação ao mundo: cartas, encomendas, vales e telegramas. Muitas vilas têm um edifício dos correios do Estado Novo, todos parecidos.',
  r'\b(correios?|ctt|telegrafos?|postos? de correio)\b', ['letreiro', 'marco-correio', 'balcao', 'apartados', 'telegrafo', 'relogio']),
 ('fabrica', 'Ler uma fábrica antiga', 'Já sei ler uma fábrica',
  'As fábricas do século XIX e do princípio do XX mudaram vilas inteiras: a chaminé, o apito a marcar as horas, o bairro dos operários. Muitas são hoje museus ou centros de cultura.',
  r'\b(fabricas?|fabril|arqueologia industrial|moagem|fiacao|tecelagem|conserveira|ceramica|vidreira|industrial)\b', ['chamine-fabrica', 'shed', 'casa-maquinas', 'caldeira-vapor', 'levada', 'armazem', 'bairro-operario']),
 ('termas', 'Ler umas termas', 'Já sei ler umas termas',
  'As termas tiveram a época de ouro no princípio do século XX: as famílias passavam semanas a beber a água e a tomar banhos, entre o hotel, o parque e o casino.',
  r'\b(termas?|caldas|balnearios?|buvete|estancias? termal|grande hotel)\b', ['nascente', 'buvete', 'balneario-termal', 'grande-hotel', 'parque-termal', 'coreto']),
 # lote E
 ('coluna', 'Ler uma coluna', 'Já sei as ordens das colunas',
  'Os gregos e os romanos inventaram três maneiras de fazer colunas, as ordens. Voltaram no Renascimento e no neoclássico, e reconhecem-se logo pelo capitel.',
  r'\b(templo|portico|colunata|neoclassic\w*|teatro|tribunal|renascen\w*)\b', ['base-coluna', 'fuste', 'capitel', 'dorica', 'jonica', 'corintia', 'entablamento', 'arquitrave', 'friso', 'cornija']),
 ('abobada', 'Ler uma abóbada', 'Já sei ler uma abóbada',
  'Olha para cima: o teto de pedra conta o estilo. O românico tem abóbadas de berço, pesadas; o gótico cruza nervuras que levam o peso a pontos certos e deixam abrir janelas grandes.',
  r'gotic|\b(se|mosteiros?|basilica|abobadas?)\b(?! \()', ['abobada', 'berco', 'aresta', 'nervuras', 'fecho', 'misula', 'tramo']),
 ('tumulo', 'Ler um túmulo', 'Já sei ler um túmulo',
  'Os túmulos dos reis e dos nobres eram para ser vistos: a figura do morto deitada, de mãos postas, o brasão, os anjos e o animal aos pés diziam quem era e como queria ser lembrado.',
  r'\b(tumulos?|sepulcros?|jazigos?|pante(ao|oes)|capelas? funerarias?|mausoleus?)\b', ['arcossolio', 'arca', 'jacente', 'animal-pes', 'epitafio', 'brasao']),
 ('talha', 'Ler a talha dourada', 'Já sei ler a talha',
  'A talha dourada cobre altares e igrejas inteiras como um tesouro: madeira esculpida e forrada a ouro. Portugal tem das mais ricas do mundo, sobretudo do tempo de D. João V.',
  r'\b(talha|barroc\w*|retabulos?|joanin\w*)\b', ['talha', 'folha-ouro', 'coluna-torsa', 'parras', 'putti', 'trono', 'dossel', 'sanefa']),
 ('teto', 'Ler um teto', 'Já sei ler um teto',
  'Os tetos de madeira e de estuque das igrejas e dos palácios são muitas vezes o mais bonito: caixotões pintados, tetos de masseira mudéjares ou pinturas que fingem um céu aberto.',
  r'\b(tecto|teto|caixotoes|masseira|mudejar|apainelad\w*)\b', ['masseira', 'caixotoes', 'florao', 'sanca', 'quadratura', 'estuque']),
 ('mosaico', 'Ler um mosaico romano', 'Já sei ler um mosaico',
  'Os mosaicos romanos são tapetes de pedra: uma moldura, um campo com desenhos que se repetem e, no meio, um quadro com uma cena. Conímbriga e Torre de Palma têm dos melhores.',
  r'\bmosaicos?\b|conimbriga|\bvillas? romanas?\b|ruinas romanas', ['mosaico', 'tesselas', 'emblema', 'orla', 'entrancado', 'no-salomao']),
 ('sinos', 'Ler uma torre sineira', 'Já sei ler uma torre',
  'A torre sineira era o relógio e o telefone da terra: os sinos davam as horas, chamavam à missa, anunciavam mortes, festas e fogos, cada coisa com o seu toque.',
  r'\b(torres? sineiras?|campanarios?|torres? do relogio|sineira)\b|\bigreja matriz\b', ['corucheu', 'cata-vento', 'ventana', 'sino', 'badalo', 'relogio', 'escada-caracol']),
 ('ponte-ferro', 'Ler uma ponte de ferro', 'Já sei ler uma ponte de ferro',
  'No século XIX o ferro permitiu pontes enormes e leves para o comboio e para a estrada. No Porto, a D. Maria Pia (1877), de Eiffel, e a D. Luís (1886) ainda hoje espantam.',
  r'\bpontes?\b.*(metalica|ferro|ferroviaria|eiffel)|maria pia|ponte (d\. )?lu[iy]s', ['arco-metalico', 'trelica', 'tabuleiro', 'pilar', 'rebites', 'encontro', 'guarda']),
 # lote F
 ('lagar', 'Ler um lagar de azeite', 'Já sei ler um lagar',
  'No inverno, depois da apanha, o lagar trabalhava dia e noite: as galgas moíam a azeitona, a massa ia para os capachos e a prensa apertava até sair o azeite.',
  r'\blagar(es)?\b', ['pio', 'galgas', 'capachos', 'prensa', 'vara-lagar', 'tarefas', 'fornalha']),
 ('forno', 'Ler um forno comunitário', 'Já sei ler um forno',
  'Em muitas aldeias do interior, o forno era de todos: cada família tinha o seu dia para cozer a broa e o pão, e quem acendia primeiro aquecia o forno para os outros.',
  r'\bfornos? (comunitari\w*|do povo|de lenha|public\w*)\b', ['forno-comunitario', 'boca-forno', 'abobada', 'chamine', 'pa-forno', 'amassadeira']),
 ('mergulho', 'Ler uma fonte de mergulho', 'Já sei ler uma fonte antiga',
  'As fontes de mergulho são das mais antigas: um tanque coberto por uma abóbada, para a água estar fresca e limpa, e degraus para descer e mergulhar o cântaro.',
  r'\b(fontes? de mergulho|fonte (velha|medieval|gotica|romana)|fontes? d[ao]s? mouros?|fonte de (cima|baixo))\b', ['fonte-mergulho', 'arco', 'cantaria', 'degraus', 'tanque', 'nicho']),
 ('touros', 'Ler uma praça de touros', 'Já sei ler uma praça de touros',
  'As praças de touros redondas são sobretudo do século XIX e do XX. Algumas, como o Campo Pequeno em Lisboa, são também salas de espetáculos.',
  r'\b(pracas? de touros|tauromaq\w*|redondel|campo pequeno)\b', ['arena', 'barreira', 'trincheira', 'bancadas', 'presidencia', 'toril', 'curros']),
 ('brasileiro', 'Ler uma casa de brasileiro', 'Já sei ler uma casa de brasileiro',
  'No Minho e no Douro há casas vistosas do século XIX feitas por emigrantes que voltaram ricos do Brasil: azulejo na fachada, platibanda com estátuas, mirante e uma palmeira no jardim.',
  r'\b(casas? de brasileiro|brasileiro de torna|torna-viagem|palacetes?)\b', ['torna-viagem', 'mirante', 'platibanda', 'fogareu', 'azulejo', 'gradeamento', 'palmeira']),
 ('artenova', 'Ler uma fachada Arte Nova', 'Já sei ler a Arte Nova',
  'A Arte Nova chegou a Portugal por volta de 1900: fachadas com curvas, ferro em forma de planta, vitrais e azulejos com flores. Aveiro, Porto e Lisboa têm bons exemplos.',
  r'arte nova', ['arte-nova', 'linha-curva', 'ferro-forjado', 'vitral', 'azulejo', 'carranca']),
 ('padrao', 'Ler um padrão', 'Já sei ler um padrão',
  'Os padrões são colunas de pedra com cruz e brasão que marcam um lugar e um momento: uma batalha, uma chegada, uma fronteira.',
  r'\bpadr(ao|oes)\b', ['padrao', 'cruz-cristo', 'esfera', 'brasao', 'epigrafe', 'fuste', 'plinto']),
 ('cemiterio', 'Ler um cemitério antigo', 'Já sei ler um cemitério',
  'Até ao século XIX enterrava-se dentro das igrejas. Os cemitérios públicos vieram por lei, por saúde, e muitos do século XIX são verdadeiros museus de escultura.',
  r'\b(cemiterios?|jazigos?)\b', ['portao', 'cipreste', 'capela-cemiterio', 'jazigo', 'campa', 'epitafio', 'ossario']),
]

A.W += W
A.E += E

if __name__ == '__main__':
    A.main()
