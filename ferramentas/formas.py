#!/usr/bin/env python3
"""Famílias de formas de «Ler um monumento» (fase 2, 19 nov 2026).

Gera o formas.js do site: FORMAS = [{id, n (nome), t (frase), v (viewBox), c: [variantes]}]
cada variante: {id, n, s (subtítulo), ep (época), t (o que é), ver (onde se vê), pal (palavra do glossário ou None),
               re (expressão que encontra a forma numa descrição), d (desenho SVG), k (construção, só nos arcos)}

A ordem das famílias segue a contagem de termos nos livros (/mnt/project-files/propostas/esquemas-termos-fontes.md):
remates e coberturas, torres, portais e frontões, arcos, plantas, abóbadas, janelas, azulejo;
depois (19 nov 2026, tarde) colunas e capitéis, cruzeiros e pelourinhos, motivos manuelinos.
Desenhos e textos próprios do De Caminho (CC BY 4.0). Cores dos materiais: var(--m-…), as mesmas dos esquemas (ler.js).
O código da página (prancha, ficha, jogo «Que forma é esta?») está em ferramentas/formas_ui.js e vai junto no formas.js.

Correr:  python3 ferramentas/formas.py   (depois: python3 ferramentas/versao_locais.py)
"""
import json, math, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz / 'ferramentas'))
from esquemas_cor import R, P, T, C, E, juntas, cantaria, frange  # noqa: E402


def g(x):
    return f'{x:.1f}'.rstrip('0').rstrip('.')


def pts(lst):
    return ' '.join(f'{g(x)} {g(y)}' for x, y in lst)


def poly(lst, cor, ln=True, extra=''):
    return P('M' + pts(lst) + 'Z', cor, ln, extra)


def polig(cx, cy, r, n, rot=-90):
    return [(cx + r * math.cos(math.radians(rot + i * 360 / n)), cy + r * math.sin(math.radians(rot + i * 360 / n))) for i in range(n)]


CHAO = 112
V1 = '0 0 120 120'


def ceu(v=V1, chao=CHAO):
    x, y, w, h = map(float, v.split())
    return (R(x, y, w, chao - y, 'ceu1', False) + R(x, chao, w, y + h - chao, 'chao', False))


def parede(x=0, y=0, w=120, h=120, cor='cal'):
    return R(x, y, w, h, cor, False)


# ================================================================ 1. remates e coberturas
def remate_base(y=78):
    """muro de cantaria com cornija simples, onde assenta o remate"""
    return R(0, y, 120, CHAO - y, 'cal', False) + R(0, y - 4, 120, 5, 'gra') + R(-2, y - 7, 124, 3.5, 'gra')


def pinaculo_g(x, base, h, w):
    s = R(x - w / 2, base - h * .28, w, h * .28, 'gra')
    s += poly([(x - w / 2 + 1, base - h * .28), (x, base - h), (x + w / 2 - 1, base - h * .28)], 'gra')
    for i in range(4):  # folhas (cogulhos)
        yy = base - h * .28 - (h * .62) * (i + 1) / 5
        dx = (w / 2 - 1) * (1 - (i + 1) / 5)
        s += C(x - dx, yy, 1.6, 'gra2', False) + C(x + dx, yy, 1.6, 'gra2', False)
    s += C(x, base - h - 2.5, 2.6, 'gra')
    return s


REMATES = [
    dict(id='pinaculo', n='Pináculo', s='agulha de pedra', pal='glossario-pinaculo', re=r'pinacul',
         ep='Gótico e manuelino (séc. XIV–XVI); volta no barroco.',
         t='Pequena torre em bico, com folhas de pedra a subir pelas arestas. Remata contrafortes, cantos e empenas e faz o edifício parecer mais alto.',
         ver='O Mosteiro da Batalha está coberto deles.',
         d=lambda: ceu() + remate_base(86) + ''.join(pinaculo_g(x, 79, h, w) for x, h, w in ((22, 46, 12), (60, 66, 15), (98, 46, 12)))),
    dict(id='corucheu', n='Coruchéu', s='bico alto de uma torre', pal='glossario-corucheu', re=r'coruch',
         ep='Desde o gótico; muito no séc. XVI–XVIII.',
         t='O telhado em bico, de pirâmide ou de cone, que acaba uma torre. Pode ser de pedra, de telha ou forrado a azulejo.',
         ver='A torre da Sé do Funchal tem um coruchéu forrado a azulejo.',
         d=lambda: ceu() + cantaria(38, 62, 44, 50, 9) + R(34, 58, 52, 5, 'gra') + poly([(36, 58), (60, 10), (84, 58)], 'telha')
         + T('M60 10L48 58M60 10L72 58', 'gra2', .7) + R(44, 70, 10, 16, 'vidro') + R(66, 70, 10, 16, 'vidro') + T('M60 10V3M57 6H63', 'ferro', 1.4)),
    dict(id='fogareu', n='Fogaréu', s='vaso com chama', pal='glossario-fogareu', re=r'fogareu',
         ep='Barroco (séc. XVII–XVIII).',
         t='Remate de pedra em forma de vaso ou urna, de onde sai uma chama esculpida. Diz «luz» e «fé ardente», e enfeita frontarias, portões e escadarias.',
         ver='No alto das frontarias e dos portões dos solares e igrejas barrocas, sobretudo no Norte.',
         d=lambda: ceu() + remate_base(86) + ''.join(R(x - 7, 72, 14, 7, 'gra') + P(f'M{x - 9} 72q-2 -14 6 -18h6q8 4 6 18Z', 'gra')
                                                     + R(x - 4, 52, 8, 3, 'gra2') + P(f'M{x} 52c-7 -6 -2 -12 0 -20c2 8 7 14 0 20Z', 'ouro')
                                                     for x in (30, 90))),
    dict(id='cornija', n='Cornija', s='moldura que sai da parede', pal='glossario-cornija', re=r'cornija',
         ep='Desde os romanos; em quase todos os estilos.',
         t='A faixa de pedra saliente no alto da parede, feita de molduras que avançam umas sobre as outras. Afasta a água da chuva da fachada e marca onde a parede acaba.',
         ver='Em quase todas as igrejas e casas nobres; olha para o perfil, de lado.',
         d=lambda: ceu() + R(0, 70, 120, 42, 'cal', False) + R(-2, 60, 124, 4, 'gra') + R(-4, 54, 128, 6, 'gra') + R(-6, 50, 132, 4, 'gra2')
         + R(0, 64, 120, 6, 'gra') + ''.join(R(x, 64, 4, 6, 'gra2', False) for x in range(4, 120, 9))
         + P('M86 112V70h10v-6h4v-4h4v-6h4v-4h12V112Z', 'gra', True, 'opacity=".55"')),
    dict(id='platibanda', n='Platibanda', s='muro que esconde o telhado', pal='glossario-platibanda', re=r'platiband',
         ep='Sobretudo séc. XIX e início do XX.',
         t='Um muro baixo e liso por cima da cornija, que esconde o telhado e faz a fachada acabar numa linha direita. Muitas vezes tem urnas, balaústres ou o ano da obra ao centro.',
         ver='Nas casas e prédios do séc. XIX das vilas e cidades.',
         d=lambda: ceu() + poly([(8, 66), (60, 40), (112, 66)], 'telha', True, 'opacity=".55"') + R(0, 66, 120, 46, 'cal', False) + R(0, 62, 120, 5, 'gra')
         + R(0, 44, 120, 18, 'cal') + R(46, 36, 28, 26, 'cal') + T('M50 47h20', 'gra2', .8) + P('M60 30c-4 0-4 6 0 6c4 0 4-6 0-6Z', 'gra')
         + R(16, 76, 14, 24, 'vidro') + R(53, 76, 14, 24, 'vidro') + R(90, 76, 14, 24, 'vidro')),
    dict(id='beiral', n='Beiral', s='telhas que saem da parede', pal='glossario-beiral', re=r'beira(l|is)\b',
         ep='Popular, de todas as épocas.',
         t='As fiadas de telhas que avançam sobre a parede para a chuva cair longe. O beiral duplo ou triplo, com duas ou três filas de telhas encaixadas em argamassa, mostrava o estatuto da casa.',
         ver='Nas casas de vila do Alentejo, do Algarve e de Lisboa antiga.',
         d=lambda: ceu() + poly([(4, 54), (60, 26), (116, 54)], 'telha') + R(10, 66, 100, 46, 'cal', False)
         + ''.join(''.join(P(f'M{x} {y}a3.6 3.6 0 0 1 7.2 0Z', 'telha') for x in frange(4 + k * 3.6, 116 - k * 3.6, 7.2)) + R(4 + k * 3, y, 112 - k * 6, 3.4, 'cal')
                   for k, y in enumerate((56, 61.5, 67)))
         + R(48, 82, 22, 30, 'mad') + R(20, 78, 14, 16, 'vidro') + R(86, 78, 14, 16, 'vidro')),
    dict(id='ameias', n='Ameias', s='dentes no alto da muralha', pal='glossario-ameias', re=r'\bameia',
         ep='Castelos e cercas (séc. X–XVI); depois só decorativas.',
         t='Os blocos (merlões) e os vãos que alternam no alto de uma muralha. O defensor escondia-se atrás do merlão e atirava pelo vão.',
         ver='O Castelo de Guimarães e quase todos os castelos medievais.',
         d=lambda: ceu() + cantaria(0, 62, 120, 50, 9) + ''.join(cantaria(x, 42, 16, 21, 7) for x in range(2, 120, 24))
         + P('M30 82v-10a3 3 0 0 1 6 0v10Z', 'poche', False) + P('M84 82v-10a3 3 0 0 1 6 0v10Z', 'poche', False)),
    dict(id='balaustrada', n='Balaustrada', s='fila de balaústres', pal='glossario-balaustrada', re=r'balaust',
         ep='Do Renascimento em diante; muito no barroco.',
         t='Um parapeito feito de pequenas colunas bojudas, os balaústres, entre um corrimão e uma base. Remata terraços, coros, escadas e torres.',
         ver='Nos terraços dos palácios e nas torres das igrejas barrocas.',
         d=lambda: ceu() + R(0, 80, 120, 32, 'cal', False) + R(-2, 74, 124, 6, 'gra') + R(-2, 46, 124, 6, 'gra')
         + ''.join(P(f'M{x - 3} 74h6q-1 -4 -1 -7q4 -4 0 -10q-1 -3 1 -5h-6q2 2 1 5q-4 6 0 10q0 3 -1 7Z', 'gra') for x in range(8, 120, 10))
         + R(-2, 42, 124, 4, 'gra2') + ''.join(R(x, 36, 8, 10, 'gra') + C(x + 4, 33, 3, 'gra') for x in (0, 56, 112))),
]

# ================================================================ 2. torres
def torre_corpo(x, w, top, cor='cal'):
    return R(x, top, w, CHAO - top, cor) + R(x - 2, top - 3, w + 4, 4, 'gra')


def ventana(cx, y, w=10, h=16, sino=True):
    s = P(f'M{cx - w / 2} {y + h}V{y + w / 2}a{w / 2} {w / 2} 0 0 1 {w} 0V{y + h}Z', 'poche')
    if sino:
        s += P(f'M{cx - 3.5} {y + h - 3}q0 -8 3.5 -8q3.5 0 3.5 8Z', 'bronze', False)
    return s


TORRES = [
    dict(id='sineira', n='Sineira de parede', s='os sinos num muro', pal='glossario-sineira', re=r'sineira|campanario',
         ep='Popular, de todas as épocas; muito em capelas e ermidas.',
         t='Em vez de uma torre, um muro levantado sobre a fachada ou ao lado, aberto em um ou dois arcos onde ficam os sinos. É a solução barata das capelas e igrejas pequenas.',
         ver='Em capelas e igrejas rurais por todo o país.',
         d=lambda: ceu() + poly([(20, 70), (60, 46), (100, 70), (100, 112), (20, 112)], 'cal') + R(16, 68, 88, 3, 'gra')
         + poly([(42, 46), (78, 46), (78, 20), (70, 14), (60, 10), (50, 14), (42, 20)], 'cal') + ventana(51, 22, 10, 18) + ventana(69, 22, 10, 18)
         + T('M60 10V2M57 5H63', 'gra2', 1.4) + P('M52 112V88a8 8 0 0 1 16 0V112Z', 'mad')),
    dict(id='torre-corucheu', n='Torre com coruchéu', s='acaba em bico', pal='glossario-torre-sineira', re=r'torre sineira',
         ep='Gótico e depois, até ao séc. XVIII.',
         t='A torre sineira que acaba num coruchéu de pirâmide ou de cone. As ventanas (os vãos dos sinos) ficam no último andar, por baixo do bico.',
         ver='Muitas matrizes; o bico pode ser de pedra ou de azulejo.',
         d=lambda: ceu() + torre_corpo(44, 32, 40) + juntas(44, 40, 32, 72, 10) + ventana(60, 44, 12, 18)
         + poly([(42, 37), (60, 4), (78, 37)], 'gra') + ''.join(C(x, 37, 2.4, 'gra') for x in (43, 77))),
    dict(id='torre-cupula', n='Torre com cúpula', s='acaba em meia-laranja', pal='glossario-cupula', re=r'cupul|lanternim',
         ep='Barroco (séc. XVII–XVIII).',
         t='A torre acaba numa cúpula, por vezes com uma lanterna aberta por cima. Os cantos levam pináculos ou fogaréus e o último andar tem as ventanas.',
         ver='A Torre dos Clérigos, no Porto, é o exemplo mais alto.',
         d=lambda: ceu() + torre_corpo(44, 32, 46) + R(42, 66, 36, 3, 'gra') + ventana(60, 48, 12, 16)
         + P('M44 43a16 16 0 0 1 32 0Z', 'gra') + R(56, 20, 8, 8, 'cal') + P('M55 20a5 5 0 0 1 10 0Z', 'gra') + T('M60 15V7M57 10H63', 'ferro', 1.2)
         + ''.join(pinaculo_g(x, 43, 12, 5) for x in (44, 76))),
    dict(id='torre-terraco', n='Torre com terraço', s='sem bico, com pináculos', pal='glossario-torre-sineira', re=r'torre sineira',
         ep='Séc. XVI–XVIII, muito no Norte e no Centro.',
         t='Uma torre quadrada que acaba plana, num terraço com balaustrada ou parapeito e um pináculo em cada canto. É a torre das igrejas «chãs» e maneiristas.',
         ver='Nas matrizes dos séc. XVII e XVIII de muitas vilas.',
         d=lambda: ceu() + torre_corpo(42, 36, 34) + juntas(42, 34, 36, 78, 10) + ventana(52, 38, 10, 16) + ventana(68, 38, 10, 16)
         + R(40, 26, 40, 8, 'gra') + ''.join(R(x, 27, 2, 6, 'gra2', False) for x in range(46, 76, 4))
         + ''.join(pinaculo_g(x, 26, 16, 6) for x in (42, 78))),
    dict(id='torre-ameias', n='Torre com ameias', s='igreja que parece castelo', pal='glossario-ameias', re=r'torres? ameiad|ameiad',
         ep='Românico e gótico (séc. XII–XIV).',
         t='Torres grossas, com poucas aberturas e ameias no alto: nas primeiras sés e igrejas fortificadas a torre servia também para defender.',
         ver='A Sé de Lisboa e a Sé de Évora.',
         d=lambda: ceu() + cantaria(36, 34, 48, 78, 8) + ''.join(cantaria(x, 24, 8, 11, 5) for x in (36, 50, 64, 76))
         + R(57, 52, 6, 14, 'poche', False) + ventana(60, 76, 8, 14, False)),
    dict(id='duas-torres', n='Duas torres', s='uma de cada lado', pal='glossario-frontaria', re=r'duas torres',
         ep='Das sés românicas ao barroco.',
         t='A frontaria fica entre duas torres iguais. Dá solenidade: é sinal de igreja importante, uma sé, um mosteiro ou uma basílica.',
         ver='A Sé de Lisboa, a Sé do Porto e a Basílica da Estrela.',
         d=lambda: ceu() + R(38, 54, 44, 58, 'cal') + poly([(36, 54), (60, 38), (84, 54)], 'cal') + C(60, 64, 6, 'vidro') + P('M52 112V90a8 8 0 0 1 16 0V112Z', 'mad')
         + ''.join(torre_corpo(x, 24, 30) + ventana(x + 12, 34, 9, 15) + P(f'M{x} 27a12 12 0 0 1 24 0Z', 'gra') + T(f'M{x + 12} 15V8M{x + 9.5} 10.5H{x + 14.5}', 'ferro', 1.1)
                   for x in (14, 82))),
    dict(id='torre-relogio', n='Torre do relógio', s='a hora da vila', pal='glossario-torre-relogio', re=r'torre do relogio|torre do relógio',
         ep='Séc. XV–XIX; da câmara, não da igreja.',
         t='Uma torre civil com o relógio da terra e, por cima, o sino das horas, muitas vezes numa armação de ferro. Marcava o tempo do trabalho e das feiras.',
         ver='Nas praças de muitas vilas, perto dos paços do concelho.',
         d=lambda: ceu() + torre_corpo(44, 32, 36) + juntas(44, 36, 32, 76, 10) + C(60, 52, 10, 'cal') + T('M60 52V45M60 52L65 55', 'ferro', 1.4)
         + ''.join(C(60 + 8 * math.cos(a * math.pi / 6), 52 + 8 * math.sin(a * math.pi / 6), .7, 'ferro', False) for a in range(12))
         + T('M48 33Q48 14 60 12Q72 14 72 33', 'ferro', 1.4) + P('M55 28q0 -9 5 -9q5 0 5 9Z', 'bronze') + T('M60 12V5', 'ferro', 1.2)
         + P('M54 112V96a6 6 0 0 1 12 0V112Z', 'mad')),
]

# ================================================================ 3. portais e frontões
def porta(cx=60, top=70, w=24, cor='mad'):
    return P(f'M{cx - w / 2} {CHAO}V{top + w / 2}a{w / 2} {w / 2} 0 0 1 {w} 0V{CHAO}Z', cor)


def portal_reto(cx=60, top=66, w=26):
    return (R(cx - w / 2 - 6, top - 6, w + 12, CHAO - top + 6, 'gra') + R(cx - w / 2, top, w, CHAO - top, 'mad')
            + T(f'M{cx} {top + 2}V{CHAO}', 'poche', .8))


def pilastras(cx=60, w=26, top=58):
    return ''.join(R(x, top, 6, CHAO - top, 'gra') for x in (cx - w / 2 - 14, cx + w / 2 + 8))


PORTAIS = [
    dict(id='frontao-triangular', n='Frontão triangular', s='um triângulo por cima', pal='glossario-frontao', re=r'frontao triangular|frontão triangular',
         ep='Renascimento e classicismo (séc. XVI em diante); também neoclássico.',
         t='Um triângulo de molduras sobre a porta, à maneira dos templos antigos. É o mais citado nos livros: dá ar de ordem e de antiguidade clássica.',
         ver='Em portais de igrejas e casas nobres do séc. XVI ao XIX.',
         d=lambda: parede() + pilastras() + portal_reto() + R(24, 52, 72, 6, 'gra') + poly([(24, 52), (60, 26), (96, 52)], 'gra') + poly([(32, 49), (60, 31), (88, 49)], 'cal', False)),
    dict(id='frontao-curvo', n='Frontão curvo', s='um arco por cima', pal='glossario-frontao', re=r'frontao curvo|frontão curvo|segmentad',
         ep='Renascimento e maneirismo (séc. XVI–XVII).',
         t='O mesmo remate, mas em arco de círculo em vez de triângulo. Às vezes alterna com o triangular nas janelas de uma mesma fachada.',
         ver='Em portais e janelas de igrejas e palácios dos séc. XVI e XVII.',
         d=lambda: parede() + pilastras() + portal_reto() + R(24, 52, 72, 6, 'gra') + P('M24 52Q60 18 96 52Z', 'gra') + P('M32 49Q60 25 88 49Z', 'cal', False)),
    dict(id='frontao-interrompido', n='Frontão interrompido', s='partido no alto', pal='glossario-frontao', re=r'frontao (interrompido|partido|quebrado)|frontão (interrompido|partido)',
         ep='Maneirismo e barroco (séc. XVII–XVIII).',
         t='O frontão abre-se ao meio e deixa espaço para um nicho, um brasão, uma cruz ou um vaso. É uma das marcas do barroco: a forma clássica, mas a mexer.',
         ver='Em portais barrocos, com um nicho de santo ou um brasão no meio.',
         d=lambda: parede() + pilastras() + portal_reto() + R(24, 52, 72, 6, 'gra') + poly([(24, 52), (46, 36), (48, 39), (31, 52)], 'gra') + poly([(96, 52), (74, 36), (72, 39), (89, 52)], 'gra')
         + R(52, 24, 16, 28, 'gra') + P('M55 50V33a5 5 0 0 1 10 0V50Z', 'poche') + C(60, 20, 4, 'gra')),
    dict(id='frontao-contracurvado', n='Frontão de volutas', s='curvas e contracurvas', pal='glossario-voluta', re=r'contracurvad|volutas?',
         ep='Barroco e rococó (séc. XVIII).',
         t='O remate torce-se em curvas e contracurvas que acabam em volutas, como caracóis de pedra. Muito usado nas frontarias do barroco do Norte.',
         ver='Em igrejas e capelas barrocas do Minho e do Porto.',
         d=lambda: parede() + pilastras() + portal_reto() + R(24, 52, 72, 6, 'gra')
         + P('M24 52c0-10 10-10 12-4c2-12 14-14 18-22c2-4 10-4 12 0c4 8 16 10 18 22c2-6 12-6 12 4Z', 'gra')
         + C(36, 46, 3, 'gra2') + C(84, 46, 3, 'gra2') + C(60, 30, 4, 'cal')),
    dict(id='arquivoltas', n='Portal de arquivoltas', s='arcos uns dentro dos outros', pal='glossario-arquivolta', re=r'arquivolta',
         ep='Românico (séc. XII–XIII) e gótico.',
         t='A porta fica no fundo de vários arcos que vão diminuindo, cada um assente nas suas colunas. Quanto mais arquivoltas, mais rico o portal.',
         ver='A Igreja de São Salvador de Bravães (Ponte da Barca).',
         d=lambda: (R(0, 0, 120, 120, 'cal', False) + R(14, 30, 92, 82, 'gra')
                   + ''.join(P(f'M{60 - r} {CHAO}V{70}a{r} {r} 0 0 1 {2 * r} 0V{CHAO}Z', c) for r, c in ((40, 'gra'), (33, 'gra2'), (26, 'gra'), (19, 'gra2')))
                   + P('M48 112V70a12 12 0 0 1 24 0V112Z', 'mad') + ''.join(R(60 + s * r - 2.5, 70, 5, 42, 'gra') for r in (36.5, 29.5, 22.5) for s in (-1, 1)))),
    dict(id='timpano', n='Portal com tímpano', s='pedra esculpida sobre a porta', pal='glossario-timpano', re=r'timpano|tímpano',
         ep='Românico (séc. XII–XIII).',
         t='Por cima do lintel da porta, o meio-círculo dentro do arco é uma pedra lisa ou esculpida: uma cruz, o Cordeiro de Deus, Cristo em glória ou animais.',
         ver='A Igreja de São Pedro de Rates (Póvoa de Varzim).',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + R(22, 40, 76, 72, 'gra') + P('M28 112V72a32 32 0 0 1 64 0V112Z', 'gra2') + P('M36 72a24 24 0 0 1 48 0Z', 'cpd')
         + R(36, 72, 48, 5, 'gra') + R(38, 77, 44, 35, 'mad') + T('M60 54v14M54 60h12', 'gra2', 2) + C(60, 60, 8, 'none') + T('M52 60a8 8 0 0 1 16 0a8 8 0 0 1-16 0', 'gra2', 1)),
    dict(id='alfiz', n='Portal com alfiz', s='o arco dentro de um quadro', pal='glossario-alfiz', re=r'\balfiz',
         ep='Mudéjar e manuelino (séc. XV–XVI), muito no Alentejo.',
         t='Uma moldura retangular emoldura o arco da porta, como um quadro. Veio da arte islâmica da Península e ficou no gosto alentejano.',
         ver='Em portas de igrejas e casas de Évora e de outras terras do Alentejo.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + R(28, 40, 64, 72, 'gra') + R(33, 45, 54, 67, 'cal') + P('M40 112V76a20 20 0 0 1 40 0V112Z', 'gra')
         + P('M45 112V76a15 15 0 0 1 30 0V112Z', 'mad') + T('M28 40h64v72', 'gra2', 1) + C(37, 50, 2.4, 'gra2') + C(83, 50, 2.4, 'gra2')),
]

# ================================================================ 4. arcos (traçados com compasso)
AY, AXL, AXR = 160, 40, 160


def inter(c1, r1, c2, r2, cima):
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(0, r1 * r1 - a * a))
    xm, ym = c1[0] + a * dx / d, c1[1] + a * dy / d
    p1, p2 = (xm + h * dy / d, ym - h * dx / d), (xm - h * dy / d, ym + h * dx / d)
    return p1 if (p1[1] < p2[1]) == cima else p2


def arco_volta():
    return f'M{AXL} {AY}A60 60 0 0 1 {AXR} {AY}', [(100, AY, 60)], (AXL, AXR)


def arco_quebrado():
    t = AY - math.sqrt(120 * 120 - 60 * 60)
    return f'M{AXL} {AY}A120 120 0 0 1 100 {g(t)}A120 120 0 0 1 {AXR} {AY}', [(AXL, AY, 120), (AXR, AY, 120)], (AXL, AXR)


def arco_abatido():
    return f'M{AXL} {AY}A84.9 84.9 0 0 1 {AXR} {AY}', [(100, AY + 60, 84.9)], (AXL, AXR)


def arco_asa():
    k = 25 / math.hypot(35, 35)
    Rr = 25 + math.hypot(35, 35)
    t1, t2 = (65 - 35 * k, AY - 35 * k), (135 + 35 * k, AY - 35 * k)
    return (f'M{AXL} {AY}A25 25 0 0 1 {g(t1[0])} {g(t1[1])}A{g(Rr)} {g(Rr)} 0 0 1 {g(t2[0])} {g(t2[1])}A25 25 0 0 1 {AXR} {AY}',
            [(65, AY, 25), (135, AY, 25), (100, AY + 35, Rr)], (AXL, AXR))


def arco_ferradura():
    ox = math.sqrt(3600 - 22 * 22)
    return f'M{g(100 - ox)} {AY}A60 60 0 1 1 {g(100 + ox)} {AY}', [(100, AY - 22, 60)], (100 - ox, 100 + ox)


def arco_contra():
    return f'M{AXL} {AY}C{AXL} 104 100 112 100 52C100 112 {AXR} 104 {AXR} {AY}', [], (AXL, AXR)


def arco_trilobado():
    L, Tt, Rr, r = (66, 122), (100, 96), (134, 122), 27
    a, b = inter(L, r, Tt, r, True), inter(Tt, r, Rr, r, True)
    return (f'M{AXL} {AY}V122A{r} {r} 0 0 1 {g(a[0])} {g(a[1])}A{r} {r} 0 0 1 {g(b[0])} {g(b[1])}A{r} {r} 0 0 1 {AXR} 122V{AY}',
            [(66, 122, 27), (100, 96, 27), (134, 122, 27)], (AXL, AXR))


def arco_svg(f):
    d, cir, pe = f()
    s = R(10, 20, 180, AY + 18 - 20, 'cal')
    s += P(f'{d}L{AXR} {AY + 18}H{AXL}Z', 'vidro', False, 'opacity=".9"')
    s += f'<path d="{d}" fill="none" stroke="var(--m-gra)" stroke-width="16" stroke-linejoin="round"/>'
    s += f'<path d="{d}" fill="none" stroke="var(--m-gra2)" stroke-width="16" stroke-dasharray="1 11" opacity=".9"/>'
    s += R(pe[0] - 16, AY, 16, 18, 'gra') + R(pe[1], AY, 16, 18, 'gra')
    s += f'<path d="M0 {AY + 18}H200" stroke="var(--ink)" stroke-width="1.2"/>'
    if cir:
        k = ''.join(f'<path d="M{g(x + r)} {g(y)}A{g(r)} {g(r)} 0 1 0 {g(x - r)} {g(y)}A{g(r)} {g(r)} 0 1 0 {g(x + r)} {g(y)}"/>' for x, y, r in cir)
        k += ''.join(f'<circle class="c" cx="{g(x)}" cy="{g(y)}" r="3"/>' for x, y, r in cir)
    else:
        k = '<text x="100" y="188" text-anchor="middle" font-size="9" font-family="Inter,sans-serif">quatro centros: dois em baixo, dois por fora</text>'
    return s, k


ARCOS = [
    dict(id='volta-perfeita', n='Volta perfeita', s='meia circunferência', f=arco_volta, pal='glossario-arco', re=r'volta perfeita|arco pleno|arcos? de volta inteira',
         ep='Romanos e românico (séc. XII–XIII); volta no Renascimento e depois.',
         t='Meio círculo certinho, traçado com o compasso num só centro, à altura onde o arco começa. É o arco mais citado nos livros.',
         ver='Em portais românicos, aquedutos e arcadas de claustros.'),
    dict(id='quebrado', n='Quebrado', s='ou ogival', f=arco_quebrado, pal='glossario-ogiva', re=r'arcos? quebrad|ogiva',
         ep='Gótico (séc. XIII–XV).',
         t='Dois arcos de círculo que se encontram num bico. Empurra menos para os lados do que a volta perfeita, por isso as igrejas góticas puderam ser mais altas e abrir mais janelas.',
         ver='O Mosteiro da Batalha e o de Alcobaça.'),
    dict(id='abatido', n='Abatido', s='menos de meia circunferência', f=arco_abatido, pal='glossario-arco', re=r'arcos? abatid|arcos? rebaixad',
         ep='Do séc. XV em diante, em portas largas, arcadas e varandas.',
         t='Um bocado de círculo mais pequeno do que meio: o centro fica abaixo do arranque. Vence vãos largos sem subir muito.',
         ver='Em portões, arcadas de praças e varandas de casas.'),
    dict(id='asa-de-cesto', n='Asa de cesto', s='três centros', f=arco_asa, pal='glossario-arco', re=r'asa de cesto|tres centros|três centros',
         ep='Gótico final e manuelino; depois muito em pontes e portões.',
         t='Achatado como o abatido, mas mais suave: dois arcos pequenos nos lados e um grande no meio, com três centros.',
         ver='Em portais manuelinos e em pontes dos séc. XVI–XVIII.'),
    dict(id='ferradura', n='Ferradura', s='mais de meia circunferência', f=arco_ferradura, pal='glossario-ferradura', re=r'ferradura',
         ep='Visigótico e moçárabe (séc. VII–X); depois no revivalismo.',
         t='O círculo continua para baixo do arranque e fecha-se um pouco, como uma ferradura. É raro em Portugal, por isso é uma descoberta quando aparece.',
         ver='A Capela de São Frutuoso de Montélios (Braga) e São Pedro de Lourosa.'),
    dict(id='contracurvado', n='Contracurvado', s='ou canopial', f=arco_contra, pal='glossario-manuelino', re=r'contracurvad|canopial',
         ep='Gótico final e manuelino (fim do séc. XV, início do XVI).',
         t='As curvas viram ao contrário perto do bico, que fica afiado como uma chama. Junta-se muitas vezes a cordas e nós de pedra.',
         ver='Em portas e janelas manuelinas, de Tomar ao Alentejo.'),
    dict(id='trilobado', n='Trilobado', s='três lóbulos', f=arco_trilobado, pal='glossario-arco', re=r'trilobad|polilobad',
         ep='Gótico e manuelino.',
         t='O vão acaba em três meios-círculos, como um trevo. Aparece em janelas, nichos, claustros e portas pequenas.',
         ver='Em claustros e janelas góticas, como em Alcobaça.'),
]

# ================================================================ 5. plantas de igreja (vistas de cima)
VP = '0 0 120 140'


def planta(pol, extra=''):
    """contorno da igreja (paredes grossas) + porta em baixo + seta do altar"""
    s = R(0, 0, 120, 140, 'chao', False)
    for p in pol:
        s += P('M' + pts(p) + 'Z', 'piso', False, 'stroke="var(--m-poche)" stroke-width="4.5" stroke-linejoin="miter"')
    s += extra
    return s


def pilares(xs, ys, r=2.6):
    return ''.join(R(x - r, y - r, 2 * r, 2 * r, 'poche', False) for x in xs for y in ys)


def porta_planta(x=60, y=130, w=12):
    return R(x - w / 2, y - 3, w, 6, 'piso', False)


def altar(x, y):
    return R(x - 6, y - 2.5, 12, 5, 'ouro', False)


PLANTAS = [
    dict(id='nave-unica', n='Nave única', s='um só corpo e a capela-mor', pal='glossario-nave', re=r'nave unica|nave única|uma so nave|uma só nave',
         ep='Todas as épocas; é a planta da maior parte das igrejas e capelas.',
         t='Um retângulo para os fiéis (a nave) e outro mais pequeno e estreito para o altar (a capela-mor), separados pelo arco triunfal. Simples, barata e boa para ouvir o padre.',
         ver='Na maioria das igrejas paroquiais e capelas do país.',
         d=lambda: planta([[(36, 130), (36, 56), (46, 56), (46, 20), (74, 20), (74, 56), (84, 56), (84, 130)]],
                          porta_planta() + altar(60, 26) + T('M46 56h28', 'ouro', 1.6, 'stroke-dasharray="3 2"'))),
    dict(id='capelas-laterais', n='Nave com capelas laterais', s='capelas de cada lado', pal='glossario-capela-lateral', re=r'capelas laterais|capelas intercomunicantes',
         ep='Séc. XVI–XVIII; a planta dos jesuítas e do barroco.',
         t='Uma nave larga e sem colunas, com capelas abertas de um lado e do outro, cada uma com o seu altar. Todos veem o altar-mor e o púlpito.',
         ver='A Igreja de São Roque, em Lisboa.',
         d=lambda: planta([[(30, 130), (30, 52), (44, 52), (44, 18), (76, 18), (76, 52), (90, 52), (90, 130)]],
                          ''.join(R(x, y, 12, 14, 'piso', False, 'stroke="var(--m-poche)" stroke-width="3"') for x in (18, 90) for y in (62, 84, 106))
                          + ''.join(R(x, y + 1.5, 4, 11, 'piso', False) for x in (28.5, 87.5) for y in (62, 84, 106))
                          + porta_planta() + altar(60, 24))),
    dict(id='tres-naves', n='Três naves', s='nave central e duas laterais', pal='glossario-naves-laterais', re=r'tres naves|três naves',
         ep='Românico e gótico (séc. XII–XV); depois nas sés e grandes igrejas.',
         t='Duas filas de colunas ou pilares dividem o corpo em três naves: a do meio mais larga e mais alta. Ao fundo, uma capela-mor e muitas vezes duas capelas mais pequenas, os absidíolos.',
         ver='A Sé de Lisboa, a Sé de Braga e Santa Clara-a-Velha (Coimbra).',
         d=lambda: planta([[(24, 130), (24, 50), (36, 50), (36, 30), (48, 30), (48, 14), (72, 14), (72, 30), (84, 30), (84, 50), (96, 50), (96, 130)]],
                          pilares((44, 76), range(62, 128, 16)) + porta_planta() + porta_planta(34, 130, 6) + porta_planta(86, 130, 6) + altar(60, 20))),
    dict(id='cruz-latina', n='Cruz latina', s='com transepto', pal='glossario-transepto', re=r'cruz latina|transepto',
         ep='Românico e gótico; também no Renascimento e no barroco.',
         t='Um braço atravessado (o transepto) corta a igreja perto da cabeceira: vista de cima, desenha uma cruz com o pé mais comprido. O cruzamento chama-se cruzeiro.',
         ver='O Mosteiro de Alcobaça e o da Batalha.',
         d=lambda: planta([[(42, 130), (42, 56), (14, 56), (14, 38), (46, 38), (46, 14), (74, 14), (74, 38), (106, 38), (106, 56), (78, 56), (78, 130)]],
                          pilares((54, 66), range(66, 128, 14), 2) + porta_planta() + altar(60, 20) + T('M42 47h36M60 38v18', 'gra2', .8, 'stroke-dasharray="2 2"'))),
    dict(id='cruz-grega', n='Cruz grega', s='quatro braços iguais', pal='glossario-cupula', re=r'cruz grega',
         ep='Renascimento e barroco; rara.',
         t='Quatro braços do mesmo tamanho à volta de um centro, quase sempre coberto por uma cúpula. Quem entra fica logo no meio de tudo.',
         ver='A Igreja de Santa Engrácia (Panteão Nacional), em Lisboa.',
         d=lambda: planta([[(46, 130), (46, 88), (14, 88), (14, 52), (46, 52), (46, 14), (74, 14), (74, 52), (106, 52), (106, 88), (74, 88), (74, 130)]],
                          T('M60 70m-18 0a18 18 0 1 0 36 0a18 18 0 1 0-36 0', 'gra2', 1, 'stroke-dasharray="3 2"') + porta_planta() + altar(60, 20))),
    dict(id='octogonal', n='Octogonal', s='oito lados', pal='glossario-cupula', re=r'octogon|oitavad',
         ep='Renascimento e barroco, em ermidas e santuários.',
         t='Uma igreja de oito lados, com o altar de um deles e a porta do lado oposto. É uma planta «centralizada»: o espaço gira à volta do meio, como debaixo de um céu.',
         ver='Em ermidas e santuários dos séc. XVI–XVIII.',
         d=lambda: planta([polig(60, 74, 40, 8, -112.5)], porta_planta(60, 111.5) + R(52, 22, 16, 18, 'piso', False, 'stroke="var(--m-poche)" stroke-width="4"') + R(53.5, 34, 13, 6, 'piso', False) + altar(60, 28))),
    dict(id='redonda', n='Redonda com deambulatório', s='um anel à volta do centro', pal='glossario-charola', re=r'charola|deambulatorio|deambulatório|planta circular',
         ep='Templários (séc. XII) e depois.',
         t='Um centro redondo ou de muitos lados, rodeado por um corredor em anel (o deambulatório) por onde se andava à volta. Lembra a igreja do Santo Sepulcro de Jerusalém.',
         ver='A Charola do Convento de Cristo, em Tomar (16 lados).',
         d=lambda: planta([polig(60, 72, 46, 16, -90 + 11.25)],
                          P('M' + pts(polig(60, 72, 22, 8, -90 + 22.5)) + 'Z', 'ouro', False, 'fill-opacity=".25" stroke="var(--m-poche)" stroke-width="4"')
                          + ''.join(R(x - 2, y - 2, 4, 4, 'poche', False) for x, y in polig(60, 72, 22, 8, -90 + 22.5)) + porta_planta(60, 117.5, 10))),
]

# ================================================================ 6. abóbadas e tetos
VA = V1


def tramo_baixo(fundo='cal'):
    """um tramo quadrado visto de baixo: paredes à volta"""
    return R(0, 0, 120, 120, 'gra', False) + R(12, 12, 96, 96, fundo)


ABOBADAS = [
    dict(id='berco', n='Abóbada de berço', s='um túnel', pal='glossario-berco', re=r'abobada de berco|abóbada de berço|berço',
         ep='Romanos e românico; volta no Renascimento e no barroco.',
         t='Um meio-cilindro de pedra, como um túnel, apoiado em duas paredes grossas e contínuas. Por isso as igrejas românicas têm paredes largas e janelas pequenas.',
         ver='Em capelas-mores românicas e em muitas naves dos séc. XVI–XVIII.',
         d=lambda: R(0, 0, 120, 120, 'piso', False) + P('M18 104V62a30 30 0 0 1 60 0V104Z', 'none', False)
         + P('M42 82V44a30 30 0 0 1 60 0V82', 'gra', True, 'fill-opacity=".35"')
         + P('M18 104V62a30 30 0 0 1 60 0V104h-6V62a24 24 0 0 0-48 0V104Z', 'gra')
         + T('M18 62L42 44M78 62L102 44M48 32.6L72 14', 'gra2', 1) + T('M24 104L42 82M72 104L96 82', 'gra2', .8)
         + ''.join(T(f'M{g(48 - 24 * math.cos(a))} {g(62 - 24 * math.sin(a))}l24 -18', 'gra2', .5) for a in (.6, 1.2, 1.9, 2.5))),
    dict(id='aresta', n='Abóbada de aresta', s='dois túneis cruzados', pal='glossario-aresta', re=r'abobadas? de aresta|abóbadas? de aresta',
         ep='Romanos e românico; depois em claustros, galerias e caves.',
         t='Dois berços que se cruzam: vista de baixo, as arestas desenham um X, mas sem nervuras salientes. O peso vai para os quatro cantos.',
         ver='Em claustros, galerias, cisternas e caves de conventos.',
         d=lambda: tramo_baixo('cpd') + poly([(12, 12), (60, 60), (108, 12)], 'cal', False) + poly([(12, 108), (60, 60), (108, 108)], 'cal', False)
         + T('M12 12L108 108M108 12L12 108', 'gra2', .9) + R(12, 12, 96, 96, 'none')),
    dict(id='nervuras', n='Abóbada de nervuras', s='o X com costelas', pal='glossario-nervuras', re=r'nervuras|ogivas? cruzad|cruzaria',
         ep='Gótico (séc. XIII–XV).',
         t='Arcos de pedra salientes, as nervuras, cruzam-se em X e seguram a abóbada. No cruzamento fica uma pedra esculpida, o fecho ou chave. As paredes entre os apoios já podem ter janelas grandes.',
         ver='O Mosteiro de Alcobaça e a Sé de Évora.',
         d=lambda: tramo_baixo('cal') + T('M12 12L108 108M108 12L12 108', 'gra', 5) + T('M12 12L108 108M108 12L12 108', 'gra2', 1.2)
         + T('M12 12H108V108H12Z', 'gra', 4) + C(60, 60, 7, 'ouro')),
    dict(id='estrelada', n='Abóbada estrelada', s='nervuras em estrela', pal='glossario-nervuras', re=r'estrelad|abobada manuelina|abóbada manuelina|nervuras? (secundari|terceir)',
         ep='Gótico final e manuelino (séc. XV–XVI).',
         t='Às nervuras do X juntam-se outras que desenham estrelas e redes, com vários fechos esculpidos. Já não é só construção: é tapeçaria de pedra.',
         ver='O Mosteiro dos Jerónimos, em Lisboa.',
         d=lambda: tramo_baixo('cal') + T('M12 12L108 108M108 12L12 108M12 12H108V108H12Z', 'gra', 4)
         + T('M60 12L84 36L108 60L84 84L60 108L36 84L12 60L36 36Z', 'gra', 3) + T('M60 12L60 36M108 60H84M60 108V84M12 60H36M36 36L60 36L84 36L84 60L84 84L60 84L36 84L36 60Z', 'gra2', 1.2)
         + ''.join(C(x, y, 3.5, 'ouro') for x, y in ((60, 60), (36, 36), (84, 36), (84, 84), (36, 84), (60, 36), (84, 60), (60, 84), (36, 60)))),
    dict(id='caixotoes', n='Caixotões', s='quadrados fundos', pal='glossario-caixotoes', re=r'caixot',
         ep='Renascimento e séc. XVII, em pedra ou em madeira.',
         t='O teto ou a abóbada é dividido em quadrados rebaixados, como caixas. Em madeira, cada caixotão podia ter uma pintura: um santo, uma flor, um brasão.',
         ver='Em tetos de madeira pintada de igrejas do séc. XVII.',
         d=lambda: R(0, 0, 120, 120, 'mad', False) + ''.join(R(8 + i * 26, 8 + j * 26, 26, 26, 'mad') + P(f'M{8 + i * 26} {8 + j * 26}l5 5h16l5-5Z', 'ouro', False, 'opacity=".5"')
                                                                + R(13 + i * 26, 13 + j * 26, 16, 16, 'azul') + C(21 + i * 26, 21 + j * 26, 4, 'ouro', False)
                                                                for i in range(4) for j in range(4))),
    dict(id='masseira', n='Teto de masseira', s='como uma masseira virada', pal='glossario-masseira', re=r'masseira',
         ep='Séc. XVI–XVIII.',
         t='Um teto de madeira com a parte do meio plana e os lados inclinados, como uma masseira de amassar o pão virada ao contrário. Muitas vezes pintado ou de caixotões.',
         ver='Nas naves de muitas igrejas e capelas dos séc. XVI–XVIII.',
         d=lambda: R(0, 0, 120, 120, 'piso', False) + R(10, 52, 8, 60, 'cal') + R(102, 52, 8, 60, 'cal')
         + poly([(10, 52), (34, 20), (86, 20), (110, 52), (102, 52), (82, 28), (38, 28), (18, 52)], 'mad')
         + ''.join(T(f'M{x} 20v8', 'ouro', .8) for x in range(40, 84, 8)) + T('M14 47L36 22M106 47L84 22', 'ouro', .8)
         + R(38, 102, 44, 10, 'gra2', False, 'opacity=".4"') + T('M10 112H110', 'poche', 1)),
    dict(id='cupula', n='Cúpula', s='meia esfera sobre um tambor', pal='glossario-cupula', re=r'cupula|cúpula|zimborio|zimbório',
         ep='Renascimento e barroco.',
         t='Uma meia esfera que cobre um espaço redondo ou quadrado. Muitas vezes assenta num cilindro com janelas, o tambor, e acaba numa lanterna que deixa entrar a luz.',
         ver='O Panteão Nacional (Santa Engrácia) e a Basílica da Estrela.',
         d=lambda: ceu() + R(14, 84, 92, 28, 'cal') + R(30, 62, 60, 22, 'cal') + ''.join(R(x, 67, 6, 12, 'vidro') for x in (36, 50, 64, 78))
         + R(28, 60, 64, 3, 'gra') + P('M30 60a30 30 0 0 1 60 0Z', 'gra') + T('M45 33Q52 44 52 60M75 33Q68 44 68 60M60 30V60', 'gra2', .8)
         + R(54, 18, 12, 12, 'cal') + R(57, 21, 6, 8, 'vidro', False) + P('M53 18a7 6 0 0 1 14 0Z', 'gra') + T('M60 12V5M57 8H63', 'ferro', 1.2)),
]

# ================================================================ 7. janelas
def mold(d, w=4):
    return f'<path d="{d}" fill="var(--m-vidro)" stroke="var(--m-gra)" stroke-width="{w}" stroke-linejoin="round"/>'


JANELAS = [
    dict(id='fresta', n='Fresta', s='rasgo estreito', pal='glossario-fresta', re=r'\bfrestas?\b|seteira',
         ep='Românico e castelos (séc. XII–XIV).',
         t='Uma abertura alta e muito estreita, que se alarga para dentro. Deixa entrar luz sem enfraquecer a parede grossa, e é difícil de atingir de fora.',
         ver='Nas igrejas românicas e nas torres dos castelos.',
         d=lambda: cantaria(0, 0, 120, 120, 12) + R(48, 18, 24, 84, 'gra2') + P('M54 102V30a6 6 0 0 1 12 0V102Z', 'gra') + R(57.5, 26, 5, 72, 'poche', False)),
    dict(id='oculo', n='Óculo', s='janela redonda', pal='glossario-oculo', re=r'\boculo|óculo',
         ep='Todas as épocas; muito nos séc. XVII–XVIII, por cima da porta.',
         t='Uma janela redonda ou oval, quase sempre no eixo da frontaria, por cima do portal, a dar luz ao coro alto.',
         ver='Na frontaria de muitas igrejas, por cima da porta.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + C(60, 56, 30, 'gra') + C(60, 56, 22, 'vidro') + T('M38 56h44M60 34v44', 'ferro', 1) + C(60, 56, 22, 'none')),
    dict(id='rosacea', n='Rosácea', s='a rosa de pedra', pal='glossario-rosacea', re=r'rosacea|rosácea',
         ep='Românico tardio e gótico (séc. XIII–XV).',
         t='Uma grande janela redonda dividida por raios de pedra, como as pétalas de uma flor, muitas vezes com vitrais. Fica na frontaria, sobre o portal.',
         ver='A Sé de Lisboa e o Mosteiro de Alcobaça.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + C(60, 60, 46, 'gra') + C(60, 60, 40, 'vidro')
         + ''.join(T(f'M{g(60 + 9 * math.cos(a))} {g(60 + 9 * math.sin(a))}L{g(60 + 40 * math.cos(a))} {g(60 + 40 * math.sin(a))}', 'gra', 3) for a in [i * math.pi / 6 for i in range(12)])
         + ''.join(C(60 + 32 * math.cos(a + math.pi / 12), 60 + 32 * math.sin(a + math.pi / 12), 5, 'azul', False) for a in [i * math.pi / 6 for i in range(12)])
         + C(60, 60, 9, 'gra') + C(60, 60, 4, 'verm', False)),
    dict(id='geminada', n='Janela geminada', s='duas luzes e um colunelo', pal='glossario-mainel', re=r'gemin|mainel',
         ep='Românico, gótico e manuelino.',
         t='Duas aberturas lado a lado, separadas por uma coluna fina (o mainel ou colunelo) e muitas vezes debaixo de um arco maior.',
         ver='Em paços, torres e casas nobres medievais.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + P('M24 100V52a36 36 0 0 1 72 0V100Z', 'gra') + P('M32 96V56a14 14 0 0 1 28 0V96Z', 'vidro') + P('M60 96V56a14 14 0 0 1 28 0V96Z', 'vidro')
         + R(57, 56, 6, 40, 'gra') + R(55, 52, 10, 5, 'gra2') + C(60, 34, 6, 'vidro') + R(20, 96, 80, 6, 'gra')),
    dict(id='janela-manuelina', n='Janela manuelina', s='cordas, nós e folhas', pal='glossario-manuelino', re=r'janela manuelina|manuelin',
         ep='Manuelino (c. 1490–1530).',
         t='A moldura vira corda torcida, troncos, folhas, esferas armilares e a cruz de Cristo. O arco é muitas vezes contracurvado.',
         ver='A Janela do Capítulo, no Convento de Cristo (Tomar).',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + P('M30 102V48C30 32 60 34 60 14C60 34 90 32 90 48V102Z', 'gra')
         + P('M38 98V50C38 38 60 40 60 24C60 40 82 38 82 50V98Z', 'vidro')
         + T('M30 102V48C30 32 60 34 60 14C60 34 90 32 90 48V102', 'gra2', 3, 'stroke-dasharray="2.5 2.5"')
         + ''.join(pinaculo_g(x, 102, 40, 6) for x in (22, 98)) + C(60, 10, 5, 'ouro') + T('M55 10h10M60 5v10', 'gra2', .8)
         + R(26, 100, 68, 6, 'gra')),
    dict(id='sacada', n='Janela de sacada', s='porta-janela com varanda', pal='glossario-sacada', re=r'sacada',
         ep='Séc. XVII–XIX.',
         t='Uma janela que desce até ao chão, com uma pequena varanda de ferro ou de pedra à frente. É a janela nobre das casas de cidade.',
         ver='Nas fachadas pombalinas e nas casas nobres de todo o país.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + R(36, 14, 48, 80, 'gra') + R(41, 22, 38, 72, 'vidro') + T('M60 22v72M41 46h38M41 70h38', 'cal', 2)
         + R(30, 92, 60, 5, 'gra') + T('M32 92V74H88V92' + ''.join(f'M{x} 92V74' for x in range(38, 88, 6)), 'ferro', 1.4) + R(32, 8, 56, 6, 'gra')),
    dict(id='guilhotina', n='Janela de guilhotina', s='abre a deslizar para cima', pal='glossario-janela-guilhotina', re=r'guilhotina',
         ep='Séc. XVIII–XIX.',
         t='Duas folhas de vidros pequenos, uma por cima da outra; a de baixo sobe e desce por trás da de cima. Muito comum nas casas do Porto e do Norte.',
         ver='Nas casas antigas do Porto e das vilas do Norte.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + R(34, 14, 52, 90, 'gra') + R(40, 20, 40, 78, 'cal', False)
         + R(40, 20, 40, 40, 'vidro') + R(40, 56, 40, 42, 'vidro') + T('M40 58h40', 'cal', 3)
         + T('M53.3 20v38M66.6 20v38M40 33h40M40 46h40M53.3 58v40M66.6 58v40M40 72h40M40 85h40', 'cal', 1.4) + R(30, 102, 60, 5, 'gra')),
    dict(id='trapeira', n='Trapeira', s='janela no telhado', pal='glossario-trapeira', re=r'trapeira|aguas-furtadas|águas-furtadas',
         ep='Séc. XVIII–XIX; a Baixa pombalina está cheia delas.',
         t='Uma janela que sai do telhado, com o seu telhadinho, para dar luz às águas-furtadas, o último andar debaixo das telhas.',
         ver='Nos telhados da Baixa de Lisboa e de casas do séc. XIX.',
         d=lambda: ceu() + poly([(0, 84), (24, 30), (96, 30), (120, 84)], 'telha') + R(0, 84, 120, 28, 'cal') + R(0, 82, 120, 4, 'gra')
         + R(46, 44, 28, 32, 'cal') + R(51, 50, 18, 24, 'vidro') + T('M60 50v24M51 62h18', 'cal', 1.6) + poly([(42, 46), (60, 32), (78, 46)], 'telha')
         + R(16, 92, 12, 16, 'vidro') + R(54, 92, 12, 16, 'vidro') + R(92, 92, 12, 16, 'vidro')),
]

# ================================================================ 8. azulejo
def grelha(n=4, x0=10, y0=10, lado=100):
    p = lado / n
    d = ''.join(f'M{g(x0 + i * p)} {y0}v{lado}M{x0} {g(y0 + i * p)}h{lado}' for i in range(1, n))
    return f'<path d="{d}" stroke="var(--m-gra2)" stroke-width=".6" fill="none"/>' + R(x0, y0, lado, lado, 'none')


def ladrilhos(fn, n=4, x0=10, y0=10, lado=100):
    p = lado / n
    return ''.join(fn(x0 + i * p, y0 + j * p, p, i, j) for i in range(n) for j in range(n))


def t_aresta(x, y, p, i, j):
    c = (x + p / 2, y + p / 2)
    estrela = [(c[0] + (p * .42 if k % 2 == 0 else p * .2) * math.cos(k * math.pi / 8), c[1] + (p * .42 if k % 2 == 0 else p * .2) * math.sin(k * math.pi / 8)) for k in range(16)]
    return (R(x, y, p, p, 'verde', False) + poly([(x, y + p / 2), (x + p / 2, y), (x + p, y + p / 2), (x + p / 2, y + p)], 'cal', False)
            + poly(estrela, 'ouro', False) + C(c[0], c[1], p * .1, 'azul', False)
            + f'<path d="M{g(x)} {g(y + p / 2)}L{g(x + p / 2)} {g(y)}L{g(x + p)} {g(y + p / 2)}L{g(x + p / 2)} {g(y + p)}Z" fill="none" stroke="var(--m-poche)" stroke-width=".7"/>')


def t_enx(x, y, p, i, j):
    cor = 'cal' if (i + j) % 2 == 0 else 'verde'
    s = R(x, y, p, p, cor, False)
    if (i + j) % 2 == 0:
        s += R(x + p * .35, y + p * .35, p * .3, p * .3, 'azul', False)
    return s


def t_padrao(x, y, p, i, j):
    # cada azulejo leva um quarto do motivo em cada canto: de 2 em 2 formam-se flores inteiras
    s = R(x, y, p, p, 'cal', False)
    for cx, cy in ((x, y), (x + p, y), (x, y + p), (x + p, y + p)):
        s += f'<circle cx="{g(cx)}" cy="{g(cy)}" r="{g(p * .42)}" fill="var(--m-azul)" clip-path="url(#tq{i}{j})"/>'
        s += f'<circle cx="{g(cx)}" cy="{g(cy)}" r="{g(p * .22)}" fill="var(--m-ouro)" clip-path="url(#tq{i}{j})"/>'
    s += C(x + p / 2, y + p / 2, p * .12, 'ouro', False) + T(f'M{g(x + p / 2)} {g(y + p * .2)}v{g(p * .6)}M{g(x + p * .2)} {g(y + p / 2)}h{g(p * .6)}', 'azul', 1.2)
    return f'<clipPath id="tq{i}{j}"><rect x="{g(x)}" y="{g(y)}" width="{g(p)}" height="{g(p)}"/></clipPath>' + s


def t_avulsa(x, y, p, i, j):
    s = R(x, y, p, p, 'cal', False)
    cx, cy = x + p / 2, y + p / 2
    m = (i * 3 + j) % 3
    if m == 0:
        s += ''.join(E(cx + p * .14 * math.cos(a), cy + p * .14 * math.sin(a), p * .09, p * .05, 'azul', False, f'transform="rotate({g(math.degrees(a))} {g(cx + p * .14 * math.cos(a))} {g(cy + p * .14 * math.sin(a))})"') for a in [k * math.pi / 3 for k in range(6)])
    elif m == 1:
        s += P(f'M{g(cx - p * .2)} {g(cy + p * .1)}q{g(p * .2)} {g(-p * .3)} {g(p * .4)} 0', 'none', False, 'stroke="var(--m-azul)" stroke-width="1.6"') + C(cx, cy - p * .05, p * .07, 'azul', False)
    else:
        s += P(f'M{g(cx)} {g(cy - p * .2)}l{g(p * .12)} {g(p * .2)}l{g(-p * .12)} {g(p * .2)}l{g(-p * .12)} {g(-p * .2)}Z', 'azul', False)
    s += ''.join(P(f'M{g(qx)} {g(qy)}m-2 0h4m-2 -2v4', 'none', False, 'stroke="var(--m-azul)" stroke-width=".8"') for qx, qy in ((x + 3, y + 3), (x + p - 3, y + 3), (x + 3, y + p - 3), (x + p - 3, y + p - 3)))
    return s


def painel():
    s = R(10, 10, 100, 100, 'cal', False) + R(10, 10, 100, 100, 'none', False, 'stroke="var(--m-azul)" stroke-width="7"')
    s += T('M18 80Q34 70 50 78T82 74T104 78', 'azul', 1.4) + T('M18 88h86', 'azul', .8)
    s += P('M28 80V58l8-6l8 6V80Z', 'none', False, 'stroke="var(--m-azul)" stroke-width="1.4"') + T('M36 52V42M33 45h6', 'azul', 1.2)
    s += T('M70 76c0-8 4-14 4-22M74 54c-6-4-10-2-12 2M74 54c6-4 10-2 12 2M74 58c-4 0-8 3-9 6M74 58c4 0 8 3 9 6', 'azul', 1.2)
    s += T('M52 34c4-2 8-2 12 0M60 26c3-2 6-2 9 0', 'azul', .9) + P('M86 34a6 6 0 1 0 0.1 0Z', 'azul', False, 'opacity=".5"')
    return s + grelha(6, 10, 10, 100)


def t_fachada(x, y, p, i, j):
    s = R(x, y, p, p, 'cal', False)
    s += poly([(x + p / 2, y + 2), (x + p - 2, y + p / 2), (x + p / 2, y + p - 2), (x + 2, y + p / 2)], 'verde', False)
    s += poly([(x + p / 2, y + p * .3), (x + p * .7, y + p / 2), (x + p / 2, y + p * .7), (x + p * .3, y + p / 2)], 'cal', False) + C(x + p / 2, y + p / 2, p * .08, 'ouro', False)
    return s


AZULEJOS = [
    dict(id='az-aresta', n='Aresta ou corda-seca', s='hispano-mourisco', pal='glossario-azulejo', re=r'corda.seca|hispano.?arabe|hispano.?mourisc|azulejos? de aresta',
         ep='Séc. XV–XVI, vindos de Sevilha.',
         t='As cores ficam separadas por pequenos rebordos de barro (aresta) ou por um traço de gordura (corda-seca), para não se misturarem no forno. Desenhos geométricos, estrelas e laçarias.',
         ver='O Palácio Nacional de Sintra.',
         d=lambda: ladrilhos(t_aresta) + grelha()),
    dict(id='az-enxaquetado', n='Enxaquetado', s='xadrez de cores lisas', pal='glossario-azulejo', re=r'enxaquetad',
         ep='Séc. XVI–XVII.',
         t='Azulejos de uma só cor, inteiros e cortados, arrumados como um xadrez ou um mosaico geométrico. Barato e muito elegante.',
         ver='Em igrejas e capelas dos séc. XVI e XVII.',
         d=lambda: ladrilhos(t_enx) + grelha()),
    dict(id='az-padrao', n='Azulejo de padrão', s='o desenho repete-se', pal='glossario-azulejo-padrao', re=r'azulejos? de padrao|azulejos? de padrão|tapete',
         ep='Séc. XVII, em azul e amarelo.',
         t='Cada azulejo tem só um bocado do desenho: juntando 4, 16 ou mais, forma-se o motivo, que se repete pela parede toda como um tapete. Forrava igrejas inteiras.',
         ver='Em naves e capelas-mores de igrejas do séc. XVII.',
         d=lambda: ladrilhos(t_padrao) + grelha()),
    dict(id='az-avulsa', n='Figura avulsa', s='um bonequinho em cada azulejo', pal='glossario-figura-avulsa', re=r'figura avulsa',
         ep='Séc. XVII–XVIII.',
         t='Azulejos brancos com uma pequena figura azul solta no meio: uma flor, um pássaro, um barco. Os cantos levam um sinal que, junto ao vizinho, faz um desenho.',
         ver='Em cozinhas, escadas e corredores de conventos e casas.',
         d=lambda: ladrilhos(t_avulsa) + grelha()),
    dict(id='az-painel', n='Painel azul e branco', s='uma pintura em azulejos', pal='glossario-azulejo', re=r'paineis de azulejo|painéis de azulejo|painel de azulejo',
         ep='Barroco (séc. XVIII).',
         t='Dezenas ou centenas de azulejos pintados como uma só tela, em azul sobre branco, com uma moldura à volta. Contam a vida de santos, caçadas, cidades.',
         ver='Em claustros, igrejas e palácios barrocos.',
         d=lambda: painel()),
    dict(id='az-fachada', n='Azulejo de fachada', s='a casa toda forrada', pal='glossario-azulejo', re=r'azulejos? de fachada|fachada azulejad|revestid[ao] a azulejo',
         ep='Séc. XIX e início do XX.',
         t='Padrões pequenos e repetidos, muitas vezes de fábrica, a cobrir a fachada inteira: protegem da chuva e enfeitam a rua. Moda trazida também por quem voltou do Brasil.',
         ver='Ovar, o Porto e Lisboa.',
         d=lambda: ladrilhos(t_fachada) + grelha()),
]

# ================================================================ 9. colunas e capitéis (19 nov 2026, tarde)
CX, FW = 60, 22  # eixo e largura do fuste


def entabl():
    return R(30, 4, 60, 6, 'gra') + R(34, 10, 52, 4, 'gra2')


def fuste(tipo='liso', top=34, base=98, w=FW):
    x = CX - w / 2
    if tipo == 'salom':
        esq, dir_ = [], []
        for i in range(17):
            y = top + (base - top) * i / 16
            o = 4 * math.sin(i * math.pi / 4)
            esq.append((x + 2 + o, y)); dir_.append((x + w - 2 + o, y))
        s = poly(esq + dir_[::-1], 'ouro')
        for i in range(8):  # parras da talha
            y = top + 4 + i * (base - top - 8) / 7
            s += E(CX + 4 * math.sin((i * 2 + 1) * math.pi / 4), y, 5, 2.4, 'verde', False, f'transform="rotate(-30 {g(CX)} {g(y)})"')
        return s
    s = R(x, top, w, base - top, 'gra') + R(x + w - 5, top, 4, base - top, 'gra2', False)
    if tipo == 'canelado':
        s += T(''.join(f'M{g(x + i * w / 6)} {top + 2}V{base - 2}' for i in range(1, 6)), 'gra2', 1.2)
    if tipo == 'torso':
        s += T(''.join(f'M{g(x)} {g(y)}L{g(x + w)} {g(y - 9)}' for y in frange(top + 10, base + .1, 6)), 'gra2', 1.6)
    return s


def base_atica(y=98, w=FW):
    return R(CX - w / 2 - 4, y, w + 8, 4, 'gra') + R(CX - w / 2 - 2, y - 3, w + 4, 3, 'gra') + R(CX - w / 2 - 7, y + 4, w + 14, 8, 'gra')


def coluna(cap, tipo='liso', base=True, cor_fundo='cal'):
    s = R(0, 0, 120, 120, cor_fundo, False) + R(0, CHAO, 120, 8, 'piso', False) + entabl()
    s += fuste(tipo, 34, 98 if base else CHAO)
    if base:
        s += base_atica()
    return s + cap


def cap_toscano():
    return (R(46, 14, 28, 6, 'gra') + P('M48 20H72Q72 28 68 29H52Q48 28 48 20Z', 'gra') + R(50, 30, 20, 3, 'gra2'))


def voluta(cx, cy, r, lado):
    d = f'M{g(cx)} {g(cy - r)}'
    for i in range(1, 15):
        a = -math.pi / 2 + lado * i * math.pi / 4
        rr = r * (1 - i / 17)
        d += f'L{g(cx + rr * math.cos(a))} {g(cy + rr * math.sin(a))}'
    return C(cx, cy, r, 'gra') + T(d, 'gra2', 1.2)


def acanto(y, n=4, h=10, w=24):
    s = ''
    for i in range(n):
        x = CX - w / 2 + (i + .5) * w / n
        s += P(f'M{g(x - w / n / 2)} {g(y)}Q{g(x - w / n / 2)} {g(y - h)} {g(x)} {g(y - h - 2)}Q{g(x + w / n / 2)} {g(y - h)} {g(x + w / n / 2)} {g(y)}Z', 'verde')
        s += T(f'M{g(x)} {g(y)}V{g(y - h + 1)}', 'gra2', .8)
    return s


def cap_jonico():
    return (R(44, 14, 32, 4, 'gra') + R(46, 18, 28, 8, 'gra') + ''.join(E(x, 24, 2.2, 3, 'gra2', False) for x in (54, 60, 66))
            + voluta(45, 24, 7, -1) + voluta(75, 24, 7, 1) + R(50, 30, 20, 3, 'gra2'))


def cap_corintio(volutas=False):
    s = P('M50 34L46 16H74L70 34Z', 'gra') + acanto(34, 4, 9, 22) + acanto(26, 3, 8, 26)
    s += P('M40 12H80L76 16H44Z', 'gra')
    if volutas:
        s += voluta(46, 21, 6, -1) + voluta(74, 21, 6, 1) + ''.join(E(x, 21, 2, 2.6, 'gra2', False) for x in (54, 60, 66))
    else:
        s += P('M46 17Q42 18 41 14', 'none') + T('M47 18Q42 19 42 13M73 18Q78 19 78 13', 'gra2', 1.6) + C(60, 14, 2.2, 'verde', False)
    return s


def cap_romanico():
    s = P('M42 14H78L70 34H50Z', 'gra') + R(40, 10, 40, 5, 'gra2')
    s += P('M50 33Q52 22 60 20Q68 22 70 33', 'none') + T('M50 33Q52 22 60 20Q68 22 70 33M46 16L54 32M74 16L66 32', 'gra2', 1.4)
    s += C(60, 26, 3.5, 'cal') + C(58.7, 25.5, .6, 'poche', False) + C(61.3, 25.5, .6, 'poche', False)  # a cara que espreita
    return s


def pilastra_d():
    s = cantaria(0, 0, 120, CHAO, 12) + R(0, CHAO, 120, 8, 'piso', False)
    s += R(48, 22, 24, 76, 'cal') + R(70, 22, 3, 76, 'gra2', False) + R(44, 14, 32, 8, 'cal') + R(46, 98, 28, 14, 'cal')
    s += T('M48 22h24M48 98h24', 'gra2', 1) + R(0, 4, 120, 6, 'gra2')
    return s


COLUNAS = [
    dict(id='toscana', n='Toscana', s='a mais simples', pal='glossario-coluna', re=r'toscan',
         ep='Renascimento e maneirismo (séc. XVI–XVII); depois em todo o lado.',
         t='Fuste liso, base simples e capitel de três peças lisas: a almofada redonda (equino), a placa quadrada por cima (ábaco) e um anel por baixo.',
         ver='Nos claustros e alpendres maneiristas e nas igrejas «chãs» do séc. XVII.',
         d=lambda: coluna(cap_toscano())),
    dict(id='dorica', n='Dórica', s='forte e canelada', pal='glossario-dorica', re=r'\bdoric',
         ep='Grécia antiga; volta no Renascimento e no neoclássico (séc. XVIII–XIX).',
         t='Parecida com a toscana, mas com o fuste cortado por caneluras, sulcos ao alto. Na grega nem tem base: assenta direta no chão.',
         ver='Em fachadas neoclássicas, tribunais e teatros do séc. XIX.',
         d=lambda: coluna(cap_toscano() + ''.join(R(x, 4, 4, 6, 'gra2', False) for x in (36, 50, 64, 78)), 'canelado', False)),
    dict(id='jonica', n='Jónica', s='os caracóis', pal='glossario-jonica', re=r'\bjonic',
         ep='Grécia antiga; Renascimento e neoclássico.',
         t='Reconhece-se pelas duas volutas, como caracóis enrolados de cada lado do capitel, com uma fiada de óvulos no meio.',
         ver='Nos portais renascentistas e nas fachadas neoclássicas.',
         d=lambda: coluna(cap_jonico(), 'canelado')),
    dict(id='corintia', n='Coríntia', s='folhas de acanto', pal='glossario-corintia', re=r'corinti',
         ep='Roma antiga; muito no Renascimento, barroco e neoclássico.',
         t='O capitel é um cesto coberto por duas fiadas de folhas de acanto, com pequenas volutas nos cantos. É a mais rica das ordens.',
         ver='No Templo Romano de Évora e em muitos retábulos e fachadas.',
         d=lambda: coluna(cap_corintio(), 'canelado')),
    dict(id='composita', n='Compósita', s='caracóis sobre folhas', pal='glossario-capitel', re=r'composit',
         ep='Roma antiga; Renascimento e barroco.',
         t='Junta as duas: as volutas grandes da jónica por cima das folhas de acanto da coríntia.',
         ver='Em retábulos e portais dos séc. XVI–XVIII.',
         d=lambda: coluna(cap_corintio(True), 'liso')),
    dict(id='capitel-romanico', n='Capitel românico', s='bichos, folhas e caras', pal='glossario-capitel', re=r'capite(l|is) (historiad|romanic|vegetalist|zoomorf|antropomorf)|historiad',
         ep='Românico (séc. XII–XIII).',
         t='Um bloco de pedra em forma de tronco de pirâmide virado ao contrário, esculpido com folhas, animais, monstros ou cenas. Quando conta uma história chama-se historiado.',
         ver='Nos portais das igrejas românicas do Minho, Douro e Beiras.',
         d=lambda: coluna(cap_romanico(), 'liso')),
    dict(id='torsa', n='Coluna torsa', s='torcida como uma corda', pal='glossario-coluna-torsa', re=r'colunas? (torsa|torcida|retorcida|helicoidal)|\btorsas?\b',
         ep='Manuelino (c. 1490–1530).',
         t='O fuste parece torcido, como uma corda ou um tronco que gira. É uma das marcas do manuelino, nos pelourinhos, portais e naves.',
         ver='Na Igreja de Jesus (Setúbal) e em muitos pelourinhos manuelinos.',
         d=lambda: coluna(R(44, 14, 32, 6, 'gra') + R(48, 20, 24, 10, 'gra') + ''.join(C(x, 25, 2.2, 'gra2', False) for x in (52, 60, 68)), 'torso')),
    dict(id='salomonica', n='Coluna salomónica', s='em espiral, dourada', pal='glossario-talha', re=r'salomonic|pseudo-salomonic',
         ep='Barroco nacional e joanino (c. 1680–1750).',
         t='Uma coluna que sobe em espiral, coberta de parras, cachos e pássaros, quase sempre em talha dourada. É a coluna dos retábulos barrocos.',
         ver='Nos altares de talha dourada de quase todas as igrejas.',
         d=lambda: coluna(P('M50 34L46 16H74L70 34Z', 'ouro') + acanto(34, 4, 9, 22).replace('var(--m-verde)', 'var(--m-ouro)') + R(42, 12, 36, 4, 'ouro'), 'salom', True, 'verm')),
    dict(id='pilastra', n='Pilastra', s='a coluna achatada contra a parede', pal='glossario-pilastra', re=r'pilastra',
         ep='Renascimento em diante; marca as esquinas e divide as fachadas.',
         t='Um pilar plano, preso à parede, com base e capitel como uma coluna. Não aguenta muito peso: serve para dar ritmo e marcar as esquinas.',
         ver='Nas esquinas e frontarias de igrejas e solares dos séc. XVII–XVIII.',
         d=pilastra_d),
]

# ================================================================ 10. cruzeiros e pelourinhos
def degraus(cx=60, y=CHAO, n=3, w=60, h=5):
    return ''.join(R(cx - (w - i * 14) / 2, y - (i + 1) * h, w - i * 14, h, 'gra') for i in range(n))


def haste(cx=60, top=40, y=97, w=8, tipo='liso'):
    s = R(cx - w / 2 - 3, y - 6, w + 6, 6, 'gra') + R(cx - w / 2, top, w, y - 6 - top, 'gra') + R(cx + w / 2 - 2, top, 2, y - 6 - top, 'gra2', False)
    if tipo == 'torso':
        s += T(''.join(f'M{g(cx - w / 2)} {g(yy)}L{g(cx + w / 2)} {g(yy - 5)}' for yy in frange(top + 6, y - 6, 4)), 'gra2', 1.2)
    return s + R(cx - w / 2 - 2.5, top - 4, w + 5, 4, 'gra')


def cruz(cx=60, top=10, h=30, br=9, w=4, cor='gra'):
    return R(cx - w / 2, top, w, h, cor) + R(cx - br, top + h * .28, br * 2, w, cor)


def cruz_flor(cx=60, top=10, h=30, br=10):
    s = cruz(cx, top, h, br, 4)
    for x, y, rot in ((cx, top - 1, 0), (cx - br - 1, top + h * .28 + 2, -90), (cx + br + 1, top + h * .28 + 2, 90)):
        s += P(f'M{g(x)} {g(y - 5)}Q{g(x + 4)} {g(y - 1)} {g(x)} {g(y + 2)}Q{g(x - 4)} {g(y - 1)} {g(x)} {g(y - 5)}Z', 'gra', True, f'transform="rotate({rot} {g(x)} {g(y)})"')
    return s


def cristo(cx=60, y=21):
    return (C(cx, y - 1, 3, 'cal') + P(f'M{g(cx - 10)} {g(y + 2)}L{g(cx + 10)} {g(y + 2)}L{g(cx + 3)} {g(y + 6)}L{g(cx + 2.5)} {g(y + 22)}L{g(cx - 2.5)} {g(y + 22)}L{g(cx - 3)} {g(y + 6)}Z', 'cal'))


def cruzeiro_d(cabeca, tipo='liso'):
    return ceu() + degraus() + haste(tipo=tipo) + cabeca


def alminhas_d():
    s = ceu() + R(14, 20, 92, CHAO - 20, 'cal') + R(14, 18, 92, 4, 'gra')
    s += R(34, 34, 52, 50, 'gra') + R(40, 40, 40, 38, 'azul')
    s += P('M40 78V66Q46 60 50 66Q55 58 60 66Q65 58 70 66Q74 60 80 66V78Z', 'verm') + P('M44 78V70Q48 66 52 70Q56 64 60 70Q64 64 68 70Q72 66 76 70V78Z', 'ouro')
    s += ''.join(C(x, 72, 2.4, 'cal') for x in (48, 60, 72)) + cruz(60, 42, 18, 6, 2.4, 'cal')
    s += cruz(60, 8, 18, 6, 3) + R(50, 88, 20, 10, 'mad') + R(57, 90, 6, 1.6, 'poche', False)
    return s


def pelourinho_d(remate, tipo='liso'):
    s = ceu() + degraus(n=4, w=70, h=4) + haste(top=42, y=96, w=9, tipo=tipo)
    s += T('M51 46h-8v5M69 46h8v5', 'ferro', 1.6)  # os braços de ferro
    return s + remate


def gaiola():
    s = R(46, 34, 28, 4, 'gra') + R(48, 16, 3, 18, 'gra') + R(69, 16, 3, 18, 'gra') + R(58.5, 16, 3, 18, 'gra')
    s += R(46, 12, 28, 4, 'gra') + P('M48 12Q60 2 72 12Z', 'gra') + T('M60 4V-2M56 0h8', 'ferro', 1.2)
    return s


CRUZEIROS = [
    dict(id='cruzeiro', n='Cruzeiro', s='a cruz de pedra no adro', pal='glossario-cruzeiro', re=r'(^|\| )cruzeiros?\b',
         ep='Sobretudo séc. XVI–XVIII; ainda hoje se erguem.',
         t='Uma cruz alta de pedra sobre uma coluna e uns degraus. Marca o adro das igrejas, as encruzilhadas e a entrada das terras, e era ponto de procissões.',
         ver='Em quase todas as freguesias, sobretudo no Norte e nas Beiras.',
         d=lambda: cruzeiro_d(cruz(60, 6, 30, 10, 5))),
    dict(id='calvario', n='Cruzeiro com Cristo', s='o crucificado de um lado', pal='glossario-cruzeiro', re=r'calvario|cruzeiro.{0,80}(crucificad|cristo)',
         ep='Séc. XVI–XVIII.',
         t='No alto, a figura de Cristo crucificado esculpida na própria pedra; do outro lado vê-se muitas vezes Nossa Senhora. Chama-se também calvário.',
         ver='Nos adros e nas estradas antigas do Minho e de Trás-os-Montes.',
         d=lambda: cruzeiro_d(cruz(60, 4, 34, 12, 6) + cristo(60, 16))),
    dict(id='cruzeiro-coberto', n='Cruzeiro coberto', s='com alpendre de quatro colunas', pal='glossario-alpendre', re=r'cruzeiro.{0,40}(alpendr|cobert)|alpendre.{0,40}cruzeiro',
         ep='Séc. XVII–XVIII.',
         t='O cruzeiro fica abrigado debaixo de um pequeno telhado de pedra ou telha, assente em quatro colunas. Dava sombra a quem rezava ou esperava a procissão.',
         ver='Em algumas terras do Minho e da Beira Alta.',
         d=lambda: ceu() + degraus(w=96, n=2) + ''.join(R(x, 30, 6, CHAO - 40, 'gra') for x in (20, 94)) + poly([(10, 32), (60, 8), (110, 32)], 'telha') + R(12, 30, 96, 4, 'gra')
         + R(56, 64, 8, 38, 'gra') + R(53, 98, 14, 4, 'gra') + cruz(60, 38, 26, 9, 4)),
    dict(id='cruz-florenciada', n='Cruz florenciada', s='braços acabados em flor', pal='glossario-cruzeiro', re=r'florenciad|flordelisad',
         ep='Gótico ao barroco.',
         t='As pontas dos braços da cruz abrem-se como flores-de-lis. É uma das cruzes mais vistas nos cruzeiros e nos remates das igrejas.',
         ver='No alto de cruzeiros e de frontões.',
         d=lambda: cruzeiro_d(cruz_flor(60, 8, 30, 11))),
    dict(id='alminhas', n='Alminhas', s='o painel das almas do Purgatório', pal=None, re=r'alminhas',
         ep='Séc. XVII–XX.',
         t='Um nicho na parede ou um pequeno oratório à beira do caminho, com almas entre as chamas a pedir orações e esmola. Quase sempre tem uma caixa para a moeda.',
         ver='À beira das estradas antigas e nas encruzilhadas, sobretudo no Norte.',
         d=alminhas_d),
    dict(id='pelourinho', n='Pelourinho', s='a coluna da justiça da terra', pal='glossario-pelourinho', re=r'(^|\| )pelourinhos?\b',
         ep='Sobretudo séc. XVI, com os forais manuelinos.',
         t='Uma coluna de pedra na praça, sinal de que a terra tinha concelho e justiça própria. Os braços de ferro serviam para prender e mostrar os condenados.',
         ver='Nas praças das sedes de concelho antigas, mais de 400 pelo país.',
         d=lambda: pelourinho_d(R(48, 30, 24, 8, 'gra') + P('M50 30Q50 16 60 10Q70 16 70 30Z', 'gra') + T('M54 28Q56 18 60 14M66 28Q64 18 60 14', 'gra2', 1) + C(60, 8, 2.4, 'gra'))),
    dict(id='pelourinho-gaiola', n='Pelourinho de gaiola', s='remate como uma lanterna', pal='glossario-pelourinho', re=r'pelourinho.*gaiola|gaiola.{0,60}pelourinho',
         ep='Manuelino (séc. XVI).',
         t='O alto da coluna abre-se numa pequena «gaiola» de colunelos, com cobertura em cúpula ou pirâmide. Um dos remates mais comuns nos pelourinhos manuelinos.',
         ver='Em muitos pelourinhos do Alentejo e das Beiras.',
         d=lambda: pelourinho_d(gaiola(), 'torso')),
    dict(id='pelourinho-esfera', n='Pelourinho com esfera', s='a esfera armilar de D. Manuel', pal='glossario-esfera', re=r'pelourinho.*esferas? armilar',
         ep='Manuelino (c. 1495–1521).',
         t='No alto, a esfera armilar, o emblema do rei D. Manuel I, muitas vezes com a cruz de Cristo ou um catavento por cima.',
         ver='Em pelourinhos de terras com foral manuelino.',
         d=lambda: pelourinho_d(R(50, 32, 20, 6, 'gra') + esfera(60, 20, 11) + T('M60 9V3', 'ferro', 1.4), 'torso')),
]

# ================================================================ 11. motivos manuelinos
def esfera(cx, cy, r):
    s = C(cx, cy, r, 'bronze') + C(cx, cy, r * .8, 'ceu1', False)
    s += E(cx, cy, r, r * .3, 'none') + E(cx, cy, r * .3, r, 'none')
    s += P(f'M{g(cx - r * .9)} {g(cy + r * .4)}L{g(cx + r * .9)} {g(cy - r * .4)}', 'none') + T(f'M{g(cx - r * .95)} {g(cy + r * .3)}L{g(cx + r * .95)} {g(cy - r * .3)}', 'ouro', r * .18)
    s += T(f'M{g(cx)} {g(cy - r - 3)}V{g(cy + r + 3)}', 'ferro', 1.2) + C(cx, cy, r * .12, 'ouro', False)
    return s


def cruz_cristo(cx, cy, r):
    br = []
    for k in range(4):
        a = k * math.pi / 2
        pts_ = [(0, -r * .2), (r, -r * .55), (r * .82, 0), (r, r * .55), (0, r * .2)]
        br.append([(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts_])
    s = ''.join(poly(b, 'verm') for b in br) + R(cx - r * .2, cy - r * .2, r * .4, r * .4, 'verm', False)
    s += T(f'M{g(cx - r * .72)} {g(cy)}H{g(cx + r * .72)}M{g(cx)} {g(cy - r * .72)}V{g(cy + r * .72)}', 'cal', r * .12)
    return s


def corda(d_pts, w=7):
    """corda torcida ao longo de uma linha: o traço grosso e as voltas por cima"""
    d = 'M' + pts(d_pts)
    return (T(d, 'gra', w) + T(d, 'gra2', w * .55, f'stroke-dasharray="{g(w * .5)} {g(w * .5)}"'))


def arco_pts(cx, cy, rx, ry, n=24):
    return [(cx - rx * math.cos(math.pi * i / n), cy - ry * math.sin(math.pi * i / n)) for i in range(n + 1)]


def no_d():
    s = R(0, 0, 120, 120, 'cal', False) + corda([(4, 60), (36, 60)], 8) + corda([(84, 60), (116, 60)], 8)
    s += T('M36 60C36 30 84 30 84 60C84 90 36 90 36 60C36 45 60 40 66 54C72 68 52 76 48 62', 'gra', 8)
    s += T('M36 60C36 30 84 30 84 60C84 90 36 90 36 60C36 45 60 40 66 54C72 68 52 76 48 62', 'gra2', 4.4, 'stroke-dasharray="4 4"')
    return s


def troncos_d():
    s = R(0, 0, 120, 120, 'cal', False) + R(36, 30, 48, CHAO - 30, 'mad') + R(36, CHAO, 48, 8, 'piso', False)
    for x in (28, 92):
        s += P(f'M{x - 5} {CHAO}C{x - 7} 80 {x - 3} 50 {x - 4} 20L{x + 4} 20C{x + 3} 50 {x + 7} 80 {x + 5} {CHAO}Z', 'gra')
        for y, l in ((34, -1), (52, 1), (70, -1), (88, 1)):
            s += P(f'M{x} {y}l{l * 9} -4l{l * 1} 4Z', 'gra') + E(x + l * 9.4, y - 2, 1.4, 2.4, 'gra2', False)
    s += T('M24 24C40 4 80 4 96 24', 'gra', 7) + ''.join(E(x, y, 3.5, 2, 'verde', False, f'transform="rotate({r} {x} {y})"') for x, y, r in ((40, 12, -20), (60, 8, 0), (80, 12, 20), (32, 18, -40), (88, 18, 40)))
    return s


def escudo_d():
    s = R(0, 0, 120, 120, 'cal', False) + P('M30 14H90V64C90 92 60 108 60 108C60 108 30 92 30 64Z', 'verm')
    s += P('M38 22H82V62C82 84 60 98 60 98C60 98 38 84 38 62Z', 'cal')
    for x, y in ((24 + 36, 32), (48, 52), (60, 52), (72, 52), (60, 72)):
        s += P(f'M{x - 5} {y - 7}H{x + 5}V{y + 3}Q{x + 5} {y + 7} {x} {y + 8}Q{x - 5} {y + 7} {x - 5} {y + 3}Z', 'azul')
        s += ''.join(C(x + dx, y + dy, .9, 'cal', False) for dx, dy in ((-2.4, -3.5), (2.4, -3.5), (0, -.5), (-2.4, 2.5), (2.4, 2.5)))
    for x, y in ((34, 22), (86, 22), (34, 44), (86, 44), (36, 68), (84, 68), (46, 88), (74, 88)):
        s += R(x - 2.5, y - 2, 5, 5, 'ouro', False) + R(x - 3, y - 4, 1.6, 2, 'ouro', False) + R(x + 1.4, y - 4, 1.6, 2, 'ouro', False)
    s += P('M36 14Q60 -2 84 14Z', 'ouro') + ''.join(C(x, 6, 2, 'ouro') for x in (44, 60, 76))
    return s


def conchas_d():
    s = cantaria(0, 0, 120, 120, 14)
    for cx, cy, r in ((60, 64, 34), (20, 22, 12), (100, 22, 12)):
        s += P(f'M{g(cx)} {g(cy + r * .7)}L{g(cx - r)} {g(cy - r * .1)}A{g(r)} {g(r)} 0 0 1 {g(cx + r)} {g(cy - r * .1)}Z', 'cal')
        s += T(''.join(f'M{g(cx)} {g(cy + r * .7)}L{g(cx + r * math.cos(math.pi + a))} {g(cy - r * .1 + r * math.sin(math.pi + a) * .95)}' for a in [i * math.pi / 8 for i in range(1, 8)]), 'gra2', max(.8, r / 30))
        s += R(cx - r * .25, cy + r * .6, r * .5, r * .2, 'cal')
    return s


MANUELINOS = [
    dict(id='esfera-armilar', n='Esfera armilar', s='o emblema de D. Manuel', pal='glossario-esfera', re=r'esferas? armilar',
         ep='Manuelino (c. 1495–1521); volta na bandeira de 1911.',
         t='Um globo feito de anéis cruzados, o instrumento dos astrónomos e navegadores. D. Manuel I usou-o como emblema pessoal, e espalhou-o por portais, janelas e pelourinhos.',
         ver='No Mosteiro dos Jerónimos, na Torre de Belém e em muitos pelourinhos.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + esfera(60, 58, 40)),
    dict(id='cruz-cristo', n='Cruz de Cristo', s='a cruz das velas das naus', pal='glossario-cruz-cristo', re=r'cruz(es)? (de|da ordem de) cristo',
         ep='Desde o séc. XIV; símbolo das Descobertas.',
         t='Cruz vermelha de braços que alargam nas pontas, com uma cruz branca dentro. Era a insígnia da Ordem de Cristo, que pagou parte das viagens marítimas.',
         ver='No Convento de Cristo (Tomar), nas velas das naus e em portais manuelinos.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + cruz_cristo(60, 60, 46)),
    dict(id='corda', n='Corda', s='o cabo dos navios em pedra', pal='glossario-cordame', re=r'cordame|calabre|\bcordas?\b',
         ep='Manuelino (c. 1490–1530).',
         t='Uma corda grossa e torcida, esculpida na pedra, a contornar portas, janelas e arcos. Lembra os cabos dos navios das Descobertas.',
         ver='Na Janela do Capítulo (Tomar) e em centenas de portas manuelinas.',
         d=lambda: R(0, 0, 120, 120, 'cal', False) + R(36, 44, 48, CHAO - 44, 'mad') + R(0, CHAO, 120, 8, 'piso', False)
         + corda([(30, CHAO)] + arco_pts(60, 46, 30, 30) + [(90, CHAO)], 8)),
    dict(id='no', n='Nó', s='a corda atada', pal='glossario-no-manuelino', re=r'\bnos? (manuelin|de corda|gordio)|nos e cordas|cordas e nos',
         ep='Manuelino.',
         t='A corda dá uma volta e ata-se num nó, muitas vezes no alto de um arco ou ao meio de uma janela. É um dos motivos mais finos do manuelino.',
         ver='No Convento de Cristo (Tomar) e no Mosteiro de Jesus (Setúbal).',
         d=no_d),
    dict(id='troncos', n='Troncos e ramos', s='a pedra que parece árvore', pal='glossario-manuelino', re=r'troncos?.{0,30}(podad|cortad|nodos|ramos)|naturalist',
         ep='Manuelino final (c. 1510–1530).',
         t='Colunas e molduras feitas como troncos de árvore, com os ramos cortados e folhas. O manuelino gosta de trazer a natureza para dentro da pedra.',
         ver='No portal da Igreja da Golegã e na Janela do Capítulo (Tomar).',
         d=troncos_d),
    dict(id='escudo-real', n='Escudo real', s='as quinas e os castelos', pal='glossario-escudo', re=r'escudos? (real|reais|regio|nacional|de portugal|das quinas)|\bquinas\b',
         ep='Desde a fundação; muito usado no manuelino.',
         t='As cinco quinas azuis (escudetes com cinco pontos) dentro de uma bordadura vermelha com castelos, debaixo da coroa. Marca obra feita por ordem do rei.',
         ver='Sobre os portais de igrejas, paços e misericórdias.',
         d=escudo_d),
    dict(id='conchas', n='Conchas', s='o mar esculpido', pal='glossario-manuelino', re=r'\bconchas?\b|\bvieiras\b',
         ep='Manuelino e renascimento; a vieira é também o sinal dos peregrinos.',
         t='Conchas de vieira abertas em leque, sozinhas ou em fiada, no alto de nichos e portais. No manuelino juntam-se a algas, corais e cordas.',
         ver='Nos nichos renascentistas e nos portais manuelinos.',
         d=conchas_d),
]

# ================================================================ famílias
FAMILIAS = [
    ('remates', 'Remates e coberturas', 'O alto de um edifício diz muito: como acaba a parede, o telhado, a torre.', V1, REMATES),
    ('torres', 'Torres', 'Onde ficam os sinos, e como acaba a torre, ajudam a datar uma igreja.', V1, TORRES),
    ('portais', 'Portais e frontões', 'O portal é o cartão de visita do edifício; o frontão por cima mostra a época.', V1, PORTAIS),
    ('arcos', 'Arcos', 'Os livros descrevem quase todas as portas, janelas e capelas-mores pelo arco. Toca em «Ver como se traça» para ver os centros do compasso.', '0 0 200 190', ARCOS),
    ('plantas', 'Plantas de igreja', 'Vista de cima, uma igreja é uma forma simples. O altar fica em cima, a porta em baixo.', VP, PLANTAS),
    ('abobadas', 'Abóbadas e tetos', 'Olha para cima: a maneira de cobrir o espaço mudou muito de época para época.', VA, ABOBADAS),
    ('janelas', 'Janelas', 'A forma da janela conta a época, a riqueza e até para que servia a sala.', V1, JANELAS),
    ('azulejo', 'Azulejo', 'Cinco séculos de azulejo em Portugal, do geométrico ao azul e branco e às fachadas.', V1, AZULEJOS),
    ('colunas', 'Colunas e capitéis', 'O capitel, no alto da coluna, é a maneira mais rápida de saber a época: folhas, caracóis ou nada.', V1, COLUNAS),
    ('cruzeiros', 'Cruzeiros e pelourinhos', 'As cruzes dos adros e caminhos, e as colunas da justiça nas praças dos concelhos.', V1, CRUZEIROS),
    ('manuelino', 'Motivos manuelinos', 'Cordas, esferas, cruzes e troncos: o mar e a natureza em pedra, no tempo de D. Manuel I.', V1, MANUELINOS),
]


def main():
    s = (raiz / 'palavras.js').read_text(encoding='utf-8')
    PAL = json.loads(s[s.index('{'):s.rindex('}') + 1])
    pids = {p[0] for p in PAL['p']}
    out, ids = [], set()
    for fid, nome, frase, vb, lst in FAMILIAS:
        fam = {'id': fid, 'n': nome, 't': frase, 'v': vb, 'c': []}
        if fid == 'arcos':
            fam['vk'] = '-30 -20 260 262'  # com a construção à vista cabem os centros do compasso
        for x in lst:
            assert x['id'] not in ids, x['id']
            ids.add(x['id'])
            assert x['pal'] is None or x['pal'] in pids, (x['id'], x['pal'])
            if fid == 'arcos':
                d, k = arco_svg(x['f'])
            else:
                d, k = x['d'](), None
            v = {'id': x['id'], 'n': x['n'], 's': x['s'], 'ep': x['ep'], 't': x['t'], 'ver': x['ver'], 'pal': x['pal'], 're': x['re'], 'd': d}
            if k:
                v['k'] = k
            fam['c'].append(v)
        out.append(fam)
    corpo = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    ui = (raiz / 'ferramentas' / 'formas_ui.js').read_text(encoding='utf-8')
    cab = ('// «Ler um monumento»: famílias de formas e jogo «Que forma é esta?» (19 nov 2026). Gerado por ferramentas/formas.py '
           '(dados) e ferramentas/formas_ui.js (código): não editar à mão. Desenhos e textos próprios do De Caminho, CC BY 4.0.\n')
    (raiz / 'formas.js').write_text(cab + 'const FORMAS = ' + corpo + ';\n' + ui, encoding='utf-8')
    n = sum(len(f['c']) for f in out)
    print(f'formas.js: {len(out)} famílias, {n} formas, {len(corpo) // 1024} KB')


if __name__ == '__main__':
    main()
