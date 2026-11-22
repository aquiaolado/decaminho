#!/usr/bin/env python3
"""Desenhos «A casa por dentro» (grupo casa): casa de gente comum cortada ao meio, 4 épocas.
Correr: python3 desenhos/casa.py  -> desenhos/casa.json"""
import json, math, pathlib

AQUI = pathlib.Path(__file__).resolve().parent
LN = 'class="ln"'


def _f(cor):
    return cor if cor == 'none' else f'var(--m-{cor})'


def R(x, y, w, h, cor, ln=True, extra=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def P(d, cor='none', ln=True, extra=''):
    return f'<path d="{d}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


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


def _rnd(i):
    return (math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1


def pedras(x, y, w, h, cor='gra', fiada=9, seed=0):
    """aparelho de pedra irregular (parede cortada)"""
    s = R(x, y, w, h, cor)
    d = ''
    k = seed
    for yy in frange(y + fiada, y + h, fiada):
        d += f'M{x:g} {yy:g}h{w:g}'
    for i, yy in enumerate(frange(y, y + h, fiada)):
        xx = x + 2 + _rnd(k + i) * (w - 4)
        d += f'M{xx:.1f} {yy:g}v{min(fiada, y + h - yy):g}'
    return s + T(d, 'gra2', .7)


def xisto(x, y, w, h, seed=3):
    """parede de lajes finas de xisto (fundo)"""
    d = ''
    i = seed
    for yy in frange(y + 5, y + h, 5):
        xx = x + _rnd(i) * 14
        while xx < x + w - 4:
            l = 8 + _rnd(i + 7) * 14
            d += f'M{xx:.1f} {yy:g}h{min(l, x + w - xx):.1f}'
            xx += l + 3
            i += 1
    return T(d, 'gra2', .6, 'opacity=".55"')


# ---------------------------------------------------------------- figuras
def vaca(x, y, s=1.0, cor='terra'):
    """vaca de lado, virada para a esquerda; x à esquerda do focinho, y nos cascos"""
    k = s
    body = P(f'M{x + 12 * k:g} {y - 30 * k:g}Q{x + 30 * k:g} {y - 34 * k:g} {x + 52 * k:g} {y - 31 * k:g}Q{x + 58 * k:g} {y - 26 * k:g} {x + 56 * k:g} {y - 15 * k:g}'
             f'L{x + 14 * k:g} {y - 14 * k:g}Q{x + 10 * k:g} {y - 22 * k:g} {x + 12 * k:g} {y - 30 * k:g}Z', cor)
    pernas = ''.join(R(x + px * k, y - 16 * k, 4 * k, 16 * k, cor) for px in (15, 22, 46, 52))
    cab = P(f'M{x + 14 * k:g} {y - 30 * k:g}L{x + 4 * k:g} {y - 32 * k:g}Q{x - 1 * k:g} {y - 26 * k:g} {x + 1 * k:g} {y - 19 * k:g}L{x + 7 * k:g} {y - 18 * k:g}L{x + 15 * k:g} {y - 22 * k:g}Z', cor)
    chif = T(f'M{x + 9 * k:g} {y - 31 * k:g}q-2 -7 -8 -7M{x + 11 * k:g} {y - 31 * k:g}q3 -7 8 -6', 'cal', 1.6 * k) + T(f'M{x + 9 * k:g} {y - 31 * k:g}q-2 -7 -8 -7M{x + 11 * k:g} {y - 31 * k:g}q3 -7 8 -6', 'poche', .5)
    olho = C(x + 6 * k, y - 27 * k, .9 * k, 'poche', False)
    cauda = T(f'M{x + 56 * k:g} {y - 27 * k:g}q4 6 2 16', cor, 1.6 * k)
    return cauda + pernas + body + cab + chif + olho


def porco(x, y, s=1.0):
    k = s
    return (''.join(R(x + px * k, y - 6 * k, 3 * k, 6 * k, 'pele') for px in (6, 11, 22, 27))
            + E(x + 18 * k, y - 11 * k, 14 * k, 8 * k, 'pele')
            + E(x + 3 * k, y - 11 * k, 3 * k, 3.5 * k, 'pele') + P(f'M{x + 8 * k:g} {y - 17 * k:g}l-1 -5l5 3Z', 'pele')
            + C(x + 7 * k, y - 13 * k, .8 * k, 'poche', False) + T(f'M{x + 32 * k:g} {y - 13 * k:g}q4 -1 2 -4', 'pele', 1.2))


def galinha(x, y, s=1.0, cor='cal'):
    k = s
    return (T(f'M{x:g} {y:g}v-4M{x + 3 * k:g} {y:g}v-4', 'ouro', 1)
            + P(f'M{x - 5 * k:g} {y - 6 * k:g}Q{x - 6 * k:g} {y - 13 * k:g} {x + 2 * k:g} {y - 11 * k:g}L{x + 5 * k:g} {y - 15 * k:g}Q{x + 9 * k:g} {y - 13 * k:g} {x + 7 * k:g} {y - 8 * k:g}Q{x + 4 * k:g} {y - 3 * k:g} {x - 5 * k:g} {y - 6 * k:g}Z', cor)
            + P(f'M{x + 5 * k:g} {y - 15 * k:g}l1 -2.5l1.5 2Z', 'verm') + P(f'M{x + 8.5 * k:g} {y - 13 * k:g}l2.5 1l-2.5 1Z', 'ouro', False))


def ovelha(x, y, s=1.0):
    k = s
    return (''.join(R(x + px * k, y - 7 * k, 2.5 * k, 7 * k, 'poche', False) for px in (5, 9, 19, 23))
            + E(x + 15 * k, y - 13 * k, 13 * k, 8 * k, 'lan') + E(x + 2 * k, y - 15 * k, 4 * k, 5 * k, 'gra2'))


def sentada(x, y, cor='pano', vira=-1, cab='pele', lenco=None):
    """pessoa sentada num banco (y = assento); vira -1 = olha para a esquerda"""
    v = vira
    corpo = P(f'M{x - 6:g} {y:g}L{x - 4:g} {y - 18:g}Q{x:g} {y - 21:g} {x + 4:g} {y - 18:g}L{x + 6:g} {y:g}Z', cor)
    pernas = P(f'M{x - 5:g} {y:g}h{-0:g}L{x + 12 * v:g} {y:g}L{x + 12 * v:g} {y + 12:g}L{x + 8 * v:g} {y + 12:g}L{x + 8 * v:g} {y + 4:g}L{x - 4 * v:g} {y + 4:g}Z', cor)
    cabeca = C(x + v, y - 24, 4.8, cab)
    l = P(f'M{x + v - 5.5:g} {y - 24:g}a5.5 5.5 0 0 1 11 0L{x + v + 5 * -v:g} {y - 18:g}Z', lenco) if lenco else ''
    return pernas + corpo + cabeca + l


def pe(x, y, cor='pano', cab='pele', s=1.0):
    k = s
    return (P(f'M{x - 7 * k:g} {y:g}L{x - 4 * k:g} {y - 24 * k:g}Q{x:g} {y - 27 * k:g} {x + 4 * k:g} {y - 24 * k:g}L{x + 7 * k:g} {y:g}Z', cor)
            + C(x, y - 29 * k, 4.8 * k, cab))


def cantaro(x, y, h=16, cor='telha'):
    """cântaro de barro, x ao centro, y na base"""
    w = h * .42
    return P(f'M{x - w * .55:g} {y:g}Q{x - w * 1.25:g} {y - h * .45:g} {x - w * .5:g} {y - h * .8:g}L{x - w * .3:g} {y - h:g}H{x + w * .3:g}L{x + w * .5:g} {y - h * .8:g}Q{x + w * 1.25:g} {y - h * .45:g} {x + w * .55:g} {y:g}Z', cor) \
        + T(f'M{x + w * .4:g} {y - h * .9:g}q{w * .9:g} {h * .05:g} {w * .6:g} {h * .4:g}', cor, 1.3)


def lume(x, y, w=14, h=14):
    """chamas: x ao centro, y na base"""
    return (P(f'M{x - w / 2:g} {y:g}Q{x - w / 2:g} {y - h * .5:g} {x - w * .15:g} {y - h:g}Q{x:g} {y - h * .45:g} {x + w * .15:g} {y - h * .75:g}Q{x + w / 2:g} {y - h * .4:g} {x + w / 2:g} {y:g}Z', 'fogo')
            + P(f'M{x - w * .22:g} {y:g}Q{x - w * .2:g} {y - h * .35:g} {x:g} {y - h * .55:g}Q{x + w * .22:g} {y - h * .3:g} {x + w * .2:g} {y:g}Z', 'ouro', False))


def lenha(x, y, w=18):
    return R(x - w / 2, y - 4, w, 3, 'mad') + R(x - w / 2 + 3, y - 3, w - 6, 3, 'mad', True, f'transform="rotate(-12 {x:g} {y - 2:g})"')


def fumo(pts, w=5):
    d = 'M' + ' '.join(f'{a:g} {b:g}' for a, b in pts[:1]) + ''.join(f'Q{pts[i][0]:g} {pts[i][1]:g} {pts[i + 1][0]:g} {pts[i + 1][1]:g}' for i in range(1, len(pts) - 1, 2))
    return T(d, 'gra2', w, 'opacity=".75"') + T(d, 'gra', w * .45, 'opacity=".8"')


def brilho(x, y, r=12):
    return C(x, y, r, 'ouro', False, 'opacity=".22"')


def tabua_lines(x0, x1, y, h, p=14):
    return T(''.join(f'M{x:g} {y:g}v{h:g}' for x in frange(x0 + p, x1, p)), 'poche', .5, 'opacity=".5"')


# ---------------------------------------------------------------- casa de dois pisos (comum)
TOP, SOB, CH = 86, 146, 222       # linha (tirante), sobrado, chão
ROOF_O = 'M26 82L180 16L334 82'
ROOF = 'M26 82L180 16L334 82L334 92L180 26L26 92Z'


def roof_y(x, inner=True):
    base = 92 if inner else 82
    return base - (180 - abs(x - 180)) * (66 / 154)


def telhado2(tipo='telha'):
    s = P(ROOF, 'telha')
    # bocas de telha no dorso
    d = ''
    for i in range(0, 15):
        t = i / 15
        for (x0, y0, x1, y1) in ((26, 82, 180, 16), (334, 82, 180, 16)):
            xa, ya = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            d += f'M{xa:.1f} {ya:.1f}l0 10'
    s += T(d, 'mad', .6, 'opacity=".5"')
    s += T('M26 82L180 16L334 82', 'telha', 3) + T('M26 82L180 16L334 82', 'poche', .8)
    # beirais
    s += P('M22 82h12v6h-12Z', 'telha') + P('M326 82h12v6h-12Z', 'telha')
    if tipo == 'xisto':
        s += P('M150 29L180 16L210 29L210 34L180 21L150 34Z', 'gra2')
    return s


def sotao():
    """espaço do telhado por dentro (fundo)"""
    ys = roof_y(50)
    s = P(f'M50 {TOP}L50 {ys:.1f}L180 26L310 {ys:.1f}L310 {TOP}Z', 'mad', False, 'opacity=".22"')
    d = ''.join(f'M{x:g} {TOP}V{roof_y(x) + 1:.1f}' for x in (90, 140, 220, 270))
    s += T(d, 'mad', 1.6, 'opacity=".6"') + T(f'M70 {roof_y(70) + 2:.1f}L180 31L290 {roof_y(290) + 2:.1f}', 'mad', 1.4, 'opacity=".5"')
    return s


def corpo2(parede='cal', fundo_baixo='gra', xist=False, divis=True, chao=True, escada=True):
    s = sotao()
    s += R(58, TOP, 244, SOB - TOP, parede, False)
    s += R(58, SOB, 244, CH - SOB, fundo_baixo, False, 'opacity=".75"')
    if xist:
        s += xisto(58, SOB, 244, CH - SOB)
    else:
        s += pedras_fundo(58, SOB, 244, CH - SOB)
    s += R(50, TOP - 4, 260, 4, 'mad')              # tirante
    s += pedras(48, roof_y(48) + 2, 10, CH - roof_y(48) - 2, 'gra', 9, 1)
    # parede direita, com porta no sobrado (para a escada de fora)
    yR = roof_y(312) + 2
    s += pedras(302, yR, 10, 104 - yR, 'gra', 9, 5) + pedras(302, SOB, 10, CH - SOB, 'gra', 9, 9)
    s += R(302, 104, 10, SOB - 104, 'poche', False, 'opacity=".12"') + R(302, 101, 10, 3, 'gra')
    if divis:
        s += divisoes2(True)
    if chao:
        s += R(58, SOB, 244, 6, 'mad') + tabua_lines(58, 302, SOB, 6, 18)
    if escada:
        s += escada_fora()
    return s


def pedras_fundo(x, y, w, h):
    d = ''
    i = 0
    for yy in frange(y + 9, y + h, 9):
        d += f'M{x:g} {yy:g}h{w:g}'
        xx = x + _rnd(i) * 20
        while xx < x + w:
            d += f'M{xx:.1f} {yy - 9:g}v9'
            xx += 16 + _rnd(i + 3) * 14
            i += 1
    return T(d, 'gra2', .6, 'opacity=".55"')


def divisoes2(fundo=False):
    s = ''
    # tabique de madeira no sobrado, com porta
    s += R(222, TOP, 4, 22, 'mad') + R(222, TOP + 22, 4, 4, 'mad')
    s += R(219, TOP + 24, 10, 2, 'mad')
    s += R(220, TOP + 26, 2, SOB - TOP - 26, 'mad', True, 'opacity=".6"')
    # parede de pedra na loja (adega/celeiro do outro lado)
    s += pedras(170, SOB + 6, 6, CH - SOB - 6, 'gra', 8, 2)
    return s


def escada_fora():
    s = ''
    # escada de pedra encostada à parede direita, a subir para a porta do sobrado
    pts = 'M312 222V146H330'
    for i in range(7):
        pts += f'V{146 + (i + 1) * 10.9:.1f}H{330 + (i + 1) * 4:g}'
    pts += 'V222Z'
    s += P(pts, 'gra') + T('M312 146H330', 'gra2', 1)
    s += T('M312 128L332 128M330 128V146', 'ferro', 1.2)    # guarda
    return s


def loja_fundo():
    """adega/celeiro do lado direito da loja (fundo)"""
    s = ''
    for x in (190, 226):
        s += E(x + 15, CH - 16, 16, 15, 'mad') + T(f'M{x + 3:g} {CH - 16:g}h24M{x + 15:g} {CH - 31:g}v30', 'ferro', 1, 'opacity=".7"')
    s += P(f'M262 {CH}q-2 -18 8 -22q10 4 8 22Z', 'lan') + P(f'M276 {CH}q-2 -14 7 -18q9 3 7 18Z', 'lan')
    s += P(f'M180 {CH}l4 -14l8 6l-2 8Z', 'palha', False, 'opacity=".7"')
    return s


def manjedoura():
    return R(60, 176, 104, 6, 'mad') + T(''.join(f'M{x:g} 176v-6' for x in range(66, 164, 8)), 'palha', 1.2) + T(f'M60 {CH - 1}h108', 'palha', 2, 'opacity=".8"')


# ---------------------------------------------------------------- peças comuns (dois pisos)
def pc_fogo_lareira(chamine=True, panela=True):
    s = R(90, SOB - 6, 46, 6, 'gra') + lenha(113, SOB - 6, 22) + lume(113, SOB - 9, 16, 16)
    if panela:
        s += T(f'M104 {SOB - 6}l9 -22l9 22', 'ferro', 1.2) + P(f'M106 {SOB - 26}h14q0 9 -7 9q-7 0 -7 -9Z', 'ferro')
    if chamine:
        ys = roof_y(120, False)
        s += P(f'M92 {TOP + 18}L134 {TOP + 18}L122 {TOP - 2}L104 {TOP - 2}Z', 'cal')
        s += R(106, ys - 12, 14, TOP - 2 - ys + 12, 'cal') + R(103, ys - 16, 20, 4, 'gra')
        s += fumo([(113, ys - 18), (106, ys - 26), (114, ys - 34), (124, ys - 42), (118, ys - 50)], 4)
    return s


def pc_janela(tipo):
    x, y, w, h = 252, 96, 22, 26
    s = R(x - 3, y - 3, w + 6, h + 6, 'gra')
    if tipo == 'portadas':
        s += R(x, y, w, h, 'ceu1') + P(f'M{x:g} {y:g}L{x - 8:g} {y + 3:g}V{y + h + 3:g}L{x:g} {y + h:g}Z', 'mad') + P(f'M{x + w:g} {y:g}L{x + w + 8:g} {y + 3:g}V{y + h + 3:g}L{x + w:g} {y + h:g}Z', 'mad')
        s += T(f'M{x + 4:g} {y + h - 2:g}l6 -7l5 4l7 -9', 'verde', 1.4)
    else:
        s += R(x, y, w, h, 'vidro') + T(f'M{x + w / 2:g} {y:g}v{h:g}M{x:g} {y + h / 2:g}h{w:g}', 'cal', 1.4)
        s += P(f'M{x:g} {y:g}h6q-2 {h * .6:g} 2 {h:g}h-8Z', 'verm') + P(f'M{x + w:g} {y:g}h-6q2 {h * .6:g} -2 {h:g}h8Z', 'verm')
    return s


def pc_animais(ovelha_=False, galinhas=True):
    s = manjedoura() + vaca(64, CH - 2, 1.0)
    s += porco(128, CH - 2, .95)
    if galinhas:
        s += galinha(150, CH - 26, .9) + R(140, CH - 26, 28, 2, 'mad')
    return s


# ---------------------------------------------------------------- MEDIEVAL
def medieval():
    TH = 'M22 140L180 34L338 140L338 156L180 50L22 156Z'
    b = R(58, 120, 244, 102, 'cpd', False, 'opacity=".8"') + pedras_fundo(58, 150, 244, 72)
    b += P('M58 136L180 54L302 136Z', 'mad', False, 'opacity=".25"')
    b += T('M90 116L90 136M140 82L140 136M220 82L220 136M270 116L270 136M70 136H290', 'mad', 1.6, 'opacity=".55"')
    b += T('M180 54V136', 'mad', 2.4, 'opacity=".7"')
    p, n = {}, {}
    p['paredes'] = pedras(46, 136, 12, 86, 'gra', 10, 1) + pedras(302, 136, 12, 86, 'gra', 10, 4) \
        + T('M70 140q6 -3 12 0M246 146q8 -3 14 1M110 150q6 -2 10 1', 'gra2', 1.2, 'opacity=".7"')
    n['paredes'] = [36, 196]
    thatch = P(TH, 'palha') + T(''.join(f'M{22 + i * 10.5:.1f} {140 - i * 7.07:.1f}l-3 16' for i in range(1, 15)) + ''.join(f'M{338 - i * 10.5:.1f} {140 - i * 7.07:.1f}l3 16' for i in range(1, 15)), 'mad', .6, 'opacity=".5"')
    thatch += T('M22 156L18 160M338 156L342 160', 'palha', 2)
    p['telhado'] = thatch
    n['telhado'] = [94, 70]
    p['chao'] = R(58, 216, 244, 8, 'terra') + T(''.join(f'M{x:g} {219 + (_rnd(x) * 3):.1f}l{5 + _rnd(x + 1) * 4:.1f} {-1 + _rnd(x + 2) * 2:.1f}' for x in range(62, 296, 9)), 'palha', 1.2)
    n['chao'] = [196, 238]
    # fogo ao meio, fumo pelo telhado
    p['fogo'] = ''.join(C(x, 216, 3.4, 'gra') for x in (136, 142, 148, 154, 160)) + lenha(148, 214, 22) + lume(148, 211, 18, 20) \
        + T('M136 214l12 -30l12 30', 'ferro', 1.2) + P('M140 186h16q0 10 -8 10q-8 0 -8 -10Z', 'ferro') \
        + fumo([(150, 178), (142, 160), (150, 144), (160, 126), (152, 108), (146, 92), (154, 78), (164, 62), (158, 46), (150, 34), (158, 22)], 6)
    n['fogo'] = [124, 172]
    p['luz'] = brilho(198, 160, 11) + T('M198 150v4', 'ferro', 1.2) + P('M192 156h12l-2 5h-8Z', 'terra') + P('M203 156q3 -1 4 -4l-2 4Z', 'terra') + lume(205, 153, 4, 7)
    n['luz'] = [198, 138]
    # porta (única abertura) na parede do fundo
    p['janela'] = R(212, 168, 24, 54, 'ceu2') + T('M214 210l8 -6l6 3l6 -5', 'verde', 1.4) + R(209, 165, 30, 4, 'mad') \
        + P('M212 168L204 172V222H212Z', 'mad') + R(208, 168, 4, 54, 'mad', False, 'opacity="0"')
    n['janela'] = [224, 150]
    p['cama'] = P('M258 222q2 -9 10 -10h28q6 2 6 10Z', 'palha') + T('M262 218l6 -2M272 219l7 -3M286 218l6 -2', 'mad', .8) \
        + P('M268 213q14 -6 32 0v9h-32Z', 'pano') + E(262, 210, 5, 3, 'lan')
    n['cama'] = [282, 194]
    p['arrumar'] = R(234, 204, 22, 18, 'mad') + R(232, 200, 26, 5, 'mad') + T('M240 204v18M250 204v18', 'ferro', 1) + R(243, 205, 4, 4, 'ferro', False)
    n['arrumar'] = [246, 186]
    p['comer'] = R(166, 204, 34, 4, 'mad') + R(169, 208, 3, 14, 'mad') + R(194, 208, 3, 14, 'mad') \
        + sentada(184, 204, 'pano', -1, 'pele', 'lan') + P('M171 202h10q0 5 -5 5q-5 0 -5 -5Z', 'mad')
    n['comer'] = [176, 160]
    p['agua'] = cantaro(115, 222, 18) + cantaro(125, 222, 14) + P('M108 222l-1 -10h0Z', 'mad')
    n['agua'] = [120, 190]
    p['animais'] = T('M104 222V172M108 222V174' + ''.join(f'M{102:g} {y:g}q4 -2 8 0' for y in range(178, 222, 7)), 'mad', 1.6) \
        + vaca(58, 222, .78) + galinha(94, 222, .8)
    n['animais'] = [72, 166]
    p['retrete'] = P('M4 222q6 -18 20 -20q14 2 20 20Z', 'terra') + T('M10 214l6 -3M22 206l5 2M30 212l6 -2', 'palha', 1.2) \
        + C(18, 196, .8, 'poche', False) + C(26, 192, .8, 'poche', False) + C(22, 198, .8, 'poche', False) + T('M38 222l-6 -26', 'mad', 1.6) + P('M30 194l4 -6l3 2l-4 6Z', 'ferro')
    n['retrete'] = [22, 176]
    p['horta'] = T('M318 222V200M358 222V200M318 206H358M318 214H358', 'mad', 1.4) \
        + ''.join(C(x, 220, 3.6, 'verde') for x in (324, 334, 344, 354)) + ''.join(C(x, 211, 2.6, 'verde') for x in (329, 339, 349)) \
        + E(338, 236, 18, 4, 'gra', True) + P('M334 236l-6 -12M342 236l2 -12', 'palha', False)
    n['horta'] = [338, 184]
    return dict(v='0 0 360 260', c=222, b=b, p=p, n=n)


# ---------------------------------------------------------------- SÉCULO XVII
def seculo17():
    b = corpo2('cal', 'gra', False, divis=False) + loja_fundo()
    p, n = {}, {}
    p['telhado'] = telhado2()
    n['telhado'] = [70, 50]
    p['divisoes'] = divisoes2()
    n['divisoes'] = [188, 168]
    p['fogo'] = pc_fogo_lareira()
    n['fogo'] = [140, 96]
    p['fogareiro'] = P(f'M140 {SOB}l2 -12h12l2 12Z', 'telha') + P(f'M139 {SOB - 12}h18l-2 -3h-14Z', 'telha') + E(148, SOB - 16, 6, 2, 'poche', False) + lume(148, SOB - 16, 7, 6) + R(144, SOB - 7, 8, 4, 'poche', False)
    n['fogareiro'] = [148, 120]
    p['cama'] = P(f'M258 {SOB}v-7q0 -2 3 -2h36q3 0 3 2v7Z', 'lan') + T(f'M264 {SOB - 6}h32', 'pano', 1.2) + P(f'M274 {SOB - 10}q12 -3 26 0v6h-26Z', 'pano') + E(264, SOB - 11, 5, 2.6, 'cal')
    n['cama'] = [286, 124]
    p['arrumar'] = R(228, SOB - 16, 24, 16, 'mad') + R(226, SOB - 19, 28, 4, 'mad') + R(232, SOB - 29, 16, 10, 'mad') + T(f'M234 {SOB - 16}v16M246 {SOB - 16}v16', 'ferro', 1)
    n['arrumar'] = [240, 106]
    p['comer'] = P(f'M166 {SOB}q-1 -10 6 -11q8 0 8 11Z', 'lan') + sentada(186, SOB - 8, 'pano', -1, 'pele', 'cal') + R(180, SOB - 8, 12, 8, 'lan') \
        + E(176, SOB - 1, 10, 1.5, 'palha', False) + P(f'M196 {SOB - 6}h8q0 5 -4 5q-4 0 -4 -5Z', 'mad')
    n['comer'] = [166, 124]
    p['janela'] = pc_janela('portadas')
    n['janela'] = [282, 100]
    p['luz'] = T(f'M200 {TOP}v12', 'ferro', 1) + brilho(200, TOP + 18, 10) + P(f'M194 {TOP + 14}h12l-2 6h-8Z', 'bronze') + P(f'M205 {TOP + 15}l4 -2l-2 4Z', 'bronze') + lume(208, TOP + 14, 4, 7)
    n['luz'] = [184, 98]
    p['oratorio'] = P('M204 94l7 -5l7 5Z', 'mad') + R(204, 94, 14, 16, 'mad') + R(206.5, 96, 9, 12, 'ouro', False) + pe(211, 107, 'azul', 'pele', .35)
    n['oratorio'] = [211, 72]
    p['retrete'] = R(40, 128, 10, 3, 'mad') + T('M40 129q-4 2 -4 10', 'terra', 1.4, 'stroke-dasharray="2 3"') \
        + P('M4 222q6 -16 18 -18q12 2 18 18Z', 'terra') + T('M10 214l6 -3M22 208l5 2', 'palha', 1.2) \
        + P('M30 222q-3 -9 2 -11h8q5 2 2 11Z', 'gra') + E(36, 211, 6, 1.6, 'gra2')
    n['retrete'] = [20, 186]
    p['agua'] = R(62, SOB - 14, 20, 3, 'mad') + R(64, SOB - 11, 2, 11, 'mad') + R(78, SOB - 11, 2, 11, 'mad') + cantaro(67, SOB - 14, 17) + cantaro(77, SOB - 14, 14)
    n['agua'] = [72, 104]
    p['animais'] = pc_animais(True)
    n['animais'] = [94, 160]
    return dict(v='0 0 360 260', c=222, b=b, p=p, n=n)


# ---------------------------------------------------------------- 1900
def ano1900():
    b = corpo2('cal', 'gra', True, chao=False) + loja_fundo() + pc_janela('portadas').replace('ceu1', 'ceu1') \
        + R(206, 98, 10, 14, 'none', False)
    p, n = {}, {}
    p['fogo'] = pc_fogo_lareira() + P(f'M60 {SOB}v-0Z', 'none')
    n['fogo'] = [146, 92]
    p['luz'] = T(f'M184 {TOP}v8', 'ferro', 1) + brilho(184, TOP + 22, 13) + P(f'M180 {TOP + 8}h8l-1 4h-6Z', 'ouro') \
        + P(f'M181.5 {TOP + 12}q-3 6 0 12h5q3 -6 0 -12Z', 'vidro', True, 'fill-opacity=".35"') + lume(184, TOP + 22, 3.4, 6) + P(f'M178 {TOP + 24}h12l-2 5h-8Z', 'ouro')
    n['luz'] = [188, 70]
    p['serao'] = R(146, SOB - 10, 14, 3, 'mad') + R(148, SOB - 7, 2, 7, 'mad') + R(156, SOB - 7, 2, 7, 'mad') \
        + sentada(153, SOB - 10, 'ferro', -1, 'pele', 'poche') + T(f'M146 {SOB - 22}l-6 -16', 'mad', 1.2) + E(139, SOB - 40, 4, 5, 'lan') \
        + T(f'M140 {SOB - 36}q-3 10 -2 20', 'lan', .8) + T(f'M138 {SOB - 16}v6', 'mad', 1.6)
    n['serao'] = [168, 106]
    p['comer'] = R(172, SOB - 9, 30, 3, 'mad') + R(174, SOB - 6, 2, 6, 'mad') + R(198, SOB - 6, 2, 6, 'mad') \
        + R(180, SOB - 6, 12, 6, 'mad') + P(f'M178 {SOB - 6}q8 -1 16 0q0 -10 -8 -10q-8 0 -8 10Z', 'telha') + E(186, SOB - 16, 6, 1.4, 'telha') + T(f'M192 {SOB - 18}l6 -6', 'mad', 1.2)
    n['comer'] = [186, 120]
    p['cama'] = T(f'M298 {SOB}V116M290 {SOB - 12}V118M258 {SOB}V126', 'ferro', 1.6) + T(f'M290 118Q294 112 298 116M258 126h8', 'ferro', 1.6) \
        + R(258, SOB - 18, 40, 6, 'lan') + P(f'M266 {SOB - 18}q14 -4 32 0v6h-32Z', 'pano') + E(292, SOB - 21, 5, 2.6, 'cal')
    n['cama'] = [282, 140]
    p['arrumar'] = R(228, SOB - 16, 26, 16, 'mad') + R(226, SOB - 19, 30, 4, 'mad') + T(f'M233 {SOB - 13}h4v6h-4ZM245 {SOB - 13}h4v6h-4Z', 'ouro', .8) \
        + R(232, SOB - 23, 18, 4, 'cal') + R(234, SOB - 26, 14, 3, 'cal')
    n['arrumar'] = [240, 104]
    p['louca'] = R(60, 104, 34, 3, 'mad') + T('M62 107l4 5M92 107l-4 5', 'mad', 1.2) \
        + ''.join(C(x, 97, 6, 'cal') + C(x, 97, 3, 'azul', False, 'opacity=".5"') for x in (67, 79)) + P('M86 104q-1 -6 4 -6q5 0 4 6Z', 'bronze')
    n['louca'] = [100, 114]
    p['agua'] = cantaro(68, SOB, 17) + P(f'M74 {SOB}l2 -6h14l2 6Z', 'terra')
    n['agua'] = [84, 131]
    p['animais'] = pc_animais(False)
    n['animais'] = [94, 160]
    p['retrete'] = P('M4 222q6 -16 18 -18q12 2 18 18Z', 'terra') + T('M10 214l6 -3M22 208l5 2M30 214l5 -2', 'palha', 1.2) \
        + C(18, 198, .8, 'poche', False) + C(26, 195, .8, 'poche', False) + T('M36 222l-4 -26', 'mad', 1.6) + P('M28 196l3 -8l3 1l-2 8Z', 'ferro')
    n['retrete'] = [20, 186]
    p['telhado'] = telhado2('xisto')
    n['telhado'] = [70, 50]
    p['chao'] = R(58, SOB, 244, 6, 'mad') + tabua_lines(58, 302, SOB, 6, 12) \
        + R(58, CH - 4, 244, 4, 'gra') + T(''.join(f'M{x:g} {CH - 4}v4' for x in range(70, 302, 16)), 'gra2', .7)
    n['chao'] = [208, 160]
    p['oratorio'] = R(204, 96, 12, 15, 'ouro') + R(206, 98, 8, 11, 'azul', False) + C(210, 102, 1.8, 'pele', False) + cruz_(210, 125, 12)
    n['oratorio'] = [218, 70]
    return dict(v='0 0 360 260', c=222, b=b, p=p, n=n)


def cruz_(x, y, h):
    return T(f'M{x:g} {y:g}v-{h:g}M{x - h * .3:g} {y - h * .68:g}h{h * .6:g}', 'mad', 2.2)


# ---------------------------------------------------------------- 1965
def ano1965():
    b = corpo2('cal', 'gra', False) + telhado2()
    # fio elétrico ao longo do tirante
    b += T(f'M58 {TOP + 1}H300', 'ferro', .6, 'opacity=".6"')
    # galinheiro debaixo da escada, lá fora
    b += R(318, 206, 26, 16, 'mad', True, 'opacity=".9"') + T('M322 206v16M328 206v16M334 206v16M340 206v16', 'cal', .6) + galinha(352, 222, .8, 'telha')
    p, n = {}, {}
    p['luz'] = T(f'M180 {TOP}v12', 'ferro', 1) + brilho(180, TOP + 18, 14) + P(f'M173 {TOP + 16}l3 -4h8l3 4Z', 'cal') + C(180, TOP + 18, 3, 'ouro') \
        + T(f'M170 {TOP + 26}l-3 3M190 {TOP + 26}l3 3M180 {TOP + 28}v4', 'ouro', 1) + R(214, 120, 3, 5, 'cal')
    n['luz'] = [180, 72]
    p['fogo'] = R(90, SOB - 6, 24, 6, 'gra') + lenha(102, SOB - 6, 16) + lume(102, SOB - 9, 12, 12) \
        + P(f'M88 {TOP + 18}L116 {TOP + 18}L108 {TOP - 2}L96 {TOP - 2}Z', 'cal') + R(97, roof_y(104, False) - 12, 12, TOP - 2 - roof_y(104, False) + 12, 'cal') + R(94, roof_y(104, False) - 16, 18, 4, 'gra') \
        + R(116, SOB - 22, 22, 22, 'cal') + R(116, SOB - 24, 22, 3, 'ferro') + E(121, SOB - 25, 3.4, 1, 'poche', False) + E(133, SOB - 25, 3.4, 1, 'poche', False) \
        + R(119, SOB - 18, 16, 10, 'vidro', False, 'opacity=".5"') + R(140, SOB - 14, 0, 0, 'none', False)
    n['fogo'] = [126, 100]
    p['frigorifico'] = P(f'M141 {SOB}V{SOB - 34}q0 -4 4 -4h10q4 0 4 4V{SOB}Z', 'cal') + T(f'M141 {SOB - 24}h18M156 {SOB - 30}v4M156 {SOB - 20}v6', 'ferro', 1.2)
    n['frigorifico'] = [150, 98]
    p['televisao'] = R(200, 130, 20, 3, 'mad') + T(f'M202 133l-1 13M218 133l1 13', 'mad', 1.4) + R(199, 114, 22, 16, 'mad') + R(202, 116, 12, 12, 'vidro') + C(217, 119, 1.2, 'cal', False) + C(217, 124, 1.2, 'cal', False) + T('M206 114l-4 -8M214 114l4 -8', 'ferro', .8)
    n['televisao'] = [210, 98]
    p['radio'] = R(60, 104, 34, 3, 'mad') + P('M64 104v-9q0 -3 3 -3h20q3 0 3 3v9Z', 'mad') + R(67, 95, 9, 7, 'lan') + C(82, 98.5, 3, 'ouro')
    n['radio'] = [76, 74]
    p['agua'] = R(66, SOB - 16, 22, 16, 'gra') + R(64, SOB - 18, 26, 3, 'cal') + T(f'M70 {SOB - 18}v-7h5', 'ferro', 1.6) + P(f'M75 {SOB - 24}q1 4 0 5q-1 -1 0 -5Z', 'agua') + cantaro(84, SOB - 0, 0.1)
    n['agua'] = [88, 118]
    # casa de banho: anexo encostado à parede esquerda
    p['retrete'] = R(8, 176, 40, 46, 'cal') + P('M4 178L48 162L48 168L4 182Z', 'telha') + R(14, 182, 8, 8, 'vidro') \
        + P('M24 222v-8h10v8Z', 'cal') + E(29, 212, 7, 2.6, 'cal') + R(32, 196, 8, 12, 'cal') + T('M10 222h4', 'cal', 1) + P('M10 222q0 -10 5 -10', 'agua', False, 'opacity="0"')
    n['retrete'] = [28, 150]
    p['cama'] = R(258, SOB - 24, 4, 24, 'mad') + R(296, SOB - 30, 4, 30, 'mad') + R(258, SOB - 16, 42, 6, 'lan') + P(f'M262 {SOB - 16}q14 -4 26 0v6h-26Z', 'pano') \
        + E(290, SOB - 19, 4.5, 2.4, 'cal') + E(280, SOB - 19, 4.5, 2.4, 'cal') + R(260, SOB - 10, 38, 4, 'mad')
    n['cama'] = [282, 112]
    p['arrumar'] = R(228, 100, 18, 46, 'mad') + T('M237 102v42M234 122h1M240 122h1', 'poche', 1) \
        + R(247, SOB - 14, 10, 2, 'mad') + T(f'M249 {SOB - 12}v12M255 {SOB - 12}v12', 'ferro', 1) + P(f'M248 {SOB - 14}v-6h6v-3h-6', 'ferro', True)
    n['arrumar'] = [238, 92]
    p['comer'] = R(160, SOB - 18, 36, 3, 'mad') + R(162, SOB - 15, 2, 15, 'mad') + R(192, SOB - 15, 2, 15, 'mad') \
        + R(166, SOB - 10, 0, 0, 'mad') + E(170, SOB - 19, 6, 1.4, 'cal') + E(186, SOB - 19, 6, 1.4, 'cal') \
        + T(f'M164 {SOB - 30}v30M164 {SOB - 12}h-6v12', 'mad', 1.6) + T(f'M194 {SOB - 30}v30M194 {SOB - 12}h6v12', 'mad', 1.6)
    n['comer'] = [178, 118]
    p['animais'] = pc_animais(False, galinhas=False)
    n['animais'] = [94, 160]
    p['janela'] = pc_janela('vidro')
    n['janela'] = [262, 76]
    # quarto dos filhos no lado direito do rés-do-chão
    p['quarto'] = R(176, SOB + 6, 126, CH - SOB - 6, 'piso', False) + R(176, SOB + 6, 4, CH - SOB - 6, 'cal') \
        + R(236, 166, 20, 16, 'vidro', True) + T('M246 166v16', 'cal', 1.2) \
        + R(260, CH - 16, 38, 6, 'lan') + R(260, CH - 10, 38, 10, 'mad') + R(296, CH - 26, 4, 26, 'mad') + E(291, CH - 19, 4.5, 2.4, 'cal') + P(f'M262 {CH - 16}q12 -3 26 0v4h-26Z', 'azul') \
        + R(188, CH - 26, 30, 3, 'mad') + T(f'M190 {CH - 23}v23M216 {CH - 23}v23', 'mad', 1.6) + P(f'M196 {CH - 26}l3 -5h8l-2 5Z', 'cal') + R(206, CH - 35, 2, 9, 'ferro', False) + P(f'M203 {CH - 37}h8l-2 3h-4Z', 'verde') \
        + T(f'M224 {CH - 22}v22M224 {CH - 10}h-6v10', 'mad', 1.6)
    n['quarto'] = [236, 200]
    return dict(v='0 0 360 260', c=222, b=b, p=p, n=n)


DES = {'casa/medieval': medieval(), 'casa/seculo17': seculo17(), 'casa/1900': ano1900(), 'casa/1965': ano1965()}

if __name__ == '__main__':
    # verificação: ids iguais aos do conteúdo, números afastados e dentro do viewBox
    cont = json.loads((AQUI.parent / 'conteudo' / 'casa.json').read_text())
    for e in cont['epocas']:
        d = DES['casa/' + e['id']]
        ids = [p['id'] for p in e['pecas']]
        assert set(ids) == set(d['p']) == set(d['n']), (e['id'], set(ids) ^ set(d['p']), set(ids) ^ set(d['n']))
        d['p'] = {i: d['p'][i] for i in ids}
        d['n'] = {i: d['n'][i] for i in ids}
        pts = list(d['n'].items())
        for i in range(len(pts)):
            x, y = pts[i][1]
            assert 9 <= x <= 351 and 9 <= y <= 251, pts[i]
            for j in range(i):
                if math.dist(pts[i][1], pts[j][1]) < 18:
                    print('PERTO', e['id'], pts[i][0], pts[j][0])
    (AQUI / 'casa.json').write_text(json.dumps(DES, ensure_ascii=False))
    print('ok', len(DES))
