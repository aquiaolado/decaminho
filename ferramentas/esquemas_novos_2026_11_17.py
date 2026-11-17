#!/usr/bin/env python3
"""Junta à base comum os 36 esquemas novos (lotes A, B e C) «Ler um monumento» (17 nov 2026), as palavras novas que eles precisam,
as linhas do tempo de 10 monumentos e o material do jogo «Ler uma pedra».

Correr uma vez: python3 ferramentas/esquemas_novos_2026_11_17.py ../asfeiras
Mexe em comum/esquemas.json (versão 2) e comum/notas_genericas.json (família glossario). Pode correr outra vez sem
duplicar: substitui o que já lá estiver com o mesmo id. Textos escritos de raiz para o De Caminho (CC BY 4.0).
"""
import json, pathlib, sys

HOJE = '2026-11-17'

# palavra nova: id (sem «glossario-»), título, texto, termos (regex sobre texto sem acentos, em minúsculas), grupo, nível
W = [
 # ponte
 ('tabuleiro', 'Tabuleiro', 'O chão da ponte, por onde se passa. Nas pontes romanas e medievais é empedrado e muitas vezes sobe até ao meio, em cavalete, e volta a descer.', [r'\btabuleiro (da|de) ponte'], 'engenhos', 1),
 ('guarda', 'Guarda', 'O muro baixo de cada lado do tabuleiro, que impede quem passa de cair ao rio. Também se chama parapeito.', [r'\bguardas? (da ponte|de pedra)', r'\bparapeitos?\b'], 'engenhos', 1),
 ('arco', 'Arco', 'Pedras talhadas em cunha, encostadas umas às outras em curva, que vencem um vão e passam o peso para os lados. O arco redondo, de volta perfeita, é romano e românico; o arco em bico, ogival, é gótico.', [r'\barcos? de volta perfeita', r'\barcos? (abatidos?|redondos?)'], 'engenhos', 1),
 ('aduela', 'Aduela', 'Cada uma das pedras em cunha que formam um arco. Na ponte romana são grandes e muito certas, e às vezes têm marcas do canteiro.', [r'\baduelas?\b'], 'engenhos', 2),
 ('chave-arco', 'Chave do arco', 'A aduela do meio, no alto do arco, que é posta em último lugar e aperta todas as outras. Sem ela, o arco cai.', [r'\bchave (do|de) arco', r'\bpedra de fecho\b'], 'engenhos', 2),
 ('talhamar', 'Talhamar', 'Esporão de pedra em bico, à frente de cada pilar, virado para a corrente. Corta a água e os troncos que ela traz nas cheias, para não baterem de frente.', [r'\btalhamar'], 'engenhos', 2),
 ('pegao', 'Pegão', 'Cada um dos pilares grossos da ponte, assente no leito do rio, onde nascem dois arcos.', [r'\bpegao\b|\bpegoes\b'], 'engenhos', 2),
 ('olhal', 'Olhal', 'Abertura pequena por cima de um pilar, entre dois arcos. Deixa passar a água das grandes cheias e torna a ponte mais leve.', [r'\bolha(l|is)\b'], 'engenhos', 3),
 ('calcada', 'Calçada', 'Caminho empedrado com pedras grandes assentes à mão. A «calçada romana» de muitas terras é, quase sempre, uma calçada medieval ou mais nova sobre um traçado antigo.', [r'\bcalcadas?\b(?! portuguesa)'], 'romano', 1),
 # aqueduto
 ('pilar', 'Pilar', 'Coluna grossa, quadrada ou com cantos, que segura arcos, tetos ou o canal de um aqueduto.', [r'\bpilares\b'], 'engenhos', 1),
 ('caleira', 'Caleira', 'O canal de pedra por onde corre a água, lá em cima, no aqueduto. Tem uma inclinação tão pequena que quase não se vê, mas chega para a água andar quilómetros.', [r'\bcaleiras?\b|\bconduta\b'], 'engenhos', 2),
 ('respiradouro', 'Respiradouro', 'Pequena torre ou chaminé ao longo do aqueduto, que deixa sair o ar e serve para limpar e vigiar o canal.', [r'\brespiradouros?\b'], 'engenhos', 3),
 # chafariz
 ('espaldar', 'Espaldar', 'A parede de pedra levantada atrás de um chafariz, onde estão as bicas, a data e, às vezes, o brasão de quem o mandou fazer.', [r'\bespaldar'], 'popular', 2),
 ('bica', 'Bica', 'O tubo ou a boca de pedra por onde a água sai. Muitas vezes sai da boca de uma carranca.', [r'\bbicas?\b'], 'popular', 1),
 ('tanque', 'Tanque', 'A bacia de pedra onde a água cai. No chafariz enchiam-se cântaros; nos tanques maiores lavava-se roupa.', [], 'popular', 1),
 ('bebedouro', 'Bebedouro', 'Tanque baixo e comprido ao lado do chafariz, para os animais beberem. Lembra o tempo em que se viajava a cavalo e de carro de bois.', [r'\bbebedouros?\b'], 'popular', 1),
 # azulejo
 ('silhar', 'Silhar', 'A faixa de azulejos que cobre a parte de baixo de uma parede, até à altura de uma pessoa ou pouco mais. É o sítio mais comum dos azulejos nas igrejas.', [r'\bsilhar'], 'igreja', 2),
 ('cercadura', 'Cercadura', 'A moldura de azulejos que contorna um painel, como a moldura de um quadro. No barroco são grinaldas, conchas e volutas.', [r'\bcercaduras?\b'], 'igreja', 2),
 ('barra', 'Barra', 'Uma tira estreita de azulejos que separa ou acaba um painel, por cima ou por baixo.', [], 'igreja', 2),
 ('cartela', 'Cartela', 'Uma moldura pintada ou esculpida, com aspeto de papel enrolado ou de escudo, onde se escreve uma legenda ou uma data.', [r'\bcartelas?\b'], 'fachada', 3),
 ('figura-avulsa', 'Figura avulsa', 'Azulejo com um desenho pequeno e solto ao meio, um pássaro, uma flor, um barco, repetido em azulejos diferentes. Foram muito usados nas cozinhas e nas escadas dos séculos XVII e XVIII.', [r'figuras? avulsas?'], 'igreja', 2),
 ('registo', 'Registo de azulejo', 'Um pequeno painel de azulejo com um santo, posto na fachada de uma casa para a proteger. Às vezes tem por baixo o ano e o nome de quem o pôs.', [r'\bregistos? (de azulejo|de santo|devocional)'], 'iconografia', 1),
 # casa senhorial
 ('sacada', 'Sacada', 'Uma porta-janela com varanda estreita, saída da parede, com grade de ferro ou balaústres. Na casa senhorial fica no andar nobre, por cima da porta.', [r'\bsacadas?\b'], 'fachada', 1),
 ('escadaria', 'Escadaria', 'Escada larga e de pedra, por fora ou à entrada, que sobe ao andar nobre. Servia também para mostrar quem ali vivia.', [r'\bescadaria'], 'fachada', 1),
 ('loja', 'Loja', 'O rés-do-chão das casas antigas, com chão de terra ou pedra, onde ficavam os animais, a lenha, o vinho e as alfaias. A família vivia no andar de cima.', [r'\blojas? (da casa|terrea)'], 'popular', 2),
 ('capela-privativa', 'Capela privativa', 'Capela da própria casa ou quinta, às vezes encostada a ela e com porta para a rua, para o povo também ouvir missa.', [r'capelas? (privativa|particular|da casa)'], 'igreja', 1),
 # brasão
 ('escudo', 'Escudo', 'A forma onde se pintam as armas de uma família ou de uma terra. O português tem o fundo redondo, como um U.', [r'\bescudo (de armas|nacional|portugues)'], 'heraldica', 1),
 ('esquartelado', 'Esquartelado', 'Escudo dividido em quatro partes, os quartéis, cada uma com as armas de uma família. Mostra que a pessoa vinha de vários apelidos nobres.', [r'esquartelad'], 'heraldica', 3),
 ('quinas', 'Quinas', 'Os cinco escudetes azuis, cada um com cinco besantes de prata, postos em cruz. Estão nas armas de Portugal desde o primeiro rei.', [r'\bquinas\b'], 'heraldica', 1),
 ('bordadura', 'Bordadura', 'Uma faixa à volta do escudo. Nas armas de Portugal é vermelha e tem sete castelos de ouro.', [r'\bbordadura'], 'heraldica', 3),
 ('elmo', 'Elmo', 'O capacete desenhado por cima do escudo. A posição e o número de grades diziam a categoria de quem o usava.', [r'\belmos?\b'], 'heraldica', 2),
 ('paquife', 'Paquife', 'As folhas recortadas que saem do elmo e caem para os lados do escudo. Lembram o pano que protegia o cavaleiro do sol.', [r'\bpaquife'], 'heraldica', 3),
 ('timbre', 'Timbre', 'A figura posta no alto do elmo, muitas vezes um animal ou meio animal do brasão. Ajuda a saber de que família é a pedra de armas.', [r'\btimbre\b'], 'heraldica', 3),
 ('coronel', 'Coronel', 'Uma pequena coroa por cima do escudo, que mostrava o título: conde, marquês, duque. As terras usam a coroa mural, com torres.', [r'\bcoroa mural\b|\bcoronel (de|heraldic)'], 'heraldica', 3),
 # farol
 ('lanterna', 'Lanterna', 'A sala de vidro no alto do farol, onde está a luz. Nas igrejas, é a pequena torre com janelas por cima de uma cúpula.', [r'\blanterna\b'], 'engenhos', 1),
 ('optica', 'Ótica', 'O conjunto de lentes e prismas de vidro que junta a luz num feixe e a manda longe, a mais de 30 km. Ao rodar, faz os clarões que distinguem cada farol.', [r'\boptica do farol|lentes? de fresnel'], 'engenhos', 2),
 ('varandim', 'Varandim', 'A varanda estreita à volta da lanterna, por onde o faroleiro saía para limpar os vidros.', [r'\bvarandim'], 'engenhos', 2),
 ('torre-farol', 'Torre do farol', 'A torre que levanta a luz o mais alto possível, para se ver de longe por cima da curva do mar. Cada farol tem a sua cor e as suas riscas, para ser reconhecido de dia.', [r'\btorre do farol\b'], 'engenhos', 1),
 ('casa-faroleiro', 'Casa do faroleiro', 'A casa ao pé do farol onde vivia o faroleiro com a família, muitas vezes isolada. Hoje quase todos os faróis são automáticos.', [r'\bfaroleiros?\b'], 'engenhos', 1),
 # moinho de vento
 ('capelo', 'Capelo', 'O telhado em cone do moinho de vento. Roda, com o mastro e as velas, para virar para o lado de onde sopra o vento.', [r'\bcapelo\b'], 'engenhos', 2),
 ('mastro', 'Mastro', 'O eixo grosso de madeira que sai do moinho e onde estão presas as varas das velas. Ao rodar, faz andar a mó lá dentro.', [r'\bmastro (do|de) moinho'], 'engenhos', 2),
 ('velas', 'Velas', 'Os panos triangulares presos às varas do moinho. O moleiro abria mais ou menos pano conforme a força do vento.', [r'\bvelas (do|de) moinho'], 'engenhos', 1),
 ('buzios', 'Búzios', 'Pequenos potes de barro presos às cordas das velas. Com o vento, assobiam, e o som dizia ao moleiro se o vento estava bom.', [r'\bbuzios\b'], 'engenhos', 2),
 ('rabo', 'Rabo do moinho', 'A trave comprida que sai do capelo para fora ou para dentro, com que o moleiro virava o telhado e as velas para o vento.', [], 'engenhos', 3),
 ('tremonha', 'Tremonha', 'A caixa de madeira em funil, por cima das mós, onde se deita o grão. Vai caindo aos poucos para o olho da mó.', [r'\btremonha'], 'engenhos', 2),
 # moinho de água
 ('roda-de-agua', 'Roda de água', 'A roda grande com pás que a corrente faz girar. Na azenha está de pé, metida no rio; no moinho de rodízio está deitada, por baixo da casa.', [r'\brodas? (de agua|hidraulica)'], 'engenhos', 1),
 ('carreto', 'Carreto', 'A roda dentada de madeira que passa o movimento da roda de água para a mó, mudando a direção do eixo.', [r'\bcarretos?\b'], 'engenhos', 3),
 # forte
 ('cortina', 'Cortina', 'O pano de muralha direito entre dois baluartes, nas fortalezas em estrela.', [r'\bcortinas? (de muralha|da muralha)'], 'castelo', 3),
 ('praca-armas', 'Praça de armas', 'O terreiro no meio da fortaleza, onde se juntavam e exercitavam os soldados.', [r'praca d(e|as) armas'], 'castelo', 2),
 ('paiol', 'Paiol', 'O armazém da pólvora, com paredes muito grossas e teto em abóbada, longe dos outros edifícios para o caso de explodir.', [r'\bpaio(l|is)\b'], 'castelo', 2),
 # muralha
 ('porta-vila', 'Porta da vila', 'A entrada na cerca de uma vila ou cidade, fechada de noite e em tempo de guerra. Muitas têm por cima um nicho com uma santa que protegia quem entrava.', [r'\bportas? d(a|e) (vila|cidade)\b'], 'castelo', 1),
 # sé
 ('naves-laterais', 'Naves laterais', 'As naves mais baixas e estreitas, de cada lado da nave central, separadas dela por fiadas de arcos.', [r'\bnaves laterais\b|\btres naves\b'], 'igreja', 2),
 ('absidiolo', 'Absidíolo', 'Pequena capela redonda ou poligonal que sai da cabeceira, ao lado da capela-mor ou à volta do deambulatório.', [r'\babsidiolos?\b'], 'igreja', 3),
 ('catedra', 'Cátedra', 'A cadeira do bispo, que dá nome à catedral. Só há sé onde há bispo.', [r'\bcatedra\b'], 'igreja', 2),
 # castro
 ('casa-redonda', 'Casa redonda', 'As casas dos castros eram redondas, de pedra seca, com telhado de colmo em cone. Algumas tinham um banco corrido à volta e a lareira ao meio.', [r'casas? (redondas?|circulares)'], 'arqueologia', 1),
 ('vestibulo', 'Vestíbulo', 'Um pequeno átrio à entrada de uma casa. Nos castros, algumas casas tinham um vestíbulo com a porta decorada.', [r'\bvestibulo'], 'arqueologia', 3),
 ('arruamento', 'Arruamento', 'As ruas de um povoado. Nas citânias como a de Briteiros as ruas lajeadas cruzam-se e dividem o povoado em quarteirões.', [r'\barruamentos?\b'], 'arqueologia', 2),
 ('pedra-formosa', 'Pedra formosa', 'A grande laje decorada à entrada dos balneários castrejos, com uma abertura em arco por onde se passava agachado para a sala do vapor.', [r'pedra formosa|balnearios? castrej'], 'arqueologia', 2),
 ('nucleo-familiar', 'Núcleo familiar', 'Um grupo de casas redondas e retangulares, com um pátio comum e um muro à volta, onde vivia uma família alargada.', [r'nucleos? familia'], 'arqueologia', 3),
 # villa
 ('peristilo', 'Peristilo', 'O pátio interior rodeado de colunas, com jardim e tanque, no centro da casa romana rica.', [r'\bperistilo'], 'romano', 2),
 ('impluvio', 'Implúvio', 'O tanque no meio do átrio da casa romana, por baixo de uma abertura no telhado, que recolhia a chuva.', [r'\bimpluvio'], 'romano', 3),
 ('triclinio', 'Triclínio', 'A sala de jantar romana, onde se comia deitado em leitos. Costumava ter o mosaico mais rico da casa.', [r'\btriclinio'], 'romano', 2),
 ('tesselas', 'Tesselas', 'Os cubinhos de pedra, vidro ou barro com que se faz um mosaico. Um metro quadrado pode ter mais de dez mil.', [r'\btesselas?\b'], 'romano', 2),
 ('termas', 'Termas', 'Os banhos romanos, com salas fria, morna e quente, aquecidas por baixo do chão. Eram também sítio de conversa e de negócio.', [r'\btermas romanas\b'], 'romano', 1),
 ('pars-rustica', 'Parte rústica', 'A parte da villa romana onde se trabalhava: lagares, celeiros, fornos, currais e as casas dos trabalhadores e escravos.', [r'pars rustica'], 'romano', 3),
 # via romana
 ('via-romana', 'Via romana', 'As estradas que os romanos abriram por toda a Hispânia, com pontes, marcos de milha e estalagens. Muitas estradas de hoje seguem o mesmo traçado.', [r'\bvias? romanas?\b|\bestradas? romanas?\b'], 'romano', 1),
 ('lajeado', 'Lajeado', 'Chão coberto de lajes grandes de pedra. Nas vias romanas só se lajeava junto às cidades; o resto era de saibro e pedra miúda bem batida.', [r'\blajead'], 'romano', 2),
 ('guias', 'Guias', 'As pedras compridas postas de pé nas bordas da estrada, que seguram o piso e marcam a largura.', [], 'romano', 3),
 ('mansio', 'Mansio', 'Estalagem oficial ao longo da via romana, mais ou menos de dia a dia de viagem, onde se dormia e se trocavam os cavalos.', [r'\bmansio\b|\bmansiones\b'], 'romano', 3),
 # necrópole
 ('antropomorfica', 'Sepultura antropomórfica', 'Sepultura cavada na rocha com a forma do corpo humano: mais larga nos ombros e com um lugar redondo para a cabeça.', [r'antropomorfic'], 'arqueologia', 2),
 ('lugar-cabeca', 'Lugar da cabeça', 'A parte redonda ou em ferradura numa ponta da sepultura. Quase sempre fica a poente, para o morto olhar o nascente.', [], 'arqueologia', 2),
 ('rebaixe', 'Rebaixe', 'O degrau talhado à volta da boca da sepultura, onde assentava a tampa de pedra.', [r'\brebaixes?\b'], 'arqueologia', 3),
 ('tampa', 'Tampa', 'A laje que fechava a sepultura. Quase todas desapareceram: foram levadas para muros e casas.', [r'\btampas? de (pedra|sepultura)'], 'arqueologia', 2),
 # cruzeiro e alminhas
 ('plinto', 'Plinto', 'O bloco de pedra quadrado em que assenta a coluna, por cima dos degraus.', [r'\bplintos?\b'], 'fachada', 2),
 ('painel-almas', 'Painel das almas', 'A pintura ou o azulejo das alminhas: as almas do Purgatório entre chamas, de mãos postas, a pedir orações a quem passa.', [r'\balminhas\b'], 'iconografia', 1),
 ('purgatorio', 'Purgatório', 'Na fé católica, o lugar onde as almas se purificam antes de chegar ao céu. As orações e as esmolas dos vivos ajudavam a encurtar a espera.', [r'\bpurgatorio\b'], 'iconografia', 2),
 ('caixa-esmolas', 'Caixa das esmolas', 'A ranhura ou caixinha de ferro onde quem passa deixa uma moeda para as missas pelas almas.', [r'\bcaixas? d(as|e) esmolas'], 'iconografia', 1),
 # espigueiro
 ('pe-espigueiro', 'Pés do espigueiro', 'Os esteios de pedra que levantam o espigueiro do chão, para o milho não ganhar humidade.', [], 'popular', 1),
 ('mesa-espigueiro', 'Mesas', 'As lajes redondas ou quadradas por cima dos pés, mais largas do que eles. Os ratos sobem o pé mas não conseguem virar a mesa.', [r'\bmesas? (do|de) espigueiro'], 'popular', 2),
 ('fresta', 'Fresta', 'Abertura estreita e comprida na parede. No espigueiro, deixa passar o ar para o milho secar; no castelo e na igreja românica, deixa entrar a luz.', [r'\bfrestas?\b'], 'popular', 1),
 # pombal
 ('ferradura', 'Planta em ferradura', 'Muitos pombais de Trás-os-Montes têm a forma de uma ferradura ou de um U aberto, com a parte curva virada ao vento frio.', [], 'popular', 2),
 ('meia-agua', 'Telhado de meia-água', 'Telhado com uma só descida. No pombal desce para o lado do sol, onde os pombos se aquecem.', [r'meia[- ]agua'], 'popular', 2),
 ('poiso', 'Poiso', 'A fiada de pedras ou telhas saídas no alto da parede, onde os pombos pousam antes de entrar.', [], 'popular', 3),
 ('ninho', 'Ninhos', 'As cavidades em fiadas por dentro das paredes do pombal, uma para cada casal de pombos.', [], 'popular', 1),
 # órgão
 ('caixa-orgao', 'Caixa do órgão', 'O móvel de madeira, muitas vezes de talha dourada, que guarda os tubos e o mecanismo do órgão.', [r'\bcaixa do orgao'], 'igreja', 2),
 ('tubos', 'Tubos', 'Cada tubo dá uma só nota; os grandes dão os sons graves e os pequenos os agudos. Um órgão pode ter milhares, a maioria escondidos.', [r'\btubos do orgao'], 'igreja', 1),
 ('trompetaria', 'Trompetaria', 'Os tubos postos na horizontal, a sair da fachada do órgão como trombetas. São típicos dos órgãos portugueses e espanhóis.', [r'\btrompetaria|tubos? em chamada'], 'igreja', 2),
 ('consola', 'Consola', 'O lugar do organista, com os teclados para as mãos, a pedaleira para os pés e os puxadores dos registos.', [], 'igreja', 2),
 ('registos', 'Registos', 'Os puxadores que o organista abre e fecha para escolher que fiadas de tubos soam, e assim muda o timbre: flauta, trombeta, voz humana.', [], 'igreja', 3),
 ('fole', 'Fole', 'O saco de couro e madeira que enche o órgão de ar. Antes da eletricidade, havia um homem só para o encher, a fazer força com os pés ou as mãos.', [r'\bfoles?\b'], 'igreja', 2),
 # janela manuelina
 ('cordame', 'Cordame', 'Cordas de pedra torcidas, como as dos navios, que contornam portas e janelas manuelinas. Lembram as viagens por mar.', [r'\bcordames?\b|\bcordas? (de pedra|torcidas?)'], 'estilo', 1),
 ('no-manuelino', 'Nó', 'O nó dado nas cordas de pedra, como se fossem verdadeiras. Às vezes é um nó de marinheiro bem reconhecível.', [], 'estilo', 2),
 ('troncos', 'Troncos e ramos', 'Troncos cortados, raízes, folhas e alcachofras em pedra, com aspeto de coisa viva. É a natureza a entrar na arquitetura manuelina.', [r'\btroncos (cortados|e ramos)'], 'estilo', 2),
 # portal românico
 ('arquivolta', 'Arquivolta', 'Cada um dos arcos que se encaixam uns dentro dos outros por cima de um portal, cada um mais pequeno, como um funil de pedra.', [r'\barquivoltas?\b'], 'fachada', 2),
 # coreto
 ('embasamento', 'Embasamento', 'A base alta de pedra ou alvenaria onde assenta um edifício. No coreto levanta a banda para se ouvir e ver melhor.', [r'\bembasamento'], 'fachada', 2),
 ('gradeamento', 'Gradeamento', 'A grade de ferro forjado ou fundido à volta do coreto, muitas vezes com desenhos de liras e flores.', [r'\bgradeamentos?\b'], 'popular', 1),
 ('cobertura', 'Cobertura', 'O telhado. No coreto é de zinco ou ferro, em cúpula ou em bico, com rendilhado à volta.', [], 'popular', 1),
 ('cata-vento', 'Cata-vento', 'A peça de ferro que roda no alto de um telhado ou torre para mostrar de onde vem o vento. Pode ser um galo, uma seta, uma lira.', [r'\bcata[- ]?ventos?\b'], 'popular', 1),
 ('coreto', 'Coreto', 'Pequeno pavilhão redondo ou com oito lados, no jardim ou na praça, onde a banda tocava aos domingos e nas festas. A maioria é do fim do século XIX e do princípio do XX.', [r'\bcoretos?\b'], 'popular', 1),
 # paços do concelho
 ('torre-relogio', 'Torre do relógio', 'A torre com o relógio da terra, muitas vezes ao lado da câmara ou da igreja. Dava as horas a quem não tinha relógio.', [r'torres? do relogio|torres? sineira e relogio'], 'historia', 1),
 ('cadeia', 'Cadeia', 'Nas câmaras antigas, a prisão ficava no rés-do-chão, com grades para a rua, e a sala das sessões por cima.', [r'\bcadeia (comarca|civil|velha|antiga|publica)|antiga cadeia'], 'historia', 1),
]

# esquemas novos: id, título, carimbo, frase, regex (sobre «nome | tipo» sem acentos), elementos
E = [
 ('ponte', 'Ler uma ponte antiga', 'Já sei ler uma ponte',
  'As pontes de pedra de arcos, romanas ou medievais, foram feitas para durar: a pedra trabalha à compressão, e o arco passa o peso para os pilares e para as margens.',
  r'\bpontes?\b(?!.*(metalica|ferro|ferroviaria|rodoviaria|pedonal|suspensa|betao|25 de abril|vasco da gama))',
  ['tabuleiro', 'guarda', 'arco', 'aduela', 'chave-arco', 'talhamar', 'pegao', 'olhal']),
 ('aqueduto', 'Ler um aqueduto', 'Já sei ler um aqueduto',
  'O aqueduto leva a água de uma nascente até à cidade sempre a descer muito devagar. Os arcos só aparecem onde é preciso atravessar um vale; no resto, o canal vai enterrado.',
  r'\baquedutos?\b', ['aqueduto', 'arcada', 'pilar', 'caleira', 'respiradouro', 'mae-dagua', 'chafariz']),
 ('chafariz', 'Ler um chafariz', 'Já sei ler um chafariz',
  'Antes da água canalizada, o chafariz era o centro da terra: ali se enchiam os cântaros, se davam as notícias e se namorava. Quem o mandava fazer deixava lá a data e o brasão.',
  r'\b(chafariz(es)?|fontanarios?|fontes?)\b', ['espaldar', 'remate', 'brasao', 'carranca', 'bica', 'tanque', 'bebedouro']),
 ('azulejo', 'Ler um painel de azulejos', 'Já sei ler azulejos',
  'Portugal usou o azulejo como nenhum outro país: em igrejas, palácios, estações, fontes e fachadas. Num painel há uma ordem, de baixo para cima e de fora para dentro.',
  r'\bazulej|\bpainel', ['silhar', 'cercadura', 'barra', 'cartela', 'figura-avulsa', 'azulejo-padrao', 'registo']),
 ('solar', 'Ler uma casa senhorial', 'Já sei ler um solar',
  'A casa senhorial tem regras: os animais e as colheitas em baixo, a família no andar nobre, o brasão por cima da porta para todos saberem de quem era, e muitas vezes uma capela ao lado.',
  r'\b(solar(es)?|casas? (nobre|senhorial|brasonada|grande|da quinta)|pacos?|palacios?|palacete)\b',
  ['brasao', 'portal', 'sacada', 'cunhal', 'beiral', 'escadaria', 'alpendre', 'sobrado', 'loja', 'capela-privativa']),
 ('brasao', 'Ler um brasão', 'Já sei ler um brasão',
  'As pedras de armas estão em solares, pelourinhos, igrejas e chafarizes. Cada desenho tem regras e nomes próprios, a heráldica, e diz a quem pertencia o edifício.',
  r'\b(brasao|brasoes|brasonad[ao]|pedras? de armas|armas reais|solar|pelourinho|pacos do concelho)\b', ['escudo', 'esquartelado', 'quinas', 'bordadura', 'elmo', 'paquife', 'timbre', 'coronel']),
 ('farol', 'Ler um farol', 'Já sei ler um farol',
  'Cada farol tem um sinal só seu, um número de clarões e um intervalo, para quem está no mar saber exatamente onde está. De dia reconhece-se pela cor e pela forma da torre.',
  r'\bfar(ol|ois)\b', ['cupula', 'lanterna', 'optica', 'varandim', 'torre-farol', 'casa-faroleiro']),
 ('moinho-vento', 'Ler um moinho de vento', 'Já sei ler um moinho',
  'Os moinhos de vento ficam nos altos, onde o vento é mais certo. O moleiro virava o telhado para o vento e abria mais ou menos pano conforme a força dele.',
  r'\bmoinhos?\b(?! de (agua|mare|rodizio))', ['capelo', 'mastro', 'velas', 'buzios', 'rabo', 'mo', 'tremonha']),
 ('moinho-agua', 'Ler um moinho de água', 'Já sei ler uma azenha',
  'A água de um rio, presa num açude e levada por um canal, faz girar uma roda que faz andar a mó. Há dois tipos: a azenha, com a roda de pé, e o moinho de rodízio, com a roda deitada.',
  r'\b(azenhas?|moinhos? de (agua|rodizio|mare))\b', ['acude', 'levada', 'roda-de-agua', 'carreto', 'mo', 'tremonha']),
 ('forte', 'Ler uma fortaleza em estrela', 'Já sei ler um forte',
  'Quando chegaram os canhões, as muralhas altas deixaram de servir. As fortalezas passaram a ser baixas, grossas e em estrela, para não haver nenhum canto onde o inimigo se escondesse.',
  r'\b(fortes?|fortaleza|fortim|praca-forte|reduto)\b|baluart', ['baluarte', 'cortina', 'revelim', 'fosso', 'guarita', 'troneira', 'paiol', 'praca-armas']),
 ('muralha', 'Ler uma porta de muralha', 'Já sei ler uma muralha',
  'Quase todas as vilas antigas tiveram uma cerca, com portas que fechavam ao pôr do sol. Muitas portas têm um nicho com uma santa, e o nome delas ficou nas ruas: Porta da Vila, Arco de…',
  r'\b(muralhas?|cerca (moura|velha|nova|medieval)|portas? d[ao] (vila|cidade)|arco d[aeo])\b',
  ['cerca', 'porta-vila', 'arco', 'nicho', 'cubelo', 'adarve', 'ameias', 'matacaes', 'barbaca']),
 ('se', 'Ler uma sé', 'Já sei ler uma sé',
  'Vista de cima, a sé é uma cruz: a nave comprida é o corpo, o transepto os braços, a cabeceira a cabeça, virada a nascente. À volta da capela-mor, um corredor deixava os peregrinos andar sem perturbar a missa.',
  r'\b(se|catedral|basilica)\b', ['torre-sineira', 'nave', 'naves-laterais', 'transepto', 'capela-mor', 'deambulatorio', 'absidiolo', 'catedra', 'claustro', 'sala-capitulo']),
 # lote B
 ('castro', 'Ler um castro', 'Já sei ler um castro',
  'Os castros são aldeias muradas no alto dos montes, da Idade do Ferro, com casas redondas de pedra. Os romanos encontraram muitos ainda habitados.',
  r'\b(castros?|citanias?|cividades?|crastos?)\b', ['cerca', 'fosso', 'casa-redonda', 'vestibulo', 'nucleo-familiar', 'arruamento', 'pedra-formosa']),
 ('villa', 'Ler uma villa romana', 'Já sei ler uma villa',
  'A villa era uma grande quinta romana: a casa do dono, com pátios, mosaicos e banhos, e à volta a parte de trabalho, com lagares, celeiros e oficinas.',
  r'\b(villa|vila romana|ruinas romanas|mosaicos? romanos?|cidade romana)\b|\bromana? d[aeo]', ['peristilo', 'impluvio', 'triclinio', 'mosaico', 'tesselas', 'hipocausto', 'termas', 'pars-rustica']),
 ('via', 'Ler uma estrada romana', 'Já sei ler uma via romana',
  'As estradas romanas ligavam Braga, Lisboa, Mérida e todo o império. Os marcos de milha diziam a distância e o nome do imperador que a mandou arranjar.',
  r'\b(vias? romanas?|estradas? romanas?|calcadas? romanas?|miliarios?|marcos? miliarios?)\b', ['via-romana', 'lajeado', 'guias', 'miliario', 'epigrafe', 'mansio']),
 ('necropole', 'Ler sepulturas na rocha', 'Já sei ler uma necrópole',
  'Por todo o interior há sepulturas cavadas no granito, da Alta Idade Média. Ficavam muitas vezes ao pé de uma capela ou de um caminho, e quase todas olham para nascente.',
  r'\b(sepulturas?|necropoles?)\b', ['necropole', 'sepulturas-rocha', 'antropomorfica', 'lugar-cabeca', 'rebaixe', 'tampa']),
 ('cruzeiro', 'Ler um cruzeiro', 'Já sei ler um cruzeiro',
  'Os cruzeiros marcam adros, encruzilhadas e entradas de terras. Muitos têm Cristo crucificado de um lado e Nossa Senhora do outro, para se rezar dos dois lados do caminho.',
  r'\bcruzeiros?\b', ['degraus', 'plinto', 'fuste', 'capitel', 'crucifixo', 'pieta']),
 ('alminhas', 'Ler umas alminhas', 'Já sei ler alminhas',
  'As alminhas são pequenos altares de beira de estrada, sobretudo no Norte. Pedem a quem passa uma oração ou uma moeda pelas almas do Purgatório.',
  r'\b(alminhas?|nichos? das almas)\b', ['nicho', 'painel-almas', 'purgatorio', 'caixa-esmolas', 'lampadario']),
 ('espigueiro', 'Ler um espigueiro', 'Já sei ler um espigueiro',
  'Os espigueiros são celeiros de milho levantados do chão, com paredes que deixam passar o ar. Em Soajo e no Lindoso há dezenas juntos, ao lado da eira comum.',
  r'\b(espigueiros?|canastros?|canicos?)\b', ['pe-espigueiro', 'mesa-espigueiro', 'fresta', 'remate', 'eira']),
 ('pombal', 'Ler um pombal', 'Já sei ler um pombal',
  'Os pombais tradicionais, sobretudo em Trás-os-Montes, davam carne e estrume para as hortas. Hoje muitos estão vazios, mas continuam brancos no meio dos campos.',
  r'\bpombais\b|\bpombal (tradicional|redondo|de )', ['ferradura', 'meia-agua', 'poiso', 'ninho', 'cal']),
 ('orgao', 'Ler um órgão', 'Já sei ler um órgão',
  'O órgão de tubos é o maior instrumento musical que existe. Em Portugal há órgãos históricos em sés e mosteiros, e alguns ainda se tocam em concertos.',
  r'\borgaos?\b|\b(se|basilica|mosteiro)\b', ['caixa-orgao', 'tubos', 'trompetaria', 'consola', 'registos', 'fole']),
 ('manuelina', 'Ler uma janela manuelina', 'Já sei ler o manuelino',
  'O manuelino, do tempo de D. Manuel I, enche portas e janelas de cordas, nós, troncos e símbolos do rei e da Ordem de Cristo. É a arte do tempo das viagens marítimas.',
  r'manuelin|jeronimos|convento de cristo|torre de belem', ['cordame', 'no-manuelino', 'troncos', 'esfera', 'cruz-cristo', 'brasao', 'pinaculo']),
 ('romanico', 'Ler um portal românico', 'Já sei ler o românico',
  'O portal românico é fundo e arredondado: vários arcos uns dentro dos outros, assentes em colunas, com bichos e plantas esculpidos nos capitéis e cabeças por baixo do telhado.',
  r'romanic', ['arquivolta', 'timpano', 'capitel', 'colunelo', 'ombreira', 'cachorro']),
 ('coreto', 'Ler um coreto', 'Já sei ler um coreto',
  'O coreto é a sala de concertos da praça. Levanta a banda acima do público e o telhado devolve o som para baixo.',
  r'\bcoretos?\b', ['embasamento', 'gradeamento', 'coluna', 'cobertura', 'cata-vento', 'escadaria']),
 ('pacos', 'Ler uns paços do concelho', 'Já sei ler uma câmara',
  'A câmara é a casa de todos: tem o brasão da terra, uma varanda de onde se faziam os anúncios, o relógio e, antigamente, a cadeia em baixo. O pelourinho costuma estar à frente.',
  r'\b(pacos do concelho|camara municipal|casa da camara|antigos pacos|domus municipalis)\b', ['paços-concelho', 'torre-relogio', 'sineira', 'brasao', 'sacada', 'cadeia', 'pelourinho']),
]

# linhas do tempo: ano (número; negativo = antes de Cristo), texto
LINHAS = [
 ('batalha', 'Mosteiro da Batalha', r'mosteiro (de santa maria )?da (vitoria|batalha)', [
  (1385, 'D. João I vence a batalha de Aljubarrota e promete um mosteiro à Virgem.'), (1386, 'Começam as obras, com o mestre Afonso Domingues.'),
  (1433, 'Morre D. João I, que fica sepultado na Capela do Fundador.'), (1437, 'D. Duarte começa a sua capela funerária, que nunca será acabada: as Capelas Imperfeitas.'),
  (1834, 'Com a extinção das ordens religiosas, os frades dominicanos deixam o mosteiro.'), (1983, 'É classificado Património Mundial pela UNESCO.')]),
 ('guimaraes', 'Castelo de Guimarães', r'castelo de guimaraes', [
  (950, 'A condessa Mumadona Dias manda erguer uma torre para defender o mosteiro dos ataques.'), (1096, 'O conde D. Henrique e D. Teresa fazem de Guimarães a sua corte.'),
  (1128, 'Batalha de São Mamede, ali perto: D. Afonso Henriques fica com o governo do condado.'), (1910, 'É classificado Monumento Nacional.'),
  (1940, 'Acaba um grande restauro, para as comemorações dos centenários da fundação.'), (2001, 'O centro histórico de Guimarães passa a Património Mundial.')]),
 ('conimbriga', 'Ruínas de Conímbriga', r'conimbriga', [
  (-800, 'Já há um povoado da Idade do Ferro no esporão entre duas ribeiras.'), (-20, 'No tempo do imperador Augusto, a cidade romana ganha fórum, termas e aqueduto.'),
  (300, 'Constrói-se a muralha que ainda hoje se vê, mais pequena do que a cidade.'), (468, 'Os suevos atacam e saqueiam a cidade.'),
  (1930, 'Começam as grandes escavações que mostram as casas e os mosaicos.'), (1962, 'Abre o museu monográfico de Conímbriga.')]),
 ('jeronimos', 'Mosteiro dos Jerónimos', r'jeronimos', [
  (1496, 'D. Manuel I pede ao papa licença para fundar um mosteiro em Belém.'), (1502, 'Começam as obras, com o arquiteto Diogo de Boitaca.'),
  (1517, 'João de Castilho toma conta da obra e desenha o portal sul.'), (1755, 'O mosteiro resiste ao grande terramoto quase sem danos.'),
  (1880, 'Os restos de Vasco da Gama e de Camões são levados para a igreja.'), (1983, 'É classificado Património Mundial pela UNESCO.')]),
 ('belem', 'Torre de Belém', r'torre de belem', [
  (1514, 'Começa a construção da torre, no meio do rio, para defender a entrada de Lisboa.'), (1519, 'A torre fica pronta.'),
  (1580, 'As tropas do duque de Alba tomam a torre, na crise da sucessão.'), (1983, 'É classificada Património Mundial pela UNESCO.')]),
 ('tomar', 'Convento de Cristo, Tomar', r'convento de cristo|castelo de tomar', [
  (1160, 'O templário Gualdim Pais funda o castelo de Tomar.'), (1319, 'É criada a Ordem de Cristo, herdeira dos Templários em Portugal.'),
  (1357, 'A Ordem de Cristo passa a ter a sede em Tomar.'), (1510, 'Faz-se a famosa janela manuelina do capítulo.'),
  (1557, 'Começa o grande claustro renascentista de D. João III.'), (1581, 'Nas Cortes de Tomar, Filipe II de Espanha é aclamado rei de Portugal.')]),
 ('alcobaca', 'Mosteiro de Alcobaça', r'mosteiro (de santa maria )?de alcobaca', [
  (1153, 'D. Afonso Henriques doa as terras de Alcobaça aos monges de Cister.'), (1178, 'Começa a construção da igreja.'),
  (1252, 'A igreja é consagrada.'), (1360, 'D. Pedro I manda fazer os túmulos dele e de D. Inês de Castro.'),
  (1834, 'Os monges deixam o mosteiro com a extinção das ordens.'), (1989, 'É classificado Património Mundial pela UNESCO.')]),
 ('evora', 'Templo romano de Évora', r'templo romano', [
  (1, 'Constrói-se o templo, no século I, no fórum da cidade romana.'), (1300, 'Na Idade Média, as colunas ficam presas dentro de uma torre fortificada.'),
  (1836, 'Ainda servia de açougue, e por isso escapou à destruição.'), (1871, 'Um restauro tira os acrescentos e deixa as colunas à vista.'),
  (1986, 'O centro histórico de Évora passa a Património Mundial.')]),
 ('lisboa', 'Sé de Lisboa', r'se de lisboa|igreja de santa maria maior', [
  (1147, 'D. Afonso Henriques conquista Lisboa e começa-se a sé.'), (1344, 'Um terramoto estraga a sé.'),
  (1350, 'D. Afonso IV manda fazer a nova capela-mor gótica e o claustro.'), (1755, 'O grande terramoto e o incêndio destroem parte da sé.'),
  (1940, 'Um restauro tenta devolver-lhe o aspeto da Idade Média.')]),
 ('obidos', 'Castelo de Óbidos', r'castelo de obidos|muralhas de obidos', [
  (1148, 'D. Afonso Henriques conquista Óbidos aos mouros.'), (1282, 'D. Dinis dá a vila à rainha D. Isabel, como prenda de casamento.'),
  (1755, 'O terramoto deita abaixo parte do castelo.'), (1951, 'Os paços do castelo passam a pousada.')]),
]

# jogo «Ler uma pedra»: abreviaturas que aparecem em lápides, portas e altares
PEDRA = [
 ('D.O.M.', 'Deo Optimo Maximo', 'A Deus, o melhor e o maior. Abre muitas lápides e altares.'),
 ('I.N.R.I.', 'Iesus Nazarenus Rex Iudaeorum', 'Jesus Nazareno, Rei dos Judeus: o letreiro posto no alto da cruz.'),
 ('IHS', 'Iesus Hominum Salvator', 'As primeiras letras do nome de Jesus em grego; também se lê «Jesus, Salvador dos Homens». É o símbolo dos jesuítas.'),
 ('A.D.', 'Anno Domini', 'No ano do Senhor: vem antes da data contada a partir do nascimento de Cristo.'),
 ('ERA', 'Era de César', 'Até 1422 contavam-se os anos pela Era de César, 38 anos à frente. Para saber o ano, tira-se 38.'),
 ('AQVI IAZ', 'Aqui jaz', 'Aqui está sepultado. Na pedra, o U escreve-se V, como no latim.'),
 ('D.M.S.', 'Dis Manibus Sacrum', 'Consagrado aos deuses Manes, os espíritos dos mortos. Abre as lápides funerárias romanas.'),
 ('H.S.E.', 'Hic Situs Est', 'Aqui está sepultado, em latim. Aparece nas lápides romanas a seguir ao nome e à idade.'),
 ('S.T.T.L.', 'Sit Tibi Terra Levis', 'Que a terra te seja leve: a despedida das lápides romanas.'),
 ('ANN.', 'Annorum', 'De idade de tantos anos: ANN. XXX quer dizer que viveu 30 anos.'),
 ('IMP. CAES.', 'Imperator Caesar', 'Imperador César: o começo do nome do imperador nos marcos miliários.'),
 ('M.P.', 'Milia Passuum', 'Milhas: a distância, nos marcos miliários. Uma milha romana tinha cerca de 1480 metros.'),
 ('AM', 'Ave Maria', 'As letras A e M entrelaçadas são o monograma de Nossa Senhora, por cima de portas e em altares.'),
 ('R.', 'Rei', 'Depois do nome do rei: «D. Manuel R.». Também pode aparecer «EL REI».'),
]

# ---------- Lote C (17 nov, a pedido do Paulo): os tipos mais comuns ainda sem esquema, religiosos e não religiosos ----------
W += [
 ('janela-guilhotina', 'Janela de guilhotina', 'Janela com duas folhas de vidro que sobem e descem uma à frente da outra, em vez de abrirem para dentro. Muito comum nas casas dos séculos XVIII e XIX.', [r'guilhotina'], 'fachada', 1),
 ('trapeira', 'Trapeira', 'Janela aberta no telhado, com o seu próprio telhadinho, que dá luz ao sótão ou às águas-furtadas.', [r'\btrapeiras?\b|aguas[- ]furtadas'], 'fachada', 2),
 ('bandeira', 'Bandeira', 'A parte de cima de uma porta, por cima das folhas, com vidro ou uma grade de ferro trabalhado, que deixa entrar luz no corredor.', [r'\bbandeiras? (da porta|de ferro|de vidro)'], 'fachada', 2),
 ('plano-centenarios', 'Plano dos Centenários', 'O grande plano de construção de escolas primárias do Estado Novo, lançado por volta de 1940. Quase todas as aldeias ganharam uma escola com o mesmo desenho, adaptado a cada região.', [r'plano dos centenarios|escolas? dos centenarios'], 'historia', 1),
 ('portas-separadas', 'Portas separadas', 'Muitas escolas antigas têm duas portas e duas salas, uma para os rapazes e outra para as raparigas, que não podiam estar na mesma aula.', [r'escolas? (masculina|feminina)'], 'historia', 1),
 ('sala-aula', 'Sala de aula', 'A sala com o estrado do professor, o quadro preto, o crucifixo e os retratos na parede, e as carteiras de madeira em filas.', [r'\bsalas? de aula'], 'historia', 1),
 ('janelas-altas', 'Janelas grandes', 'As escolas tinham janelas grandes e altas viradas a nascente ou a sul, para entrar muita luz nas carteiras sem os alunos se distraírem com a rua.', [], 'historia', 2),
 ('recreio', 'Recreio', 'O terreiro à volta da escola onde se brincava no intervalo, muitas vezes com uma árvore grande e um bebedouro.', [r'\brecreio'], 'historia', 1),
 ('sineta', 'Sineta', 'O pequeno sino da escola, ou da fábrica, que marcava a entrada e o fim das aulas.', [r'\bsinetas?\b'], 'historia', 1),
 ('cais', 'Cais', 'O passeio alto ao longo da linha, onde se espera e se entra no comboio. Também se diz plataforma ou gare.', [r'\bcais (de embarque|da estacao)|\bgares? (ferroviaria|da estacao)'], 'engenhos', 1),
 ('pala', 'Pala', 'A cobertura saliente que protege o cais da chuva, muitas vezes de ferro fundido e madeira recortada.', [r'\bpala (do cais|da estacao)'], 'engenhos', 2),
 ('bilheteira', 'Bilheteira', 'O guiché onde se compravam os bilhetes, com um postigo de vidro para o passageiro e o horário afixado ao lado.', [r'\bbilheteiras?\b'], 'engenhos', 1),
 ('relogio', 'Relógio', 'O relógio da estação, da câmara ou da torre, visto de longe. Nas estações acertava-se pela hora de Lisboa, para os comboios não chocarem.', [r'\brelogios? da (estacao|camara|fachada)'], 'engenhos', 1),
 ('carris', 'Carris', 'As barras de ferro onde rodam os comboios, assentes em travessas. Em Portugal a bitola, a distância entre carris, é larga, como em Espanha, e há linhas estreitas no Douro e no Vouga.', [r'\bcarris\b|\bbitola'], 'engenhos', 1),
 ('caixa-agua', 'Depósito de água', 'A torre com um tanque no alto, junto à linha, onde as locomotivas a vapor se enchiam de água.', [r'deposito de agua|caixa de agua|reservatorio de agua'], 'engenhos', 2),
 ('justica', 'Justiça', 'A figura de mulher com uma balança, uma espada e às vezes uma venda nos olhos: a justiça pesa as razões, castiga e não olha a quem.', [r'\bfigura da justica|\bjustica (de olhos vendados|com balanca)'], 'iconografia', 1),
 ('sala-audiencias', 'Sala de audiências', 'A sala onde se fazem os julgamentos. Nos tribunais do Estado Novo tem tapeçarias ou pinturas com cenas de justiça e de leis antigas.', [r'salas? de audiencias'], 'historia', 2),
 ('teia', 'Teia', 'A balaustrada de madeira que separa, na sala de audiências, o público dos juízes, advogados e réus.', [], 'historia', 3),
 ('estrado', 'Estrado', 'O soalho levantado onde ficam o juiz na sala de audiências, ou o professor na sala de aula, para ser visto e ouvido de todos.', [r'\bestrado\b'], 'historia', 2),
 ('boca-cena', 'Boca de cena', 'A grande moldura à frente do palco, muitas vezes dourada e com o brasão da terra ou uma pintura por cima.', [r'boca de cena'], 'popular', 2),
 ('pano-boca', 'Pano de boca', 'A cortina grande que fecha o palco entre os atos. Nos teatros antigos é pintada, com uma paisagem ou uma alegoria.', [r'pano de boca'], 'popular', 2),
 ('palco', 'Palco', 'O estrado onde os atores representam. Nos teatros antigos é inclinado para a plateia, para se ver melhor o fundo.', [r'\bpalco do teatro|\bpalcos? (inclinado|giratorio)'], 'popular', 1),
 ('fosso-orquestra', 'Fosso da orquestra', 'O espaço mais baixo à frente do palco onde tocam os músicos, sem tapar a vista.', [r'fosso (da|de) orquestra'], 'popular', 2),
 ('plateia', 'Plateia', 'A sala de baixo, com as cadeiras viradas para o palco.', [r'\bplateias?\b'], 'popular', 1),
 ('camarotes', 'Camarotes', 'Os pequenos compartimentos em andares à volta da sala, em forma de ferradura, onde as famílias viam o espetáculo e eram vistas.', [r'\bcamarotes?\b|\bfrisas\b'], 'popular', 1),
 ('lustre', 'Lustre', 'O grande candeeiro pendurado do teto, de cristal ou bronze, que dava luz à sala antes do espetáculo.', [r'\blustres?\b'], 'popular', 1),
 ('estrutura-ferro', 'Estrutura de ferro', 'Colunas e vigas de ferro fundido, feitas em fábrica e montadas no lugar, que permitiram no século XIX mercados, estações e pontes grandes e cheios de luz.', [r'ferro fundido|estrutura (metalica|em ferro|de ferro)'], 'engenhos', 1),
 ('lanternim', 'Lanternim', 'O telhado mais alto, por cima do telhado principal, com aberturas dos lados que deixam sair o ar quente e entrar a luz.', [r'\blanternim'], 'engenhos', 2),
 ('bancas', 'Bancas', 'As mesas de pedra ou de madeira onde se vende o peixe, a fruta e a hortaliça, cada uma com o seu dono.', [r'\bbancas?\b'], 'popular', 1),
 ('alameda', 'Alameda', 'Um caminho largo com árvores alinhadas de cada lado, que dá sombra e leva o olhar até um chafariz, uma estátua ou uma igreja.', [r'\balamedas?\b'], 'natureza', 1),
 ('buxo', 'Buxo', 'Arbusto de folha pequena e sempre verde, aparado em sebes baixas e desenhos geométricos nos canteiros dos jardins antigos.', [r'\bbuxo'], 'natureza', 1),
 ('lago', 'Lago', 'O tanque do jardim, com repuxo, peixes ou cisnes, muitas vezes no cruzamento das alamedas.', [r'\blagos? (do jardim|ornamenta)'], 'natureza', 1),
 ('estatua', 'Estátua', 'Figura esculpida de corpo inteiro, num pedestal, que lembra uma pessoa ou uma ideia.', [r'\bestatuas?\b'], 'fachada', 1),
 ('arvore-notavel', 'Árvore notável', 'Uma árvore classificada pelo Estado pela idade, pelo tamanho ou pela história. Tem placa e não pode ser cortada.', [r'arvores? (notave(l|is)|classificadas?|monumenta(l|is))'], 'natureza', 1),
 ('painel-rocha', 'Painel', 'A superfície lisa da rocha onde estão as gravuras. Os artistas escolhiam rochas viradas para o rio ou para o nascer do sol.', [r'\bpaineis? (gravados?|rupestres?)'], 'arqueologia', 2),
 ('picotado', 'Picotado', 'Gravura feita a bater na rocha com uma pedra dura, ponto a ponto, até desenhar a figura.', [r'\bpicotad'], 'arqueologia', 2),
 ('inciso', 'Traço inciso', 'Gravura riscada na rocha com uma ponta de pedra, fina como um fio. No Côa só se vê com luz rasante.', [r'\bincis(o|oes|ao)\b|filiforme'], 'arqueologia', 3),
 ('covinhas', 'Covinhas', 'Pequenas covas redondas gravadas na rocha, sozinhas ou em grupos e ligadas por sulcos. Ninguém sabe ao certo para que serviam.', [r'\bcovinhas?\b|\bfossetes?\b'], 'arqueologia', 2),
 ('sobreposicao', 'Sobreposição', 'Figuras gravadas por cima de outras mais antigas. Ajudam a saber o que veio primeiro.', [r'\bsobreposi'], 'arqueologia', 3),
 ('figura-animal', 'Auroque, cabra e cavalo', 'Os animais mais gravados no Paleolítico, como no Vale do Côa: o auroque, o boi selvagem que já desapareceu, a cabra-montês e o cavalo.', [r'\bauroques?\b'], 'arqueologia', 1),
 ('escadorio', 'Escadório', 'Uma escadaria monumental que sobe a encosta em lanços e patamares até ao santuário. Subir era já uma oração, e muitos subiam de joelhos.', [r'\bescadorios?\b'], 'igreja', 1),
 ('patamar', 'Patamar', 'O espaço plano entre dois lanços de escada, onde se descansa. Nos escadórios tem capelas, fontes e estátuas.', [r'\bpatamar'], 'igreja', 1),
 ('terreiro', 'Terreiro', 'O largo de terra ou de pedra em frente a uma igreja ou santuário, onde se faz o arraial da festa.', [r'\bterreiro (do santuario|da igreja|da festa)'], 'popular', 1),
 ('casa-romeiros', 'Casa dos romeiros', 'Casas compridas ao lado dos santuários onde dormiam os peregrinos que vinham de longe para a romaria.', [r'casas? dos? (romeiros|peregrinos|novenas)'], 'igreja', 2),
 ('portaria', 'Portaria', 'A entrada do convento, com a roda onde se passavam coisas para dentro sem ver quem estava do outro lado, e o locutório para falar com os de fora.', [r'\bportaria do (convento|mosteiro)'], 'claustro', 2),
 ('cozinha-conventual', 'Cozinha', 'A cozinha do convento, com uma grande chaminé. Foi nas cozinhas dos conventos que nasceram muitos doces de ovos portugueses.', [r'cozinhas? (do|dos|conventua)'], 'claustro', 1),
 ('celas', 'Celas', 'Os quartos pequenos dos frades e das freiras, com uma cama, uma mesa e uma janela. Ficavam no dormitório, no andar de cima.', [r'\bcelas\b'], 'claustro', 1),
 ('cerca-conventual', 'Cerca do convento', 'O terreno murado à volta do convento, com horta, pomar, poços e às vezes uma mata, que dava de comer à comunidade.', [r'cerca (do convento|conventual|do mosteiro)'], 'claustro', 2),
]

E += [
 ('casa', 'Ler uma casa antiga da vila', 'Já sei ler uma casa antiga',
  'As casas das vilas e cidades dos séculos XVIII e XIX têm sempre as mesmas peças: cantaria à volta dos vãos, cunhais, varandas de ferro e, muitas, azulejo na fachada.',
  r'\b(casas?|edificios?|predios?|moradias?|habitac)', ['beiral', 'platibanda', 'trapeira', 'sacada', 'janela-guilhotina', 'azulejo', 'cantaria', 'bandeira', 'cunhal']),
 ('escola', 'Ler uma escola primária antiga', 'Já sei ler uma escola',
  'Há escolas primárias antigas em quase todas as freguesias: as Conde de Ferreira, do século XIX, e as do Plano dos Centenários, do Estado Novo. Muitas fecharam e são hoje sedes de associações.',
  r'\bescola|\bedificio escolar', ['plano-centenarios', 'portas-separadas', 'sala-aula', 'janelas-altas', 'recreio', 'sineta']),
 ('estacao', 'Ler uma estação de comboio', 'Já sei ler uma estação',
  'As estações de comboio são das construções mais bonitas do país, muitas com painéis de azulejo sobre a terra e a região. Algumas linhas fecharam e as estações ficaram à espera.',
  r'\b(estac(ao|oes) (ferroviaria|de caminhos? de ferro|da cp|de comboios?)|apeadeiros?)\b', ['cais', 'pala', 'bilheteira', 'azulejo', 'relogio', 'carris', 'caixa-agua']),
 ('tribunal', 'Ler um tribunal', 'Já sei ler um tribunal',
  'Os tribunais das sedes de concelho, quase todos do Estado Novo, são parecidos de propósito: escadaria, colunas e a figura da Justiça, para impor respeito a quem entra.',
  r'\b(tribuna(l|is)|palacios? da justica)\b', ['justica', 'frontao', 'coluna', 'escadaria', 'sala-audiencias', 'teia', 'estrado']),
 ('teatro', 'Ler um teatro', 'Já sei ler um teatro',
  'Os teatros à italiana têm a sala em ferradura, com camarotes em andares, para todos verem o palco e se verem uns aos outros. Muitas vilas tiveram o seu, a partir do século XIX.',
  r'\b(teatros?|cine-?teatros?|coliseus?)\b', ['boca-cena', 'pano-boca', 'palco', 'fosso-orquestra', 'plateia', 'camarotes', 'lustre']),
 ('mercado', 'Ler um mercado', 'Já sei ler um mercado',
  'Os mercados municipais nasceram no século XIX para tirar a venda da rua e pôr ordem e limpeza. Os mais antigos são de ferro e vidro, os do século XX de betão com azulejo.',
  r'\bmercados?\b', ['estrutura-ferro', 'lanternim', 'bancas', 'azulejo', 'gradeamento', 'relogio']),
 ('jardim', 'Ler um jardim histórico', 'Já sei ler um jardim',
  'Os jardins públicos do século XIX eram o passeio de domingo: alamedas, lagos, canteiros de buxo, estátuas, árvores de outros continentes e o coreto para a banda.',
  r'\b(jardi(m|ns)|parques?|passeio publico|matas?)\b', ['alameda', 'buxo', 'lago', 'coreto', 'estatua', 'arvore-notavel', 'gradeamento']),
 ('rupestre', 'Ler uma rocha gravada', 'Já sei ler gravuras',
  'Há rochas gravadas por todo o país, do Paleolítico do Côa às covinhas e figuras da Idade do Bronze. Veem-se melhor de manhã cedo ou ao fim da tarde, com a luz de lado.',
  r'\b(arte rupestre|gravuras?|rochas? gravadas?|petroglifos?|insculturas?)\b', ['painel-rocha', 'picotado', 'inciso', 'covinhas', 'sobreposicao', 'figura-animal']),
 ('capela', 'Ler uma capela de aldeia', 'Já sei ler uma capela',
  'A capela é a igreja pequena de um lugar ou de uma família. Quase todas têm um alpendre para os romeiros se abrigarem, uma sineira e o santo da festa por cima da porta.',
  r'\b(capelas?|ermidas?)\b', ['adro', 'alpendre', 'portal', 'nicho', 'sineira', 'remate', 'fresta', 'cunhal']),
 ('santuario', 'Ler um santuário de escadório', 'Já sei ler um santuário',
  'Os grandes santuários do Norte põem a igreja no alto e uma escadaria monumental a subir até ela, com capelas da Via Sacra e fontes nos patamares. Subir é parte da visita.',
  r'\b(santuarios?|escadorios?|bom jesus)\b', ['escadorio', 'patamar', 'via-sacra', 'chafariz', 'terreiro', 'torre-sineira', 'casa-romeiros', 'ex-voto']),
 ('convento', 'Ler um convento', 'Já sei ler um convento',
  'Um convento é uma pequena cidade fechada: igreja, claustro no meio e, à volta dele, as salas onde se rezava, comia, dormia e trabalhava, com a horta murada atrás.',
  r'\b(conventos?|mosteiros?|recolhimentos?)\b', ['convento', 'claustro', 'portaria', 'refeitorio', 'cozinha-conventual', 'celas', 'sala-capitulo', 'cerca-conventual']),
]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    asf = pathlib.Path(sys.argv[1])
    fn = asf / 'comum' / 'notas_genericas.json'
    fe = asf / 'comum' / 'esquemas.json'
    N = json.load(open(fn, encoding='utf-8'))
    S = json.load(open(fe, encoding='utf-8'))
    pos = {n['id']: i for i, n in enumerate(N['notas'])}
    novas = 0
    for wid, tit, txt, termos, grupo, nivel in W:
        nota = {'id': 'glossario-' + wid, 'familia': 'glossario', 'titulo': tit, 'texto': txt, 'sabias': '',
                'regras': {'termos': termos}, 'prioridade': 0, 'estado': 'escrito', 'autor': 'De Caminho', 'data': HOJE,
                'grupo': grupo, 'nivel': nivel}
        if nota['id'] in pos:
            N['notas'][pos[nota['id']]] = nota
        else:
            N['notas'].append(nota); novas += 1
    ids = {n['id'] for n in N['notas'] if n['familia'] == 'glossario'}
    velhos = {e['id']: e for e in S['esquemas']}
    for eid, tit, car, frase, apl, els in E:
        els = ['glossario-' + x for x in els]
        falta = [x for x in els if x not in ids]
        assert not falta, (eid, falta)
        velhos[eid] = {'id': eid, 'titulo': tit, 'carimbo': car, 'frase': frase, 'aplica': apl, 'elementos': els,
                       'fotos': velhos.get(eid, {}).get('fotos', [])}
    S['esquemas'] = list(velhos.values())
    for e in S['esquemas']:
        e.setdefault('fotos', [])
    # campo «esquema» de cada palavra: em que esquemas entra
    em = {}
    for e in S['esquemas']:
        for x in e['elementos']:
            em.setdefault(x, []).append(e['id'])
    for n in N['notas']:
        if n['familia'] == 'glossario':
            if n['id'] in em:
                n['esquema'] = em[n['id']]
            else:
                n.pop('esquema', None)
    S['versao'] = 2
    S['descricao'] = ('Esquemas «Ler um monumento» do De Caminho: as partes de 43 tipos de monumento (igreja, castelo, ponte, '
                      'chafariz, farol, moinho, castro, villa romana…), ligadas às palavras do glossário (família glossario de '
                      'comum/notas_genericas.json); «fotos» são fotografias reais com os números por cima. Também as linhas do tempo '
                      'de monumentos e as abreviaturas do jogo «Ler uma pedra». Texto próprio, licença CC BY 4.0. Formato em '
                      'docs/decaminho/ler-um-monumento.md.')
    S['linhas'] = [{'id': i, 'nome': n, 'aplica': a, 'factos': [{'ano': y, 'texto': t} for y, t in f]} for i, n, a, f in LINHAS]
    S['pedra'] = [{'sigla': s, 'latim': l, 'texto': t} for s, l, t in PEDRA]
    # mesmo formato do ficheiro: cabeçalho indentado, uma nota por linha
    cab = json.dumps({k: v for k, v in N.items() if k != 'notas'}, ensure_ascii=False, indent=1)
    linhas = ',\n'.join(json.dumps(n, ensure_ascii=False, separators=(',', ':')) for n in N['notas'])
    open(fn, 'w', encoding='utf-8').write(cab[:-2] + ',\n "notas":[\n' + linhas + '\n]}\n')
    json.dump(S, open(fe, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(fe, 'a').write('\n')
    print(f'{novas} palavras novas ({len(ids)} no glossário), {len(S["esquemas"])} esquemas, {len(LINHAS)} linhas do tempo, {len(PEDRA)} abreviaturas.')


if __name__ == '__main__':
    main()
