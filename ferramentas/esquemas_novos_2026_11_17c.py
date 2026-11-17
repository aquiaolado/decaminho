#!/usr/bin/env python3
"""Lote G dos esquemas «Ler um monumento» (17 nov 2026, «avança», Paulo): os tipos mais comuns que ainda ficavam sem esquema
depois dos lotes D–F: hospital antigo, posto da Guarda Fiscal, atalaia, mina, gruta, árvore notável, menir e cromeleque.

Junta-se aos lotes A–F (esquemas_novos_2026_11_17.py e …_17b.py) e corre o mesmo main(). Correr a partir de um comum/ limpo:
python3 ferramentas/esquemas_novos_2026_11_17c.py ../asfeiras
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import esquemas_novos_2026_11_17b  # noqa: E402,F401  (junta os lotes D–F)
import esquemas_novos_2026_11_17 as A  # noqa: E402

W = [
 # hospital antigo
 ('enfermaria', 'Enfermaria', 'A sala comprida das camas, nos hospitais antigos: os doentes ficavam alinhados dos dois lados e, ao fundo, havia um altar para todos poderem ouvir missa sem se levantarem.', [r'\benfermarias?\b'], 'historia', 1),
 ('botica', 'Botica', 'A farmácia antiga, com potes de faiança alinhados nas prateleiras, balanças e almofarizes. Muitos hospitais e conventos tinham a sua.', [r'\bboticas?\b|\bboticario'], 'historia', 1),
 ('roda-expostos', 'Roda dos expostos', 'Um cilindro de madeira que girava na parede: de fora punha-se um bebé que não se podia criar, rodava-se, e do lado de dentro alguém o recolhia sem ver quem o deixou. Acabou em 1867.', [r'roda dos (expostos|enjeitados)'], 'historia', 1),
 # guarda fiscal
 ('caserna', 'Caserna', 'A casa onde vivem e dormem os soldados ou os guardas de um posto, com a cozinha e a camarata.', [r'\bcasernas?\b'], 'castelo', 1),
 ('marco-fronteira', 'Marco de fronteira', 'Uma pedra numerada que marca a linha entre Portugal e Espanha. De um lado tem um P, do outro um E, e os números seguem ao longo da raia.', [r'marcos? (de fronteira|fronteiri)'], 'historia', 1),
 ('carreiro', 'Carreiro do contrabando', 'O caminho estreito, por montes e rios, por onde passava o contrabando de café, de volfrâmio ou de gado. Os guardas conheciam-nos tão bem como os contrabandistas.', [r'\bcontraband'], 'historia', 1),
 # atalaia
 ('porta-alta', 'Porta alta', 'Nas torres de vigia a porta ficava a meia altura e só se chegava lá por uma escada de mão, que se puxava para dentro em caso de ataque.', [], 'castelo', 2),
 ('fogo-sinal', 'Fogo de sinal', 'De noite uma fogueira, de dia fumo: as atalaias e os fachos passavam o aviso de torre em torre, mais depressa do que qualquer cavalo.', [r'\bfachos?\b|\balmenaras?\b'], 'castelo', 1),
 # mina
 ('castelete', 'Castelete', 'A torre de ferro ou madeira por cima do poço da mina, com a roda que fazia subir e descer a jaula com os mineiros e o minério.', [r'\bcasteletes?\b'], 'engenhos', 1),
 ('poco-mina', 'Poço', 'O buraco vertical que desce até às galerias da mina, às vezes com centenas de metros.', [r'pocos? (de mina|mestre)'], 'engenhos', 1),
 ('galeria-mina', 'Galeria', 'O túnel escavado na rocha, seguindo o filão, com carris no chão e escoras de madeira no teto.', [], 'engenhos', 1),
 ('escombreira', 'Escombreira', 'O monte de pedra e terra que sobra da mina, muitas vezes de cores estranhas, ferrugem ou cinzento.', [r'\bescombreiras?\b'], 'engenhos', 1),
 ('vagoneta', 'Vagoneta', 'O pequeno carro de ferro sobre carris que levava o minério pelas galerias até ao poço.', [r'\bvagonetas?\b'], 'engenhos', 1),
 ('lavaria', 'Lavaria', 'O edifício onde se partia e lavava o minério para separar o metal da pedra.', [r'\blavarias?\b'], 'engenhos', 2),
 # gruta
 ('sala-gruta', 'Sala', 'Numa gruta, um espaço largo onde a galeria se abre, às vezes do tamanho de uma igreja.', [], 'natureza', 1),
 ('coluna-gruta', 'Coluna', 'Quando a estalactite que desce e a estalagmite que sobe se tocam, fazem uma coluna. Leva milhares de anos.', [], 'natureza', 1),
 ('rio-subterraneo', 'Rio subterrâneo', 'A água da chuva entra pelo calcário, abre as grutas e corre lá dentro, para sair mais abaixo numa nascente ou olho de água.', [r'rios? subterrane'], 'natureza', 1),
 ('morcegos', 'Morcegos', 'As grutas são casa de morcegos, que comem milhares de insetos por noite. São protegidos: entra-se em silêncio e sem luz forte.', [r'\bmorcegos?\b'], 'natureza', 1),
 # arvore
 ('copa', 'Copa', 'A parte de cima da árvore, com os ramos e as folhas. Mede-se de ponta a ponta para saber a sua largura.', [], 'natureza', 1),
 ('tronco-arvore', 'Tronco', 'O corpo da árvore. Os mais velhos ficam ocos por dentro e continuam vivos, porque a vida está na camada de fora, debaixo da casca.', [], 'natureza', 1),
 ('pap', 'Perímetro à altura do peito', 'A medida que se usa para comparar árvores: a volta do tronco a 1,30 m do chão. Às vezes são precisos vários braços dados para a abraçar.', [], 'natureza', 2),
 ('raizes', 'Raízes', 'Debaixo da terra, as raízes chegam a ocupar tanto espaço como a copa. Pisar à volta da árvore faz-lhe mal.', [], 'natureza', 1),
 ('aneis', 'Anéis', 'Cada ano a árvore faz um anel novo no tronco: contá-los num toro cortado diz a idade, e os anéis largos são anos de chuva.', [], 'natureza', 1),
 # menir e cromeleque
 ('serpentiforme', 'Serpentiforme', 'Uma linha ondulada gravada na pedra, como uma cobra. Aparece em menires e antas e pode ter a ver com a água e a fertilidade.', [r'serpentiforme'], 'arqueologia', 2),
 ('baculo', 'Báculo', 'Um bastão de ponta enrolada gravado em menires e placas de xisto: um sinal de poder, como o cajado de um chefe.', [r'\bbaculos?\b'], 'arqueologia', 2),
 ('calcos', 'Calços', 'As pedras mais pequenas enterradas à volta da base para manter o menir de pé. Muitos caíram quando os calços se soltaram.', [], 'arqueologia', 2),
 ('alinhamento', 'Alinhamento', 'Menires postos em fila ou em curva, apontados a um sítio no horizonte por onde o sol ou a lua nascem num dia certo do ano.', [r'alinhamentos? megalitic'], 'arqueologia', 2),
 ('recinto', 'Recinto', 'O espaço no meio do cromeleque, rodeado de menires. Seria um lugar de encontro e de cerimónias, há mais de 6000 anos.', [r'recintos? megalitic'], 'arqueologia', 1),
 ('nascer-sol', 'Nascer do sol', 'Muitos cromeleques estão virados para onde o sol nasce nos equinócios ou no solstício: um calendário de pedra para saber quando semear.', [r'\bequinoci|\bsolstici'], 'arqueologia', 1),
]

E = [
 ('hospital', 'Ler um hospital antigo', 'Já sei ler um hospital antigo',
  'Os hospitais antigos, quase sempre das Misericórdias, eram casas de caridade: a enfermaria com o altar ao fundo, a botica, o claustro e a roda onde se deixavam os bebés.',
  r'\bhospita(l|is)\b(?! public)|\bgafarias?\b|leprosaria|\balbergarias?\b|\bhospicios?\b|sanatorio|dispensario',
  ['portaria', 'roda-expostos', 'enfermaria', 'altar', 'botica', 'claustro']),
 ('guarda-fiscal', 'Ler um posto da Guarda Fiscal', 'Já sei ler um posto da Guarda Fiscal',
  'Ao longo da raia e da costa, os postos da Guarda Fiscal vigiavam o contrabando. Muitos estão hoje vazios ou passaram a casas de turismo, mas o desenho é sempre o mesmo.',
  r'guarda fiscal|postos? fisca(l|is)|\balfandegas?\b|\baduanas?\b',
  ['caserna', 'brasao', 'mastro', 'guarita', 'marco-fronteira', 'carreiro']),
 ('atalaia', 'Ler uma atalaia', 'Já sei ler uma atalaia',
  'Uma atalaia é uma torre de vigia num alto, com vista larga: da costa, contra os piratas, ou da raia. Passava os avisos de torre em torre, com fogo e fumo.',
  r'(^|\| )(atalaias?|fachos?)\b|torres?[- ](atalaia|de vigia)|\balmenaras?\b|casa do facho',
  ['atalaia', 'alambor', 'porta-alta', 'seteira', 'ameias', 'fogo-sinal']),
 ('mina', 'Ler uma mina antiga', 'Já sei ler uma mina',
  'Volfrâmio, estanho, cobre, ouro, carvão: Portugal teve centenas de minas. À superfície ficam o castelete sobre o poço, a lavaria, as escombreiras e as casas dos mineiros.',
  r'\bminas?\b(?! de agua| d.agua)|\bmineir[oa]s?\b|couto mineiro|\blavarias?\b|volframio',
  ['castelete', 'poco-mina', 'galeria-mina', 'vagoneta', 'casa-maquinas', 'lavaria', 'escombreira']),
 ('gruta', 'Ler uma gruta', 'Já sei ler uma gruta',
  'As grutas abrem-se no calcário, com a água que o vai dissolvendo durante milhões de anos. Lá dentro há salas, rios e formas de pedra que crescem um centímetro por século.',
  r'\bgrutas?\b|\bcavernas?\b|\balgar(es)?\b',
  ['carsico', 'algar', 'sala-gruta', 'estalactite', 'coluna-gruta', 'rio-subterraneo', 'morcegos']),
 ('arvore', 'Ler uma árvore notável', 'Já sei ler uma árvore notável',
  'Há árvores classificadas como monumentos, pela idade, pelo tamanho ou pela história: oliveiras milenares, sobreiros, plátanos e castanheiros. Mede-se, conta-se e não se pisa.',
  r'arvores? (notave|classificad|monumenta|de interesse)|\b(oliveira|sobreiro|castanheiro|carvalho|teixo|dragoeiro|platano|cedro|azinheira)s? (milenar|monumental|centenari)',
  ['arvore-notavel', 'copa', 'tronco-arvore', 'pap', 'raizes', 'aneis']),
 ('menir', 'Ler um menir', 'Já sei ler um menir',
  'Um menir é uma pedra grande posta de pé há mais de 6000 anos. Uns estão sozinhos, outros em filas ou em círculo, e alguns têm sinais gravados.',
  r'\bmenir(es)?\b|\bpedras? (talhas|alcadas|fincadas)\b|\bbetilos?\b',
  ['menir', 'covinhas', 'serpentiforme', 'baculo', 'calcos', 'granito', 'alinhamento']),
 ('cromeleque', 'Ler um cromeleque', 'Já sei ler um cromeleque',
  'Um cromeleque é um círculo ou uma oval de menires. O dos Almendres, perto de Évora, é dos maiores e mais antigos da Europa, mais velho do que Stonehenge.',
  r'cromeleques?|recintos? megalitic|\balmendres\b',
  ['cromeleque', 'menir', 'recinto', 'alinhamento', 'nascer-sol', 'covinhas']),
]

A.W += W
A.E += E

if __name__ == '__main__':
    A.main()
