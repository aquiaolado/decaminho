#!/usr/bin/env python3
"""Desenhos «Como era» do grupo mesa_rua: a mesa (5 épocas) e a rua de aldeia no séc. XX (3 épocas).

Escreve mesa_rua.json ao lado deste script: {chave: {v, c, b, p, n, f}}.
Cores só por materiais (var(--m-…)), contorno class="ln". Desenhos próprios, CC BY 4.0.
"""
import json, math, pathlib

AQUI = pathlib.Path(__file__).resolve().parent
LN = 'class="ln"'


# ---------------------------------------------------------------- ajudas (como em esquemas_cor.py)
def _f(cor):
    return cor if cor == 'none' or cor.startswith('url(') else f'var(--m-{cor})'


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


def juntas(x, y, w, h, p=9, cor='gra2'):
    d = ''.join(f'M{x:g} {yy:g}h{w:g}' for yy in frange(y + p, y + h, p))
    return T(d, cor, .6) if d else ''


def pedra(x, y, w, h, p=9):
    return R(x, y, w, h, 'gra') + juntas(x, y, w, h, p)


def telhas(x0, x1, y, h, cor='telha'):
    d = ''.join(f'M{x:g} {y:g}v{h:g}' for x in frange(x0 + 5, x1, 5))
    return R(x0, y, x1 - x0, h, cor) + T(d, 'mad', .5, 'opacity=".45"')


def telhado(x0, x1, ybase, alt, cor='telha'):
    """telhado de duas águas visto de frente (empena triangular)"""
    m = (x0 + x1) / 2
    return P(f'M{x0 - 3:g} {ybase:g}L{m:g} {ybase - alt:g}L{x1 + 3:g} {ybase:g}Z', cor)


def telhado_frente(x0, x1, ybase, alt, cor='telha'):
    """telhado visto de frente pelo lado comprido (trapézio com fiadas)"""
    d = ''.join(f'M{x:g} {ybase:g}L{x + (2 if x > (x0 + x1) / 2 else -2) * 0:g} {ybase - alt:g}' for x in [])
    s = P(f'M{x0 - 4:g} {ybase:g}L{x0 + 4:g} {ybase - alt:g}H{x1 - 4:g}L{x1 + 4:g} {ybase:g}Z', cor)
    d = ''.join(f'M{x:g} {ybase:g}V{ybase - alt:g}' for x in frange(x0 + 2, x1 - 1, 5))
    return s + T(d, 'mad', .5, 'opacity=".4"') + d * 0


def jan(x, y, w, h, cor='vidro', mold='gra', cruz=True):
    s = R(x, y, w, h, cor, False, f'stroke="var(--m-{mold})" stroke-width="2.2"')
    if cruz:
        s += T(f'M{x + w / 2:g} {y:g}v{h:g}M{x:g} {y + h / 2:g}h{w:g}', 'gra2', .7)
    return s


def portadas(x, y, w, h):
    """janela com portadas de madeira fechadas"""
    return R(x, y, w, h, 'mad') + T(f'M{x + w / 2:g} {y:g}v{h:g}' + ''.join(f'M{x + 1:g} {yy:g}h{w - 2:g}' for yy in frange(y + 3, y + h, 3)), 'poche', .5, 'opacity=".5"')


def sino(cx, y, w=8):
    h = w * 1.05
    return P(f'M{cx - w / 2:g} {y + h:g}q0-{h * .9:g} {w / 2:g}-{h:g}t{w / 2:g} {h:g}z', 'bronze')


def cruz(x, y, h=14, cor='gra2', w=2.4):
    return T(f'M{x:g} {y:g}v-{h:g}M{x - h * .3:g} {y - h * .66:g}h{h * .6:g}', cor, w)


def arvore(x, y, r=12):
    return R(x - 1.5, y - r, 3, r, 'mad', False) + C(x, y - r * 1.4, r, 'verde', False) + C(x - r * .5, y - r * 1.1, r * .7, 'verde', False, 'opacity=".85"')


def pessoa(x, y, s=1.0, cor='pano', cab='mad', saia=True):
    """pessoa de pé, de frente: x ao centro, y nos pés"""
    if saia:
        corpo = P(f'M{x - 7 * s:g} {y - 1 * s:g}L{x - 5 * s:g} {y - 22 * s:g}Q{x:g} {y - 25 * s:g} {x + 5 * s:g} {y - 22 * s:g}L{x + 7 * s:g} {y - 1 * s:g}Z', cor)
        pernas = T(f'M{x - 2.5 * s:g} {y - 1 * s:g}v{1 * s:g}M{x + 2.5 * s:g} {y - 1 * s:g}v{1 * s:g}', 'poche', 1.4 * s)
    else:
        corpo = P(f'M{x - 5.5 * s:g} {y - 11 * s:g}L{x - 5 * s:g} {y - 22 * s:g}Q{x:g} {y - 25 * s:g} {x + 5 * s:g} {y - 22 * s:g}L{x + 5.5 * s:g} {y - 11 * s:g}Z', cor)
        pernas = P(f'M{x - 5 * s:g} {y - 11 * s:g}L{x - 5 * s:g} {y:g}H{x - .8 * s:g}L{x:g} {y - 7 * s:g}L{x + .8 * s:g} {y:g}H{x + 5 * s:g}L{x + 5 * s:g} {y - 11 * s:g}Z', 'lan')
    cabeca = C(x, y - 28.5 * s, 4.6 * s, 'pele')
    cabelo = P(f'M{x - 4.6 * s:g} {y - 29 * s:g}a{4.6 * s:g} {4.6 * s:g} 0 0 1 {9.2 * s:g} 0Q{x:g} {y - 31 * s:g} {x - 4.6 * s:g} {y - 29 * s:g}Z', cab, False) if cab else ''
    return pernas + corpo + cabeca + cabelo


def busto(x, s=1.0, cor='pano', cab='mad', base=142, lenco=None):
    """pessoa sentada atrás da mesa: só se vê da cintura para cima, até à borda de trás do tampo"""
    yh = base - 44 * s
    corpo = P(f'M{x - 15 * s:g} {base:g}L{x - 13 * s:g} {yh + 18 * s:g}Q{x - 12 * s:g} {yh + 11 * s:g} {x:g} {yh + 11 * s:g}Q{x + 12 * s:g} {yh + 11 * s:g} {x + 13 * s:g} {yh + 18 * s:g}L{x + 15 * s:g} {base:g}Z', cor)
    cab_ = C(x, yh, 9 * s, 'pele')
    if lenco:
        cabelo = P(f'M{x - 10 * s:g} {yh + 3 * s:g}Q{x - 11 * s:g} {yh - 11 * s:g} {x:g} {yh - 11 * s:g}Q{x + 11 * s:g} {yh - 11 * s:g} {x + 10 * s:g} {yh + 3 * s:g}L{x + 7 * s:g} {yh - 3 * s:g}Q{x:g} {yh - 6 * s:g} {x - 7 * s:g} {yh - 3 * s:g}Z', lenco)
    else:
        cabelo = P(f'M{x - 9 * s:g} {yh - 1 * s:g}a{9 * s:g} {9 * s:g} 0 0 1 {18 * s:g} 0Q{x:g} {yh - 5 * s:g} {x - 9 * s:g} {yh - 1 * s:g}Z', cab, False)
    return corpo + cab_ + cabelo


def chama(x, y, s=1.0):
    return P(f'M{x:g} {y:g}q{-4 * s:g} {-6 * s:g} 0 {-12 * s:g}q{4 * s:g} {6 * s:g} 0 {12 * s:g}Z', 'fogo', False) + C(x, y - 3 * s, 1.6 * s, 'palha', False)


def brilho(x, y, r):
    return C(x, y, r, 'fogo', False, 'opacity=".18"') + C(x, y, r * .6, 'palha', False, 'opacity=".22"')


def riscado(cx, cy, r):
    """sinal de «não havia»: círculo com risca"""
    k = r * .7071
    return C(cx, cy, r, 'none', False, 'stroke="var(--m-verm)" stroke-width="3.2"') + T(f'M{cx - k:g} {cy - k:g}L{cx + k:g} {cy + k:g}', 'verm', 3.2)


SAIDA = {}


def guarda(chave, v, c, b, p, n, f=''):
    SAIDA[chave] = {'v': v, 'c': c, 'b': b, 'p': p, 'n': n, 'f': f}


# ================================================================ MESA (360 x 250, sem céu)
TAMPO = 'M62 178L72 142H288L298 178Z'


def sala(parede='cal', chao='piso', pedra_=False, trave=False):
    s = R(0, 0, 360, 196, parede, False)
    if pedra_:
        s += juntas(0, 0, 360, 196, 14, 'gra2')
        s += T(''.join(f'M{x + (7 if (y // 14) % 2 else 0):g} {y:g}v14' for y in range(0, 196, 14) for x in range(0, 360, 34)), 'gra2', .5, 'opacity=".6"')
    s += R(0, 196, 360, 54, chao, False) + T('M0 196H360', 'gra2', 1)
    if trave:
        s += R(0, 0, 360, 9, 'mad') + R(170, 9, 20, 4, 'mad')
    return s


def mesa_base(cor='mad', pano=None):
    s = P(TAMPO, cor) + R(60, 178, 240, 8, cor)
    s += R(70, 186, 8, 52, cor) + R(282, 186, 8, 52, cor)
    if pano:
        s += P('M60 186V200Q180 206 300 200V186Z', pano)
    return s


def n_ok(chave, n, p, v):
    W, H = map(float, v.split()[2:])
    assert set(n) == set(p), (chave, set(p) ^ set(n))
    for k, (x, y) in n.items():
        assert 9 <= x <= W - 9 and 9 <= y <= H - 9, (chave, k, x, y)
    ks = list(n)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = n[ks[i]], n[ks[j]]
            d = math.hypot(a[0] - b[0], a[1] - b[1])
            assert d >= 18, (chave, ks[i], ks[j], round(d, 1))


# ---------- peças da mesa (cada uma num sítio fixo)
# T1 pão (105,154) · T2 conduto (158,140) · T3 prato (200,166) · T4 talher (238,166) · T5 bebida (268,140)
# T6 frente esq. (126,170) · T7 trás dir. (222,144) · L esquerda (5-62) · V1/V2/V3 vinhetas à direita · F1 chão

def pao(tipo):
    if tipo == 'escuro':
        return E(105, 154, 18, 9, 'mad') + T('M95 150q4 4 9 0M103 149q4 4 9 0', 'terra', 1.2) + P('M118 162l8 -4l3 6l-8 4Z', 'mad')
    if tipo == 'trigo':
        return E(98, 156, 12, 7, 'cpd') + E(116, 151, 12, 7, 'cpd') + T('M93 154q5 3 10 0M111 149q5 3 10 0', 'terra', .9)
    if tipo == 'tres':
        return E(92, 157, 11, 7, 'cpd') + E(112, 158, 11, 7, 'palha') + E(103, 148, 11, 7, 'terra') + T('M88 155q4 3 8 0M108 156q4 3 8 0M99 146q4 3 8 0', 'mad', .8)
    if tipo == 'broa':
        return E(105, 153, 18, 11, 'palha') + T('M94 148l5 4l4 -3l5 5l5 -4l4 3M96 157l5 -2l6 3l6 -2', 'terra', 1)
    if tipo == 'carcacas':  # cesto com carcaças
        return P('M86 152H124L120 166H90Z', 'palha') + T('M88 157h34M89 161h32', 'mad', .6) + E(97, 150, 8, 5, 'cpd') + E(113, 149, 8, 5, 'cpd') + E(105, 146, 8, 5, 'cpd') + T('M93 149h8M109 148h8M101 145h8', 'terra', .8)
    return ''


def conduto(tipo):
    if tipo == 'caldo':  # panela de barro com caldo de couves, a fumegar
        return (P('M138 132Q136 152 158 154Q180 152 178 132Z', 'terra') + E(158, 132, 20, 5, 'verde') + C(150, 131, 2, 'palha', False) + C(164, 133, 2, 'palha', False)
                + T('M152 124q-3 -5 0 -9M162 123q3 -5 0 -9', 'gra2', 1, 'opacity=".7"') + T('M136 138q-5 1 -4 6M180 138q5 1 4 6', 'terra', 2))
    if tipo == 'capao':  # travessa com ave assada
        return (E(158, 146, 26, 7, 'gra') + E(158, 144, 22, 5, 'cal', False) + P('M142 144Q144 128 160 129Q176 130 175 144Z', 'fogo')
                + T('M148 136q8 -5 18 -1', 'mad', 1.2) + P('M172 140l7 -6l3 2l-6 6Z', 'cpd') + P('M144 140l-6 -6l-3 2l6 6Z', 'cpd') + C(150, 146, 2.5, 'verde', False) + C(168, 146, 2.5, 'verde', False))
    if tipo == 'sardinha':  # sardinhas e bacalhau
        s = E(158, 146, 25, 7, 'cal')
        for i, x in enumerate((143, 155, 167)):
            s += P(f'M{x - 7:g} {144 - i % 2:g}q7 -4 14 0q-7 4 -14 0Zm14 0l4 -3v6Z', 'gra2')
        s += P('M150 132l18 -2l4 10l-20 3Z', 'cal') + T('M154 135l14 -2', 'gra', .8)
        return s
    if tipo == 'caldo-batata':
        return (P('M140 134Q139 150 156 152Q173 150 172 134Z', 'cal') + T('M141 139h30', 'azul', 1.4) + E(156, 134, 16, 4, 'verde') + C(150, 133, 1.8, 'palha', False) + C(161, 134, 1.8, 'palha', False)
                + T('M151 127q-3 -4 0 -8M160 126q3 -4 0 -8', 'gra2', 1, 'opacity=".7"') + E(184, 148, 6, 4.5, 'terra') + E(178, 141, 5.5, 4, 'terra') + P('M174 152q8 -4 16 0q-8 4 -16 0Zm16 0l4 -3v6Z', 'gra2'))
    if tipo == 'bife':  # bife com batatas fritas
        return (E(158, 146, 22, 7, 'cal') + E(158, 146, 17, 5, 'none', False, 'stroke="var(--m-gra)" stroke-width=".8"') + P('M144 146Q146 138 156 139Q166 140 164 147Q156 151 144 146Z', 'mad')
                + T('M164 141l10 -3M166 144l11 0M165 147l10 2M163 139l7 -5', 'palha', 2.2) + C(150, 141, 1.5, 'cpd', False))
    return ''


def prato(tipo):
    if tipo == 'escudela':
        return P('M184 162Q186 176 200 177Q214 176 216 162Z', 'terra') + E(200, 162, 16, 4.5, 'mad') + E(200, 162, 12, 3, 'verde', False) + P('M216 164q6 -2 6 2q0 3 -6 2', 'terra')
    if tipo == 'prata':
        return E(200, 168, 17, 6, 'gra') + E(200, 167, 12, 4, 'cal', False) + P('M207 146h12l-2 8q-4 3 -8 0Z', 'gra') + R(211.5, 154, 3, 6, 'gra') + E(213, 161, 5, 1.6, 'gra')
    if tipo == 'malga':
        return E(200, 170, 17, 6, 'cal') + T('M184 170a16 5 0 0 0 32 0', 'azul', 1.4) + P('M190 160Q191 168 200 168Q209 168 210 160Z', 'cal') + E(200, 160, 10, 3, 'cpd') + T('M191 163h18', 'azul', 1)
    return ''


def talher(tipo):
    colher = lambda x, c='mad': E(x, 156, 3, 4.5, c) + R(x - 1, 160, 2, 15, c, False)
    faca = lambda x: P(f'M{x - 1.5:g} 152h3v12h-3Z', 'gra') + R(x - 1.8, 164, 3.6, 11, 'mad')
    garfo = lambda x: T(f'M{x - 2.2:g} 152v6M{x:g} 152v6M{x + 2.2:g} 152v6M{x - 2.2:g} 158q2.2 3 4.4 0', 'gra2', 1) + R(x - 1, 160, 2, 15, 'gra2', False)
    if tipo == 'pobre':  # colher de pau, faca, e a mão
        return colher(232) + faca(244) + P('M224 176q-2 -8 3 -9l2 -4q2 -1 2 2l1 -3q2 -1 2 2l1 -2q2 -1 2 2v6q0 6 -6 6Z', 'pele')
    if tipo == 'rico':
        return colher(230, 'gra') + faca(240) + P('M249 150l4 0l-1 14h-2Z', 'gra') + R(248.5, 164, 4, 11, 'ouro')
    if tipo == 'sem-garfo':
        return colher(232) + faca(244) + riscado(256, 160, 6) + T('M254 156v5M256 156v5M258 156v5', 'gra2', .8)
    if tipo == 'garfo':
        return garfo(228) + faca(238) + E(248, 156, 3, 4.5, 'gra') + R(247, 160, 2, 15, 'gra', False)
    if tipo == 'cada-um':
        return P('M222 174l4 -18h26l4 18Z', 'cal') + garfo(229) + faca(239) + E(249, 158, 3, 4, 'gra') + R(248, 162, 2, 11, 'gra', False)
    return ''


def bebida(tipo):
    if tipo == 'pichel':
        return P('M260 146Q256 130 262 122L260 114H278L276 122Q282 130 278 146Z', 'terra') + P('M278 124q9 2 4 14', 'none') + T('M278 124q9 2 4 14', 'terra', 2.4) + T('M262 130h14', 'mad', .8)
    if tipo == 'taca':
        return (P('M252 146Q250 126 256 120L254 112H270L268 120Q274 126 272 146Z', 'gra') + P('M256 112l6 -6l6 6', 'gra') + T('M272 122q8 3 3 14', 'gra', 2.2)
                + P('M276 126h12l-2 9q-4 3 -8 0Z', 'ouro') + R(280.5, 135, 3, 8, 'ouro') + E(282, 145, 5, 1.6, 'ouro'))
    if tipo == 'jarro':
        return (P('M254 146Q250 130 256 122L254 112H270L268 122Q274 130 270 146Z', 'cal') + T('M256 130h12', 'azul', 1.2) + T('M270 120q7 3 3 13', 'cal', 2.2)
                + P('M277 128h10l-1 18h-8Z', 'vidro', True, 'fill-opacity=".35"') + R(278, 136, 8, 9.5, 'verm', False))
    if tipo == 'garrafa':
        return (P('M256 146V126q0 -6 4 -8V108h4v10q4 2 4 8V146Z', 'verde') + R(259, 104, 6, 4, 'mad', False)
                + P('M274 130h11l-1 16h-9Z', 'vidro', True, 'fill-opacity=".35"') + R(275, 136, 9, 9.5, 'verm', False))
    if tipo == 'cafe':  # cafeteira e caneca de café com leite
        return (P('M254 146L256 122Q262 116 268 122L270 146Z', 'gra') + P('M256 128l-7 -5', 'none') + T('M256 128l-7 -5', 'gra', 2.4) + T('M269 126q6 4 1 14', 'ferro', 2)
                + P('M276 132h12v12q0 3 -3 3h-6q-3 0 -3 -3Z', 'cal') + E(282, 132, 6, 1.6, 'cpd') + T('M288 135q5 1 0 7', 'cal', 1.8) + T('M280 126q-2 -3 0 -6M284 126q2 -3 0 -6', 'gra2', .8))
    return ''


def luz(tipo):
    if tipo == 'candeia':
        return (brilho(180, 46, 26) + T('M180 0V34', 'ferro', 1) + P('M168 40Q170 48 180 48Q192 48 194 40L198 38H168Z', 'ferro') + T('M172 38q8 -6 16 0', 'ferro', 1) + chama(196, 38, .9))
    if tipo == 'roda':  # roda de ferro com velas
        s = T('M180 0V18M180 18L156 34M180 18L204 34', 'ferro', 1) + E(180, 36, 28, 5, 'none', False, 'stroke="var(--m-ferro)" stroke-width="2.4"')
        for x in (156, 172, 188, 204):
            s += brilho(x, 22, 9) + R(x - 2, 25, 4, 10, 'cal') + chama(x, 25, .7)
        return s
    if tipo == 'petroleo':
        return (brilho(180, 38, 26) + T('M180 0V14', 'ferro', 1) + P('M160 22Q180 10 200 22Z', 'verde') + P('M174 22h12l-2 6h-8Z', 'ouro') + P('M176 28q-2 12 4 18q6 -6 4 -18Z', 'vidro', True, 'fill-opacity=".35"')
                + chama(180, 42, .7) + E(180, 50, 9, 4, 'ouro'))
    if tipo == 'lampada':
        return brilho(180, 42, 24) + T('M180 0V18', 'ferro', 1) + P('M162 34Q164 20 180 18Q196 20 198 34Z', 'cal') + C(180, 38, 5, 'palha')
    return ''


def lume(tipo):
    if tipo == 'lareira':
        return (brilho(34, 196, 34) + T('M34 0V150', 'ferro', 1.4) + T('M30 150h8', 'ferro', 2)
                + P('M18 152Q18 176 34 178Q50 176 50 152Z', 'ferro') + E(34, 152, 16, 3.5, 'poche') + R(4, 196, 60, 8, 'gra')
                + T('M14 196l20 -8l20 8M18 192l32 0', 'mad', 3) + chama(26, 192, 1.1) + chama(36, 190, 1.4) + chama(46, 192, 1) + T('M28 170q-4 -10 0 -18', 'gra2', 1, 'opacity=".6"'))
    if tipo == 'gas':  # fogão a gás e botija
        return (R(8, 150, 46, 88, 'cal') + R(8, 150, 46, 5, 'gra') + E(20, 149, 7, 2, 'ferro') + E(42, 149, 7, 2, 'ferro')
                + P('M15 146q5 -6 10 0', 'none') + T('M15 147q2.5 -3 5 0M20 147q2.5 -3 5 0M37 147q2.5 -3 5 0', 'azul', 1.4)
                + R(14, 170, 34, 34, 'vidro', True, 'fill-opacity=".5"') + R(18, 165, 26, 2.5, 'gra', False) + C(16, 160, 2, 'ferro', False) + C(31, 160, 2, 'ferro', False) + C(46, 160, 2, 'ferro', False)
                + P('M44 238V218q0 -6 6 -7h6q6 1 6 7V238Z', 'fogo') + R(50, 205, 6, 6, 'gra') + T('M53 205q-6 -6 -10 -2', 'ferro', 1.2))
    return ''


def quem():
    return busto(110, .95, 'pano', 'mad') + busto(158, 1, 'lan', None, lenco='verm') + busto(206, .7, 'azul', 'terra') + busto(246, .8, 'verde', 'mad')


def falta(so_batata=False):
    if so_batata:  # século XVI: ao lado do mercado, mais abaixo
        return C(328, 132, 22, 'cal') + E(328, 133, 12, 8, 'terra') + C(323, 130, 1.3, 'mad', False) + C(332, 136, 1.3, 'mad', False) + C(330, 128, 1.1, 'mad', False) + riscado(328, 132, 21)
    s = C(328, 54, 26, 'cal')
    if so_batata:
        s += E(328, 56, 13, 9, 'terra') + C(323, 53, 1.3, 'mad', False) + C(332, 59, 1.3, 'mad', False) + C(330, 51, 1.1, 'mad', False)
    else:
        s += E(322, 60, 9, 6.5, 'terra') + C(319, 58, 1.1, 'mad', False) + C(325, 62, 1.1, 'mad', False)
        s += P('M330 42q6 -2 8 4l2 16q-2 5 -6 4q-5 -2 -5 -7Z', 'palha') + T('M332 48l5 -1M332 53l6 -1M333 58l6 -1', 'ouro', .7) + P('M330 42q-2 8 1 20M340 46q2 8 -1 18', 'none', False) + T('M329 44q-3 9 1 20', 'verde', 1.6)
        s += C(318, 46, 6, 'verm') + T('M316 41l2 1l2 -1', 'verde', 1.2)
    return s + riscado(328, 54, 25)


def porco():
    return (P('M302 222Q300 204 322 202Q344 202 346 216Q348 226 340 228H306Z', 'cpd') + P('M344 210q8 0 10 6q-2 5 -9 4Z', 'cpd') + E(352, 214, 2.4, 3, 'pele') + C(343, 208, 1.4, 'poche', False)
            + P('M336 203l3 -7l4 6Z', 'cpd') + R(308, 226, 5, 12, 'cpd') + R(320, 226, 5, 12, 'cpd') + R(330, 226, 5, 12, 'cpd') + R(338, 226, 5, 12, 'cpd') + T('M302 212q-6 -2 -4 -7', 'cpd', 1.6))


def lei1340():
    return (P('M306 30h40q4 0 4 4v42q0 4 -4 4h-40q4 0 4 -4v-42q0 -4 -4 -4Z', 'cpd') + E(306, 34, 4, 4, 'cpd') + E(306, 76, 4, 4, 'cpd')
            + T('M316 40h26M316 46h26M316 52h20M316 58h24', 'gra2', 1.4)
            + T('M330 80l-4 10M332 80l4 10', 'verm', 1.6) + C(331, 76, 7, 'verm') + C(331, 76, 3.5, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1"')
            + E(312, 100, 0, 0, 'none', False))


def mercado():
    s = R(302, 46, 4, 44, 'mad') + R(348, 46, 4, 44, 'mad')
    s += P('M298 46L304 28H350L356 46Z', 'cal') + ''.join(P(f'M{304 + i * 9.2:g} 28h4.6l{2 * (i - 2.5) / 3 + 1:g} 18h-5.6Z', 'verm', False) for i in range(5))
    s += R(298, 70, 58, 8, 'mad') + E(312, 68, 7, 4, 'palha') + C(326, 66, 4, 'fogo') + C(333, 67, 4, 'fogo') + E(344, 68, 7, 3.5, 'gra2')
    s += T('M327 46v10M318 56h18', 'ferro', 1) + T('M318 56l-3 6h6ZM336 56l-3 6h6Z', 'ferro', .8)
    return s


def relogio():  # almoço, jantar e ceia
    return (R(312, 22, 32, 70, 'mad') + P('M310 22l18 -10l18 10Z', 'mad') + C(328, 40, 12, 'cal') + T('M328 40v-8M328 40l6 3', 'ferro', 1.6)
            + ''.join(C(328 + 9.5 * math.sin(a * math.pi / 6), 40 - 9.5 * math.cos(a * math.pi / 6), .9, 'ferro', False) for a in range(12))
            + R(318, 56, 20, 30, 'vidro', True, 'fill-opacity=".35"') + T('M328 58v18', 'ouro', 1) + C(328, 79, 4, 'ouro'))


def festa(tipo):
    s = ''
    if tipo == 'bolo':
        s += T('M298 104Q328 116 358 104', 'mad', .8)
        for i, x in enumerate((304, 314, 324, 334, 344, 354)):
            yb = 104 + 12 * (1 - ((x - 328) / 30) ** 2) * .5
            s += P(f'M{x - 4:g} {yb:g}h8l-4 8Z', ('verm', 'azul', 'palha', 'verde')[i % 4])  # pão de ló de festa
        s += E(328, 148, 22, 4, 'gra') + R(326, 140, 4, 8, 'gra') + P('M310 140V126Q328 118 346 126V140Z', 'palha') + E(328, 126, 18, 4.5, 'cpd') + T('M313 132q15 4 30 0', 'fogo', 1.2)
    else:  # consoada: bolo-rei e bacalhau com couves, com um ramo de pinheiro
        s += T('M300 112l24 10M308 115l-3 -6M308 115l2 -7M316 119l-3 -6M316 119l2 -7M308 115l-4 5M316 119l-4 5', 'verde', 1.8) + C(322, 124, 3, 'verm') + C(312, 122, 2.4, 'ouro')
        s += E(316, 146, 16, 4.5, 'gra') + E(316, 141, 14, 6, 'fogo') + E(316, 140, 5, 2, 'gra', True)
        for i, a in enumerate(range(0, 360, 60)):
            s += C(316 + 9.5 * math.cos(math.radians(a)), 140 + 4 * math.sin(math.radians(a)), 1.6, ('verm', 'verde', 'palha')[i % 3], False)
        s += E(344, 145, 12, 4, 'cal') + P('M336 143q8 -6 16 0Z', 'cal') + C(340, 141, 3, 'verde') + C(348, 141, 3, 'verde') + E(343, 137, 3, 2, 'terra')
    return s


def mesa_rica_vinheta():  # na esquerda (1900)
    s = R(6, 198, 54, 6, 'cal') + R(8, 204, 4, 34, 'mad') + R(54, 204, 4, 34, 'mad') + P('M6 204h54v10q-27 4 -54 0Z', 'cal')
    s += P('M20 196Q20 180 33 180Q46 180 46 196Z', 'cal') + E(33, 180, 5, 2, 'gra') + T('M24 186h18', 'azul', 1)
    s += E(13, 197, 6, 1.6, 'gra') + E(53, 197, 6, 1.6, 'gra') + R(52, 168, 3, 28, 'ouro', False) + chama(53.5, 168, .6) + R(10, 172, 3, 24, 'ouro', False) + chama(11.5, 172, .6)
    s += T('M6 176h8M52 176h8', 'none', 0)
    return s


def frigorifico():
    return (P('M302 240V172q0 -10 10 -10h28q10 0 10 10V240Z', 'cal') + T('M302 192h48', 'gra', 1) + R(342, 172, 3, 14, 'gra', False) + R(342, 198, 3, 22, 'gra', False)
            + R(304, 238, 6, 4, 'ferro', False) + R(342, 238, 6, 4, 'ferro', False))


def televisao():
    return (R(298, 84, 60, 4, 'mad') + T('M304 88l6 8M352 88l-6 8', 'mad', 2) + R(302, 34, 52, 48, 'mad') + R(307, 39, 32, 36, 'vidro') + P('M311 50q8 -6 22 0', 'none', False)
            + T('M311 44q6 -2 10 2', 'cal', 1.2, 'opacity=".5"') + C(346, 46, 3, 'ouro') + C(346, 56, 3, 'ouro') + T('M328 34l-10 -18M328 34l12 -20', 'ferro', 1.2))


def campo_janela():  # janela que dá para a aldeia: o campo onde a mudança chega devagar
    return (R(10, 24, 50, 64, 'ceu1', True) + R(10, 64, 50, 24, 'verde', False) + P('M10 64Q30 54 60 62V64H10Z', 'verde', False)
            + R(20, 52, 16, 14, 'gra') + P('M18 52l10 -8l10 8Z', 'telha') + R(26, 58, 4, 8, 'mad', False) + T('M44 88v-16M44 74l-3 -4M44 78l3 -4M50 88v-14M50 78l3 -4', 'palha', 1.4)
            + T('M42 46q-3 -6 0 -10', 'gra2', 1) + R(10, 24, 50, 64, 'none', False, 'stroke="var(--m-mad)" stroke-width="3"') + T('M35 24v64M10 56h50', 'mad', 2))


def gordura():
    return (R(298, 140, 60, 5, 'mad') + T('M304 145l6 8M352 145l-6 8', 'mad', 2)
            + P('M304 140V118q0 -4 4 -4h14q4 0 4 4V140Z', 'terra') + E(315, 114, 10, 3, 'palha') + P('M332 140l2 -16h20l2 16Z', 'cal') + T('M334 130h20M334 135h20', 'verm', 1.6))


def especiarias(tipo):
    if tipo == 'pimenta':
        s = P('M210 150q-2 -12 12 -12q14 0 12 12Z', 'terra') + E(222, 140, 10, 2.5, 'ferro')
        return s + ''.join(C(214 + i * 3.5, 136 - (i % 2) * 2, 1.4, 'ferro', False) for i in range(5)) + C(238, 148, 1.6, 'ferro', False) + C(241, 150, 1.6, 'ferro', False)
    return (E(212, 147, 7, 3, 'gra') + P('M205 147q0 -6 7 -6q7 0 7 6', 'ouro') + E(229, 147, 7, 3, 'gra') + P('M222 147q0 -6 7 -6q7 0 7 6', 'verm')
            + T('M219 138l4 -4M224 138l-1 -5', 'mad', 1.6) + C(240, 146, 2, 'mad', False))


def doce(tipo):
    if tipo == 'mel':
        return P('M114 178V166q0 -4 4 -4h8q4 0 4 4V178Z', 'palha') + E(122, 162, 7, 2, 'mad') + T('M122 162v-6', 'mad', 1.4) + C(136, 175, 4, 'verm') + C(108, 176, 3.5, 'verde')
    if tipo == 'acucar':  # pão de açúcar e caixa de marmelada
        return P('M114 178l6 -22l6 22Z', 'cal') + T('M116 172h8', 'azul', 1.2) + R(128, 168, 18, 9, 'mad') + R(129, 166, 16, 3, 'fogo', False)
    if tipo == 'filhos':
        return E(126, 174, 16, 5, 'cal') + E(120, 170, 8, 4, 'palha') + E(132, 171, 7, 3.6, 'palha') + E(126, 166, 7, 3.6, 'palha') + T('M117 169h6M128 170h6', 'terra', .8)
    if tipo == 'acucareiro':
        return P('M114 176q-2 -12 10 -12q12 0 10 12Z', 'cal') + E(124, 164, 9, 2.4, 'cal') + C(124, 160, 2.4, 'cal') + T('M116 170h16', 'azul', 1.2) + P('M136 176l8 -12', 'none') + T('M136 176l8 -10', 'gra', 1.4)
    return ''


def peixe_brasa():
    return (R(204, 146, 34, 3, 'ferro') + T('M208 146v-2M216 146v-2M224 146v-2M232 146v-2', 'ferro', 1)
            + P('M206 140q8 -5 16 0q-8 5 -16 0Zm16 0l5 -3v6Z', 'gra2') + P('M214 135q8 -5 16 0q-8 5 -16 0Zm16 0l5 -3v6Z', 'gra2') + C(210, 139.5, .9, 'poche', False) + C(218, 134.5, .9, 'poche', False))


def carne():
    return E(222, 148, 12, 4, 'cal') + P('M214 147q0 -6 8 -6q8 0 7 6Z', 'verm') + T('M216 145q5 -2 10 0', 'cal', .8)


def milho():
    s = T('M34 22V30', 'mad', 1.2)
    for i, (x, r) in enumerate(((26, -18), (34, 0), (42, 18), (30, -8), (38, 8))):
        s += f'<g transform="rotate({r} 34 30)">' + P(f'M{x - 4:g} 34q0 -4 4 -4q4 0 4 4l-1 30q-3 4 -6 0Z', 'palha') + T(f'M{x - 2:g} 40h4M{x - 2:g} 46h4M{x - 2:g} 52h4M{x - 2:g} 58h4', 'ouro', .8) + '</g>'
    s += P('M12 238Q8 210 22 206L18 200H46L42 206Q56 210 52 238Z', 'lan') + E(32, 201, 13, 3, 'palha') + C(28, 200, 2.4, 'palha', False) + C(36, 200, 2.4, 'palha', False)
    return s


def castanha():
    s = P('M80 222h44l-4 18h-36Z', 'palha') + T('M82 228h40M83 234h38', 'mad', .6)
    for i, x in enumerate((88, 96, 104, 112, 92, 108, 100)):
        y = 220 - (4 if i >= 4 else 0) - (3 if i == 6 else 0)
        s += P(f'M{x - 4:g} {y:g}q0 -6 4 -7q4 1 4 7Z', 'mad')
    s += C(128, 236, 5, 'verde', True, 'stroke-dasharray="1 1"')
    return s


def fruta():
    s = P('M300 216h56l-6 22h-44Z', 'palha') + T('M302 222h52M304 230h48', 'mad', .6)
    for i, (x, y) in enumerate(((310, 213), (320, 212), (330, 213), (340, 212), (348, 214), (315, 205), (326, 204), (337, 205))):
        s += C(x, y, 5, 'fogo' if i % 3 else 'palha')
    s += T('M326 199l3 -4', 'verde', 1.4)
    return s


def toalha():
    return (P('M70 141H290L300 177H60Z', 'cal') + P('M58 177H302V204H58Z', 'cal') + T('M58 198H302', 'verm', 1.6) + T(''.join(f'M{x:g} 202l3 -3l3 3' for x in range(62, 298, 8)), 'ouro', 1))


def mesa_rica():
    s = mesa_base('mad')
    # segunda mesa ao fundo, à esquerda, com banco
    s += P('M4 158L10 138H60L64 158Z', 'mad') + R(3, 158, 62, 5, 'mad') + R(8, 163, 4, 40, 'mad') + R(56, 163, 4, 40, 'mad')
    s += E(24, 150, 7, 2.4, 'gra') + E(44, 150, 7, 2.4, 'gra') + R(2, 206, 64, 5, 'mad') + R(6, 211, 4, 26, 'mad') + R(58, 211, 4, 26, 'mad')
    return s


def mesa_desenhos():
    # --- medieval pobre
    b = sala('gra', 'terra', pedra_=True, trave=True) + mesa_base('mad') + R(66, 200, 228, 6, 'mad') + R(70, 206, 6, 30, 'mad') + R(284, 206, 6, 30, 'mad')
    p = {'quem': quem(), 'lume': lume('lareira'), 'luz': luz('candeia'), 'pao': pao('escuro'), 'conduto': conduto('caldo'), 'prato': prato('escudela'),
         'talher': talher('pobre'), 'bebida': bebida('pichel'), 'peixe': peixe_brasa(), 'porco': porco(), 'falta': falta()}
    n = {'quem': [86, 100], 'lume': [52, 128], 'luz': [208, 24], 'pao': [100, 196], 'conduto': [148, 112], 'prato': [200, 196], 'talher': [236, 196],
         'bebida': [272, 196], 'peixe': [228, 120], 'porco': [314, 190], 'falta': [296, 24]}
    guarda('mesa/medieval-pobre', '0 0 360 250', None, b, p, n)

    # --- medieval rico
    b = sala('cal', 'piso') + R(90, 14, 180, 76, 'verm', True, 'opacity=".55"') + T('M96 20h168v64h-168Z', 'ouro', 1, 'opacity=".6"') + juntas(0, 196, 360, 54, 12, 'gra')
    p = {'mesa': mesa_rica(), 'toalha': toalha(), 'luz': luz('roda'), 'gordura': gordura(), 'pao': pao('trigo'), 'conduto': conduto('capao'),
         'especiarias': especiarias('rico'), 'prato': prato('prata'), 'talher': talher('rico'), 'bebida': bebida('taca'), 'doce': doce('mel'), 'lei1340': lei1340()}
    n = {'mesa': [34, 126], 'toalha': [80, 226], 'luz': [222, 22], 'gordura': [296, 104], 'pao': [100, 136], 'conduto': [158, 114], 'especiarias': [222, 126],
         'prato': [200, 190], 'talher': [240, 188], 'bebida': [262, 96], 'doce': [124, 190], 'lei1340': [296, 22]}
    guarda('mesa/medieval-rico', '0 0 360 250', None, b, p, n)

    # --- século XVI
    b = sala('cal', 'chao') + mesa_base('mad') + T('M0 196H360', 'gra2', 1)
    p = {'milho': milho(), 'castanha': castanha(), 'fruta': fruta(), 'mercado': mercado(), 'falta': falta(True), 'pao': pao('tres'), 'conduto': conduto('sardinha'),
         'especiarias': especiarias('pimenta'), 'talher': talher('sem-garfo'), 'bebida': bebida('jarro'), 'doce': doce('acucar')}
    n = {'milho': [62, 34], 'castanha': [140, 224], 'fruta': [300, 192], 'mercado': [296, 22], 'falta': [300, 112], 'pao': [100, 196], 'conduto': [158, 116],
         'especiarias': [224, 118], 'talher': [240, 196], 'bebida': [266, 96], 'doce': [128, 152]}
    p = {k: p[k] for k in ['milho', 'castanha', 'fruta', 'mercado', 'falta', 'pao', 'conduto', 'especiarias', 'talher', 'bebida', 'doce']}
    guarda('mesa/seculo16', '0 0 360 250', None, b, p, n)

    # --- 1900
    b = sala('cal', 'piso') + R(0, 150, 360, 46, 'cpd', False, 'opacity=".5"') + T('M0 150H360', 'gra', 1) + mesa_base('mad')
    p = {'refeicoes': relogio(), 'festa': festa('bolo'), 'mesa-rica': mesa_rica_vinheta(), 'fruta': fruta(), 'luz': luz('petroleo'), 'pao': pao('broa'),
         'conduto': conduto('caldo-batata'), 'carne': carne(), 'prato': prato('malga'), 'talher': talher('garfo'), 'bebida': bebida('garrafa'), 'doce': doce('filhos')}
    n = {'refeicoes': [298, 24], 'festa': [296, 126], 'mesa-rica': [34, 158], 'fruta': [300, 190], 'luz': [208, 24], 'pao': [100, 132], 'conduto': [150, 108],
         'carne': [222, 126], 'prato': [200, 196], 'talher': [236, 196], 'bebida': [264, 92], 'doce': [126, 196]}
    guarda('mesa/1900', '0 0 360 250', None, b, p, n)

    # --- 1965
    b = sala('cal', 'piso') + R(0, 120, 360, 76, 'azul', False, 'opacity=".12"') + T('M0 120H360', 'azul', 1, 'opacity=".5"') + mesa_base('verm', None)
    b += T(''.join(f'M{x:g} 196l-6 54' for x in range(20, 380, 30)), 'gra', .6)
    p = {'campo': campo_janela(), 'lume': lume('gas'), 'frigorifico': frigorifico(), 'televisao': televisao(), 'festa': festa('consoada'), 'luz': luz('lampada'),
         'pao': pao('carcacas'), 'conduto': conduto('bife'), 'talher': talher('cada-um'), 'bebida': bebida('cafe'), 'doce': doce('acucareiro')}
    n = {'campo': [70, 22], 'lume': [66, 158], 'frigorifico': [296, 182], 'televisao': [296, 22], 'festa': [296, 126], 'luz': [208, 24],
         'pao': [100, 132], 'conduto': [158, 120], 'talher': [238, 196], 'bebida': [264, 104], 'doce': [124, 196]}
    guarda('mesa/1965', '0 0 360 250', None, b, p, n)


# ================================================================ RUA DE ALDEIA (400 x 250, chão a 205)
# lavadouro 2-42 · igreja 46-100 · fonte 104-122 · escola 126-178 · taberna 182-228 · luz 230 · casas 232-292
# casas fechadas na encosta, por trás das casas · casa de emigrante 296-338 · lar 342-398 · estrada 212-240

def montes(abandono=False):
    s = P('M0 150Q60 120 130 136Q200 112 270 130Q340 108 400 128V205H0Z', 'verde', False, 'opacity=".45"')
    return s


def encosta(abandono=False):
    """campos em socalcos à direita"""
    s = P('M286 205V150Q330 120 400 118V205Z', 'verde')
    for i, y in enumerate((140, 156, 172, 188)):
        s += P(f'M{292 if i else 300:g} {y + 12:g}Q340 {y - 6:g} 400 {y - 6:g}V{y + 6:g}Q340 {y + 4:g} 292 {y + 16:g}Z', ('palha', 'verde', 'terra', 'palha')[i] if not abandono else 'verde', False, 'opacity=".9"' if not abandono else 'opacity=".55"')
    if not abandono:
        s += T(''.join(f'M{x:g} {192 - (x - 300) * .12:g}v-9' for x in range(304, 398, 7)), 'verde', 1.4)
        s += arvore(386, 150, 9)
    else:
        s += ''.join(C(300 + i * 13, 150 + (i % 3) * 14, 7, 'verde', False, 'opacity=".9"') for i in range(8))
    return s


def igreja(luz_=False):
    s = R(50, 128, 40, 72, 'cal') + telhado(50, 90, 128, 20) + cruz(70, 108, 12)
    s += R(46, 128, 4, 72, 'gra', False) + R(90, 128, 4, 72, 'gra', False)
    s += P('M62 200V178a8 8 0 0 1 16 0V200Z', 'mad') + C(70, 148, 6, 'vidro', True, 'stroke="var(--m-gra)" stroke-width="2"')
    s += pedra(84, 92, 16, 108, 10) + R(82, 88, 20, 4, 'gra') + P('M84 88l8 -10l8 10Z', 'gra') + cruz(92, 78, 8)
    s += P('M87 112V104a5 5 0 0 1 10 0V112Z', 'poche') + sino(92, 104, 7)
    return s


def lavadouro(gente=True, agua=True):
    s = R(4, 186, 36, 14, 'gra') + R(7, 186, 30, 5, 'agua' if agua else 'gra2', False) + R(5, 168, 3, 18, 'gra') + R(36, 168, 3, 18, 'gra')
    s += telhado_frente(4, 40, 168, 10)
    if gente:
        for x, c in ((14, 'noite'), (29, 'pano')):
            s += P(f'M{x - 5:g} 186q-1 -9 5 -11q6 2 5 11Z', c) + C(x, 172, 3.4, 'pele') + P(f'M{x - 3.6:g} 172a3.6 3.6 0 0 1 7.2 0Z', 'cal', False)
        s += R(10, 184, 8, 3, 'cal', False) + R(25, 184, 8, 3, 'azul', False)
    return s


def fonte(agua=True):
    s = R(106, 194, 16, 8, 'gra') + R(108, 162, 12, 32, 'gra') + P('M106 162l8 -8l8 8Z', 'gra') + C(114, 172, 2.5, 'gra2') + T('M114 174h5', 'ferro', 1.6)
    s += R(104, 190, 20, 4, 'gra')
    if agua:
        s += T('M119 175q2 6 1 15', 'agua', 1.6) + P('M115 190q0 -8 5 -8q5 0 5 8Z', 'terra')
    return s


def escola(meninos=3):
    s = R(128, 162, 48, 38, 'cal') + telhado_frente(128, 176, 162, 10) + R(150, 140, 4, 14, 'gra')
    s += jan(132, 170, 10, 14) + jan(162, 170, 10, 14) + R(146, 180, 12, 20, 'mad') + R(144, 176, 16, 4, 'gra', False)
    s += R(126, 198, 52, 2, 'gra', False)
    s += sino(152, 146, 5) if False else ''
    xs = [(136, 'azul'), (168, 'verm'), (174, 'azul')][:meninos]
    for x, c in xs:
        s += pessoa(x, 207, .5, c, 'mad', saia=(c == 'verm'))
    return s


def taberna(tipo):
    s = R(184, 158, 44, 42, 'cal' if tipo != '1940' else 'gra') + (juntas(184, 158, 44, 42, 8) if tipo == '1940' else '') + telhado_frente(184, 228, 158, 9)
    if tipo == '1940':
        s += R(192, 172, 16, 28, 'mad') + T('M192 172l-6 -4', 'mad', 1.2) + P('M184 166q-4 2 -2 8q4 0 4 -6Z', 'verde') + E(219, 194, 6, 7, 'mad') + T('M213 192h12M213 196h12', 'ferro', .8)
        s += jan(212, 168, 10, 10, 'vidro', 'mad')
    elif tipo == '1970':
        s += R(188, 162, 36, 6, 'verm', False) + R(190, 172, 12, 28, 'mad') + R(206, 172, 18, 18, 'vidro', True, 'stroke="var(--m-gra)" stroke-width="1.6"')
        s += R(209, 175, 12, 10, 'mad') + R(211, 177, 8, 6, 'agua', False) + pessoa(214, 200, .45, 'noite', 'mad', saia=False)
    else:
        s += R(188, 162, 36, 6, 'azul', False) + R(188, 172, 10, 28, 'vidro') + R(201, 172, 24, 20, 'vidro', True, 'stroke="var(--m-gra)" stroke-width="1.4"')
        s += R(205, 175, 14, 9, 'ferro') + R(206.5, 176.5, 11, 6, 'agua', False)
        s += T('M200 206V196M190 196h20', 'gra', 1.4) + R(196, 194, 8, 2, 'verm', False) + P('M186 196q14 -16 28 0Z', 'verm') + T('M200 180V206', 'ferro', 1)
    return s


def casas(tipo):
    s = ''
    if tipo == '2000':
        s += R(234, 166, 28, 34, 'cpd') + telhado(234, 262, 166, 12) + jan(238, 174, 8, 10, 'vidro', 'cal') + R(250, 182, 8, 18, 'mad')
        s += R(264, 160, 28, 40, 'cal') + telhado(264, 292, 160, 12) + jan(268, 168, 8, 9, 'vidro', 'gra') + jan(280, 168, 8, 9, 'vidro', 'gra') + R(276, 182, 9, 18, 'azul')
        s += R(268, 182, 6, 4, 'gra', True)
        return s
    s += pedra(234, 166, 28, 34) + telhado(234, 262, 166, 12) + jan(238, 174, 7, 7, 'poche', 'mad', False) + R(250, 182, 8, 18, 'mad')
    s += pedra(264, 160, 28, 40) + telhado(264, 292, 160, 12) + R(264, 178, 28, 3, 'mad') + T('M266 181v4M290 181v4', 'mad', 1)
    s += jan(268, 166, 7, 9, 'poche', 'mad', False) + R(280, 164, 9, 14, 'mad') + T('M264 200l8 -18', 'gra2', 3) + R(270, 186, 7, 14, 'mad')
    if tipo == '1940':
        s += T('M242 152q-3 -6 0 -12q3 -5 0 -10', 'gra2', 1.2, 'opacity=".7"') + R(240, 150, 5, 6, 'gra')
    return s


def encosta_casas(fechadas):
    """duas casas na encosta, por trás das casas"""
    s = P('M222 205Q224 140 250 128Q284 116 306 142V205Z', 'verde', False)
    for x, y in ((240, 146), (268, 140)):
        s += R(x, y - 18, 22, 22, 'cal' if not fechadas else 'gra') + telhado(x, x + 22, y - 18, 9)
        s += portadas(x + 4, y - 13, 6, 7) if fechadas else jan(x + 4, y - 13, 6, 7, 'vidro', 'mad', False)
        s += portadas(x + 13, y - 13, 6, 7) if fechadas else jan(x + 13, y - 13, 6, 7, 'vidro', 'mad', False)
    if fechadas:
        s += T('M244 128q4 -3 8 0M276 122q3 -3 6 0', 'verde', 1.4) + P('M256 148q4 -10 10 0Z', 'verde') + P('M284 140q3 -8 8 0Z', 'verde')
    return s


def casa_emigrante(tipo):
    if tipo == '1970':
        s = R(298, 150, 38, 50, 'cal') + R(298, 150, 38, 50, 'telha', False, 'opacity=".5"')
        s += T(''.join(f'M298 {y:g}h38' for y in range(155, 200, 5)) + ''.join(f'M{x + (3 if (y // 5) % 2 else 0):g} {y:g}v5' for y in range(150, 200, 5) for x in range(300, 336, 7)), 'cal', .5)
        s += R(298, 146, 38, 4, 'gra') + jan(304, 158, 9, 10, 'vidro', 'gra') + jan(321, 158, 9, 10, 'vidro', 'gra') + R(312, 178, 10, 22, 'mad') + jan(302, 180, 7, 9, 'vidro', 'gra', False)
        s += T('M300 146V138M334 146V138', 'ferro', 1.2)
        return s
    s = R(298, 146, 38, 54, 'cal') + R(298, 146, 38, 54, 'url(#azulejo)', False)
    s += P('M294 146L306 132H328L340 146Z', 'telha') + R(298, 172, 38, 3, 'gra')
    s += jan(304, 152, 9, 12, 'vidro', 'cal', False) + jan(321, 152, 9, 12, 'vidro', 'cal', False)
    s += T('M304 152v12M306.5 152v12M309 152v12M311.5 152v12M321 152v12M323.5 152v12M326 152v12M328.5 152v12M304 158h9M321 158h9', 'ferro', .8)
    s += R(300, 168, 34, 4, 'cal') + T(''.join(f'M{x:g} 168v-6' for x in range(301, 334, 3)) + 'M300 162h34', 'ferro', .8)
    s += R(312, 180, 10, 20, 'verm') + jan(302, 180, 7, 10, 'vidro', 'cal', False) + T('M302 180v10M304.5 180v10M307 180v10', 'ferro', .7) + jan(326, 180, 7, 10, 'vidro', 'cal', False) + T('M327 180v10M329.5 180v10M332 180v10', 'ferro', .7)
    s += C(317, 139, 2, 'cal', False)
    return s


def lar():
    s = R(344, 168, 54, 32, 'cal') + R(342, 164, 58, 5, 'gra') + R(348, 174, 22, 12, 'vidro') + R(374, 176, 10, 24, 'vidro', True, 'stroke="var(--m-gra)" stroke-width="1.4"')
    s += R(386, 174, 10, 12, 'vidro') + P('M384 200l14 -6v6Z', 'gra') + T('M384 196l14 -6', 'ferro', 1)
    s += R(347, 196, 16, 2, 'mad', False) + T('M348 198v4M362 198v4', 'mad', 1.2)
    s += pessoa(355, 202, .5, 'noite', 'cal', saia=True) + T('M361 202l2 -12', 'mad', 1)
    return s


def estrada(tipo):
    if tipo == '1940':
        s = R(0, 212, 400, 28, 'terra', False) + T('M0 212H400M0 240H400', 'mad', .6, 'opacity=".6"')
        s += ''.join(E(8 + (i * 37) % 392, 216 + (i * 7) % 22, 3, 1.6, 'gra', False) for i in range(30))
        s += E(150, 232, 14, 3, 'agua', False, 'opacity=".7"') + T('M10 224H390M10 230H390', 'mad', .5, 'opacity=".4" stroke-dasharray="14 18"')
        return s
    if tipo == '1970':
        s = R(0, 212, 400, 28, 'terra', False) + R(0, 215, 400, 22, 'gra2', False) + T('M0 215H400M0 237H400', 'gra', .8)
        s += ''.join(E(8 + (i * 41) % 392, 213 + (i % 2) * 25.5, 2.4, 1, 'gra', False) for i in range(16))
        return s
    s = R(0, 208, 400, 4, 'gra') + R(0, 212, 400, 28, 'gra2', False) + R(0, 240, 400, 4, 'gra')
    s += T('M0 226H400', 'cal', 1.6, 'stroke-dasharray="14 10"') + T('M0 212H400M0 240H400', 'ferro', .8)
    return s


def luz_rua(tipo):
    if tipo == '1940':  # candeia pendurada na esquina da taberna, com o seu clarão
        return (brilho(236, 176, 17) + T('M228 158h10v5', 'ferro', 1.6) + P('M232 163h12l-2 4h-8Z', 'ferro') + R(233, 167, 10, 14, 'palha', True, 'fill-opacity=".55"')
                + chama(238, 179, .75) + P('M232 181h12l-2 3h-8Z', 'ferro') + T('M234.5 167v14M241.5 167v14', 'ferro', .8))
    return (R(228, 104, 4, 104, 'mad') + R(220, 110, 20, 3, 'mad') + C(221, 109, 1.6, 'cal') + C(239, 109, 1.6, 'cal')
            + T('M221 109Q200 116 180 110M239 109Q270 116 300 108M221 109Q160 120 100 112', 'ferro', .7) + P('M230 118l10 4v4h-6Z', 'ferro') + brilho(238, 130, 9))


def transporte(tipo):
    if tipo == '1940':  # carro de bois com feno
        s = P('M60 210h46l-4 -16h-38Z', 'mad') + P('M62 194Q64 176 84 176Q104 176 104 194Z', 'palha') + T('M70 186q8 -4 16 0M80 182q8 -4 16 0', 'ouro', .8)
        s += C(84, 214, 11, 'mad') + C(84, 214, 3, 'gra') + T('M84 203v22M73 214h22', 'mad', 1.2) + T('M60 208L38 204', 'mad', 2)
        s += P('M14 216Q12 200 24 198H42Q48 200 46 216Z', 'terra') + R(16, 214, 4, 14, 'terra') + R(40, 214, 4, 14, 'terra') + P('M42 200q8 -2 10 8q-4 4 -8 2Z', 'terra')
        s += T('M44 198q-4 -6 2 -8M50 200q4 -6 -2 -8', 'cal', 1.4) + pessoa(110, 228, .65, 'azul', 'mad', saia=False) + T('M106 210l-14 -14', 'mad', 1.2)
        return f'<g transform="translate(0 12)">{s}</g>'
    # automóvel
    return (P('M22 226V212q0 -4 6 -5l10 -12q3 -3 8 -3h30q5 0 8 4l8 11q10 1 10 7v12Z', 'azul') + P('M42 207l8 -10h12v10Z', 'vidro') + P('M66 207v-10h9l7 10Z', 'vidro')
            + C(42, 228, 7, 'ferro') + C(42, 228, 2.5, 'gra') + C(88, 228, 7, 'ferro') + C(88, 228, 2.5, 'gra') + R(100, 214, 4, 4, 'palha', False))


def camioneta():  # na estrada em 1970 (por cima, não acende)
    return '<g transform="translate(0 8)">' + (R(14, 192, 92, 32, 'verde', True, 'opacity=".9"') + R(14, 216, 92, 4, 'cal', False) + ''.join(R(20 + i * 16, 198, 12, 10, 'vidro', False) for i in range(5))
            + R(98, 198, 8, 14, 'vidro', False) + C(34, 226, 6, 'ferro') + C(88, 226, 6, 'ferro') + R(20, 186, 60, 6, 'mad', False)) + '</g>'


def gente(tipo):
    if tipo == '1940':
        s = pessoa(150, 214, .9, 'pano', 'mad') + P('M144 184Q144 176 150 176Q156 176 156 184Z', 'terra') + T('M147 176h6', 'terra', 1.6)
        s += pessoa(172, 216, .9, 'lan', 'mad', saia=False) + T('M180 216l4 -34M180 184l-6 -4', 'mad', 1.6) + P('M168 186h8l-1 -3h-6Z', 'palha', False) + P('M165 189h14l-2 -4h-10Z', 'palha')
        return s
    s = pessoa(146, 214, .9, 'noite', None) + P('M141 188q-1 -9 5 -10q6 1 5 10Z', 'noite')
    s += pessoa(162, 216, .9, 'noite', None) + P('M157 190q-1 -9 5 -10q6 1 5 10Z', 'noite') + R(168, 205, 7, 6, 'palha')
    s += pessoa(182, 216, .85, 'lan', 'cal', saia=False) + T('M188 216l2 -18', 'mad', 1.4)
    return s


def emigrantes(tipo):
    if tipo == '1940':  # parte para o Brasil, de fato e chapéu
        return pessoa(352, 228, 1, 'noite', None, saia=False) + P('M344 199h16l-2 -2h-4l-1 -4h-4l-1 4h-4Z', 'noite') + R(360, 212, 14, 10, 'mad') + T('M364 212q3 -4 6 0', 'ferro', 1.2)
    if tipo == '1970':  # «a salto»: trouxa às costas, mala na mão, a caminho da fronteira
        return pessoa(352, 230, 1, 'lan', 'mad', saia=False) + C(342, 210, 7, 'cpd') + T('M346 205l6 -4', 'mad', 1.2) + R(358, 214, 14, 10, 'mad') + T('M362 214q3 -4 6 0', 'ferro', 1.2)
    return (pessoa(340, 232, .95, 'verm', 'mad') + pessoa(358, 232, 1, 'azul', 'mad', saia=False) + pessoa(372, 232, .6, 'verde', 'palha', saia=False)
            + R(380, 220, 13, 12, 'pano') + T('M384 220q2.5 -3 5 0', 'ferro', 1.2) + R(326, 222, 10, 10, 'palha') + T('M329 222q2 -3 4 0', 'ferro', 1.2))


def televisao_rua(tipo):
    if tipo == '1970':
        return T('M212 150V118M202 124h20M204 130h16M206 136h12', 'ferro', 1.4) + T('M212 150l-6 -2', 'ferro', 1)
    return T('M212 150V124M202 128h20M204 134h16', 'ferro', 1.4) + P('M196 140q0 -12 10 -12l-2 10Z', 'gra') + T('M204 138l-6 -6', 'ferro', 1) + T('M202 150V140', 'ferro', 1.2)


def radio():
    return (R(258, 192, 28, 4, 'mad') + T('M260 196v10M284 196v10', 'mad', 1.6) + P('M262 192V180q0 -8 10 -8q10 0 10 8V192Z', 'mad') + R(265, 178, 14, 7, 'palha', False)
            + T('M266 181h12', 'mad', .6) + C(268, 188, 1.6, 'ouro', False) + C(276, 188, 1.6, 'ouro', False) + T('M284 178q6 -2 8 2M286 174q8 -3 10 3', 'gra2', 1, 'opacity=".8"'))


DEFS_AZULEJO = ('<defs><pattern id="azulejo" width="6" height="6" patternUnits="userSpaceOnUse">'
                '<rect width="6" height="6" fill="var(--m-cal)"/><path d="M0 3H6M3 0V6" stroke="var(--m-azul)" stroke-width=".5"/>'
                '<circle cx="3" cy="3" r="1.3" fill="var(--m-azul)"/></pattern></defs>')


def rua_desenhos():
    fundo = montes()
    passeio = R(0, 205, 400, 7, 'chao', False) + T('M0 205H400', 'gra2', .6)
    # ---------- 1940
    b = fundo + encosta_casas(False) + passeio
    p = {'campos': encosta(), 'lavadouro': lavadouro(), 'igreja': igreja(), 'fonte': fonte(), 'escola': escola(3), 'taberna': taberna('1940'),
         'casas': casas('1940'), 'luz': luz_rua('1940'), 'estrada': estrada('1940'), 'transporte': transporte('1940'), 'gente': gente('1940'), 'emigrantes': emigrantes('1940')}
    n = {'campos': [380, 104], 'lavadouro': [22, 154], 'igreja': [70, 96], 'fonte': [114, 140], 'escola': [140, 144], 'taberna': [206, 140],
         'casas': [276, 128], 'luz': [252, 166], 'estrada': [240, 232], 'transporte': [84, 176], 'gente': [160, 168], 'emigrantes': [332, 202]}
    guarda('seculo/1940', '0 0 400 250', 205, b, p, n)

    # ---------- 1970
    b = fundo + encosta() + encosta_casas(False) + passeio
    # camioneta desenhada depois da estrada (está na estrada): vai no «f»? não — fica por baixo das peças; por isso a estrada de 1970 deixa-a ver
    p = {'lavadouro': lavadouro(), 'igreja': igreja(), 'fonte': fonte(), 'escola': escola(3), 'taberna': taberna('1970'), 'televisao': televisao_rua('1970'),
         'casas': casas('1970'), 'radio': radio(), 'casa-emigrante': casa_emigrante('1970'), 'luz': luz_rua('1970'), 'gente': gente('1970'), 'emigrantes': emigrantes('1970')}
    p = {'estrada': estrada('1970'), **p}
    n = {'lavadouro': [22, 154], 'igreja': [70, 96], 'fonte': [114, 140], 'escola': [140, 144], 'taberna': [196, 150], 'televisao': [212, 104],
         'casas': [276, 128], 'radio': [262, 160], 'casa-emigrante': [318, 122], 'luz': [244, 96], 'gente': [160, 168], 'emigrantes': [332, 202], 'estrada': [240, 232]}
    guarda('seculo/1970', '0 0 400 250', 205, DEFS_AZULEJO + b, p, n, f=camioneta())

    # ---------- 2000
    b = DEFS_AZULEJO + fundo + encosta(True) + passeio + R(228, 120, 3, 88, 'gra') + R(222, 120, 12, 3, 'gra')
    p = {'casas-fechadas': encosta_casas(True), 'estrada': estrada('2000'), 'lavadouro': lavadouro(False, False), 'igreja': igreja(), 'fonte': fonte(False), 'escola': escola(1),
         'taberna': taberna('2000'), 'televisao': televisao_rua('2000'), 'casas': casas('2000'), 'casa-emigrante': casa_emigrante('2000'), 'lar': lar(),
         'transporte': transporte('2000'), 'emigrantes': emigrantes('2000')}
    n = {'casas-fechadas': [252, 106], 'estrada': [240, 232], 'lavadouro': [22, 154], 'igreja': [70, 96], 'fonte': [114, 140], 'escola': [140, 144],
         'taberna': [194, 150], 'televisao': [212, 104], 'casas': [276, 128], 'casa-emigrante': [318, 116], 'lar': [372, 150], 'transporte': [62, 180], 'emigrantes': [312, 210]}
    guarda('seculo/2000', '0 0 400 250', 205, b, p, n)


def confere():
    conteudo = AQUI.parent / 'conteudo'
    for mod, pref in (('mesa', 'mesa/'), ('seculo', 'seculo/')):
        d = json.loads((conteudo / f'{mod}.json').read_text())
        for e in d['epocas']:
            k = pref + e['id']
            ids = [p_['id'] for p_ in e['pecas']]
            x = SAIDA[k]
            assert set(ids) == set(x['p']), (k, set(ids) ^ set(x['p']))
            n_ok(k, x['n'], x['p'], x['v'])


if __name__ == '__main__':
    mesa_desenhos()
    rua_desenhos()
    confere()
    (AQUI / 'mesa_rua.json').write_text(json.dumps(SAIDA, ensure_ascii=False, separators=(',', ':')))
    print('ok', len(SAIDA), 'desenhos')
