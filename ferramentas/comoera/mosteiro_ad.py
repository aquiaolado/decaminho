#!/usr/bin/env python3
"""Desenhos «Como era»: planta do mosteiro cisterciense e painéis de vinhetas «antes e depois».

Escreve mosteiro_ad.json ao lado deste script, com as chaves:
  "mosteiro/planta"            (planta, 18 peças de conteudo/mosteiro.json)
  "ad/<caso>/antes|depois"     (4 casos de conteudo/antesdepois.json, painel 3 colunas)
Cores só por material (var(--m-…)); contorno class="ln". Desenhos próprios, CC BY 4.0.
"""
import json, math, pathlib

aqui = pathlib.Path(__file__).resolve().parent
raiz = aqui.parent

# ---------------------------------------------------------------- ajudas (copiadas de esquemas_cor.py)
LN = 'class="ln"'


def _f(cor):
    return cor if cor == 'none' or cor.startswith('url(') else f'var(--m-{cor})'


def R(x, y, w, h, cor, ln=True, extra=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def RR(x, y, w, h, rx, cor, ln=True, extra=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def P(d, cor='none', ln=True, extra=''):
    f = 'none' if cor == 'none' else f'var(--m-{cor})'
    return f'<path d="{d}" fill="{f}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def T(d, cor, w=1, extra=''):
    return f'<path d="{d}" fill="none" stroke="var(--m-{cor})" stroke-width="{w:g}" stroke-linecap="round" stroke-linejoin="round"{(" " + extra) if extra else ""}/>'


def C(cx, cy, r, cor, ln=True, extra=''):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def E(cx, cy, rx, ry, cor, ln=True, extra=''):
    return f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def frange(a, b, p):
    v = a
    while v < b - .01:
        yield round(v, 2)
        v += p


def cruz(x, y, h=24, cor='gra2', w=3.4):
    return T(f'M{x:g} {y:g}v-{h:g}M{x - h * .3:g} {y - h * .66:g}h{h * .6:g}', cor, w)


def vao(x0, x1, ymola, ychao):
    r = (x1 - x0) / 2
    return f'M{x0:g} {ychao:g}V{ymola:g}A{r:g} {r:g} 0 0 1 {x1:g} {ymola:g}V{ychao:g}Z'


def ondas(x0, x1, y, a=1.6, w=10, cor='cal'):
    d = f'M{x0:g} {y:g}' + ''.join(f'q{w / 4:g} -{a:g} {w / 2:g} 0t{w / 2:g} 0' for _ in frange(x0, x1, w))
    return T(d, cor, .9, 'opacity=".7"')


def polig(cx, cy, r, n, rot=0):
    return 'M' + 'L'.join(f'{cx + r * math.cos(math.radians(rot + 360 * i / n)):.1f} {cy + r * math.sin(math.radians(rot + 360 * i / n)):.1f}' for i in range(n)) + 'Z'


def estrela(cx, cy, r1, r2, n, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + 180 * i / n)
        pts.append(f'{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


# ---------------------------------------------------------------- figuras pequenas
def pessoa(x, yf, h=20, corpo='pano', cab='pele', bracos=None):
    r = h * .17
    s = P(f'M{x - h * .2:g} {yf:g}L{x - h * .14:g} {yf - h + 2 * r:g}Q{x:g} {yf - h + 1.6 * r:g} {x + h * .14:g} {yf - h + 2 * r:g}L{x + h * .2:g} {yf:g}Z', corpo)
    if bracos == 'cima':
        s += T(f'M{x - h * .12:g} {yf - h * .6:g}l-{h * .14:g} -{h * .3:g}M{x + h * .12:g} {yf - h * .6:g}l{h * .14:g} -{h * .3:g}', corpo, 2)
    return s + C(x, yf - h + r, r, cab)


def frade(x, yf, h=20):
    r = h * .17
    return pessoa(x, yf, h, 'mad') + P(f'M{x - r:g} {yf - h + r:g}a{r:g} {r:g} 0 0 1 {2 * r:g} 0l2 4h-{2 * r + 4:g}Z', 'mad', False, 'opacity=".9"') + T(f'M{x - h * .15:g} {yf - h * .45:g}h{h * .3:g}', 'cal', 1)


def freira(x, yf, h=20):
    r = h * .17
    return pessoa(x, yf, h, 'noite') + P(f'M{x - r - 1.5:g} {yf - h + r + 2:g}a{r + 1.5:g} {r + 2:g} 0 0 1 {2 * r + 3:g} 0l1 6h-{2 * r + 5:g}Z', 'noite', False) + C(x, yf - h + r + .8, r * .75, 'pele', False) + T(f'M{x - r * .8:g} {yf - h + 2 * r + 2:g}h{r * 1.6:g}', 'cal', 1.4)


def soldado(x, yf, h=20, cravo_=False):
    r = h * .17
    s = pessoa(x, yf, h, 'verde') + P(f'M{x - r - 1.5:g} {yf - h + r:g}a{r + 1.5:g} {r + 1.5:g} 0 0 1 {2 * r + 3:g} 0Z', 'verde')
    s += T(f'M{x + h * .22:g} {yf - h * .2:g}L{x + h * .3:g} {yf - h * 1.05:g}', 'ferro', 1.8)
    if cravo_:
        s += cravo(x + h * .31, yf - h * 1.1, 2.4)
    return s


def cravo(x, y, r=3):
    return T(f'M{x:g} {y:g}l-1 {r * 2:g}', 'verde', 1) + C(x, y, r, 'verm', True) + T(f'M{x - r * .6:g} {y - r * .3:g}l{r * .6:g} {r * .5:g}l{r * .6:g} -{r * .5:g}', 'cal', .6, 'opacity=".6"')


def palmeira(x, yf, h=30):
    s = T(f'M{x:g} {yf:g}q2 -{h / 2:g} -1 -{h:g}', 'mad', 2.4)
    tx, ty = x - 1, yf - h
    for a in (-160, -120, -60, -20, 200):
        dx, dy = 11 * math.cos(math.radians(a)), 11 * math.sin(math.radians(a))
        s += P(f'M{tx:g} {ty:g}q{dx * .5 - dy * .25:.1f} {dy * .5 + dx * .25:.1f} {dx:.1f} {dy + 3:.1f}q-{dx * .5:.1f} -{dy * .2 - 2:.1f} -{dx:.1f} -{dy + 3:.1f}Z', 'verde', False)
    return s


def arvore(x, yf, r=8):
    return R(x - 1.5, yf - r, 3, r, 'mad', False) + C(x, yf - r * 1.5, r, 'verde') + C(x - r * .5, yf - r * 1.2, r * .6, 'verde', False, 'opacity=".8"')


def casinha(x, yf, w=16, h=12, cor='cal', tel='telha'):
    return R(x, yf - h, w, h, cor) + P(f'M{x - 2:g} {yf - h:g}L{x + w / 2:g} {yf - h - w * .4:g}L{x + w + 2:g} {yf - h:g}Z', tel) + R(x + w / 2 - 2, yf - 6, 4, 6, 'mad', False)


def barco(x, y, w=40, bandeira='verm', velas=True, cruz_=False):
    s = P(f'M{x:g} {y:g}h{w:g}l-6 8h-{w - 12:g}Z', 'mad')
    m = x + w / 2
    s += T(f'M{m:g} {y:g}v-{w * .7:g}', 'mad', 1.4)
    if velas:
        s += P(f'M{m - w * .3:g} {y - w * .62:g}h{w * .6:g}q-3 {w * .25:g} 0 {w * .5:g}h-{w * .6:g}q3 -{w * .25:g} 0 -{w * .5:g}Z', 'cal')
    s += R(m, y - w * .7 - 1, 9, 6, 'cal' if cruz_ else bandeira)
    if cruz_:
        s += T(f'M{m + 4.5:g} {y - w * .7 - 1:g}v6M{m:g} {y - w * .7 + 2:g}h9', 'verm', 1.6)
    return s


def livros(x0, x1, y, h, cores=('verm', 'azul', 'verde', 'ouro', 'mad', 'pano', 'telha')):
    s, i, x = '', 0, x0
    while x < x1 - 2:
        w = 3 + (i * 7) % 3
        hh = h - (i * 5) % 4
        s += R(x, y - hh, min(w, x1 - x), hh, cores[i % len(cores)], True, 'stroke-width=".6"')
        x += w
        i += 1
    return s


def estante(x, y, w, h, prat=3, cheia=True, cores=None):
    s = R(x, y, w, h, 'mad')
    s += R(x + 3, y + 3, w - 6, h - 6, 'cal', False, 'opacity=".35"')
    ph = (h - 6) / prat
    for i in range(prat):
        yb = y + 3 + ph * (i + 1)
        if cheia:
            s += livros(x + 3, x + w - 3, yb - .5, ph - 3, cores) if cores else livros(x + 3, x + w - 3, yb - .5, ph - 3)
        s += R(x + 2, yb - 1, w - 4, 2, 'mad', False)
    return s


def coroa(cx, cy, w=16):
    h = w * .6
    return P(f'M{cx - w / 2:g} {cy:g}l-1 -{h:g}l{w * .25:g} {h * .5:g}l{w * .25 + 1:g} -{h * .7:g}l{w * .25 + 1:g} {h * .7:g}l{w * .25:g} -{h * .5:g}l-1 {h:g}Z', 'ouro') + R(cx - w / 2, cy, w, 3, 'ouro')


def bandeira(x, y, h=14, cor='verm', cor2=None):
    s = T(f'M{x:g} {y:g}v-{h:g}', 'ferro', 1.2) + R(x, y - h, 10, 6.5, cor)
    if cor2:
        s += R(x, y - h, 4, 6.5, cor2, False)
    return s


# ================================================================ 1. PLANTA DO MOSTEIRO
def planta():
    W, H = 340, 300
    # salas: (x, y, w, h)
    S = {
        'igreja_nave': (40, 30, 160, 48), 'transepto': (200, 8, 32, 92), 'capela': (232, 36, 30, 36),
        'claustro': (100, 82, 96, 96),
        'sacristia': (196, 102, 44, 20), 'livraria': (196, 122, 44, 16), 'capitulo': (196, 138, 44, 34), 'dormitorio': (196, 172, 44, 28),
        'cozinha': (100, 178, 40, 54), 'refeitorio': (140, 178, 56, 54),
        'conversos': (50, 82, 50, 68), 'celeiro': (50, 150, 50, 42), 'adega': (50, 192, 50, 40),
        'portaria': (14, 82, 36, 30), 'hospedaria': (8, 122, 42, 54),
        'enfermaria': (252, 170, 70, 56), 'cemiterio': (288, 16, 46, 84),
    }
    igreja_d = 'M40 30H200V8H232V36H262A18 18 0 0 1 262 72H232V100H200V78H40Z'

    b = R(0, 0, W, H, 'chao', False, 'opacity=".55"')
    b += P(igreja_d, 'piso', False)
    for k, (x, y, w, h) in S.items():
        if k in ('igreja_nave', 'transepto', 'capela', 'cemiterio'):
            continue
        b += R(x, y, w, h, 'piso', False)
    # caminho de entrada
    b += P('M0 94h14v8H0Z', 'terra', False, 'opacity=".6"')

    p = {}
    nx = [50 + 20 * i for i in range(8)]
    p['igreja'] = (P(igreja_d, 'cal', False) + R(40, 30, 160, 48, 'cpd', False, 'opacity=".5"')
                   + ''.join(R(x - 2.5, 41, 5, 5, 'gra') + R(x - 2.5, 62, 5, 5, 'gra') for x in nx if x < 130)
                   + R(203, 12, 26, 84, 'cpd', False, 'opacity=".5"') + R(232, 39, 30, 30, 'ouro', False, 'opacity=".25"')
                   + P('M244 54m18 0a18 18 0 0 0 0 0', 'none') + P('M262 39A15 15 0 0 1 262 69Z', 'ouro', False, 'opacity=".35"')
                   + R(262, 48, 7, 12, 'gra') + cruz(266, 58, 8, 'ouro', 1.6)
                   + T('M40 50v8', 'mad', 3))
    p['coro'] = (R(130, 33, 68, 42, 'cpd', False, 'opacity=".6"') + R(132, 34, 64, 8, 'mad') + R(132, 66, 64, 8, 'mad')
                 + T(''.join(f'M{x} 34v8M{x} 66v8' for x in range(140, 196, 8)), 'cpd', .8)
                 + R(136, 50, 6, 8, 'mad') + P('M134 49l5 -3l5 3Z', 'ouro'))
    p['claustro'] = (P('M100 82h96v96h-96zM112 94v72h72v-72z', 'gra', False, 'fill-rule="evenodd" opacity=".7"')
                     + R(112, 94, 72, 72, 'verde', False, 'opacity=".75"')
                     + T('M148 94v72M112 130h72', 'terra', 4)
                     + ''.join(C(x, y, 2.3, 'verde', False, 'opacity=".9"') for x, y in [(124, 106), (172, 106), (124, 154), (172, 154), (132, 116), (164, 144)])
                     + T(''.join(f'M{x} 94v-2M{x} 166v2' for x in range(118, 182, 9)) + ''.join(f'M112 {y}h-2M184 {y}h2' for y in range(100, 164, 9)), 'gra2', 2)
                     + C(148, 130, 7, 'gra') + C(148, 130, 4, 'agua'))
    p['sacristia'] = (R(196, 102, 44, 20, 'agua', False, 'opacity=".4"') + R(200, 105, 26, 7, 'mad') + T('M213 105v7', 'cpd', .7)
                      + P('M232 106h4l-1 4h-2Z', 'ouro') + T('M234 110v4M232 115h4', 'ouro', 1.2))
    p['livraria'] = (R(196, 122, 44, 16, 'cpd', False, 'opacity=".7"') + livros(198, 236, 127, 4) + R(198, 127, 38, 1.6, 'mad', False)
                     + R(206, 130, 14, 6, 'mad') + R(209, 131, 8, 3, 'cal', False))
    p['capitulo'] = (R(196, 138, 44, 34, 'azul', False, 'opacity=".28"') + T('M200 142v26M200 142h36M200 168h36', 'mad', 2.6)
                     + R(232, 150, 5, 10, 'ouro') + ''.join(C(x, y, 1.8, 'gra') for x in (212, 224) for y in (150, 160)))
    p['dormitorio'] = (R(196, 172, 44, 28, 'lan', False, 'opacity=".6"')
                       + ''.join(R(x, y, 7, 10, 'cal') + R(x + .8, y + .8, 5.4, 2.6, 'pano', False) for x in (200, 211, 222) for y in (175,))
                       + ''.join(R(x, 187, 7, 10, 'cal') + R(x + .8, 193.6, 5.4, 2.6, 'pano', False) for x in (200, 211, 222))
                       + R(232, 176, 6, 20, 'gra2', False, 'opacity=".7"') + T('M232 180h6M232 184h6M232 188h6M232 192h6', 'cal', .6)
                       + T('M194 100h48v102h-48z', 'pano', 1.4, 'stroke-dasharray="3 3"'))
    p['cozinha'] = (R(100, 178, 40, 54, 'telha', False, 'opacity=".35"') + R(103, 181, 20, 11, 'gra') + P('M107 191q2 -7 5 -2q2 -6 5 2Z', 'fogo')
                    + C(129, 186, 4, 'ferro') + R(104, 200, 10, 14, 'mad') + R(122, 200, 14, 8, 'gra'))
    p['refeitorio'] = (R(140, 178, 56, 54, 'telha', False, 'opacity=".22"')
                       + R(144, 184, 6, 40, 'mad') + R(186, 184, 6, 40, 'mad') + R(156, 225, 24, 4, 'mad')
                       + T(''.join(f'M153 {y}h1M183 {y}h1' for y in range(188, 224, 6)), 'gra2', 2)
                       + ''.join(C(147, y, 1.4, 'cal', False) + C(189, y, 1.4, 'cal', False) for y in range(190, 222, 8))
                       + P('M196 196a5 5 0 0 0 0 10Z', 'mad'))
    p['conversos'] = (R(50, 82, 50, 68, 'terra', False, 'opacity=".4"') + R(56, 100, 38, 6, 'mad') + R(56, 124, 38, 6, 'mad')
                      + T('M56 97h38M56 109h38M56 121h38M56 133h38', 'mad', 1.4) + R(60, 140, 12, 6, 'mad', True, 'opacity=".8"'))
    p['celeiro'] = (R(50, 150, 50, 42, 'palha', False, 'opacity=".4"') + P('M60 186q14 -22 30 0Z', 'palha')
                    + ''.join(E(x, y, 4, 5, 'cpd') + T(f'M{x - 2} {y - 4}h4', 'mad', 1) for x, y in [(58, 160), (68, 158), (80, 160), (91, 158)]))
    p['adega'] = (R(50, 192, 50, 40, 'verm', False, 'opacity=".18"')
                  + ''.join(R(x - 5, y - 4, 10, 8, 'mad') + T(f'M{x - 2} {y - 4}v8M{x + 2} {y - 4}v8', 'bronze', .9) for x, y in [(60, 200), (74, 200), (88, 200)])
                  + R(56, 210, 18, 16, 'gra') + R(59, 213, 12, 10, 'pano', False) + C(88, 218, 6, 'terra') + C(88, 218, 2.4, 'cpd', False))
    p['portaria'] = (R(14, 82, 36, 30, 'ouro', False, 'opacity=".35"') + R(14, 92, 8, 10, 'mad') + T('M18 92v10', 'ferro', .8)
                     + C(36, 97, 3.4, 'pele') + C(36, 97, 5.6, 'mad', True, 'fill-opacity=".0"') + C(44, 88, 2, 'bronze'))
    p['hospedaria'] = (R(8, 122, 42, 54, 'verde', False, 'opacity=".22"')
                       + ''.join(R(12, y, 12, 7, 'cal') + R(12, y + 1, 3, 5, 'pano', False) for y in (126, 136, 146))
                       + R(32, 152, 12, 18, 'mad') + ''.join(C(29.5, y, 1.8, 'mad') + C(46.5, y, 1.8, 'mad') for y in (157, 165)))
    p['enfermaria'] = (R(252, 170, 70, 56, 'agua', False, 'opacity=".3"')
                       + ''.join(R(x, 174, 9, 14, 'cal') + R(x + 1, 175, 7, 3, 'cal', True) + T(f'M{x + 4.5} 181v4M{x + 2.5} 183h4', 'verm', 1.1) for x in (256, 268, 280, 292, 304))
                       + ''.join(R(x, 208, 9, 14, 'cal') + R(x + 1, 218, 7, 3, 'cal', True) for x in (256, 268, 280))
                       + R(298, 210, 18, 12, 'gra') + P('M302 220q2 -6 4 -1q2 -5 4 1Z', 'fogo')
                       + ''.join(C(x, 198, 2.2, 'verde', False) for x in range(262, 316, 9)))
    p['cemiterio'] = (R(288, 16, 46, 84, 'verde', False, 'opacity=".45"') + T('M288 16h46v84h-46z', 'gra2', 2)
                      + ''.join(cruz(x, y, 10, 'gra2', 2) for x in (298, 311, 324) for y in (32, 50, 68, 88)))
    rcouves = ''.join(C(x, y, 2.6, 'verde') for y in (260, 268) for x in range(110, 222, 8))
    p['horta'] = (R(8, 252, 324, 42, 'verde', False, 'opacity=".3"') + T(''.join(f'M108 {y}h116' for y in (264, 272, 280, 288)), 'terra', 1.4)
                  + rcouves + ''.join(C(x, 284, 2.2, 'verde', False, 'opacity=".75"') for x in range(110, 222, 8))
                  + ''.join(arvore(x, y, 5) for x, y in [(240, 274), (258, 284), (276, 272), (294, 284), (312, 274), (250, 292), (290, 292)])
                  + ''.join(C(x, 280, 4, 'verde', True, 'opacity=".9"') for x in (24, 40, 56, 72, 88))
                  + C(200, 290, 0, 'none', False)
                  + T('M3 3H337V297H3V104M3 92V3', 'gra2', 2.6, 'stroke-dasharray="7 3"'))
    roda = ''.join(f'M26 244L{26 + 9 * math.cos(math.radians(a)):.1f} {244 + 9 * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 45))
    p['agua'] = (T('M0 244H104V222H136V244H340', 'azul', 6) + T('M0 244H104V222H136V244H340', 'agua', 3.6)
                 + R(14, 230, 24, 10, 'gra') + C(26, 244, 9, 'mad', True, 'fill-opacity=".25"') + T(roda, 'mad', 1.4)
                 + T('M150 244l4 -2M200 244l4 -2M250 244l4 -2M300 244l4 -2', 'cal', 1))

    # paredes espessas (poche), por cima
    paredes = T(igreja_d, 'poche', 4)
    for k, (x, y, w, h) in S.items():
        if k in ('igreja_nave', 'transepto', 'capela', 'cemiterio', 'claustro'):
            continue
        paredes += T(f'M{x} {y}h{w}v{h}h-{w}z', 'poche', 3.2)
    paredes += T('M100 82h96v96h-96z', 'poche', 2) + T('M232 36v36M200 30v48', 'poche', 1.4, 'opacity=".6"')
    # portas (aberturas claras)
    portas = ''.join(R(x, y, w, h, 'piso', False) for x, y, w, h in [
        (38, 50, 4, 8), (12, 92, 4, 10), (48, 92, 4, 10), (98, 112, 4, 8), (194, 145, 4, 10), (194, 108, 4, 6), (124, 176, 8, 4),
        (164, 176, 8, 4), (138, 196, 4, 8), (98, 160, 4, 8), (48, 145, 4, 8)])
    f = paredes + portas
    # rosa dos ventos simples (N): seta
    f += P('M322 120l5 14h-10z', 'poche', False) + T('M322 134v10', 'poche', 1.4)

    n = {
        'igreja': [85, 54], 'coro': [170, 54], 'sacristia': [252, 108], 'claustro': [128, 108], 'capitulo': [216, 155],
        'refeitorio': [168, 204], 'cozinha': [130, 220], 'dormitorio': [220, 186], 'livraria': [252, 130],
        'enfermaria': [287, 198], 'portaria': [26, 101], 'hospedaria': [22, 166], 'celeiro': [75, 172], 'adega': [80, 214],
        'horta': [160, 276], 'cemiterio': [311, 59], 'conversos': [75, 116], 'agua': [50, 262],
    }
    return {'v': f'0 0 {W} {H}', 'c': None, 'b': b, 'p': p, 'n': n, 'f': f}


# ================================================================ 2. ANTES E DEPOIS: vinhetas
VW, VH = 112, 72


def ceu(top, cor='ceu1'):
    return RR(0, top, VW, VH - top, 7, cor, False)


def chao(gy, cor='chao', extra=''):
    return P(f'M0 {gy:g}H{VW}V{VH - 7}a7 7 0 0 1 -7 7H7a7 7 0 0 1 -7 -7Z', cor, False, extra)


def fundo(top, cor):
    return RR(0, top, VW, VH - top, 7, cor, False)


def rio(gy, cor='agua'):
    return chao(gy, cor) + ondas(8, 100, gy + 6) + ondas(14, 96, gy + 11)


def predio_janelas(x, y, cols, rows, dx, dy, w=4, h=6, cor='vidro'):
    return ''.join(R(x + i * dx, y + j * dy, w, h, cor, False) for i in range(cols) for j in range(rows))


# ---- terramoto de 1755
def v_paco_antes(t):
    s = ceu(t) + rio(56)
    s += R(4, 52, 104, 5, 'gra')
    s += R(8, 28, 76, 24, 'cal') + R(6, 23, 80, 5, 'telha') + predio_janelas(13, 32, 9, 2, 8, 9)
    s += R(82, 14, 22, 38, 'cal') + P('M80 14L93 2L106 14Z', 'telha') + predio_janelas(87, 19, 2, 3, 8, 10)
    s += R(40, 44, 8, 8, 'mad', False) + bandeira(70, 23, 11, 'azul', 'cal')
    return s


def v_paco_depois(t):
    s = ceu(t) + chao(36, 'piso') + rio(60)
    s += R(4, 57, 104, 4, 'gra')
    s += R(4, 16, 104, 22, 'ouro', True, 'opacity=".55"') + R(4, 13, 104, 4, 'telha')
    s += P(''.join(vao(9 + 8 * i, 14 + 8 * i, 31, 38) for i in range(12)), 'gra2', False)
    s += predio_janelas(9, 20, 12, 1, 8, 0, 5, 5)
    s += R(46, 4, 20, 34, 'gra') + P(vao(51, 61, 24, 38), 'piso') + R(44, 2, 24, 4, 'gra')
    s += R(50, 44, 12, 8, 'gra') + R(48, 51, 16, 3, 'gra')
    s += P('M49 42q1 -6 7 -6h3l3 -3l1 4q-1 3 -2 5Z', 'bronze') + T('M51 42v3M60 42v3', 'bronze', 1.6) + C(55, 32, 2, 'bronze') + R(54, 34, 2.4, 4, 'bronze', False)
    s += pessoa(26, 52, 11) + pessoa(84, 50, 10, 'azul')
    return s


def v_opera(t):
    s = ceu(t) + chao(56)
    s += R(16, 20, 80, 36, 'cal') + P('M12 20L56 10L100 20Z', 'gra') + P('M30 19L56 13L82 19Z', 'ouro', False, 'opacity=".7"')
    s += ''.join(R(x, 22, 5, 34, 'gra') for x in (20, 33, 46, 61, 74, 87))
    s += P(vao(39, 45, 40, 56) + vao(52, 60, 38, 56) + vao(67, 73, 40, 56), 'mad')
    s += ''.join(C(x, 30, 2.4, 'ouro') for x in (30, 43, 69, 82))
    s += bandeira(56, 10, 9, 'verm') + pessoa(8, 64, 12, 'verm') + pessoa(104, 64, 12, 'azul')
    return s


def v_ruas_antes(t):
    s = fundo(t, 'chao')
    blocos = ['M4 6L30 4L34 20L22 28L6 24Z', 'M38 4L66 8L60 22L40 20Z', 'M70 6L106 4L108 18L84 24L68 16Z',
              'M4 30L20 32L26 46L8 52L4 44Z', 'M28 28L54 26L58 40L46 50L30 44Z', 'M62 26L82 28L90 40L72 48L60 38Z',
              'M94 24L108 22L108 46L92 44Z', 'M4 58L22 56L30 68L6 68Z', 'M34 52L52 56L56 68L36 68Z', 'M60 52L86 50L90 68L62 68Z', 'M94 50L108 52L108 66L96 68Z']
    s += ''.join(P(d, 'telha') for d in blocos)
    s += T('M10 14L26 12M44 12L58 14M76 12L100 10M8 40L18 38M34 34L50 36M66 34L82 38M12 62L22 60M40 60L50 62M66 58L84 58', 'mad', .8, 'opacity=".6"')
    s += T('M32 26q6 10 2 22q-4 8 2 20', 'cal', .6, 'opacity=".0"')
    s += pessoa(60, 50, 8, 'pano') + pessoa(28, 52, 8, 'azul')
    return s


def v_ruas_depois(t):
    s = fundo(t, 'piso')
    for i in range(4):
        for j in range(3):
            x, y = 6 + i * 26.5, 6 + j * 21
            s += R(x, y, 22, 16, 'telha') + T(f'M{x} {y + 8}h22', 'mad', .8, 'opacity=".6"')
    s += pessoa(30.5, 30, 7, 'pano') + pessoa(83.5, 51, 7, 'azul')
    return s


def v_casas_antes(t):
    s = ceu(t) + chao(58)
    s += R(38, 42, 36, 16, 'gra') + P(vao(50, 60, 48, 58), 'mad')
    s += R(34, 28, 44, 14, 'cal') + R(30, 13, 52, 15, 'cal') + P('M27 13L56 0L85 13Z', 'telha')
    s += T('M34 28h44M30 13h52M34 42h44M30 28h52', 'mad', 2.4) + T('M34 28l44 14M78 28l-44 14M30 13l52 15', 'mad', 1.4, 'opacity=".8"')
    gel = lambda x, y: R(x, y, 10, 9, 'mad') + T(f'M{x + 2.5} {y}v9M{x + 5} {y}v9M{x + 7.5} {y}v9M{x} {y + 3}h10M{x} {y + 6}h10', 'cpd', .6)
    s += gel(40, 31) + gel(62, 31) + gel(38, 16) + gel(64, 16)
    s += R(84, 18, 26, 40, 'cpd') + R(88, 26, 7, 9, 'mad') + P('M82 18L97 8L110 18Z', 'telha')
    s += R(2, 24, 26, 34, 'cpd') + R(14, 30, 7, 9, 'mad')
    return s


def v_casas_depois(t):
    s = ceu(t) + chao(58)
    s += R(16, 10, 80, 48, 'cal') + P('M14 10L22 3H90L98 10Z', 'telha')
    s += predio_janelas(22, 15, 4, 3, 12, 12, 6, 7)
    s += P(''.join(vao(22 + 12 * i, 28 + 12 * i, 51, 58) for i in range(4)), 'mad', False)
    s += R(70, 10, 26, 48, 'piso')
    for yy in (10, 22, 34, 46):
        s += T(f'M70 {yy}h26M70 {yy}l13 12l13 -12M70 {yy + 12}l13 -12l13 12', 'mad', 1.4)
    s += T('M70 10v48M83 10v48M96 10v48', 'mad', 1.8) + T('M70 10L74 6M70 58', 'gra2', 1)
    s += P('M70 10l-3 8l3 6l-4 10l4 8l-3 8l3 8Z', 'cal', False) + T('M70 10l-3 8l3 6l-4 10l4 8l-3 8l3 8', 'gra2', 1)
    return s


def v_esgotos_antes(t):
    s = ceu(t) + chao(44)
    s += R(0, 8, 30, 36, 'cpd') + R(8, 16, 7, 9, 'mad') + R(82, 12, 30, 32, 'cal') + R(92, 20, 7, 9, 'mad')
    s += E(70, 62, 22, 5, 'terra') + E(66, 61, 8, 2, 'mad', False, 'opacity=".6"')
    s += pessoa(40, 64, 22, 'pano') + P('M35 42q5 -8 10 0Z', 'terra') + E(40, 41.5, 7, 3, 'terra') + T('M35 49l-3 -6M45 49l3 -6', 'pele', 1.6)
    s += T('M66 52l1 -2M72 50l2 -1M77 54l1 -2M62 48l-1 -2', 'ferro', 1.4)
    s += T('M58 63c4 -2 8 2 12 0', 'mad', .8)
    return s


def v_esgotos_depois(t):
    s = ceu(t) + chao(30, 'terra')
    s += R(0, 28, VW, 5, 'gra') + T(''.join(f'M{x} 28v5' for x in range(8, 110, 8)), 'gra2', .6)
    s += R(4, 2, 30, 26, 'cal') + predio_janelas(9, 7, 3, 2, 8, 9) + R(78, 2, 30, 26, 'cal') + predio_janelas(83, 7, 3, 2, 8, 9)
    s += pessoa(56, 28, 16, 'azul')
    s += C(56, 52, 14, 'gra') + C(56, 52, 10, 'poche', False, 'opacity=".55"') + P('M46.5 55a10 10 0 0 0 19 0Z', 'agua', False)
    s += T('M56 33v5', 'gra2', 2) + T('M42 55h-40M70 55h40', 'agua', 3, 'opacity=".7"')
    return s


def v_livros_antes(t):
    s = fundo(t, 'cal') + chao(64, 'mad', 'opacity=".5"')
    s += estante(10, 6, 62, 58, 4)
    s += R(78, 12, 28, 22, 'ouro') + R(81, 15, 22, 16, 'ceu1', False) + P('M81 31l7 -8l5 5l4 -4l6 7Z', 'verde', False) + C(98, 19, 2, 'ouro', False)
    s += C(90, 48, 7, 'azul') + T('M84 45q6 4 12 0M90 41v14', 'verde', 1.2) + T('M90 55v6M85 62h10', 'mad', 1.6)
    return s


def v_livros_depois(t):
    s = fundo(t, 'gra') + chao(64, 'poche', 'opacity=".45"')
    s += R(10, 6, 62, 58, 'mad', True, 'opacity=".75"') + R(13, 9, 56, 52, 'poche', False, 'opacity=".55"')
    s += ''.join(R(12, y, 58, 2, 'mad', False) for y in (21, 34, 47))
    s += livros(16, 26, 33, 9) + P('M40 46l9 -6l2 3l-9 6Z', 'verm') + P('M50 46l4 -9l3 1l-4 9Z', 'azul')
    s += P('M18 64q2 -12 6 -6q2 -10 6 -2q3 -12 7 0q3 -8 6 4Z', 'fogo') + P('M50 64q2 -8 5 -4q2 -8 5 0q2 -5 4 4Z', 'fogo')
    s += C(30, 6, 6, 'gra2', False, 'opacity=".7"') + C(40, 2, 5, 'gra2', False, 'opacity=".5"')
    s += P('M80 18l24 4l-4 20l-22 -4Z', 'ouro', True, 'transform="rotate(12 92 30)"') + P('M84 24l14 2l-2 10l-14 -2Z', 'poche', False, 'opacity=".5" transform="rotate(12 92 30)"')
    s += E(92, 62, 12, 3, 'gra2', False)
    return s


def v_corte_depois_1755(t):
    s = ceu(t) + chao(56)
    s += R(8, 34, 96, 22, 'terra') + T(''.join(f'M{x} 34v22' for x in range(12, 104, 5)), 'mad', .8)
    s += P('M6 34L24 22H88L106 34Z', 'gra2')
    s += R(42, 20, 28, 36, 'terra') + P('M38 20L56 6L74 20Z', 'gra2') + T(''.join(f'M{x} 20v36' for x in range(46, 70, 5)), 'mad', .8)
    s += R(52, 42, 8, 14, 'mad') + predio_janelas(15, 40, 4, 1, 7, 0, 4, 6) + predio_janelas(78, 40, 4, 1, 7, 0, 4, 6)
    s += bandeira(56, 6, 9, 'azul', 'cal') + pessoa(30, 66, 12, 'verm')
    return s


def v_procissao(t):
    s = ceu(t) + chao(54)
    s += P('M4 54V20l6 -4v8l8 -6v36Z', 'gra') + P('M84 54V26l6 4l4 -8l6 6l4 -4v30Z', 'gra') + P('M60 54V40l6 -4v18Z', 'gra2')
    s += E(70, 56, 10, 2, 'gra2', False)
    s += pessoa(24, 66, 18, 'cal') + T('M29 66V30M24 37h10', 'ouro', 1.8)
    s += pessoa(42, 66, 16, 'pano') + T('M47 64V36', 'mad', 1.2) + P('M47 36h12v12l-6 -3l-6 3Z', 'verm')
    s += pessoa(62, 66, 16, 'azul') + pessoa(78, 66, 15, 'pano') + pessoa(92, 66, 14, 'verde')
    return s


# ---- invasões francesas
def v_corte_lisboa(t):
    s = ceu(t) + rio(56)
    s += R(4, 52, 104, 5, 'gra')
    s += R(14, 24, 84, 28, 'cal') + R(12, 20, 88, 5, 'telha') + predio_janelas(19, 28, 10, 2, 8, 10)
    s += P('M42 20L56 14L70 20Z', 'gra') + R(52, 42, 8, 10, 'mad', False)
    s += coroa(56, 13, 16)
    return s


def v_corte_rio(t):
    s = ceu(t) + rio(54)
    s += P('M2 54Q4 18 16 14Q26 14 30 54Z', 'gra2') + P('M26 54Q32 34 44 32Q52 34 54 54Z', 'verde')
    s += palmeira(64, 54, 26) + palmeira(76, 54, 20)
    s += R(82, 38, 24, 16, 'cal') + P('M80 38L94 30L108 38Z', 'telha') + coroa(94, 24, 10)
    s += barco(32, 60, 34, 'verde')
    return s


def v_portos_antes(t):
    s = ceu(t) + rio(50)
    s += R(0, 44, 36, 8, 'gra') + R(4, 34, 10, 10, 'mad') + R(16, 36, 9, 8, 'mad') + E(30, 40, 4, 5, 'mad')
    s += T('M4 39h10M9 34v10', 'cpd', .6) + pessoa(22, 36, 12, 'azul')
    s += barco(50, 52, 52, cruz_=True)
    return s


def v_portos_depois(t):
    s = ceu(t) + rio(50)
    s += R(0, 44, 30, 8, 'gra') + palmeira(10, 44, 22) + R(18, 36, 8, 8, 'mad')
    s += barco(30, 54, 26, 'azul') + barco(58, 52, 30, 'verde') + barco(84, 56, 24, 'ouro')
    return s


def v_fort_antes(t):
    s = fundo(t, 'verde')
    s += P(estrela(56, 37, 34, 22, 6), 'agua', True, 'opacity=".85"')
    s += P(estrela(56, 37, 28, 17, 6), 'gra') + P(estrela(56, 37, 22, 13, 6), 'piso', False)
    s += R(46, 30, 9, 7, 'telha') + R(58, 34, 10, 6, 'telha') + R(50, 40, 7, 6, 'telha') + R(60, 26, 6, 6, 'cal') + bandeira(63, 26, 10, 'azul', 'cal')
    return s


def v_fort_depois(t):
    s = fundo(t, 'verde')
    s += P(estrela(56, 37, 34, 22, 6), 'agua', True, 'opacity=".85"')
    s += P(estrela(56, 37, 28, 17, 6), 'gra') + P(estrela(56, 37, 22, 13, 6), 'chao', False)
    s += P('M78 26l10 -6l4 8l-8 6Z', 'verde', False) + P('M30 46l-10 6l-4 -8l10 -4Z', 'verde', False)
    s += P(estrela(56, 37, 14, 6, 8, -70), 'fogo') + P(estrela(56, 37, 7, 3, 8, -50), 'ouro', False)
    s += C(48, 22, 6, 'gra2', False, 'opacity=".8"') + C(58, 16, 7, 'gra2', False, 'opacity=".7"') + C(68, 22, 5, 'gra2', False, 'opacity=".8"')
    s += ''.join(R(x, y, 3, 2, 'gra2', False) for x, y in [(36, 30), (40, 50), (72, 46), (76, 34), (44, 56)])
    return s


def v_ponte_antes(t):
    s = ceu(t) + chao(34, 'agua') + ondas(8, 100, 58) + ondas(14, 96, 64)
    s += P('M0 34H18L14 72H7a7 7 0 0 1 -7 -7Z', 'terra', False) + P(f'M{VW} 34H94L98 72H105a7 7 0 0 0 7 -7Z', 'terra', False)
    s += casinha(0, 34, 12, 12) + casinha(98, 34, 12, 14)
    s += ''.join(P(f'M{x} 44h12l-2 5h-8Z', 'mad') for x in range(18, 92, 14))
    s += R(16, 40, 80, 3, 'gra2')
    s += pessoa(40, 40, 12, 'pano') + pessoa(66, 40, 12, 'azul')
    return s


def v_ponte_depois(t):
    s = ceu(t) + chao(34, 'agua') + ondas(8, 100, 58) + ondas(14, 96, 64)
    s += P('M0 34H18L14 72H7a7 7 0 0 1 -7 -7Z', 'terra', False) + P(f'M{VW} 34H94L98 72H105a7 7 0 0 0 7 -7Z', 'terra', False)
    s += casinha(0, 34, 12, 12) + casinha(98, 34, 12, 14)
    s += P('M18 44h12l-2 5h-8Z', 'mad') + P('M32 44h12l-2 5h-8Z', 'mad') + P('M80 44h12l-2 5h-8Z', 'mad')
    s += R(16, 40, 30, 3, 'gra2') + R(78, 40, 18, 3, 'gra2')
    s += P('M50 48l10 4l-1 3l-10 -4Z', 'mad') + R(62, 56, 14, 2.4, 'gra2', True, 'transform="rotate(-14 69 57)"')
    s += C(54, 58, 2.6, 'pele') + T('M51 56l-2 -4M57 56l2 -4', 'pele', 1.2) + C(68, 50, 2.6, 'pele') + T('M65 48l-2 -4M71 48l2 -4', 'pele', 1.2) + C(46, 62, 2.4, 'pele')
    s += pessoa(22, 40, 11, 'pano', bracos='cima') + pessoa(32, 40, 11, 'azul') + pessoa(40, 40, 10, 'verm')
    return s


def _montes(campos=True):
    s = P('M0 46Q20 22 44 40Q64 18 88 36Q100 28 112 34V65a7 7 0 0 1 -7 7H7a7 7 0 0 1 -7 -7Z', 'verde', False)
    s += P('M0 56Q30 44 60 54Q86 46 112 52V65a7 7 0 0 1 -7 7H7a7 7 0 0 1 -7 -7Z', 'palha' if campos else 'terra', False, 'opacity=".9"')
    s += T('M4 62q26 -6 52 -2M60 62q24 -6 48 -4', 'mad', .7, 'opacity=".5"')
    return s


def v_linhas_antes(t):
    s = ceu(t) + _montes()
    s += R(62, 14, 8, 14, 'cal') + P('M61 14L66 9L71 14Z', 'telha')
    s += T('M66 16l-12 -10M66 16l12 10M66 16l10 -12M66 16l-10 12', 'mad', 1.4) + T('M58 10l4 4M74 22l-4 -4', 'cal', 3, 'opacity=".9"')
    s += casinha(14, 50, 12, 9) + casinha(28, 52, 10, 8) + casinha(90, 50, 12, 9)
    return s


def v_linhas_depois(t):
    s = ceu(t) + _montes()
    for x, y in ((22, 30), (64, 22), (100, 30)):
        s += P(polig(x, y + 3, 9, 6, 0), 'gra') + P(polig(x, y + 3, 5, 6, 0), 'chao', False) + bandeira(x, y, 9, 'azul', 'cal')
        s += T(f'M{x + 7} {y + 6}l7 -2', 'ferro', 2.4)
    s += T('M0 48Q30 40 56 46T112 44', 'terra', 2.4, 'stroke-dasharray="4 2"')
    s += soldado(40, 62, 13) + soldado(52, 63, 13) + soldado(80, 62, 13)
    return s


def v_campos_antes(t):
    s = ceu(t) + chao(40, 'palha')
    s += T(''.join(f'M{x} 72l3 -14' for x in range(4, 110, 6)), 'bronze', .8, 'opacity=".7"')
    s += R(58, 16, 40, 24, 'cal') + P('M56 16L78 6L100 16Z', 'telha') + R(84, 2, 10, 14, 'cal') + cruz(89, 2, 7, 'gra2', 1.4) + R(74, 28, 7, 12, 'mad', False)
    s += E(28, 50, 12, 6, 'cal') + C(18, 46, 4, 'cal') + T('M20 54v6M24 55v6M32 55v6M36 54v6', 'mad', 1.6) + E(30, 49, 4, 2.4, 'mad', False) + T('M15 43l-2 -3', 'gra2', 1.2)
    s += pessoa(48, 66, 14, 'azul') + arvore(10, 40, 7)
    return s


def v_campos_depois(t):
    s = ceu(t, 'ceu2') + chao(40, 'terra')
    s += T(''.join(f'M{x} 72l3 -14' for x in range(4, 110, 6)), 'poche', .8, 'opacity=".5"')
    s += R(58, 16, 40, 24, 'gra') + P('M56 16L66 10L72 18L80 8L88 16L100 16Z', 'poche', False, 'opacity=".55"') + R(84, 4, 10, 12, 'gra') + R(74, 28, 7, 12, 'poche', False, 'opacity=".6"')
    s += P('M60 16q3 -10 7 -4q2 -8 6 0q3 -6 5 4Z', 'fogo')
    s += P('M10 58q3 -14 7 -6q3 -12 7 0q3 -8 5 6Z', 'fogo') + P('M30 64q2 -9 5 -4q2 -8 5 0q2 -6 4 4Z', 'fogo')
    s += C(18, 30, 6, 'gra2', False, 'opacity=".7"') + C(26, 22, 7, 'gra2', False, 'opacity=".6"') + C(72, 4, 5, 'gra2', False, 'opacity=".7"')
    s += soldado(86, 66, 16) + E(78, 54, 5, 4, 'cpd')
    return s


def v_ideias(t):
    s = ceu(t, 'ceu2')
    s += ''.join(T(f'M56 52L{56 + 50 * math.cos(math.radians(a)):.1f} {52 + 50 * math.sin(math.radians(a)):.1f}', 'ouro', 3, 'opacity=".5"') for a in range(190, 360, 20))
    s += C(56, 52, 14, 'ouro', False)
    s += P('M16 46Q36 40 56 48Q76 40 96 46V66Q76 60 56 68Q36 60 16 66Z', 'cal')
    s += T('M56 48v20', 'gra2', 1) + T('M22 52q14 -4 28 0M22 57q14 -4 28 0M22 62q14 -4 28 0M62 52q14 -4 28 0M62 57q14 -4 28 0', 'gra2', 1)
    s += P('M92 58L106 24q2 6 -2 12q-2 8 -10 22Z', 'cal') + T('M92 58l12 -30', 'gra2', .8)
    s += R(96, 60, 10, 6, 'noite')
    return s


# ---- fim das ordens religiosas (as vinhetas destas têm céu mais alto: t < 0)
def _convento(t, cruzt=True):
    s = R(10, 22, 34, 34, 'cal') + R(18, 0, 18, 22, 'cal') + P('M16 0L27 -12L38 0Z', 'telha')
    s += P(vao(23, 31, 4, 12), 'vidro') + P(vao(22, 32, 42, 56), 'mad') + C(27, 30, 4, 'vidro')
    s += R(44, 28, 62, 28, 'cal') + R(42, 24, 66, 5, 'telha') + predio_janelas(50, 34, 7, 1, 8, 0, 4, 7)
    if cruzt:
        s += cruz(27, -12, 10, 'gra2', 2)
    return s


def v_edificio_antes(t):
    s = ceu(t) + chao(56) + _convento(t)
    s += frade(62, 64, 16) + sinoico(27, 4)
    return s


def sinoico(x, y):
    return P(f'M{x - 3:g} {y + 6:g}q0 -6 3 -6t3 6z', 'bronze', False)


def v_edificio_depois(t):
    s = ceu(t) + chao(56) + _convento(t, cruzt=False)
    s += bandeira(27, -12, 12, 'verm', 'verde')
    s += R(22, 2, 10, 10, 'cal', False) + C(27, 7, 4, 'cal') + T('M27 7v-3M27 7h2', 'ferro', .9)
    s += soldado(58, 66, 18) + soldado(96, 66, 16)
    return s


def v_frades_antes(t):
    s = ceu(t) + chao(54)
    s += R(4, 8, 104, 46, 'gra') + P(vao(40, 72, 22, 54), 'poche', False, 'opacity=".55"') + P(vao(40, 72, 22, 54), 'none')
    s += frade(30, 66, 22) + frade(56, 64, 24) + frade(82, 66, 22) + R(52, 50, 8, 6, 'verm')
    return s


def v_frades_depois(t):
    s = ceu(t) + chao(54)
    s += R(4, 8, 104, 46, 'gra') + P(vao(40, 72, 22, 54), 'mad') + T('M56 22v32', 'ferro', .8)
    s += T('M38 40h36', 'ferro', 3) + R(53, 41, 6, 6, 'ferro')
    s += frade(88, 68, 20) + T('M94 56l8 -14', 'mad', 1.4) + C(102, 42, 4, 'cpd')
    s += T('M84 70q-30 -2 -76 -2', 'terra', 1.4, 'stroke-dasharray="3 3"')
    return s


def v_terras_antes(t):
    s = ceu(t) + chao(36, 'verde')
    s += P('M0 36H112V44L0 50Z', 'palha', False) + T('M0 58l112 -6M0 66l112 -8', 'mad', .8, 'opacity=".5"')
    s += casinha(86, 36, 18, 12)
    s += pessoa(34, 66, 22, 'azul') + E(46, 50, 6, 7, 'cpd') + T('M44 44l4 0', 'mad', 1.2)
    s += frade(64, 66, 22) + arvore(10, 36, 7)
    return s


def v_terras_depois(t):
    s = ceu(t) + chao(36, 'verde')
    s += P('M0 36H112V44L0 50Z', 'palha', False)
    s += T(''.join(f'M{x} 46v-8' for x in range(4, 110, 10)) + 'M0 40H112', 'mad', 1.2)
    s += R(18, 50, 40, 6, 'mad') + R(22, 56, 3, 10, 'mad', False) + R(51, 56, 3, 10, 'mad', False)
    s += pessoa(38, 50, 18, 'ferro') + T('M44 38l6 -6', 'mad', 1.6) + R(48, 28, 6, 4, 'mad', True, 'transform="rotate(-45 51 30)"')
    for x, c in ((72, 'azul'), (88, 'ferro'), (102, 'pano')):
        s += pessoa(x, 68, 20, c) + R(x - 3, 47, 6, 3, 'ferro') + R(x - 4.5, 49.5, 9, 1.4, 'ferro', False)
    s += T('M102 52l2 -8', 'pano', 1.8)
    return s


def v_livraria_antes(t):
    s = fundo(t, 'cpd') + chao(62, 'mad', 'opacity=".45"')
    s += P(vao(48, 64, -10, 20), 'vidro')
    s += estante(4, -4, 38, 66, 5, cores=('mad', 'terra', 'telha', 'bronze', 'cpd'))
    s += estante(70, -4, 38, 66, 5, cores=('mad', 'terra', 'telha', 'bronze', 'cpd'))
    s += frade(52, 66, 22) + P('M58 46l10 -2v8h-10Z', 'mad') + P('M58 44l6 -3l6 2l-6 2Z', 'cal')
    return s


def v_livraria_depois(t):
    s = fundo(t, 'cal') + chao(62, 'piso')
    s += estante(4, -4, 38, 54, 4) + estante(70, -4, 38, 54, 4)
    s += R(28, 54, 56, 4, 'mad') + R(32, 58, 3, 10, 'mad', False) + R(77, 58, 3, 10, 'mad', False)
    s += pessoa(38, 62, 18, 'verde') + pessoa(74, 62, 18, 'verm')
    s += P('M44 54l6 -3l6 3Z', 'cal') + P('M60 54l6 -3l6 3Z', 'cal')
    s += T('M56 -20v32', 'ferro', .8) + P('M50 12h12l-3 -6h-6Z', 'ouro')
    s += R(4, 54, 20, 12, 'terra') + livros(6, 22, 54, 6)
    return s


def v_freiras_antes(t):
    s = fundo(t, 'gra') + R(8, 0, 96, 60, 'poche', False, 'opacity=".25"')
    s += freira(24, 60, 24) + freira(44, 58, 26) + freira(64, 60, 24) + freira(84, 58, 26)
    s += T(''.join(f'M{x} 0v60' for x in range(14, 104, 10)) + ''.join(f'M8 {y}h96' for y in (6, 20, 34, 48)), 'ferro', 1.6)
    s += chao(60, 'mad')
    return s


def v_freiras_depois(t):
    s = fundo(t, 'gra') + R(8, 0, 96, 60, 'poche', False, 'opacity=".25"')
    s += freira(56, 60, 24) + T('M64 60l4 -18', 'mad', 1.4)
    s += R(84, 46, 4, 10, 'cal') + P('M86 46q-2 -4 0 -7q2 3 0 7Z', 'fogo')
    s += T(''.join(f'M{x} 0v60' for x in range(14, 104, 10)) + ''.join(f'M8 {y}h96' for y in (6, 20, 34, 48)), 'ferro', 1.6)
    s += chao(60, 'mad')
    return s


def _aula(t, prof):
    s = fundo(t, 'cal') + chao(56, 'piso')
    s += R(30, 2, 60, 32, 'mad') + R(33, 5, 54, 26, 'vidro', False)
    s += T('M38 12h20M38 18h28M38 24h14', 'cal', 1.2, 'opacity=".8"')
    s += prof
    for x in (22, 46, 70, 94):
        s += C(x, 50, 5, 'pele') + P(f'M{x - 7} 66q0 -12 7 -12t7 12Z', 'pano' if x % 3 else 'azul')
    s += R(10, 60, 96, 4, 'mad')
    return s


def v_escola_antes(t):
    return _aula(t, frade(98, 50, 30) + T('M90 30l-6 -10', 'mad', 1.4))


def v_escola_depois(t):
    prof = pessoa(98, 50, 30, 'ferro') + P('M96 28h4l-1 10h-2Z', 'verm', False) + P('M93 26l5 2l5 -2', 'cal', False) + T('M90 30l-6 -10', 'mad', 1.4)
    return _aula(t, prof)


# ---- 25 de Abril
def _jornal(t, censura):
    s = fundo(t, 'mad') + R(2, 2, 108, 68, 'mad', False, 'opacity=".0"')
    s += P('M16 4H96V68H16Z', 'cal') + R(22, 9, 68, 7, 'noite')
    lin = ''
    for cx in (22, 46, 70):
        for y in range(22, 66, 4):
            lin += f'M{cx} {y}h18'
    s += T(lin, 'gra2', 1.2)
    return s


def v_jornal_antes(t):
    s = _jornal(t, True)
    s += ''.join(R(x, y, w, 7, 'noite') for x, y, w in [(21, 25, 20), (45, 21, 20), (45, 37, 20), (69, 29, 20), (21, 49, 20), (69, 53, 20), (45, 57, 12)])
    s += P('M58 64L96 24l5 5L63 69Z', 'azul', True) + P('M96 24l5 5l3 -9Z', 'cpd')
    return s


def v_jornal_depois(t):
    s = fundo(t, 'mad') + P('M16 4H96V68H16Z', 'cal')
    s += R(22, 8, 68, 10, 'noite') + R(22, 21, 44, 3, 'gra2', False)
    s += R(22, 28, 36, 26, 'ceu1') + cravo(40, 38, 6) + T('M40 44v10', 'verde', 1.6)
    lin = ''.join(f'M62 {y}h28' for y in range(30, 66, 4)) + ''.join(f'M22 {y}h36' for y in range(58, 66, 4))
    s += T(lin, 'gra2', 1.2)
    return s


def _cadeia(t):
    s = fundo(t, 'gra') + chao(60, 'chao')
    s += T(''.join(f'M0 {y}H112' for y in range(8, 60, 9)), 'gra2', .7)
    s += T(''.join(f'M{x + (6 if (y // 9) % 2 else 0)} {y}v9' for y in range(-1, 58, 9) for x in range(8, 110, 14)), 'gra2', .7)
    return s


def v_prisao_antes(t):
    s = _cadeia(t)
    s += R(12, 12, 22, 18, 'poche', False, 'opacity=".7"') + T('M16 12v18M20 12v18M24 12v18M28 12v18M32 12v18', 'ferro', 1.6)
    s += R(50, 14, 30, 46, 'ferro') + T('M50 26h30M50 40h30M65 14v46', 'gra2', .8) + C(76, 37, 2, 'ouro') + R(74, 36, 6, 6, 'ouro', True)
    s += soldado(96, 66, 18)
    return s


def v_prisao_depois(t):
    s = _cadeia(t)
    s += R(12, 12, 22, 18, 'poche', False, 'opacity=".7"') + T('M16 12v18M20 12v8M28 22v8M32 12v18', 'ferro', 1.6)
    s += R(50, 14, 30, 46, 'poche', False, 'opacity=".75"') + P('M80 14l14 -4v54l-14 -4Z', 'ferro')
    s += pessoa(62, 66, 22, 'pano', bracos='cima') + pessoa(84, 68, 20, 'azul') + pessoa(32, 68, 20, 'verde', bracos='cima') + cravo(96, 44, 3.4)
    return s


def _urna(x, y):
    return R(x, y, 36, 30, 'vidro', True, 'opacity=".9"') + R(x - 2, y - 4, 40, 5, 'mad') + R(x + 12, y - 3, 12, 2, 'noite', False)


def v_votar_antes(t):
    s = fundo(t, 'cal') + chao(56, 'mad', 'opacity=".55"')
    s += _urna(38, 26)
    s += T('M36 32l40 20M76 32l-40 20', 'ferro', 2.6, 'stroke-dasharray="3 1.5"')
    s += P('M50 44a6 6 0 0 1 12 0', 'none') + T('M50 44a6 6 0 0 1 12 0v4', 'ferro', 2.4) + R(47, 44, 18, 14, 'ouro') + C(56, 50, 2, 'noite', False)
    s += pessoa(96, 66, 20, 'pano')
    return s


def v_votar_depois(t):
    s = fundo(t, 'cal') + chao(56, 'mad', 'opacity=".55"')
    s += _urna(38, 26) + R(42, 40, 10, 8, 'cal', True, 'opacity=".9"') + R(56, 44, 10, 8, 'cal', True, 'opacity=".9"')
    s += R(50, 8, 12, 14, 'cal', True, 'transform="rotate(-8 56 15)"') + T('M53 12l6 6M59 12l-6 6', 'verm', 1.2)
    s += P('M62 14q8 -2 12 4l4 6l-6 2l-4 -4Z', 'pele')
    s += pessoa(10, 66, 20, 'verm') + pessoa(22, 68, 18, 'azul') + pessoa(90, 66, 20, 'verde') + pessoa(102, 68, 18, 'pano')
    return s


def _camara(t):
    s = ceu(t) + chao(58)
    s += R(18, 24, 76, 34, 'cal') + P('M14 24L56 12L98 24Z', 'gra') + C(56, 19, 3, 'cal')
    s += R(46, 36, 20, 3, 'gra') + predio_janelas(24, 30, 2, 1, 10, 0, 5, 8) + predio_janelas(78, 30, 2, 1, 8, 0, 5, 8)
    s += P(vao(50, 62, 46, 58), 'mad') + bandeira(56, 12, 10, 'verde', 'verm')
    return s


def v_camara_antes(t):
    s = _camara(t)
    s += pessoa(56, 36, 11, 'ferro')
    s += T('M53 29L88 7M59 31L94 8M56 26L91 6', 'gra2', .6)
    s += P('M84 9q4 -6 14 -4l6 1l-1 5l-12 2Z', 'pele')
    s += pessoa(12, 68, 14, 'pano') + pessoa(100, 68, 14, 'azul')
    return s


def v_camara_depois(t):
    s = _camara(t)
    s += pessoa(56, 36, 11, 'azul')
    for i, x in enumerate((10, 24, 38, 74, 88, 102)):
        s += pessoa(x, 70, 16, ('pano', 'verm', 'azul', 'verde', 'pano', 'azul')[i], bracos='cima' if i % 2 == 0 else None)
    return s


def v_guerra_antes(t):
    s = ceu(t, 'ceu2') + chao(54, 'verde')
    s += palmeira(10, 54, 30) + palmeira(100, 56, 34) + palmeira(88, 54, 22)
    s += P('M0 54q20 -10 40 -2q30 -8 72 -2V54Z', 'verde', False, 'opacity=".6"')
    s += soldado(40, 68, 24) + soldado(64, 68, 24)
    s += P('M48 8h22l4 4h-30Z', 'verde') + T('M44 6h34M59 8v-2', 'ferro', 1.2)
    return s


def v_guerra_depois(t):
    s = ceu(t) + rio(52)
    s += P('M8 50h56l-6 10h-44Z', 'gra') + R(18, 40, 34, 10, 'cal') + R(42, 30, 8, 10, 'verm')
    s += R(64, 48, 48, 8, 'gra')
    s += pessoa(76, 48, 16, 'pano') + R(80, 40, 6, 6, 'terra') + pessoa(90, 48, 14, 'verm') + R(94, 41, 5, 5, 'mad')
    s += soldado(104, 48, 18, cravo_=True)
    return s


def v_salario_antes(t):
    s = ceu(t) + chao(52)
    s += P('M50 52L72 20L86 34L98 18L112 34V52Z', 'gra2') + P('M66 28l6 -8l4 4Z', 'cal', False)
    s += casinha(6, 52, 16, 12)
    s += T('M24 64q20 -4 34 -8q16 -4 30 -4', 'terra', 1.4, 'stroke-dasharray="3 3"')
    s += pessoa(44, 64, 22, 'pano') + R(50, 52, 10, 8, 'mad') + T('M53 52v-2h4v2', 'mad', 1)
    return s


def v_salario_depois(t):
    s = ceu(t) + chao(58)
    s += R(60, 16, 48, 42, 'telha', True, 'opacity=".55"') + P('M60 16l12 -8v8l12 -8v8l12 -8v8l12 -8v8Z', 'gra') + R(98, -2, 6, 14, 'gra')
    s += pessoa(36, 66, 30, 'azul') + R(28, 42, 3, 12, 'azul', False)
    s += R(42, 36, 18, 9, 'verde') + R(44, 38, 18, 9, 'verde', True, 'opacity=".9"') + C(53, 42.5, 2, 'cal', False)
    s += R(6, 56, 26, 3, 'mad') + ''.join(E(19, 55 - 2 * i, 6, 1.6, 'ouro') for i in range(4))
    return s


def v_carmo(t):
    s = ceu(t) + chao(46, 'piso')
    s += R(6, 6, 100, 40, 'cal') + R(4, 2, 104, 5, 'gra') + predio_janelas(12, 12, 8, 1, 12, 0, 6, 8)
    s += P(vao(48, 64, 30, 46), 'mad')
    s += P('M18 56h44l4 -8h-8l-4 -6h-24l-4 6h-8Z', 'verde') + C(26, 58, 4, 'ferro') + C(40, 58, 4, 'ferro') + C(54, 58, 4, 'ferro')
    s += soldado(34, 42, 12, cravo_=True) + soldado(46, 42, 12)
    for i, x in enumerate((70, 80, 90, 100, 76, 96)):
        y = 70 if i < 4 else 62
        s += pessoa(x, y, 16, ('pano', 'azul', 'verm', 'verde', 'azul', 'pano')[i], bracos='cima' if i % 2 else None)
    s += cravo(84, 44, 3) + cravo(104, 46, 3) + cravo(10, 60, 3)
    return s


VIN = {
    'terramoto1755': {
        'paco': (v_paco_antes, v_paco_depois), 'opera': (v_opera, None), 'ruas': (v_ruas_antes, v_ruas_depois),
        'casas': (v_casas_antes, v_casas_depois), 'esgotos': (v_esgotos_antes, v_esgotos_depois), 'livros': (v_livros_antes, v_livros_depois),
        'corte': (None, v_corte_depois_1755), 'procissao': (None, v_procissao)},
    'invasoes': {
        'corte': (v_corte_lisboa, v_corte_rio), 'portos': (v_portos_antes, v_portos_depois), 'fortaleza': (v_fort_antes, v_fort_depois),
        'ponte': (v_ponte_antes, v_ponte_depois), 'linhas': (v_linhas_antes, v_linhas_depois), 'campos': (v_campos_antes, v_campos_depois),
        'ideias': (None, v_ideias)},
    'extincao1834': {
        'edificio': (v_edificio_antes, v_edificio_depois), 'frades': (v_frades_antes, v_frades_depois), 'terras': (v_terras_antes, v_terras_depois),
        'livraria': (v_livraria_antes, v_livraria_depois), 'freiras': (v_freiras_antes, v_freiras_depois), 'escola': (v_escola_antes, v_escola_depois)},
    'abril1974': {
        'jornal': (v_jornal_antes, v_jornal_depois), 'prisao': (v_prisao_antes, v_prisao_depois), 'votar': (v_votar_antes, v_votar_depois),
        'camara': (v_camara_antes, v_camara_depois), 'guerra': (v_guerra_antes, v_guerra_depois), 'salario': (v_salario_antes, v_salario_depois),
        'carmo': (None, v_carmo)},
}


def painel(caso, lado, ordem, funcs):
    """ordem: ids pela vinheta (fixa para antes e depois); funcs: id -> função ou None"""
    linhas = 3 if len(ordem) > 6 else 2
    g = 6
    cw = (360 - 4 * g) / 3
    ch = (240 - (linhas + 1) * g) / linhas
    t = -(ch - VH)  # céu extra por cima (t <= 0)
    b, p, n = '', {}, {}
    for i, pid in enumerate(ordem):
        x = g + (i % 3) * (cw + g)
        y = g + (i // 3) * (ch + g)
        fn = funcs.get(pid)
        if fn is None:
            continue
        inner = fn(t)
        p[pid] = (f'<g transform="translate({x:g} {y - t:g})">' + inner + '</g>'
                  + RR(x, y, cw, ch, 7, 'none', True, 'stroke-width="1.6"'))
        n[pid] = [round(x + 10, 1), round(y + 10, 1)]
    # vinhetas vazias (fundo)
    for k in range(3 * linhas):
        x = g + (k % 3) * (cw + g)
        y = g + (k // 3) * (ch + g)
        pid = ordem[k] if k < len(ordem) else None
        if pid is None or funcs.get(pid) is None:
            b += RR(x, y, cw, ch, 7, 'piso', False, 'opacity=".7"') + RR(x + .8, y + .8, cw - 1.6, ch - 1.6, 6.5, 'none', False,
                                                                        'stroke="var(--m-gra2)" stroke-width="1.2" stroke-dasharray="4 3"')
    return {'v': '0 0 360 240', 'c': None, 'b': b, 'p': p, 'n': n}


def antesdepois():
    ad = json.loads((raiz / 'conteudo' / 'antesdepois.json').read_text())
    out = {}
    for caso in ad['casos']:
        cid = caso['id']
        ids_a = [q['id'] for q in caso['antes']['pecas']]
        ids_d = [q['id'] for q in caso['depois']['pecas']]
        ordem = ids_a + [i for i in ids_d if i not in ids_a]
        vin = VIN[cid]
        assert set(vin) == set(ordem), (cid, set(vin) ^ set(ordem))
        out[f'ad/{cid}/antes'] = painel(cid, 'antes', ordem, {k: vin[k][0] for k in ids_a})
        out[f'ad/{cid}/depois'] = painel(cid, 'depois', ordem, {k: vin[k][1] for k in ids_d})
        assert set(out[f'ad/{cid}/antes']['p']) == set(ids_a) and set(out[f'ad/{cid}/depois']['p']) == set(ids_d)
    return out


def verifica(chave, d):
    vb = list(map(float, d['v'].split()))
    pts = list(d['n'].items())
    assert set(d['n']) == set(d['p']), chave
    for i, (a, (x, y)) in enumerate(pts):
        assert vb[0] + 8.5 <= x <= vb[2] - 8.5 and vb[1] + 8.5 <= y <= vb[3] - 8.5, (chave, a, x, y)
        for bnome, (x2, y2) in pts[i + 1:]:
            assert math.hypot(x - x2, y - y2) >= 18, (chave, a, bnome)


if __name__ == '__main__':
    mos = json.loads((raiz / 'conteudo' / 'mosteiro.json').read_text())
    out = {'mosteiro/planta': planta()}
    assert set(out['mosteiro/planta']['p']) == {e['id'] for e in mos['espacos']}, set(out['mosteiro/planta']['p']) ^ {e['id'] for e in mos['espacos']}
    out.update(antesdepois())
    for k, d in out.items():
        verifica(k, d)
    (aqui / 'mosteiro_ad.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print('ok', len(out), 'desenhos')
