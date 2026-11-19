#!/usr/bin/env python3
"""Desenhos a cores dos esquemas «Ler um monumento» (19 nov 2026, «nova geração»).

Gera o esqcor.js do site: ESQCOR[id] = {v, c, b, f, p, n, a, h} (ver ler.js, função svg).
- v: viewBox; c: altura do chão (por cima é céu) ou None (sem céu, ex.: plantas e brasões)
- b: o que fica por baixo das peças; f: o que fica por cima (paredes das plantas)
- p: {palavra do glossário: SVG da peça}; cada peça acende sozinha quando se toca no número
- n: posição dos números, pela ordem dos elementos de comum/esquemas.json; a: ponta da linha de chamada (ou None)
- h: [x, y do chão, píxeis por metro] para desenhar a pessoa de 1,70 m

Cores: sempre as do material (var(--m-…), definidas no ler.js, com modo escuro). Desenhos próprios, CC BY 4.0.
Correr:  python3 ferramentas/esquemas_cor.py   (depois: python3 ferramentas/versao_locais.py)
"""
import json, math, pathlib, re

raiz = pathlib.Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- ajudas de desenho
LN = 'class="ln"'


def _f(cor):
    return cor if cor == 'none' or cor.startswith('url(') else f'var(--m-{cor})'


def R(x, y, w, h, cor, ln=True, extra=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def P(d, cor='none', ln=True, extra=''):
    f = 'none' if cor == 'none' else f'var(--m-{cor})'
    return f'<path d="{d}" fill="{f}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def T(d, cor, w=1, extra=''):
    """só traço, na cor de um material"""
    return f'<path d="{d}" fill="none" stroke="var(--m-{cor})" stroke-width="{w:g}" stroke-linecap="round" stroke-linejoin="round"{(" " + extra) if extra else ""}/>'


def C(cx, cy, r, cor, ln=True, extra=''):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def E(cx, cy, rx, ry, cor, ln=True, extra=''):
    return f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{_f(cor)}"{" " + LN if ln else ""}{(" " + extra) if extra else ""}/>'


def TX(x, y, t, tam=8, cor='var(--mut)', anc='middle'):
    return f'<text x="{x:g}" y="{y:g}" font-size="{tam}" fill="{cor}" text-anchor="{anc}" font-family="Inter,sans-serif">{t}</text>'


def juntas(x, y, w, h, p=11, cor='gra2'):
    """juntas horizontais de cantaria"""
    d = ''.join(f'M{x:g} {yy:g}h{w:g}' for yy in frange(y + p, y + h, p))
    return T(d, cor, .7) if d else ''


def frange(a, b, p):
    v = a
    while v < b - .01:
        yield round(v, 2)
        v += p


def cantaria(x, y, w, h, p=11):
    return R(x, y, w, h, 'gra') + juntas(x, y, w, h, p)


def arcoporta(x, y, w, h):
    """vão de porta com arco de volta perfeita: x, y do alto do arco, largura, altura total"""
    r = w / 2
    return f'M{x:g} {y + h:g}V{y + r:g}a{r:g} {r:g} 0 0 1 {w:g} 0V{y + h:g}Z'


def arcoq(x, y, w, h):
    """vão com arco quebrado"""
    return f'M{x:g} {y + h:g}V{y + w * .6:g}Q{x:g} {y:g} {x + w / 2:g} {y:g}Q{x + w:g} {y:g} {x + w:g} {y + w * .6:g}V{y + h:g}Z'


def janela(x, y, w, h, moldura=3, cruz=True):
    s = R(x, y, w, h, 'vidro', False, f'stroke="var(--m-gra)" stroke-width="{moldura}"')
    if cruz:
        s += T(f'M{x + w / 2:g} {y:g}v{h:g}M{x:g} {y + h / 2:g}h{w:g}', 'gra2', .8)
    return s


def guilhotina(x, y, w, h):
    s = R(x, y, w, h, 'vidro', False, 'stroke="var(--m-cal)" stroke-width="2.4"') + R(x - 3, y - 3, w + 6, h + 6, 'gra', True, 'fill-opacity="0"')
    d = f'M{x:g} {y + h / 2:g}h{w:g}' + ''.join(f'M{x + w * k / 3:g} {y:g}v{h:g}' for k in (1, 2)) + f'M{x:g} {y + h / 4:g}h{w:g}M{x:g} {y + 3 * h / 4:g}h{w:g}'
    return s + T(d, 'cal', 1.1)


def telhas(x0, x1, y, h, cor='telha'):
    """plano de telhado visto de frente, com fiadas de telha"""
    s = R(x0, y, x1 - x0, h, cor)
    d = ''.join(f'M{x:g} {y:g}v{h:g}' for x in frange(x0 + 6, x1, 6))
    return s + T(d, 'mad', .5, 'opacity=".45"')


def beiral(x0, x1, y):
    """beiral à portuguesa: fiadas de bocas de telha"""
    d = ''.join(f'M{x:g} {y:g}a3 3 0 0 0 6 0' for x in frange(x0, x1 - 5, 6))
    d2 = ''.join(f'M{x + 3:g} {y + 4:g}a3 3 0 0 0 6 0' for x in frange(x0, x1 - 8, 6))
    return R(x0, y - 3, x1 - x0, 3, 'telha') + T(d, 'telha', 1.6) + T(d2, 'telha', 1.6)


def pinaculo(x, y, h=20, w=10):
    return R(x - w / 2, y - 6, w, 6, 'gra') + P(f'M{x - w * .35:g} {y - 6:g}L{x:g} {y - h:g}L{x + w * .35:g} {y - 6:g}Z', 'gra') + C(x, y - h - 2.5, 2.8, 'gra')


def cruz(x, y, h=24, cor='gra2', w=3.4):
    return T(f'M{x:g} {y:g}v-{h:g}M{x - h * .3:g} {y - h * .66:g}h{h * .6:g}', cor, w)


def sino(cx, y, w=12):
    h = w * 1.05
    return P(f'M{cx - w / 2:g} {y + h:g}q0-{h * .9:g} {w / 2:g}-{h:g}t{w / 2:g} {h:g}z', 'bronze') + C(cx, y + h + 1.5, 1.6, 'ferro', False)


def lajes(x0, x1, y0, y1, p=24, cor='gra2'):
    d = ''.join(f'M{x:g} {y0:g}V{y1:g}' for x in frange(x0 + p / 2, x1, p)) + ''.join(f'M{x0:g} {y:g}H{x1:g}' for y in frange(y0 + 10, y1, 10))
    return T(d, cor, .6, 'opacity=".6"')


def erva(x0, x1, y, passo=9):
    d = ''.join(f'M{x:g} {y:g}l-2 -5M{x:g} {y:g}l2 -6' for x in frange(x0, x1, passo))
    return T(d, 'verde', 1.1)


def arvore(x, y, r=16):
    return R(x - 2, y - r * .9, 4, r * .9, 'mad', False) + C(x, y - r * 1.4, r, 'verde', False) + C(x - r * .5, y - r * 1.1, r * .7, 'verde', False, 'opacity=".85"')


def coluna_torsa(x, y0, y1, w=14, cor='ouro'):
    s = R(x - w / 2, y0, w, y1 - y0, cor)
    d = ''
    passo = 14
    for yy in frange(y0, y1 - passo / 2, passo):
        d += f'M{x - w / 2:g} {yy + passo:g}C{x - w / 4:g} {yy + passo * .6:g} {x + w / 4:g} {yy + passo * .4:g} {x + w / 2:g} {yy:g}'
    return s + T(d, 'bronze', 1.4) + R(x - w / 2 - 2, y0 - 6, w + 4, 6, cor) + R(x - w / 2 - 2, y1, w + 4, 6, cor)


def escudo_pt(cx, top, w, h):
    r = w / 2
    return f'M{cx - r:g} {top:g}H{cx + r:g}V{top + h - r:g}a{r:g} {r:g} 0 0 1 -{w:g} 0Z'


ESQ = {}


def esquema(id_, v, c, n, p, b='', f='', a=None, h=None):
    ESQ[id_] = {'v': v, 'c': c, 'b': b, 'f': f, 'p': {('glossario-' + k): s for k, s in p.items()}, 'n': n, 'a': a, 'h': h}


# ================================================================ LOTE 1
# ---------- fachada (13): igreja de fachada com rosácea, portal de arquivoltas e torre
esquema('fachada', '0 0 340 330', 300,
        n=[[150, 316], [150, 247], [176, 192], [176, 76], [194, 150], [104, 66], [30, 78], [322, 132], [322, 40], [30, 250], [116, 290], [30, 108], [30, 176]],
        a=[[150, 300], [150, 238], [158, 200], [158, 82], [174, 150], [120, 80], [50, 88], [306, 132], [298, 60], [54, 250], [100, 280], [48, 108], [74, 176]],
        h=[300, 300, 12],
        b=R(50, 112, 200, 188, 'cal'),
        p={
            'portal': P('M116 300V250a34 34 0 0 1 68 0V300Z', 'gra') + P('M124 300V250a26 26 0 0 1 52 0V300Z', 'gra2') + P('M131 300V250a19 19 0 0 1 38 0V300Z', 'gra')
                      + R(136, 250, 28, 50, 'mad') + T('M150 250v50', 'ferro', .8),
            'timpano': P('M131 250a19 19 0 0 1 38 0Z', 'cpd') + T('M150 236l-5 8h10z', 'gra2', 1),
            'nicho': P('M140 214V196a10 10 0 0 1 20 0V214Z', 'vidro') + R(137, 214, 26, 4, 'gra') + E(150, 206, 3.4, 8, 'cpd', True) + C(150, 196, 2.8, 'cpd'),
            'oculo': C(150, 82, 8, 'vidro', False, 'stroke="var(--m-gra)" stroke-width="3"'),
            'rosacea': C(150, 150, 25, 'gra') + C(150, 150, 20, 'vidro', False)
                       + ''.join(P(f'M150 150L{150 + 20 * math.cos(math.radians(a0)):.1f} {150 + 20 * math.sin(math.radians(a0)):.1f}A20 20 0 0 1 {150 + 20 * math.cos(math.radians(a0 + 30)):.1f} {150 + 20 * math.sin(math.radians(a0 + 30)):.1f}Z',
                                   ['azul', 'verm', 'ouro'][i % 3], False, 'opacity=".75"') for i, a0 in enumerate(range(0, 360, 30)))
                       + T(''.join(f'M150 150L{150 + 20 * math.cos(math.radians(k)):.1f} {150 + 20 * math.sin(math.radians(k)):.1f}' for k in range(0, 360, 30)), 'gra2', 1.2) + C(150, 150, 5, 'gra'),
            'frontao': P('M44 104L150 44L256 104Z', 'gra') + P('M62 99L150 54L238 99Z', 'cal'),
            'pinaculo': pinaculo(55, 104, 26, 12) + pinaculo(245, 104, 26, 12),
            'gargula': P('M298 128h12l10 -3l4 4l-6 3l-8 4h-12z', 'gra') + C(316, 128, 1, 'ferro', False) + T('M322 133q2 6 0 12', 'agua', 1.4, 'stroke-dasharray="2 2"'),
            'torre-sineira': R(250, 70, 48, 230, 'cal') + cantaria(250, 70, 8, 230) + cantaria(290, 70, 8, 230) + R(246, 64, 56, 6, 'gra')
                             + P('M262 108V88a6 6 0 0 1 12 0V108Z M278 108V88a6 6 0 0 1 12 0V108Z', 'vidro') + sino(268, 92, 9) + sino(284, 92, 9)
                             + R(246, 110, 56, 5, 'gra') + P('M248 64L274 26L300 64Z', 'telha') + cruz(274, 26, 14),
            'cunhal': cantaria(50, 112, 12, 188) + cantaria(238, 112, 12, 188),
            'pilastra': R(94, 116, 10, 184, 'gra') + R(196, 116, 10, 184, 'gra') + R(92, 116, 14, 5, 'gra') + R(194, 116, 14, 5, 'gra'),
            'cornija': R(44, 104, 212, 8, 'gra') + T('M44 108h212', 'gra2', .8),
            'vitral': P(arcoq(68, 150, 16, 54), 'azul') + P(arcoq(216, 150, 16, 54), 'azul') + T('M76 162v42M68 182h16M224 162v42M216 182h16', 'ouro', 1)
                      + P(arcoq(68, 150, 16, 54), 'none', False, 'stroke="var(--m-gra)" stroke-width="2.4"') + P(arcoq(216, 150, 16, 54), 'none', False, 'stroke="var(--m-gra)" stroke-width="2.4"'),
        })

# ---------- igreja (18): planta colorida, com o altar a nascente (em cima)
_paredes = (R(116, 54, 68, 72, 'poche', False) + C(150, 62, 34, 'poche', False) + R(52, 118, 196, 60, 'poche', False) + R(96, 162, 108, 136, 'poche', False)
            + R(188, 206, 56, 56, 'poche', False) + R(176, 62, 58, 56, 'poche', False))
_chao = (C(150, 62, 26, 'piso', False) + R(124, 62, 52, 56, 'piso', False) + R(132, 116, 36, 12, 'piso', False) + R(60, 126, 180, 44, 'piso', False)
         + R(104, 170, 92, 120, 'piso', False) + R(196, 214, 40, 40, 'piso', False) + R(184, 70, 42, 40, 'piso', False) + R(172, 86, 14, 12, 'piso', False)
         + R(140, 288, 20, 12, 'piso', False))
esquema('igreja', '0 0 300 352', None,
        n=[[60, 326], [150, 215], [150, 98], [116, 108], [80, 146], [118, 238], [182, 238], [86, 182], [128, 70], [150, 22], [172, 58], [62, 132], [252, 236], [116, 274], [190, 300], [150, 276], [214, 94], [176, 34]],
        a=[None, None, None, [134, 122], None, None, None, [104, 186], [140, 74], None, [156, 68], [74, 132], [230, 236], None, [164, 296], None, None, [164, 46]],
        b=_paredes + _chao,
        p={
            'adro': R(30, 304, 240, 44, 'chao', False) + lajes(30, 270, 304, 348) + cruz(250, 340, 20),
            'nave': R(104, 170, 92, 118, 'cal', False, 'opacity=".8"') + T('M118 196h64M118 208h64M118 220h64M118 252h64', 'mad', 2.4, 'opacity=".5"'),
            'capela-mor': R(124, 78, 52, 38, 'ouro', False, 'opacity=".35"') + T('M128 104h44M128 110h44', 'gra2', .8),
            'arco-triunfal': R(132, 117, 36, 10, 'acc', False) if False else T('M132 122h36', 'verm', 3.2) + T('M126 116v12M174 116v12', 'gra2', 2),
            'transepto': R(60, 126, 180, 44, 'cpd', False, 'opacity=".45"') + T('M150 148m-20 0a20 20 0 1 0 40 0a20 20 0 1 0 -40 0', 'ink', .8, 'stroke-dasharray="3 3"'),
            'evangelho': TX(127, 262, 'Evangelho', 7, 'var(--acc2)') + T('M108 266v-48', 'azul', 2, 'stroke-dasharray="4 3"'),
            'epistola': TX(173, 262, 'Epístola', 7, 'var(--acc2)') + T('M192 266v-48', 'azul', 2, 'stroke-dasharray="4 3"'),
            'pulpito': P('M104 180a8 8 0 0 1 0 16Z', 'mad'),
            'altar': R(138, 66, 24, 9, 'gra'),
            'retabulo': P('M128 50a22 22 0 0 1 44 0h-6a16 16 0 0 0 -32 0Z', 'ouro'),
            'sacrario': R(147, 63, 6, 5, 'ouro'),
            'colateral': R(64, 128, 16, 8, 'ouro') + R(220, 128, 16, 8, 'ouro'),
            'capela-lateral': R(196, 214, 40, 40, 'verde', False, 'opacity=".35"') + R(222, 228, 8, 14, 'ouro'),
            'pia-batismal': C(116, 276, 6, 'gra') + C(116, 276, 3, 'agua', False),
            'pia-agua-benta': C(176, 283, 3.6, 'gra'),
            'coro-alto': R(106, 258, 88, 30, 'mad', False, 'fill-opacity=".12" stroke="var(--ink)" stroke-width="1" stroke-dasharray="5 3"'),
            'sacristia': R(184, 70, 42, 40, 'agua', False, 'opacity=".35"') + R(196, 76, 22, 8, 'mad'),
            'abside': P('M124 62a26 26 0 0 1 52 0Z', 'ouro', False, 'opacity=".25"'),
        },
        f=TX(22, 30, 'N', 9, 'var(--ink)') + P('M22 34l5 14h-10z', 'ink', False, 'fill="var(--ink)"') + TX(272, 300, 'entrada', 8, 'var(--acc)') + T('M150 312v-14M145 304l5 -6 5 6', 'verm', 1.4)
          + T('M232 26h40M232 22v8M272 22v8', 'ferro', 1) + TX(252, 40, '10 m', 7))

# ---------- retábulo (9): retábulo barroco de talha dourada («estilo nacional»)
esquema('retabulo', '0 0 300 330', None,
        n=[[150, 318], [176, 238], [150, 168], [150, 96], [100, 140], [270, 70], [44, 182], [116, 256], [150, 18]],
        a=[[150, 300], [158, 240], None, None, [78, 140], [246, 80], [44, 170], [126, 262], None],
        b=R(0, 0, 300, 330, 'cal', False) + R(0, 300, 300, 30, 'piso', False) + lajes(0, 300, 300, 330, 30),
        p={
            'altar': R(84, 276, 132, 26, 'gra') + R(92, 280, 116, 20, 'azul', False, 'opacity=".75"') + T('M150 282v16M120 290h60', 'ouro', 1.2),
            'sacrario': R(138, 236, 24, 26, 'ouro') + P('M142 262V246a8 8 0 0 1 16 0V262Z', 'bronze') + C(150, 253, 1.6, 'cal', False),
            'trono': ''.join(R(150 - w / 2, y, w, 9, 'ouro') for w, y in ((64, 222), (52, 213), (40, 204), (30, 195), (20, 186))) + C(150, 176, 7, 'ouro') + T('M150 162v8M143 176h-6M157 176h6', 'bronze', 1.2),
            'tribuna': P('M112 232V104a38 38 0 0 1 76 0V232Z', 'mad', True, 'opacity=".85"'),
            'coluna-torsa': coluna_torsa(80, 80, 252) + coluna_torsa(220, 80, 252) + coluna_torsa(100, 92, 252, 10) + coluna_torsa(200, 92, 252, 10),
            'talha': P('M60 266V72H240V266H216V96H84V266Z', 'ouro') + T('M66 84q8 -8 16 0t16 0M202 84q8 -8 16 0t16 0M66 250q6 -10 12 0M222 250q6 -10 12 0', 'bronze', 1.2)
                     + P('M24 266V150a16 16 0 0 1 40 0V266Z', 'ouro', True, 'fill-opacity=".9"') + P('M236 266V150a16 16 0 0 1 40 0V266Z', 'ouro', True, 'fill-opacity=".9"'),
            'nicho': P('M32 214V160a12 12 0 0 1 24 0V214Z', 'vidro') + P('M244 214V160a12 12 0 0 1 24 0V214Z', 'vidro')
                     + E(44, 196, 5, 16, 'cal') + C(44, 176, 4, 'cpd') + E(256, 196, 5, 16, 'cal') + C(256, 176, 4, 'cpd'),
            'predela': R(60, 252, 180, 14, 'ouro') + T(''.join(f'M{x} 255v8' for x in range(70, 236, 12)), 'bronze', 1),
            'atico': P('M60 72Q60 24 150 24Q240 24 240 72Z', 'ouro') + P('M96 72Q96 44 150 44Q204 44 204 72Z', 'mad', True, 'opacity=".7"')
                     + T(''.join(f'M150 72L{150 + 46 * math.cos(math.radians(k)):.1f} {72 - 26 * math.sin(math.radians(k)):.1f}' for k in range(20, 170, 20)), 'ouro', 1.4) + C(150, 60, 8, 'cal'),
        })

# ---------- casa (9): duas casas da vila, uma de beiral e outra de platibanda e azulejo
_az = ('<defs><pattern id="pcasaaz" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="var(--m-cal)"/>'
       '<path d="M5 1L9 5L5 9L1 5Z" fill="var(--m-azul)"/><circle cx="5" cy="5" r="1.4" fill="var(--m-cal)"/></pattern></defs>')
esquema('casa', '0 0 320 270', 248,
        n=[[18, 108], [222, 30], [72, 70], [300, 140], [52, 196], [300, 196], [150, 262], [244, 166], [306, 96]],
        a=[[30, 118], [222, 48], [74, 82], [244, 150], [52, 178], [270, 200], [170, 238], [218, 176], [292, 100]],
        h=[124, 248, 18],
        b=R(20, 122, 120, 126, 'cal') + R(144, 62, 152, 186, 'cal') + R(72, 196, 22, 52, 'mad') + T('M83 196v52', 'ferro', .6),
        p={
            'beiral': beiral(16, 144, 124) + telhas(22, 138, 88, 33),
            'platibanda': R(140, 46, 160, 16, 'cal') + R(140, 60, 160, 5, 'gra') + R(140, 44, 160, 4, 'gra') + P('M146 44v-8h8v8Z M286 44v-8h8v8Z', 'gra') + C(150, 32, 4, 'gra') + C(290, 32, 4, 'gra'),
            'trapeira': P('M60 98L75 82L90 98Z', 'telha') + R(64, 98, 22, 16, 'cal') + R(69, 101, 12, 12, 'vidro', False),
            'sacada': janela(206, 96, 30, 54, 3) + R(198, 150, 46, 4, 'gra') + T(''.join(f'M{x} 150v-14' for x in range(201, 244, 5)) + 'M198 136h46', 'ferro', 1.2),
            'janela-guilhotina': guilhotina(36, 142, 24, 36) + guilhotina(100, 142, 24, 36),
            'azulejo': _az + R(144, 66, 152, 162, 'url(#pcasaaz)', False) + janela(160, 100, 24, 44, 3) + janela(258, 100, 24, 44, 3),
            'cantaria': cantaria(144, 228, 152, 20, 10) + R(156, 192, 30, 36, 'gra') + R(160, 196, 22, 30, 'vidro', False) + R(256, 192, 30, 36, 'gra') + R(260, 196, 22, 30, 'vidro', False),
            'bandeira': P('M204 192a16 16 0 0 1 32 0Z', 'vidro', True, 'stroke="var(--m-gra)" stroke-width="2"') + T('M220 192v-14M220 192l-11 -10M220 192l11 -10', 'ferro', 1.1)
                        + R(206, 192, 28, 56, 'mad') + T('M220 192v56', 'ferro', .6),
            'cunhal': cantaria(290, 62, 10, 186, 12),
        })

# ---------- capela (8): capela de aldeia com alpendre e sineira
esquema('capela', '0 0 300 280', 252,
        n=[[150, 268], [36, 160], [196, 214], [196, 112], [212, 36], [204, 12], [86, 120], [246, 120]],
        a=[[150, 256], [62, 160], [174, 214], [170, 116], [180, 40], [164, 14], [106, 124], [228, 120]],
        h=[40, 252, 20],
        b=R(90, 92, 140, 160, 'cal') + P('M84 94L160 50L236 94Z', 'telha') + T('M84 94L160 50L236 94', 'gra', 3),
        p={
            'adro': R(20, 252, 260, 28, 'chao', False) + lajes(20, 280, 252, 280, 26) + R(20, 244, 40, 8, 'gra') + R(240, 244, 40, 8, 'gra'),
            'alpendre': P('M58 170L90 152H230L262 170Z', 'telha') + R(58, 170, 204, 4, 'mad') + ''.join(R(x - 3, 174, 6, 78, 'gra') for x in (64, 112, 208, 256)) + T('M64 174v78', 'gra2', .5),
            'portal': P(arcoporta(138, 180, 44, 72), 'mad', True, 'stroke="var(--m-gra)" stroke-width="5"') + T('M160 202v50', 'ferro', .7),
            'nicho': P('M150 132V112a10 10 0 0 1 20 0V132Z', 'vidro') + R(147, 132, 26, 3, 'gra') + E(160, 122, 3.6, 8, 'cpd') + C(160, 112, 2.8, 'cpd'),
            'sineira': P('M140 58V30a20 10 0 0 1 40 0V58Z', 'cal') + cantaria(140, 22, 40, 4, 10) + P('M151 50V36a9 9 0 0 1 18 0V50Z', 'vidro') + sino(160, 37, 11),
            'remate': cruz(160, 22, 16) + C(144, 22, 2.5, 'gra') + C(176, 22, 2.5, 'gra'),
            'fresta': R(104, 108, 6, 34, 'vidro', False, 'rx="3" stroke="var(--m-gra)" stroke-width="2.4"'),
            'cunhal': cantaria(90, 92, 9, 160, 12) + cantaria(221, 92, 9, 160, 12),
        })

# ---------- solar (10): casa senhorial com capela, escadaria e alpendre
esquema('solar', '0 0 360 262', 234,
        n=[[180, 30], [180, 250], [126, 168], [62, 236], [100, 40], [342, 214], [340, 94], [214, 98], [250, 198], [22, 76]],
        a=[[180, 94], [180, 236], [126, 152], [76, 220], [110, 70], [322, 206], [322, 108], [200, 120], [240, 214], [38, 104]],
        h=[300, 234, 15],
        b=R(70, 74, 220, 160, 'cal'),
        p={
            'brasao': P(escudo_pt(180, 96, 22, 30), 'gra') + P(escudo_pt(180, 100, 15, 22), 'cpd', False) + T('M180 100v18M172 108h16', 'gra2', 1) + C(180, 92, 4, 'gra'),
            'portal': P(arcoporta(164, 176, 32, 58), 'mad', True, 'stroke="var(--m-gra)" stroke-width="5"') + T('M180 192v42', 'ferro', .6),
            'sacada': ''.join(janela(x, 92, 24, 50, 3) + R(x - 6, 142, 36, 4, 'gra') + T(''.join(f'M{x - 4 + k * 4} 142v-12' for k in range(9)) + f'M{x - 6} 130h36', 'ferro', 1) for x in (114, 222)),
            'cunhal': cantaria(70, 74, 10, 160, 12) + cantaria(280, 74, 10, 160, 12),
            'beiral': telhas(66, 294, 50, 22) + beiral(64, 296, 74),
            'escadaria': P('M290 234V160h8v8h8v8h8v8h8v8h8v8h8v8h8v26Z', 'gra') + T('M298 168h44M306 176h36M314 184h28', 'gra2', .6),
            'alpendre': P('M286 108L300 98H346L352 108Z', 'telha') + R(300, 108, 4, 52, 'gra') + R(342, 108, 4, 52, 'gra') + R(290, 156, 60, 4, 'gra'),
            'sobrado': R(80, 80, 200, 74, 'cpd', False, 'opacity=".35"') + R(80, 154, 200, 6, 'gra'),
            'loja': R(80, 160, 200, 74, 'terra', False, 'opacity=".25"') + P(arcoporta(96, 196, 20, 38), 'mad') + P(arcoporta(236, 196, 20, 38), 'mad') + R(128, 186, 10, 14, 'vidro', False) + R(222, 186, 10, 14, 'vidro', False),
            'capela-privativa': R(14, 112, 52, 122, 'cal') + P('M10 114L40 86L70 114Z', 'telha') + cruz(40, 86, 16) + P(arcoporta(30, 186, 20, 48), 'mad', True, 'stroke="var(--m-gra)" stroke-width="3"') + C(40, 140, 7, 'vidro', False, 'stroke="var(--m-gra)" stroke-width="2.4"') + cantaria(14, 112, 6, 122) + cantaria(60, 112, 6, 122),
        })

# ---------- brasão (8): pedra de armas completa
esquema('brasao', '0 0 240 300', None,
        n=[[206, 244], [120, 184], [94, 160], [34, 228], [206, 82], [26, 130], [206, 30], [206, 118]],
        a=[[170, 236], None, [100, 150], [64, 220], [138, 82], [52, 140], [138, 36], [140, 118]],
        b=R(8, 8, 224, 284, 'gra', True, 'rx="6"') + R(16, 16, 208, 268, 'cpd', False, 'rx="4" opacity=".35"'),
        p={
            'escudo': P(escudo_pt(120, 124, 116, 150), 'cal'),
            'esquartelado': P('M75 132H120V197H75Z', 'verm', False) + P('M120 197H165V230a45 45 0 0 1 -45 44Z', 'verm', False)
                            + T('M120 132v142M72 197h96', 'ferro', 1.4) + P('M88 150l10 -8 10 8v26h-20z', 'ouro') + P('M132 212l10 -8 10 8v26h-20z', 'ouro'),
            'quinas': ''.join(P(escudo_pt(x, y, 9, 12), 'azul', False) + ''.join(C(x + dx, y + dy, .9, 'cal', False) for dx, dy in ((-2, 3), (2, 3), (0, 6))) for x, y in
                              ((143, 140), (133, 156), (143, 156), (153, 156), (143, 172), (97, 205), (87, 221), (97, 221), (107, 221), (97, 237))),
            'bordadura': P(escudo_pt(120, 124, 116, 150) + escudo_pt(120, 132, 96, 132), 'verm', True, 'fill-rule="evenodd"')
                         + ''.join(P(f'M{x - 3:g} {y + 3:g}v-6h2v2h2v-2h2v6z', 'ouro', False) for x, y in ((66, 150), (66, 190), (72, 236), (120, 268), (168, 236), (174, 190), (174, 150))),
            'elmo': P('M100 112V82a20 22 0 0 1 40 0V112Z', 'ferro') + T('M106 86h28M106 94h28M106 102h28M114 80v30M120 78v32M126 80v30', 'gra', 1),
            'paquife': P('M100 96C70 96 50 116 46 150C58 136 66 140 64 158C80 136 84 128 76 196C92 170 88 140 98 124Z', 'azul')
                       + P('M140 96C170 96 190 116 194 150C182 136 174 140 176 158C160 136 156 128 164 196C148 170 152 140 142 124Z', 'azul')
                       + T('M98 104C76 110 62 124 56 142M142 104C164 110 178 124 184 142', 'ouro', 3),
            'timbre': P('M120 66c-4-14 -16-18 -26-14c8 2 12 8 14 14c-8-6 -16-4 -20 2c8-2 14 2 18 6Z', 'ouro') + P('M120 66c4-14 16-18 26-14c-8 2 -12 8 -14 14c8-6 16-4 20 2c-8-2 -14 2 -18 6Z', 'ouro') + C(120, 50, 6, 'ouro'),
            'coronel': P('M92 122l4 -10 8 6 8 -10 8 8 8 -8 8 10 8 -6 4 10Z', 'ouro') + ''.join(C(x, y, 2, 'cal', False) for x, y in ((96, 112), (112, 108), (128, 108), (144, 112))),
        })

# ---------- anta (5): anta de corredor com a mamoa cortada para se ver por dentro
esquema('anta', '0 0 340 230', 204,
        n=[[96, 172], [160, 78], [160, 168], [262, 140], [40, 136]],
        a=[[118, 170], None, None, [252, 166], [56, 156]],
        h=[318, 204, 26],
        b=erva(10, 330, 204, 11),
        p={
            'mamoa': P('M8 204Q40 120 170 112Q300 120 332 204Z', 'terra', True, 'opacity=".55"') + erva(30, 310, 170, 14),
            'camara': P('M128 200L132 122L188 122L194 200Z', 'poche', False, 'opacity=".75"'),
            'esteio': ''.join(P(d, 'gra') for d in ('M108 204L112 118L132 114L136 204Z', 'M132 204L138 116L160 114L158 204Z', 'M162 204L160 112L184 114L188 204Z', 'M186 204L184 116L206 120L210 204Z'))
                      + T('M118 140l8 4M140 150l10 -2M168 136l8 6M192 160l8 -4', 'gra2', 1),
            'chapeu': P('M96 120Q100 100 150 96Q206 94 224 112Q222 122 200 124Q150 128 100 126Z', 'gra') + T('M118 110q30 -6 70 -2', 'gra2', 1),
            'corredor': P('M210 204L212 162L232 160L234 204Z M236 204L238 164L258 162L260 204Z M262 204L264 166L284 166L286 204Z', 'gra')
                        + P('M208 162L290 160L290 152L210 154Z', 'gra') + P('M234 204L236 166L262 166L262 204Z', 'poche', False, 'opacity=".25"'),
        })



# ================================================================ LOTE 2
def ondas(x0, x1, y, a=2.5, w=16, cor='cal'):
    d = f'M{x0:g} {y:g}' + ''.join(f'q{w / 4:g} -{a:g} {w / 2:g} 0t{w / 2:g} 0' for _ in frange(x0, x1, w))
    return T(d, cor, 1, 'opacity=".7"')


def merloes(x0, x1, y, h=10, w=10, gap=7, cor='gra'):
    return ''.join(R(x, y - h, w, h, cor) for x in frange(x0, x1 - w + .1, w + gap))


def vao(x0, x1, ymola, ychao):
    r = (x1 - x0) / 2
    return f'M{x0:g} {ychao:g}V{ymola:g}A{r:g} {r:g} 0 0 1 {x1:g} {ymola:g}V{ychao:g}Z'


# ---------- castelo (13)
esquema('castelo', '0 0 340 272', 236,
        n=[[168, 150], [282, 142], [121, 88], [86, 142], [30, 184], [222, 62], [118, 164], [22, 132], [252, 226], [20, 258], [278, 178], [270, 60], [98, 200]],
        a=[None, [282, 118], [121, 108], [96, 125], [40, 200], [198, 76], [101, 162], [42, 132], None, None, [254, 176], [268, 84], [96, 218]],
        h=[326, 236, 7.5],
        b=R(60, 122, 240, 114, 'gra') + juntas(60, 122, 240, 114, 9) + P(vao(286, 300, 206, 236), 'poche', False) + R(20, 250, 0, 0, 'gra', False),
        p={
            'fosso': R(0, 236, 340, 36, 'agua', False) + ondas(4, 336, 250) + ondas(10, 330, 262),
            'alcacova': telhas(232, 300, 72, 14) + R(236, 86, 62, 26, 'cal') + janela(246, 92, 8, 12, 2, False) + janela(266, 92, 8, 12, 2, False) + janela(284, 92, 8, 12, 2, False),
            'menagem': R(136, 46, 64, 190, 'gra') + juntas(136, 46, 64, 190, 10) + merloes(136, 200, 46, 10, 9, 5) + janela(160, 100, 14, 22, 2, False) + P(vao(161, 175, 170, 186), 'poche', False),
            'matacaes': R(140, 70, 56, 10, 'gra') + ''.join(P(f'M{x} 80l3 7l3 -7Z', 'gra2') for x in range(143, 194, 8)) + T('M140 75h56', 'gra2', .8),
            'ameias': merloes(80, 112, 122, 10, 10, 7) + merloes(130, 136, 122, 10, 6, 0) + merloes(200, 300, 122, 10, 10, 7),
            'merlao': R(114, 112, 14, 10, 'gra2'),
            'adarve': T('M62 125h72', 'cal', 2.2, 'stroke-dasharray="4 3"') + C(104, 118, 2.6, 'ferro', False) + T('M104 121v-1', 'ferro', 1),
            'cubelo': R(40, 108, 40, 128, 'gra') + R(66, 108, 14, 128, 'gra2', False, 'opacity=".5"') + merloes(40, 80, 108, 9, 8, 4) + juntas(40, 108, 40, 128, 10)
                      + R(290, 108, 34, 128, 'gra') + R(312, 108, 12, 128, 'gra2', False, 'opacity=".5"') + merloes(290, 324, 108, 9, 8, 5) + juntas(290, 108, 34, 128, 10),
            'barbaca': R(14, 200, 58, 36, 'gra2') + merloes(14, 72, 200, 7, 7, 5, 'gra2'),
            'seteira': R(99, 150, 4, 26, 'poche', False) + R(97, 160, 8, 3, 'poche', False) + R(222, 150, 4, 26, 'poche', False) + R(220, 160, 8, 3, 'poche', False),
            'porta-traicao': P(vao(88, 102, 222, 236), 'mad'),
            'alambor': P('M200 236L206 212H284L290 236Z', 'gra2') + T('M210 220h70M206 228h80', 'gra', .8),
            'cisterna': R(214, 160, 40, 32, 'poche', False, 'rx="2"') + P('M214 176a20 14 0 0 1 40 0', 'none', False, 'stroke="var(--m-cal)" stroke-width="1" stroke-dasharray="3 2"') + R(216, 182, 36, 9, 'agua', False),
        })

# ---------- claustro (8): a galeria do fundo vista do jardim
_arcos = ''.join(f'M{36 + 40 * i:g} 200V136A15 15 0 0 1 {66 + 40 * i:g} 136V200Z' for i in range(6))
esquema('claustro', '0 0 300 265', None,
        n=[[150, 250], [16, 112], [150, 96], [110, 214], [190, 214], [40, 216], [282, 150], [74, 132]],
        a=[[150, 236], [30, 112], [150, 116], [110, 196], [190, 136], [52, 224], [264, 166], [86, 170]],
        b=R(0, 0, 300, 265, 'ceu1', False),
        p={
            'galeria': telhas(18, 282, 62, 22) + R(24, 84, 252, 116, 'poche', False, 'opacity=".85"') + T('M24 200h252', 'gra2', 1),
            'sala-capitulo': P(vao(232, 252, 170, 200), 'mad') + R(222, 168, 6, 14, 'vidro', False, 'stroke="var(--m-gra)" stroke-width="1.5"') + R(256, 168, 6, 14, 'vidro', False, 'stroke="var(--m-gra)" stroke-width="1.5"'),
            'refeitorio': P(vao(78, 94, 172, 200), 'mad') + R(98, 160, 6, 10, 'ouro', False),
            'arcada': P('M24 84H276V200H24Z' + _arcos, 'cal', True, 'fill-rule="evenodd"') + T(''.join(f'M{36 + 40 * i:g} 136A15 15 0 0 1 {66 + 40 * i:g} 136' for i in range(6)), 'gra', 4) + R(24, 98, 252, 5, 'gra') + R(24, 84, 252, 4, 'gra'),
            'colunelo': ''.join(R(x - 5, 140, 3.4, 60, 'gra') + R(x + 1.6, 140, 3.4, 60, 'gra') for x in range(30, 271, 40)),
            'capitel': ''.join(P(f'M{x - 7} 134h14l-3 6h-8Z', 'gra2') for x in range(30, 271, 40)),
            'claustro': R(0, 200, 300, 65, 'verde', False, 'opacity=".55"') + P('M140 200h20l18 65h-56Z', 'terra', False, 'opacity=".6"') + P('M0 228h300v10H0Z', 'terra', False, 'opacity=".6"')
                        + ''.join(R(x, y, 34, 8, 'verde', True) for x, y in ((40, 212), (210, 212), (30, 246), (226, 246))) + arvore(150, 232, 7),
            'lavabo': E(40, 232, 14, 5, 'gra') + R(37, 214, 6, 18, 'gra') + E(40, 214, 8, 3, 'gra') + T('M34 214q-4 6 -2 14M46 214q4 6 2 14', 'agua', 1.2),
        })

# ---------- convento (8): planta, igreja à esquerda e casa dos frades à volta do claustro
_cel = ''.join(f'M{x:g} 50V92' for x in range(98, 250, 14))
esquema('convento', '0 0 300 290', None,
        n=[[20, 110], [150, 155], [98, 270], [160, 270], [228, 270], [168, 34], [276, 140], [278, 200]],
        a=[[44, 110], None, [98, 238], [160, 236], [228, 236], [168, 54], [244, 146], None],
        b=R(0, 0, 300, 290, 'chao', False, 'opacity=".5"'),
        p={
            'cerca-conventual': R(256, 50, 40, 236, 'verde', False, 'opacity=".45"') + R(30, 256, 226, 30, 'verde', False, 'opacity=".45"')
                                + T(''.join(f'M{x} 262v20' for x in range(40, 250, 10)), 'verde', 1.2) + arvore(276, 110, 8) + arvore(276, 240, 8) + T('M26 286V256H256V46H296', 'gra2', 2, 'stroke-dasharray="6 3"'),
            'convento': R(78, 46, 176, 208, 'cal', False, 'opacity=".7"'),
            'celas': R(80, 50, 170, 42, 'cpd', False, 'opacity=".6"') + T(_cel, 'poche', 1.6) + ''.join(R(x + 4, 60, 6, 3, 'mad', False) for x in range(84, 246, 14)),
            'claustro': R(100, 112, 100, 88, 'verde', False, 'opacity=".55"') + T('M150 112v88M100 156h100', 'terra', 4) + C(150, 156, 6, 'agua')
                        + T('M104 116h92v80h-92z', 'poche', 1.6, 'stroke-dasharray="2 5"'),
            'sala-capitulo': R(206, 116, 44, 54, 'azul', False, 'opacity=".25"') + T('M214 128h28M214 158h28', 'mad', 2),
            'portaria': R(82, 206, 36, 46, 'ouro', False, 'opacity=".3"') + C(100, 222, 5, 'mad'),
            'refeitorio': R(122, 206, 80, 46, 'telha', False, 'opacity=".25"') + T('M130 220h64M130 238h64', 'mad', 2.4) + R(196, 210, 4, 8, 'mad', False),
            'cozinha-conventual': R(206, 206, 44, 46, 'telha', False, 'opacity=".4"') + R(218, 218, 20, 20, 'gra') + R(222, 222, 12, 12, 'poche', False),
        },
        f=R(30, 46, 46, 208, 'cal', False, 'stroke="var(--m-poche)" stroke-width="4"') + R(40, 30, 26, 18, 'cal', False, 'stroke="var(--m-poche)" stroke-width="4"') + cruz(53, 140, 16, 'gra2', 2.4) + TX(53, 238, 'igreja', 7)
          + T('M78 46h176v208h-176z', 'poche', 4) + T('M78 96h176M78 204h176M100 96v108M200 96v108M120 204v50M204 204v50M204 112v62', 'poche', 3)
          + R(92, 251, 14, 6, 'chao', False))

# ---------- quinta (7)
esquema('quinta', '0 0 340 270', 200,
        n=[[170, 54], [54, 92], [170, 252], [262, 128], [254, 218], [80, 214], [306, 82]],
        a=[[170, 84], [54, 110], [170, 236], [258, 150], [252, 222], [80, 232], [306, 100]],
        h=[124, 200, 12],
        b=P('M0 150Q80 120 170 140T340 130V200H0Z', 'verde', False, 'opacity=".4"') + T(''.join(f'M{x} 196L{x + 30} 150' for x in range(0, 340, 14)), 'verde', 1.4, 'opacity=".6"'),
        p={
            'solar': telhas(104, 236, 66, 18) + beiral(102, 238, 84) + R(108, 84, 124, 116, 'cal') + cantaria(108, 84, 8, 116) + cantaria(224, 84, 8, 116)
                     + ''.join(janela(x, 96, 16, 28, 2.4) for x in (128, 162, 196)) + janela(128, 150, 16, 22, 2.4) + janela(196, 150, 16, 22, 2.4) + P(arcoporta(160, 150, 20, 50), 'mad', True, 'stroke="var(--m-gra)" stroke-width="3"'),
            'capela-privativa': R(30, 116, 50, 84, 'cal') + P('M26 118L55 90L84 118Z', 'telha') + cruz(55, 90, 14) + P(arcoporta(46, 160, 18, 40), 'mad', True, 'stroke="var(--m-gra)" stroke-width="3"') + cantaria(30, 116, 5, 84) + cantaria(75, 116, 5, 84),
            'portao': R(0, 250, 340, 12, 'gra') + R(138, 206, 12, 56, 'gra') + R(190, 206, 12, 56, 'gra') + C(144, 202, 5, 'gra') + C(196, 202, 5, 'gra')
                      + T(''.join(f'M{x} 216v34' for x in range(154, 188, 5)) + 'M150 216h40M150 232h40', 'ferro', 1.2),
            'adega': R(236, 150, 50, 50, 'cal') + P('M232 152L261 136L290 152Z', 'telha') + P(arcoporta(250, 166, 22, 34), 'mad') + E(254, 192, 5, 7, 'mad', True) + E(268, 192, 5, 7, 'mad', True),
            'lagar': P('M206 212L254 200L302 212Z', 'telha') + R(208, 212, 4, 34, 'mad') + R(296, 212, 4, 34, 'mad') + T('M214 232L292 222', 'mad', 6) + R(286, 214, 4, 32, 'mad') + C(288, 244, 7, 'gra') + R(218, 236, 26, 10, 'gra'),
            'eira': E(80, 234, 54, 13, 'gra') + lajes(30, 130, 222, 246, 16) + P('M66 234q14 -14 28 0Z', 'ouro'),
            'pombal': R(292, 104, 32, 96, 'cal') + P('M288 106L308 84L328 106Z', 'telha') + T(''.join(f'M{x} {y}h4' for y in (116, 128, 140) for x in range(296, 322, 7)), 'poche', 2),
        })

# ---------- chafariz (7)
esquema('chafariz', '0 0 270 262', 238,
        n=[[24, 150], [184, 22], [184, 92], [98, 152], [160, 180], [58, 226], [250, 202]],
        a=[[56, 150], [146, 30], [148, 92], [124, 152], [140, 176], [72, 218], [240, 216]],
        h=[20, 238, 18],
        b='',
        p={
            'espaldar': P('M56 196V70H214V196Z', 'gra') + juntas(56, 70, 158, 126, 12) + R(50, 62, 170, 8, 'gra') + P('M56 70Q40 70 40 50Q52 58 56 50Z M214 70Q230 70 230 50Q218 58 214 50Z', 'gra') + R(64, 166, 142, 6, 'gra2'),
            'remate': P('M120 62Q135 34 150 62Z', 'gra') + C(135, 44, 6, 'gra') + pinaculo(60, 62, 18, 9) + pinaculo(210, 62, 18, 9),
            'brasao': P(escudo_pt(135, 76, 26, 32), 'cal') + P(escudo_pt(135, 80, 18, 24), 'azul', False, 'opacity=".55"') + C(135, 74, 4, 'ouro'),
            'carranca': C(135, 150, 12, 'gra2') + C(131, 146, 1.8, 'poche', False) + C(139, 146, 1.8, 'poche', False) + E(135, 156, 4, 3, 'poche', False) + T('M124 140q11 -8 22 0', 'gra', 1.6),
            'bica': R(132, 156, 6, 12, 'bronze') + T('M135 168q2 20 0 32', 'agua', 2.6),
            'tanque': R(40, 196, 190, 42, 'gra') + R(46, 196, 178, 8, 'agua', False) + ondas(50, 220, 200, 1.5, 12),
            'bebedouro': R(226, 220, 40, 18, 'gra2') + R(230, 220, 32, 5, 'agua', False),
        })

# ---------- pelourinho (8)
esquema('pelourinho', '0 0 200 320', 300,
        n=[[100, 312], [128, 222], [130, 112], [138, 60], [68, 88], [138, 26], [70, 176], [54, 148]],
        a=[[100, 290], [106, 222], [114, 114], [116, 62], [86, 88], [114, 28], [94, 176], [86, 148]],
        h=[14, 300, 26],
        b='',
        p={
            'degraus': R(30, 288, 140, 12, 'gra') + R(42, 276, 116, 12, 'gra') + R(54, 264, 92, 12, 'gra') + R(80, 252, 40, 12, 'gra2'),
            'fuste': R(92, 120, 16, 132, 'gra') + T('M96 124v126M100 124v126M104 124v126', 'gra2', .8),
            'capitel': P('M86 120L90 108H110L114 120Z', 'gra') + T('M90 114h20', 'gra2', 1),
            'gaiola': R(84, 102, 32, 6, 'gra') + R(86, 76, 4, 26, 'gra') + R(98, 76, 4, 26, 'gra') + R(110, 76, 4, 26, 'gra') + R(84, 70, 32, 6, 'gra'),
            'remate': P('M86 70L100 44L114 70Z', 'gra') + T('M93 58h14', 'gra2', .8),
            'esfera': C(100, 30, 12, 'none', False, 'fill="none" stroke="var(--m-bronze)" stroke-width="2"') + E(100, 30, 12, 4, 'none', False, 'fill="none" stroke="var(--m-bronze)" stroke-width="1.6"')
                      + T('M91 22L109 38M100 18v24', 'bronze', 1.4) + T('M100 42v4', 'gra', 2.4),
            'brasao': P(escudo_pt(100, 168, 14, 18), 'cal') + R(97, 172, 6, 6, 'azul', False),
            'argolas': C(86, 148, 4, 'none', False, 'fill="none" stroke="var(--m-ferro)" stroke-width="1.8"') + C(114, 148, 4, 'none', False, 'fill="none" stroke="var(--m-ferro)" stroke-width="1.8"') + T('M90 146h2M108 146h2', 'ferro', 2),
        })

# ---------- ponte (8)
_vaos = vao(20, 100, 168, 200) + vao(120, 220, 168, 200) + vao(240, 320, 168, 200)
esquema('ponte', '0 0 340 222', 200,
        n=[[250, 34], [40, 26], [44, 136], [92, 124], [170, 88], [110, 196], [230, 196], [110, 84]],
        a=[[250, 56], [40, 44], [30, 150], [124, 128], [170, 118], [110, 176], [230, 176], [110, 104]],
        h=[330, 62, 10],
        b=R(0, 168, 340, 54, 'agua', False) + ondas(0, 340, 188) + ondas(8, 330, 204) + P('M0 160L20 168V222H0Z M340 160L320 168V222H340Z', 'terra', False),
        p={
            'tabuleiro': P('M0 62Q170 46 340 62V70Q170 54 0 70Z', 'terra') + T('M10 64Q170 49 330 64', 'gra2', .8, 'stroke-dasharray="3 3"'),
            'guarda': P('M0 50Q170 34 340 50V62Q170 46 0 62Z', 'gra') + T('M0 50Q170 34 340 50', 'gra2', 1),
            'arco': P('M0 70Q170 54 340 70V200H0Z' + _vaos, 'gra', True, 'fill-rule="evenodd"') + juntas(0, 76, 340, 92, 13) + P(_vaos, 'agua', False, 'opacity=".25"'),
            'aduela': T('M120 168A50 50 0 0 1 220 168', 'gra2', 12) + T('M120 168A50 50 0 0 1 220 168', 'cal', 12, 'stroke-dasharray="1.4 10" opacity=".9"'),
            'chave-arco': P('M164 106h12l-2 14h-8Z', 'cpd'),
            'talhamar': P('M98 200V146L110 128L122 146V200Z', 'gra2') + P('M218 200V146L230 128L242 146V200Z', 'gra2'),
            'pegao': R(100, 150, 20, 50, 'gra', True, 'opacity=".001"') + T('M100 200V168M120 200V168M220 200V168M240 200V168', 'poche', 1.6),
            'olhal': P(vao(104, 116, 104, 120), 'agua', True) + P(vao(224, 236, 104, 120), 'agua', True),
        })

# ---------- cruzeiro (6)
esquema('cruzeiro', '0 0 220 320', 300,
        n=[[150, 296], [60, 252], [74, 180], [70, 108], [62, 40], [184, 70]],
        a=[[134, 290], [86, 252], [102, 180], [96, 112], [96, 46], [184, 90]],
        h=[204, 300, 26],
        b='',
        p={
            'degraus': R(36, 288, 148, 12, 'gra') + R(50, 276, 120, 12, 'gra') + R(64, 264, 92, 12, 'gra'),
            'plinto': R(86, 234, 48, 30, 'gra') + T('M90 240h40M90 258h40', 'gra2', .8),
            'fuste': R(102, 120, 16, 114, 'gra') + T('M106 124v108M114 124v108', 'gra2', .7),
            'capitel': P('M94 120L98 104H122L126 120Z', 'gra') + ''.join(C(x, 112, 2, 'gra2', False) for x in (102, 110, 118)),
            'crucifixo': R(106, 24, 8, 80, 'gra') + R(84, 40, 52, 8, 'gra') + C(110, 50, 3, 'cpd') + P('M110 53v22l-3 10M110 75l3 10M110 56l-18 -10M110 56l18 -10', 'none', False, 'stroke="var(--m-cpd)" stroke-width="3" stroke-linecap="round"'),
            'pieta': C(184, 116, 24, 'cal', True, 'stroke-dasharray="3 2"') + E(184, 110, 8, 12, 'azul') + C(184, 96, 4, 'cpd') + P('M170 126q14 -10 28 0', 'none', False, 'stroke="var(--m-cpd)" stroke-width="4" stroke-linecap="round"') + TX(184, 152, 'do outro lado', 7) + T('M126 112L160 114', 'gra2', .8, 'stroke-dasharray="2 2"'),
        })

# ---------- sinos (7): torre sineira com um sino cortado e a escada à vista
esquema('sinos', '0 0 240 320', 304,
        n=[[56, 50], [150, 14], [196, 96], [40, 112], [70, 150], [196, 186], [196, 256]],
        a=[[94, 50], [128, 16], [146, 98], [92, 112], [92, 136], [140, 186], [140, 256]],
        h=[210, 304, 9],
        b=R(70, 60, 100, 244, 'cal') + cantaria(70, 60, 10, 244) + cantaria(160, 60, 10, 244) + R(64, 140, 112, 6, 'gra') + R(64, 54, 112, 6, 'gra'),
        p={
            'ventana': P(vao(86, 116, 86, 136), 'vidro', True, 'stroke="var(--m-gra)" stroke-width="3"') + P(vao(124, 154, 86, 136), 'vidro', True, 'stroke="var(--m-gra)" stroke-width="3"'),
            'sino': sino(101, 94, 24) + sino(139, 94, 22) + R(90, 90, 22, 4, 'mad'),
            'badalo': P('M101 100v16', 'none', False, 'stroke="var(--m-ferro)" stroke-width="2"') + C(101, 119, 3.4, 'ferro', False),
            'corucheu': P('M64 54L120 14L176 54Z', 'telha') + T('M92 34L120 14L148 34', 'gra', 1.6),
            'cata-vento': T('M120 14V2', 'ferro', 1.6) + P('M114 4q6 -6 12 0l-3 2h-6Z', 'ferro', False),
            'relogio': C(120, 186, 16, 'cal', True, 'stroke="var(--m-gra)" stroke-width="3"') + T('M120 186v-10M120 186l7 4', 'ferro', 1.8) + T(''.join(f'M{120 + 13 * math.cos(math.radians(k)):.1f} {186 + 13 * math.sin(math.radians(k)):.1f}l0 .1' for k in range(0, 360, 30)), 'ferro', 2),
            'escada-caracol': R(96, 220, 48, 76, 'poche', False, 'opacity=".85"') + T(''.join(f'M{98 if i % 2 == 0 else 142} {290 - i * 9}L{142 if i % 2 == 0 else 98} {284 - i * 9}' for i in range(8)), 'gra', 2.2) + R(118, 220, 4, 76, 'gra', False),
        })

# ---------- jardim (7): planta de um jardim histórico
esquema('jardim', '0 0 320 262', None,
        n=[[160, 248], [40, 54], [160, 96], [258, 72], [212, 202], [292, 178], [300, 20]],
        a=[[160, 232], [64, 70], None, [244, 96], [196, 192], [278, 192], [282, 18]],
        b=R(0, 0, 320, 262, 'verde', False, 'opacity=".35"') + T('M160 10V220M20 110H300', 'terra', 8, 'opacity=".55"'),
        p={
            'alameda': R(10, 222, 300, 18, 'terra', False, 'opacity=".7"') + ''.join(C(x, 214, 7, 'verde') + C(x, 248, 7, 'verde') for x in range(24, 310, 30)),
            'buxo': ''.join(P(f'M{x} {y}h50v40h-50z M{x + 8} {y + 8}h34v24h-34z', 'verde', True, 'fill-rule="evenodd"') + T(f'M{x} {y}l50 40M{x + 50} {y}l-50 40', 'verde', 2) for x, y in ((40, 40), (40, 140), (230, 140))),
            'lago': C(160, 110, 26, 'agua') + C(160, 110, 6, 'gra') + T('M160 104v-8M156 98q4 -6 8 0', 'cal', 1.2),
            'coreto': P(''.join(f'{"M" if i == 0 else "L"}{258 + 20 * math.cos(math.radians(22.5 + 45 * i)):.1f} {96 + 20 * math.sin(math.radians(22.5 + 45 * i)):.1f}' for i in range(8)) + 'Z', 'ferro', True, 'fill-opacity=".25"') + C(258, 96, 4, 'ferro', False),
            'estatua': C(196, 186, 9, 'gra') + C(196, 186, 4, 'cpd'),
            'arvore-notavel': C(278, 200, 22, 'verde', True, 'opacity=".9"') + C(270, 194, 10, 'verde', False, 'opacity=".7"') + C(278, 200, 3, 'mad', False),
            'gradeamento': T('M4 4H316V258H4Z', 'ferro', 1.6) + T(''.join(f'M{x} 4v-0.1M{x} 258v-0.1' for x in range(8, 316, 8)), 'ferro', 3),
        })



# ================================================================ LOTE 3
def casinhas(pts, w=10, h=7):
    return ''.join(R(x, y, w, h, 'telha', False, 'opacity=".55"') for x, y in pts)


def polig(cx, cy, r, n, rot=0):
    return 'M' + 'L'.join(f'{cx + r * math.cos(math.radians(rot + 360 * i / n)):.1f} {cy + r * math.sin(math.radians(rot + 360 * i / n)):.1f}' for i in range(n)) + 'Z'


# ---------- centro (9): vila medieval vista de cima
_cerca = 'M60 70Q160 20 270 64Q306 150 262 236Q170 276 74 238Q30 150 60 70Z'
esquema('centro', '0 0 320 290', None,
        n=[[24, 84], [196, 276], [116, 214], [112, 176], [196, 44], [88, 116], [236, 118], [184, 140], [272, 182]],
        a=[[46, 96], [168, 254], [150, 210], [140, 184], [176, 64], [102, 126], [222, 128], [172, 146], [250, 182]],
        b=R(0, 0, 320, 290, 'verde', False, 'opacity=".3"') + casinhas([(x, y) for x in range(80, 250, 16) for y in range(80, 230, 14) if abs(x - 160) > 14 and not (130 < y < 190 and 112 < x < 210)]),
        p={
            'cerca': P(_cerca, 'none', False, 'stroke="var(--m-gra)" stroke-width="7"') + P(_cerca, 'none', False, 'stroke="var(--m-gra2)" stroke-width="1" stroke-dasharray="2 6"')
                     + ''.join(C(x, y, 6, 'gra') for x, y in ((60, 70), (270, 64), (262, 236), (74, 238), (160, 32), (40, 150), (298, 150))),
            'porta-vila': R(150, 250, 10, 14, 'gra') + R(176, 250, 10, 14, 'gra') + R(160, 254, 16, 8, 'mad'),
            'rua-direita': T('M168 262Q160 220 156 180Q152 120 170 70', 'terra', 7) + T('M168 262Q160 220 156 180Q152 120 170 70', 'gra2', .6, 'stroke-dasharray="2 3"'),
            'rossio': R(120, 150, 70, 34, 'terra', False, 'opacity=".55" rx="6"') + lajes(122, 188, 152, 182, 14),
            'igreja-matriz': R(160, 56, 34, 16, 'cal') + P('M194 56a8 8 0 0 1 0 16Z', 'cal') + R(154, 54, 8, 8, 'gra') + cruz(178, 66, 8, 'gra2', 1.6),
            'misericordia': R(84, 110, 26, 12, 'cal') + R(84, 110, 6, 12, 'gra'),
            'paços-concelho': R(212, 110, 30, 18, 'cal') + R(222, 104, 10, 8, 'gra'),
            'pelourinho': C(172, 146, 3.6, 'gra') + C(172, 146, 1.4, 'gra2', False),
            'judiaria': P('M236 160h36v44h-36z', 'azul', False, 'opacity=".2"') + T('M240 168h28M240 180h28M240 192h28M254 162v40', 'terra', 2) + casinhas([(240, 170), (256, 170), (240, 182), (256, 182), (240, 194), (256, 194)], 8, 6),
        },
        f=TX(24, 20, 'N', 9, 'var(--ink)') + P('M24 24l5 14h-10z', 'ink', False, 'fill="var(--ink)"'))

# ---------- paços do concelho (7)
esquema('pacos', '0 0 320 262', 236,
        n=[[300, 132], [254, 70], [254, 22], [196, 120], [254, 150], [118, 210], [34, 150]],
        a=[[286, 140], [238, 76], [226, 26], [216, 124], [238, 156], [140, 206], [54, 160]],
        h=[90, 236, 13],
        p={
            'paços-concelho': R(130, 96, 170, 140, 'cal') + cantaria(130, 96, 8, 140) + cantaria(292, 96, 8, 140) + telhas(126, 304, 84, 12) + R(126, 94, 178, 4, 'gra')
                              + janela(150, 110, 16, 30, 2.4) + janela(266, 110, 16, 30, 2.4) + janela(266, 180, 16, 28, 2.4) + P(arcoporta(206, 180, 20, 56), 'mad', True, 'stroke="var(--m-gra)" stroke-width="3"'),
            'torre-relogio': R(196, 34, 40, 62, 'cal') + cantaria(196, 34, 5, 62) + cantaria(231, 34, 5, 62) + C(216, 64, 11, 'cal', True, 'stroke="var(--m-gra)" stroke-width="2.4"') + T('M216 64v-7M216 64l5 3', 'ferro', 1.4),
            'sineira': R(204, 16, 24, 18, 'gra') + P(vao(209, 223, 23, 34), 'vidro', False) + sino(216, 23, 8) + P('M200 16L216 6L232 16Z', 'gra') + cruz(216, 6, 6, 'gra2', 1.4),
            'brasao': P(escudo_pt(216, 108, 18, 24), 'cal') + P(escudo_pt(216, 111, 12, 18), 'azul', False, 'opacity=".5"') + P('M208 106l4 -6 4 4 4 -4 4 6Z', 'ouro'),
            'sacada': janela(204, 130, 24, 34, 2.4) + R(198, 164, 36, 3, 'gra') + T(''.join(f'M{x} 164v-10' for x in range(200, 234, 4)) + 'M198 154h36', 'ferro', 1),
            'cadeia': janela(150, 182, 16, 26, 2.4, False) + T('M154 182v26M158 182v26M162 182v26M150 190h16M150 200h16', 'ferro', 1.4) + R(130, 220, 60, 16, 'gra2', False, 'opacity=".4"') + TX(160, 232, 'cadeia', 7, 'var(--ink)'),
            'pelourinho': R(40, 226, 30, 10, 'gra') + R(46, 216, 18, 10, 'gra') + R(52, 150, 6, 66, 'gra') + R(48, 144, 14, 6, 'gra') + P('M48 144L55 126L62 144Z', 'gra'),
        })

# ---------- escola primária (6)
esquema('escola', '0 0 320 248', 214,
        n=[[160, 22], [30, 194], [256, 120], [214, 202], [160, 236], [196, 46]],
        a=[[160, 54], [48, 190], [236, 150], [214, 180], [160, 222], [174, 58]],
        h=[140, 214, 15],
        p={
            'plano-centenarios': telhas(28, 292, 92, 18) + P('M126 92L160 64L194 92Z', 'telha') + R(32, 110, 256, 104, 'cal') + cantaria(32, 196, 256, 18, 9) + R(128, 96, 64, 12, 'cal', True) + TX(160, 105, 'ESCOLA PRIMÁRIA', 6.4, 'var(--ink)'),
            'portas-separadas': P(arcoporta(42, 156, 20, 58), 'mad', True, 'stroke="var(--m-gra)" stroke-width="2.4"') + P(arcoporta(258, 156, 20, 58), 'mad', True, 'stroke="var(--m-gra)" stroke-width="2.4"')
                                + TX(52, 152, 'meninos', 6, 'var(--ink)') + TX(268, 152, 'meninas', 6, 'var(--ink)'),
            'sala-aula': R(220, 124, 40, 58, 'cpd', False, 'opacity=".4"') + ''.join(R(226 + 12 * k, 166, 8, 4, 'mad', False) for k in range(3)) + R(228, 132, 24, 12, 'verde', False),
            'janelas-altas': ''.join(janela(x, 120, 22, 64, 2.4) for x in (82, 118, 180, 220) if x != 220) + janela(220, 120, 40, 64, 2.4, False) + T('M240 120v64M220 152h40', 'gra2', .8),
            'recreio': R(0, 214, 320, 34, 'terra', False, 'opacity=".55"') + arvore(300, 238, 9) + T('M90 234h40M110 226v16', 'cal', 1.2) + C(150, 232, 3, 'verm', False),
            'sineta': R(154, 52, 12, 12, 'gra') + sino(160, 54, 7),
        })

# ---------- forte (8): fortaleza em estrela, planta
_tl = [(90, 112), (72, 112), (58, 58), (112, 72), (112, 90)]
_estrela = []
for k in range(4):
    pts = _tl
    for _ in range(k):
        pts = [(300 - y, x) for x, y in pts]
    _estrela += pts
_dE = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in _estrela) + 'Z'
esquema('forte', '0 0 300 300', None,
        n=[[48, 48], [150, 84], [150, 276], [284, 120], [262, 30], [92, 128], [190, 128], [128, 170]],
        a=[[66, 66], [150, 100], [150, 254], [270, 140], [240, 50], [104, 104], [176, 140], None],
        b=R(0, 0, 300, 300, 'verde', False, 'opacity=".3"'),
        p={
            'fosso': P(polig(150, 150, 152, 4, 45), 'agua', False, 'opacity=".55"'),
            'revelim': P('M120 238L150 270L180 238Z', 'gra'),
            'baluarte': P(_dE, 'gra'),
            'cortina': T('M100 92L200 92M208 100L208 200M200 208L100 208M92 200L92 100', 'gra2', 5),
            'praca-armas': R(104, 104, 92, 92, 'terra', False, 'opacity=".6"') + lajes(106, 194, 106, 194, 20),
            'troneira': T(''.join(f'M{x:.1f} {y:.1f}l4 4' for x, y in [_estrela[i] for i in (1, 3, 6, 8, 11, 13, 16, 18)]), 'poche', 4),
            'guarita': ''.join(C(x, y, 5, 'cal') for x, y in [_estrela[i] for i in (2, 7, 12, 17)]),
            'paiol': R(172, 124, 20, 14, 'cal') + P('M170 124L182 116L194 124Z', 'telha'),
        },
        f=T(_dE, 'poche', 1.6))

# ---------- abóbada (7): três tramos vistos em corte (em cima) e de baixo (em baixo)
def _quad(x):
    return f'M{x} 110h86v86h-{86}z'
esquema('abobada', '0 0 340 262', None,
        n=[[24, 150], [62, 22], [170, 22], [276, 22], [302, 168], [138, 222], [170, 250]],
        a=[[30, 140], [62, 52], [170, 46], [276, 46], [278, 153], [118, 200], None],
        b=R(0, 0, 340, 262, 'piso', False) + TX(170, 104, 'vista de baixo', 7) + TX(170, 12, 'em corte', 7),
        p={
            'abobada': P(_quad(20) + _quad(127) + _quad(234), 'cal', True, 'fill-rule="nonzero"'),
            'berco': P('M20 90V70A43 30 0 0 1 106 70V90', 'gra') + P('M28 90V70A35 24 0 0 1 98 70V90Z', 'cal') + T(''.join(f'M{x} 110v86' for x in range(30, 106, 10)), 'gra2', .8),
            'aresta': P('M127 90V70A43 30 0 0 1 213 70V90', 'gra') + P('M135 90V70A35 24 0 0 1 205 70V90Z', 'cal') + T('M127 110l86 86M213 110l-86 86', 'gra2', 1.6)
                      + P('M127 110L170 153L213 110Z', 'gra', False, 'opacity=".25"') + P('M127 196L170 153L213 196Z', 'gra', False, 'opacity=".25"'),
            'nervuras': P('M234 90V64Q277 22 320 64V90', 'gra') + P('M242 90V64Q277 32 312 64V90Z', 'cal') + T('M234 110l86 86M320 110l-86 86M277 110v86M234 153h86', 'gra2', 2.6) + T('M234 110l43 20 43 -20M234 196l43 -20 43 20', 'gra2', 1.2),
            'fecho': C(277, 153, 6, 'ouro') + C(277, 72, 4, 'ouro'),
            'misula': ''.join(P(f'M{x - 5} {y}h10l-5 8Z', 'gra2') for x, y in ((127, 196), (213, 196), (234, 196), (320, 196))),
            'tramo': T('M20 214v6h86v-6M127 214v6h86v-6M234 214v6h86v-6', 'verm', 1.4) + TX(63, 232, '1 tramo', 7, 'var(--acc)'),
        })

# ---------- castro (7): castro no monte visto de cima
esquema('castro', '0 0 320 248', None,
        n=[[28, 60], [300, 48], [66, 120], [118, 52], [262, 186], [160, 140], [118, 228]],
        a=[[52, 76], [284, 60], [80, 104], [106, 72], [244, 168], None, [140, 214]],
        b=R(0, 0, 320, 248, 'verde', False, 'opacity=".35"'),
        p={
            'fosso': E(160, 118, 152, 108, 'terra', False, 'opacity=".55"') + E(160, 118, 140, 98, 'verde', False, 'opacity=".6"'),
            'cerca': E(160, 118, 132, 90, 'none', False, 'stroke="var(--m-gra)" stroke-width="7"') + E(160, 118, 132, 90, 'none', False, 'stroke="var(--m-gra2)" stroke-width="1" stroke-dasharray="2 4"'),
            'arruamento': T('M40 150Q160 128 280 100', 'terra', 8) + lajes(0, 0, 0, 0),
            'casa-redonda': ''.join(C(x, y, 11, 'gra') + C(x, y, 7, 'chao', False) for x, y in ((80, 96), (120, 108), (190, 84), (220, 120), (100, 170), (170, 176))),
            'vestibulo': C(118, 76, 11, 'gra') + C(118, 76, 7, 'chao', False) + P('M110 84h16l-3 10h-10z', 'gra'),
            'nucleo-familiar': P('M222 150h56v44h-56z', 'none', False, 'stroke="var(--m-gra)" stroke-width="3"') + C(236, 166, 8, 'gra') + C(262, 172, 9, 'gra') + R(236, 180, 14, 10, 'gra') + R(244, 162, 8, 8, 'terra', False, 'opacity=".6"'),
            'pedra-formosa': R(90, 206, 56, 34, 'cal', True, 'rx="3"') + P('M100 238V220L118 210L136 220V238Z', 'gra') + P('M114 238v-12a4 4 0 0 1 8 0v12Z', 'poche', False) + T('M104 222q6 -4 12 0M120 222q6 -4 12 0', 'gra2', 1),
        })

# ---------- coluna (10): as três ordens e o entablamento
def _col(x, cap):
    return R(x - 14, 268, 28, 8, 'gra') + R(x - 11, 260, 22, 8, 'gra') + R(x - 9, 120, 18, 140, 'gra') + T(''.join(f'M{x + d} 124v134' for d in (-5, 0, 5)), 'gra2', .7) + cap
esquema('coluna', '0 0 320 312', 290,
        n=[[196, 262], [178, 186], [204, 102], [70, 300], [160, 300], [250, 300], [304, 34], [24, 72], [24, 54], [24, 20]],
        a=[[170, 264], [164, 186], [182, 112], None, None, None, [288, 50], [44, 72], [44, 54], [44, 22]],
        h=[300, 290, 22],
        b=_col(70, '') + _col(160, '') + _col(250, ''),
        p={
            'base-coluna': R(56, 268, 28, 8, 'gra2') + R(146, 268, 28, 8, 'gra2') + R(236, 268, 28, 8, 'gra2'),
            'fuste': R(61, 120, 18, 140, 'gra') + R(151, 120, 18, 140, 'gra') + R(241, 120, 18, 140, 'gra') + T(''.join(f'M{x + d} 124v134' for x in (70, 160, 250) for d in (-5, 0, 5)), 'gra2', .7),
            'capitel': T('M48 116h230', 'verm', 1.2, 'stroke-dasharray="3 3"') + T('M48 100h230', 'verm', 1.2, 'stroke-dasharray="3 3"'),
            'dorica': R(58, 110, 24, 10, 'gra') + R(56, 104, 28, 6, 'gra'),
            'jonica': R(146, 110, 28, 8, 'gra') + C(146, 113, 6, 'gra') + C(174, 113, 6, 'gra') + T('M146 113m-3 0a3 3 0 1 0 3 -3M174 113m3 0a3 3 0 1 1 -3 -3', 'gra2', 1) + R(144, 104, 32, 5, 'gra'),
            'corintia': P('M238 120L236 100H264L262 120Z', 'gra') + T('M240 118q2 -10 6 -14M250 118v-14M260 118q-2 -10 -6 -14M238 108q4 -2 8 2M262 108q-4 -2 -8 2', 'verde', 1.4) + R(234, 98, 32, 5, 'gra'),
            'entablamento': T('M290 30v68', 'verm', 1.4) + T('M286 30h8M286 98h8', 'verm', 1.4),
            'arquitrave': R(46, 80, 228, 18, 'gra'),
            'friso': R(46, 46, 228, 34, 'cpd') + T(''.join(f'M{x} 50v26M{x + 6} 50v26' for x in range(62, 270, 44)), 'gra2', 1.6),
            'cornija': P('M38 46H282L276 30H44Z', 'gra') + T('M44 36h232', 'gra2', .8),
        })

# ---------- órgão (6): órgão ibérico, com a trompetaria horizontal
esquema('orgao', '0 0 280 300', 286,
        n=[[140, 18], [196, 126], [48, 206], [140, 272], [60, 254], [262, 240]],
        a=[[140, 40], [170, 130], [84, 208], [140, 256], [100, 246], [242, 252]],
        b=R(0, 0, 280, 300, 'cal', False) + R(0, 286, 280, 14, 'piso', False),
        p={
            'caixa-orgao': P('M70 236V60Q140 20 210 60V236Z', 'mad') + T('M70 60Q140 20 210 60', 'ouro', 4) + R(66, 230, 148, 8, 'ouro') + P('M126 40l14 -14 14 14Z', 'ouro'),
            'tubos': ''.join(R(x, 70 + abs(x - 138) * .5, 8, 120 - abs(x - 138) * .5, 'cal', True) + P(f'M{x} {190 - 0}l4 6 4 -6', 'gra2', False) for x in range(84, 196, 10)),
            'trompetaria': ''.join(T(f'M{140 - k * 8} 206H{60 - k * 2}', 'ouro', 3.4) + T(f'M{140 + k * 8} 206H{220 + k * 2}', 'ouro', 3.4) for k in range(3)) + T('M60 202l-6 -4M60 210l-6 4M220 202l6 -4M220 210l6 4', 'ouro', 2),
            'consola': R(104, 244, 72, 22, 'mad') + T(''.join(f'M{x} 250v8' for x in range(108, 174, 4)), 'cal', 2.4) + R(110, 270, 60, 6, 'mad'),
            'registos': ''.join(C(x, y, 2.6, 'cal') for x in (96, 184) for y in (246, 254, 262)),
            'fole': P('M226 270L270 250L270 280Z', 'terra') + T('M232 268l34 -14M238 272l28 -10', 'mad', 1),
        })

# ---------- hospital antigo (6)
esquema('hospital', '0 0 340 258', 232,
        n=[[52, 150], [88, 246], [170, 82], [264, 120], [318, 150], [170, 246]],
        a=[[54, 176], [88, 214], [170, 106], [262, 186], [312, 186], [170, 220]],
        h=[18, 232, 12],
        b=R(30, 100, 210, 132, 'cal') + telhas(26, 244, 84, 16) + cantaria(30, 100, 7, 132) + R(30, 160, 210, 5, 'gra'),
        p={
            'portaria': P(arcoporta(42, 182, 24, 50), 'mad', True, 'stroke="var(--m-gra)" stroke-width="3"') + T('M54 190v42', 'ferro', .6),
            'roda-expostos': R(78, 194, 20, 20, 'gra') + C(88, 204, 7, 'mad') + T('M81 204h14M88 197v14', 'gra', 1),
            'enfermaria': ''.join(janela(x, 110, 18, 40, 2.4) for x in (110, 140, 170, 200)) + TX(170, 96, 'enfermaria', 0.1),
            'altar': R(240, 112, 60, 120, 'cal') + P('M236 114L270 86L304 114Z', 'telha') + cruz(270, 86, 12) + P(arcoporta(258, 176, 24, 56), 'poche', False) + R(262, 214, 16, 8, 'ouro') + R(264, 196, 12, 18, 'ouro', True, 'opacity=".8"') + C(270, 136, 8, 'vidro', False, 'stroke="var(--m-gra)" stroke-width="2"'),
            'botica': R(300, 150, 36, 82, 'cal') + R(304, 166, 28, 40, 'vidro', False, 'stroke="var(--m-mad)" stroke-width="2"') + ''.join(R(x, y, 5, 7, 'azul', False) for x in (308, 316, 324) for y in (172, 188)) + T('M304 180h28M304 196h28', 'mad', 1),
            'claustro': P('M106 232V176H236V232Z' + ''.join(vao(110 + 32 * i, 134 + 32 * i, 196, 232) for i in range(4)), 'gra', True, 'fill-rule="evenodd"'),
        })

# ---------- museu (7): o edifício cortado, com os dois pisos à vista
esquema('museu', '0 0 320 242', None,
        n=[[44, 174], [100, 220], [150, 100], [168, 30], [226, 120], [284, 40], [284, 220]],
        a=[[54, 194], [116, 206], None, [168, 54], [204, 76], [268, 64], [262, 196]],
        b=R(0, 0, 320, 242, 'ceu1', False) + P('M10 120H310V224H10Z M10 20H310V116H10Z', 'piso', True) + R(10, 116, 300, 6, 'gra') + R(6, 224, 308, 8, 'gra') + P('M4 20L160 4L316 20Z', 'telha'),
        p={
            'bilheteira': R(30, 190, 40, 34, 'mad') + R(30, 186, 44, 4, 'gra') + C(50, 176, 4, 'ink', False, 'fill="var(--ink)"'),
            'percurso': T('M80 216H180L196 140L210 116L230 110H250', 'verm', 1.6, 'stroke-dasharray="5 4"') + P('M250 106l8 4 -8 4Z', 'verm', False),
            'sala-exposicao': R(14, 24, 230, 90, 'cpd', False, 'opacity=".35"') + R(30, 38, 26, 20, 'ouro', True) + R(34, 42, 18, 12, 'azul', False, 'opacity=".6"') + R(70, 36, 34, 26, 'ouro', True) + R(74, 40, 26, 18, 'verde', False, 'opacity=".6"'),
            'vitrina': R(150, 66, 36, 40, 'agua', True, 'fill-opacity=".25"') + R(146, 106, 44, 8, 'mad') + P('M162 104q-4 -10 2 -16h8q6 6 2 16Z', 'telha'),
            'legenda-peca': R(194, 70, 14, 10, 'cal', True) + T('M196 74h10M196 77h7', 'ink', .5),
            'reserva': R(248, 24, 62, 90, 'gra2', False, 'opacity=".35"') + T('M252 50h54M252 76h54M252 102h54', 'mad', 2) + ''.join(R(x, y, 10, 8, 'terra', True) for x in (256, 272, 290) for y in (42, 68, 94)),
            'restauro': R(244, 126, 66, 98, 'agua', False, 'opacity=".18"') + R(252, 196, 44, 5, 'mad') + R(256, 201, 3, 23, 'mad', False) + R(290, 201, 3, 23, 'mad', False) + R(266, 186, 18, 10, 'ouro') + T('M274 140v30', 'ferro', 1) + P('M266 170h16l-4 -8h-8Z', 'ferro', False),
        })

# ---------- villa romana (8): planta
esquema('villa', '0 0 320 262', None,
        n=[[162, 128], [216, 228], [112, 22], [194, 40], [292, 70], [40, 196], [26, 66], [282, 230]],
        a=[None, [186, 222], [112, 42], [178, 56], [270, 70], [70, 196], [46, 80], [262, 220]],
        b=R(0, 0, 320, 262, 'verde', False, 'opacity=".3"') + R(70, 30, 180, 214, 'poche', False) + R(78, 38, 164, 198, 'piso', False),
        p={
            'peristilo': R(110, 90, 100, 76, 'verde', False, 'opacity=".55"') + T('M110 90h100v76h-100z', 'gra2', 1.2) + ''.join(C(x, y, 2.6, 'gra') for x in range(110, 211, 20) for y in (90, 166)) + ''.join(C(x, y, 2.6, 'gra') for x in (110, 210) for y in (109, 128, 147)),
            'impluvio': R(146, 200, 30, 18, 'agua') + T('M140 194h42v30h-42z', 'gra2', 1),
            'triclinio': R(86, 44, 52, 34, 'cpd', False, 'opacity=".6"') + P('M92 50h40v6h-34v16h-6Z M132 56v16h-6', 'mad', False),
            'mosaico': '<defs><pattern id="pvilmo" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="var(--m-cal)"/><path d="M0 0h4v4H0zM4 4h4v4H4z" fill="var(--m-telha)" opacity=".7"/></pattern></defs>' + R(150, 44, 76, 34, 'url(#pvilmo)', True) + C(188, 61, 9, 'azul', True),
            'tesselas': C(290, 98, 22, 'cal', True, 'stroke-dasharray="3 2"') + ''.join(R(276 + 6 * i, 86 + 6 * j, 5, 5, ['telha', 'azul', 'cal', 'ouro'][(i + j) % 4], False) for i in range(5) for j in range(4)) + T('M226 70L270 90', 'gra2', .8, 'stroke-dasharray="2 2"'),
            'hipocausto': R(14, 150, 52, 38, 'cal', True) + R(14, 156, 52, 4, 'gra') + ''.join(R(x, 162, 4, 20, 'telha') for x in range(20, 64, 9)) + P('M14 182h52v6h-52z', 'gra') + T('M22 178q4 -4 8 0t8 0t8 0t8 0', 'verm', 1),
            'termas': R(78, 100, 28, 56, 'agua', False, 'opacity=".4"') + C(92, 118, 9, 'agua') + R(84, 136, 16, 12, 'agua', True),
            'pars-rustica': R(260, 170, 50, 60, 'terra', False, 'opacity=".55"') + R(266, 178, 18, 22, 'telha', True) + ''.join(C(x, 216, 4, 'terra', True) for x in (270, 282, 294)),
        })

# ---------- fábrica antiga (7)
esquema('fabrica', '0 0 350 252', 226,
        n=[[48, 40], [214, 104], [96, 84], [96, 196], [300, 244], [322, 132], [244, 26]],
        a=[[30, 52], [214, 124], [96, 110], [96, 180], [270, 240], [316, 156], [262, 46]],
        h=[136, 226, 8],
        p={
            'bairro-operario': ''.join(R(x, 52, 14, 14, 'cal') + P(f'M{x - 1} 52l8 -6 8 6Z', 'telha') for x in range(220, 330, 18)) + P('M200 70Q270 60 350 66V74H200Z', 'verde', False, 'opacity=".5"'),
            'chamine-fabrica': P('M14 226L20 24H32L38 226Z', 'telha') + T(''.join(f'M{18 - y * .02:.1f} {y}h{16 + y * .04:.1f}' for y in range(40, 226, 16)), 'mad', .5, 'opacity=".6"') + R(17, 20, 18, 6, 'telha') + C(32, 12, 6, 'cal', False, 'opacity=".5"'),
            'shed': P('M140 226V136L170 120V136L200 120V136L230 120V136L260 120V136L290 120V226Z', 'cal') + T('M170 120v16M200 120v16M230 120v16M260 120v16M290 120v16', 'vidro', 3) + P('M140 136L170 120L170 136Z M170 136L200 120L200 136Z M200 136L230 120L230 136Z M230 136L260 120L260 136Z', 'telha'),
            'casa-maquinas': R(60, 116, 76, 110, 'telha', True, 'fill-opacity=".85"') + P('M56 118L98 94L140 118Z', 'telha') + P(vao(72, 92, 136, 166), 'vidro', False) + P(vao(104, 124, 136, 166), 'vidro', False),
            'caldeira-vapor': R(70, 176, 54, 40, 'poche', False, 'opacity=".8"') + R(76, 186, 42, 22, 'ferro', True, 'rx="10"') + C(84, 197, 3, 'verm', False),
            'levada': P('M230 226H350V252H200Z', 'agua') + ondas(232, 346, 238) + C(244, 220, 14, 'none', False, 'stroke="var(--m-mad)" stroke-width="3"') + T('M230 220h28M244 206v28', 'mad', 2),
            'armazem': R(290, 152, 56, 74, 'cal') + P('M286 154L318 134L350 154Z', 'telha') + R(306, 190, 24, 36, 'mad'),
        })

# ---------- moinho de vento (7)
_hub = (148, 96)
esquema('moinho-vento', '0 0 260 300', 284,
        n=[[64, 60], [176, 98], [30, 150], [228, 22], [236, 214], [40, 222], [40, 186]],
        a=[[98, 70], [154, 98], [62, 150], [204, 40], [222, 230], [100, 220], [104, 192]],
        h=[30, 284, 28],
        b=P('M92 284L100 92H164L172 284Z', 'cal') + T('M96 200h72', 'gra2', .5) + P(arcoporta(122, 240, 20, 44), 'mad'),
        p={
            'rabo': T('M168 100L238 270', 'mad', 4) + C(238, 272, 4, 'gra'),
            'capelo': P('M96 96Q132 40 168 96Z', 'telha') + T('M100 92h64', 'gra', 2),
            'mastro': T('M148 96l12 4', 'mad', 6),
            'velas': ''.join(P(f'M{_hub[0]} {_hub[1]}L{_hub[0] + 74 * math.cos(math.radians(a)):.1f} {_hub[1] + 74 * math.sin(math.radians(a)):.1f}L{_hub[0] + 52 * math.cos(math.radians(a + 20)):.1f} {_hub[1] + 52 * math.sin(math.radians(a + 20)):.1f}Z', 'cal', True, 'fill-opacity=".9"') for a in range(0, 360, 45))
                     + T(''.join(f'M{_hub[0]} {_hub[1]}L{_hub[0] + 78 * math.cos(math.radians(a)):.1f} {_hub[1] + 78 * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 45)), 'mad', 1.6),
            'buzios': ''.join(E(_hub[0] + 78 * math.cos(math.radians(a)), _hub[1] + 78 * math.sin(math.radians(a)), 3, 4, 'terra') for a in range(0, 360, 45)),
            'mo': R(104, 206, 54, 26, 'poche', False, 'opacity=".85"') + E(131, 218, 22, 4, 'gra') + E(131, 225, 22, 4, 'gra') + T('M131 206v8', 'ferro', 1.4),
            'tremonha': P('M116 180h30l-10 18h-10Z', 'mad') + P('M120 182h22l-2 4h-18Z', 'ouro', False),
        })



# ================================================================ LOTE 4
# ---------- aqueduto (7)
_arq = ''.join(vao(14 + 46 * i, 46 + 46 * i, 96, 210) for i in range(5))
esquema('aqueduto', '0 0 320 240', 210,
        n=[[40, 26], [87, 112], [62, 184], [110, 46], [176, 14], [292, 92], [236, 224]],
        a=[[60, 40], [76, 98], [52, 170], [110, 66], [166, 30], [282, 110], [236, 206]],
        h=[300, 210, 9],
        b=P('M0 120Q60 96 120 110V210H0Z', 'verde', False, 'opacity=".35"'),
        p={
            'aqueduto': T(''.join(f'M{x} 50a5 5 0 0 1 10 0' for x in range(4, 120, 12)), 'gra2', 1.2, 'opacity=".6"') + T('M0 50H124', 'gra2', 1, 'opacity=".6"'),
            'arcada': P('M8 70H246V210H8Z' + _arq, 'gra', True, 'fill-rule="evenodd"') + juntas(8, 70, 238, 140, 12),
            'pilar': ''.join(R(x, 110, 14, 100, 'gra2', True, 'fill-opacity=".55"') for x in (46, 92, 138, 184)),
            'caleira': R(6, 60, 242, 10, 'gra') + R(10, 62, 234, 4, 'agua', False),
            'respiradouro': R(158, 36, 16, 24, 'gra') + P('M156 36L166 24L176 36Z', 'gra') + R(163, 42, 6, 10, 'poche', False),
            'mae-dagua': R(246, 92, 62, 118, 'gra') + P('M242 94L277 70L312 94Z', 'telha') + R(254, 140, 46, 60, 'poche', False, 'opacity=".8"') + R(256, 170, 42, 30, 'agua', False),
            'chafariz': R(222, 180, 28, 30, 'gra') + R(214, 198, 44, 12, 'gra2') + T('M236 188q2 8 0 10', 'agua', 2),
        })

# ---------- azulejo (7): parede com painel, silhar e registo
_azp = ('<defs><pattern id="pazpd" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="var(--m-cal)"/>'
        '<path d="M7 1C10 4 10 4 13 7C10 10 10 10 7 13C4 10 4 10 1 7C4 4 4 4 7 1Z" fill="var(--m-azul)"/><circle cx="7" cy="7" r="2" fill="var(--m-ouro)"/>'
        '<path d="M0 0h2v2H0zM12 0h2v2h-2zM0 12h2v2H0zM12 12h2v2h-2z" fill="var(--m-azul)"/></pattern></defs>')
esquema('azulejo', '0 0 320 242', None,
        n=[[24, 190], [40, 40], [24, 146], [160, 156], [290, 98], [130, 210], [276, 232]],
        a=[[44, 190], [58, 50], [44, 146], [160, 132], [290, 82], [130, 190], [276, 214]],
        b=R(0, 0, 320, 242, 'cal', False) + R(0, 236, 320, 6, 'piso', False),
        p={
            'cercadura': R(56, 22, 180, 108, 'azul') + R(64, 30, 164, 92, 'cal', False) + T('M60 26h172v100H60z', 'cal', 1.2) + T(''.join(f'M{x} 24l4 4-4 4' for x in range(62, 230, 8)), 'cal', .8),
            'figura-avulsa': ''.join(R(266 + 18 * (k % 2), 24 + 18 * (k // 2), 16, 16, 'cal', True) + C(274 + 18 * (k % 2), 32 + 18 * (k // 2), 3.4, 'azul', False) for k in range(6)),
            'cartela': P('M128 116h64q6 6 0 12h-64q-6 -6 0 -12Z', 'cal', True) + T('M138 120h44M144 124h32', 'azul', .8),
            'silhar': R(0, 150, 248, 86, 'cal', True),
            'azulejo-padrao': _azp + R(4, 154, 240, 80, 'url(#pazpd)', False),
            'barra': R(0, 140, 248, 10, 'ouro', True) + T(''.join(f'M{x} 141v8' for x in range(8, 248, 8)), 'azul', 1.4),
            'registo': R(256, 176, 44, 52, 'gra') + R(260, 180, 36, 44, 'cal', False) + T('M260 191h36M260 202h36M260 213h36M272 180v44M284 180v44', 'azul', .4) + E(278, 204, 6, 13, 'azul', False) + C(278, 190, 4, 'azul', False) + C(278, 190, 7, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1.2"'),
        },
        f=R(60, 26, 172, 100, 'cal', False, 'opacity=".001"') + P('M80 110q20 -40 40 -20t40 -10t30 20t26 10', 'none', False, 'stroke="var(--m-azul)" stroke-width="2"') + C(110, 60, 10, 'azul', False, 'opacity=".55"')
          + E(170, 78, 10, 20, 'azul', False, 'opacity=".7"') + C(170, 54, 6, 'azul', False, 'opacity=".7"') + P('M196 106l8 -24 8 24Z M206 108l6 -18 6 18Z', 'azul', False, 'opacity=".6"'))

# ---------- farol (6)
esquema('farol', '0 0 240 292', 270,
        n=[[150, 22], [64, 66], [176, 70], [176, 104], [60, 190], [210, 196]],
        a=[[128, 32], [94, 76], [128, 78], [150, 104], [100, 190], [196, 222]],
        h=[34, 270, 9],
        b=P('M0 270Q60 254 120 262T240 266V292H0Z', 'gra2'),
        p={
            'torre-farol': P('M98 270L104 110H136L142 270Z', 'cal') + P('M100 230L101 206H139L140 230Z M102 170L103 146H137L138 170Z', 'verm', False) + R(114, 240, 12, 30, 'mad') + T('M98 270L104 110H136L142 270', 'ink', 1.1),
            'varandim': R(94, 104, 52, 6, 'gra') + T('M94 104v-10h52v10' + ''.join(f'M{x} 94v10' for x in range(98, 146, 5)), 'ferro', 1),
            'lanterna': R(104, 62, 32, 34, 'agua', True, 'fill-opacity=".45"') + T('M112 62v34M120 62v34M128 62v34', 'ferro', 1),
            'optica': E(120, 79, 9, 13, 'ouro', True, 'fill-opacity=".85"') + T('M114 72h12M113 79h14M114 86h12', 'bronze', 1) + T('M136 76l26 -6M136 82l26 6', 'ouro', 1.4, 'opacity=".7"'),
            'cupula': P('M100 62Q120 30 140 62Z', 'verm') + C(120, 38, 3.6, 'gra') + T('M120 34v-10', 'ferro', 1.4),
            'casa-faroleiro': R(156, 230, 70, 40, 'cal') + P('M152 232L191 210L230 232Z', 'telha') + janela(168, 240, 12, 14, 2) + R(198, 242, 14, 28, 'mad'),
        })

# ---------- moinho de água (6): azenha cortada
esquema('moinho-agua', '0 0 320 242', 210,
        n=[[30, 196], [70, 72], [96, 222], [228, 220], [300, 172], [300, 112]],
        a=[[44, 186], [80, 92], [118, 202], [228, 196], [286, 156], [282, 124]],
        h=[180, 210, 14],
        b=R(0, 196, 320, 46, 'agua', False) + ondas(0, 320, 214) + ondas(6, 314, 230) + R(176, 92, 136, 118, 'gra') + R(184, 100, 120, 102, 'piso', False) + P('M172 94L244 62L316 94Z', 'telha') + R(184, 150, 120, 5, 'mad'),
        p={
            'acude': P('M0 168L60 176L70 200L0 200Z', 'gra') + T('M10 176l10 6M30 180l12 4M50 184l8 6', 'gra2', 1) + T('M4 166q30 -2 60 8', 'agua', 2),
            'levada': P('M40 100H130V112H40Z', 'gra') + R(40, 102, 92, 6, 'agua', False) + T('M130 106q10 4 12 20', 'agua', 3),
            'roda-de-agua': C(150, 168, 40, 'none', False, 'stroke="var(--m-mad)" stroke-width="5"') + T(''.join(f'M150 168L{150 + 40 * math.cos(math.radians(a)):.1f} {168 + 40 * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 30)), 'mad', 2)
                            + ''.join(R(150 + 40 * math.cos(math.radians(a)) - 4, 168 + 40 * math.sin(math.radians(a)) - 4, 8, 8, 'mad', False) for a in range(0, 360, 30)) + C(150, 168, 6, 'ferro', False),
            'carreto': T('M150 168H228', 'ferro', 3) + C(228, 168, 14, 'mad') + T(''.join(f'M{228 + 14 * math.cos(math.radians(a)):.1f} {168 + 14 * math.sin(math.radians(a)):.1f}l{3 * math.cos(math.radians(a)):.1f} {3 * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 30)), 'mad', 2.4) + T('M242 168H270V150', 'ferro', 3),
            'mo': E(270, 146, 26, 5, 'gra') + E(270, 139, 26, 5, 'gra') + R(244, 139, 52, 7, 'gra', False),
            'tremonha': P('M254 106h32l-11 22h-10Z', 'mad') + P('M258 108h24l-2 5h-20Z', 'ouro', False),
        })

# ---------- muralha: porta da vila (9)
esquema('muralha', '0 0 320 262', 236,
        n=[[296, 150], [160, 250], [126, 176], [196, 132], [84, 144], [34, 114], [30, 70], [160, 64], [24, 214]],
        a=[[280, 160], [160, 230], [140, 186], [178, 136], [100, 150], [52, 122], [50, 86], [160, 82], [40, 222]],
        h=[300, 236, 8],
        b=R(0, 236, 320, 26, 'chao', False),
        p={
            'cerca': R(0, 96, 320, 140, 'gra') + juntas(0, 96, 320, 140, 11),
            'adarve': T('M0 100h104M216 100h104', 'cal', 2, 'stroke-dasharray="4 3"') + C(40, 92, 2.6, 'ferro', False),
            'ameias': merloes(0, 104, 96, 10, 10, 7) + merloes(216, 320, 96, 10, 10, 7),
            'cubelo': R(96, 70, 40, 166, 'gra') + R(120, 70, 16, 166, 'gra2', False, 'opacity=".45"') + merloes(96, 136, 70, 9, 8, 4) + R(184, 70, 40, 166, 'gra') + R(208, 70, 16, 166, 'gra2', False, 'opacity=".45"') + merloes(184, 224, 70, 9, 8, 4),
            'matacaes': R(136, 74, 48, 14, 'gra') + ''.join(P(f'M{x} 88l3 6 3 -6Z', 'gra2') for x in range(139, 182, 7)),
            'nicho': P('M152 140V124a8 8 0 0 1 16 0V140Z', 'vidro') + E(160, 132, 3, 6, 'cpd') + R(150, 140, 20, 3, 'gra'),
            'arco': T('M136 182A24 24 0 0 1 184 182', 'gra2', 10) + T('M136 182A24 24 0 0 1 184 182', 'cal', 10, 'stroke-dasharray="1.2 7" opacity=".8"'),
            'porta-vila': P('M141 236V182a19 19 0 0 1 38 0V236Z', 'mad') + T('M160 163v73M150 180v56M170 180v56', 'ferro', .7),
            'barbaca': R(0, 206, 80, 30, 'gra2') + merloes(0, 80, 206, 7, 7, 5, 'gra2'),
        })

# ---------- sé (10): planta de uma catedral com deambulatório
_seW = R(70, 150, 130, 140, 'poche', False) + R(40, 104, 190, 50, 'poche', False) + R(96, 54, 78, 54, 'poche', False) + C(135, 54, 52, 'poche', False) + R(56, 266, 36, 36, 'poche', False) + R(178, 266, 36, 36, 'poche', False)
_seP = R(78, 156, 114, 130, 'piso', False) + R(48, 112, 174, 34, 'piso', False) + R(104, 62, 62, 52, 'piso', False) + C(135, 54, 44, 'piso', False) + R(64, 274, 20, 20, 'piso', False) + R(186, 274, 20, 20, 'piso', False) + R(126, 284, 18, 8, 'piso', False)
esquema('se', '0 0 300 322', None,
        n=[[36, 296], [135, 232], [96, 196], [26, 128], [154, 98], [196, 54], [135, 10], [135, 78], [262, 222], [262, 150]],
        a=[[60, 286], None, None, [48, 128], [146, 98], [176, 52], [135, 26], None, None, [246, 156]],
        b=R(0, 0, 300, 322, 'chao', False, 'opacity=".4"') + _seW + _seP,
        p={
            'torre-sineira': R(64, 274, 20, 20, 'gra') + R(186, 274, 20, 20, 'gra') + T('M68 278l12 12M80 278l-12 12M190 278l12 12M202 278l-12 12', 'gra2', 1),
            'nave': R(116, 156, 38, 130, 'cal', False, 'opacity=".9"'),
            'naves-laterais': R(78, 156, 34, 130, 'cpd', False, 'opacity=".55"') + R(158, 156, 34, 130, 'cpd', False, 'opacity=".55"') + ''.join(R(x - 3, y - 3, 6, 6, 'poche', False) for x in (114, 156) for y in range(176, 280, 20)),
            'transepto': R(48, 112, 174, 34, 'cpd', False, 'opacity=".45"'),
            'capela-mor': R(116, 66, 38, 46, 'ouro', False, 'opacity=".35"'),
            'deambulatorio': P('M104 112V62A31 31 0 0 1 166 62V112H156V64A21 21 0 0 0 114 64V112Z', 'agua', False, 'opacity=".35"'),
            'absidiolo': ''.join(C(135 + 50 * math.cos(math.radians(a)), 54 + 50 * math.sin(math.radians(a)), 10, 'ouro', False, 'opacity=".45"') for a in (210, 270, 330)),
            'catedra': R(129, 70, 12, 10, 'mad') + R(127, 66, 16, 4, 'mad'),
            'claustro': R(222, 176, 70, 70, 'verde', False, 'opacity=".55"') + T('M228 182h58v58h-58z', 'gra2', 1.2, 'stroke-dasharray="2 4"') + T('M257 176v70M222 211h70', 'terra', 3),
            'sala-capitulo': R(226, 126, 44, 40, 'azul', False, 'opacity=".25"') + T('M234 136h28M234 156h28', 'mad', 1.6),
        },
        f=T('M222 176h70v70h-70zM226 126h44v40h-44z', 'poche', 3) + T('M140 304v-10M135 300l5 -6 5 6', 'verm', 1.4) + TX(20, 18, 'N', 9, 'var(--ink)') + P('M20 22l5 14h-10z', 'ink', False, 'fill="var(--ink)"'))

# ---------- via romana (6)
esquema('via', '0 0 320 232', 120,
        n=[[300, 222], [140, 186], [40, 196], [288, 150], [288, 108], [40, 40]],
        a=[[230, 210], [150, 168], [64, 196], [270, 160], [266, 120], [56, 82]],
        b=P('M0 120Q160 110 320 120V232H0Z', 'verde', False, 'opacity=".45"'),
        p={
            'via-romana': P('M150 120H170L330 232H-10Z', 'terra', False, 'opacity=".5"') + T('M160 120V100', 'terra', 3, 'opacity=".5"'),
            'lajeado': P('M152 122H168L300 230H20Z', 'gra') + T(''.join(f'M{160 - (y - 122) * 1.29:.1f} {y}H{160 + (y - 122) * 1.29:.1f}' for y in (130, 140, 152, 166, 182, 200, 220)) + 'M160 122V230M110 230L156 122M210 230L164 122', 'gra2', .8),
            'guias': T('M152 122L20 230M168 122L300 230', 'gra2', 5),
            'miliario': R(256, 120, 28, 70, 'gra', True, 'rx="12"') + E(270, 120, 14, 5, 'gra'),
            'epigrafe': T('M262 132h16M261 140h18M262 148h16M263 156h14', 'poche', 1.6),
            'mansio': R(40, 84, 40, 22, 'cal') + P('M36 86L60 72L84 86Z', 'telha') + R(54, 94, 8, 12, 'mad', False) + R(84, 94, 20, 12, 'cal') + T('M84 88h20', 'telha', 3),
        })

# ---------- necrópole (6): sepulturas escavadas na rocha, vistas de cima
esquema('necropole', '0 0 320 226', None,
        n=[[30, 56], [176, 168], [124, 92], [70, 112], [112, 70], [260, 188]],
        a=[[54, 70], [168, 150], [134, 112], [94, 112], [126, 86], [250, 170]],
        b=R(0, 0, 320, 226, 'verde', False, 'opacity=".35"') + erva(0, 320, 220, 13),
        p={
            'necropole': P('M30 90Q60 40 160 50Q280 40 300 110Q300 190 180 200Q60 200 30 150Z', 'gra') + T('M60 100q30 -10 60 0M200 170q30 -6 60 0M240 70q20 10 30 30', 'gra2', 1),
            'sepulturas-rocha': ''.join(P(f'M{x} {y}h48l-4 14h-40Z', 'poche', False, 'opacity=".75"') for x, y in ((150, 130), (200, 100), (210, 140))),
            'antropomorfica': P('M96 112a10 10 0 0 1 16 -6h48a6 6 0 0 1 0 22h-48a10 10 0 0 1 -16 -6Z', 'poche', False, 'opacity=".8"'),
            'lugar-cabeca': C(102, 117, 8, 'verm', False, 'opacity=".55"'),
            'rebaixe': P('M90 117a14 14 0 0 1 22 -12h50a10 10 0 0 1 0 28h-50a14 14 0 0 1 -22 -12Z', 'none', False, 'stroke="var(--m-cpd)" stroke-width="3" stroke-dasharray="4 2"'),
            'tampa': P('M228 170h56l-4 22h-50Z', 'gra2') + T('M236 178h40', 'gra', 1),
        })

# ---------- alminhas (5)
esquema('alminhas', '0 0 220 286', 270,
        n=[[182, 212], [36, 140], [36, 196], [150, 262], [200, 96]],
        a=[[154, 206], [74, 140], [80, 192], [124, 254], [180, 110]],
        h=[20, 270, 30],
        b='',
        p={
            'nicho': P('M66 270V96L110 70L154 96V270Z', 'gra') + juntas(66, 100, 88, 170, 14) + P('M60 98L110 64L160 98Z', 'telha') + cruz(110, 64, 12),
            'painel-almas': R(78, 108, 64, 100, 'cal') + E(110, 126, 10, 12, 'azul') + C(110, 112, 5, 'cpd') + C(110, 108, 9, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1.4"'),
            'purgatorio': P('M78 208V170q8 -12 12 0q6 -14 10 0q6 -14 10 0q6 -14 10 0q6 -14 10 0q6 -12 12 0V208Z', 'verm') + T('M86 186q4 -10 8 0M104 184q4 -10 8 0M122 186q4 -10 8 0', 'ouro', 1.6)
                          + ''.join(C(x, 178, 3, 'cpd') for x in (92, 110, 128)),
            'caixa-esmolas': R(96, 230, 28, 22, 'mad') + R(104, 236, 12, 2, 'poche', False),
            'lampadario': T('M154 104h20v8', 'ferro', 1.4) + P('M168 112h12l-2 10h-8Z', 'ouro') + C(174, 124, 2, 'verm', False),
        })

# ---------- espigueiro (5)
esquema('espigueiro', '0 0 320 248', 214,
        n=[[52, 196], [124, 160], [190, 122], [40, 40], [160, 236]],
        a=[[72, 196], [124, 146], [190, 140], [60, 62], [160, 222]],
        h=[300, 214, 16],
        b='',
        p={
            'eira': P('M10 214H310V248H10Z', 'gra') + lajes(10, 310, 214, 248, 26),
            'pe-espigueiro': ''.join(R(x, 152, 12, 62, 'gra') for x in (66, 130, 194, 258)),
            'mesa-espigueiro': ''.join(R(x - 8, 144, 28, 8, 'gra2') for x in (66, 130, 194, 258)),
            'fresta': P('M52 144V80H286V144Z', 'gra') + T(''.join(f'M{x} 84v56' for x in range(62, 282, 10)), 'poche', 2.4) + P('M46 82L60 64H278L292 82Z', 'telha'),
            'remate': cruz(60, 64, 18) + pinaculo(278, 64, 16, 8),
        })

# ---------- pombal (5)
esquema('pombal', '0 0 300 242', 210,
        n=[[262, 60], [150, 46], [214, 104], [120, 150], [244, 186]],
        a=[[262, 76], [150, 72], [200, 92], [140, 150], [224, 178]],
        h=[30, 210, 16],
        b='',
        p={
            'ferradura': R(232, 20, 60, 50, 'cal', True, 'rx="4"') + P('M250 60V40a12 12 0 0 1 24 0V60', 'none', False, 'stroke="var(--m-poche)" stroke-width="5"') + TX(262, 30, 'planta', 6.4),
            'meia-agua': P('M62 92L238 92L230 84H70Z', 'telha') + P('M70 84L150 70L230 84Z', 'telha', True, 'opacity=".75"'),
            'cal': R(66, 92, 168, 118, 'cal'),
            'poiso': R(62, 92, 176, 6, 'gra') + R(62, 150, 176, 4, 'gra') + T('M90 88l4 -6 4 6M180 88l4 -6 4 6', 'ink', 1),
            'ninho': R(96, 112, 76, 70, 'poche', False, 'opacity=".75"') + T(''.join(f'M{x} {y}h6' for y in range(122, 180, 10) for x in range(102, 168, 12)), 'terra', 3),
        })

# ---------- janela manuelina (7)
esquema('manuelina', '0 0 260 300', None,
        n=[[60, 168], [130, 76], [40, 252], [36, 58], [224, 108], [182, 74], [170, 26]],
        a=[[82, 168], None, [70, 240], [62, 66], [204, 116], [152, 76], [140, 32]],
        b=R(0, 0, 260, 300, 'cal', False) + juntas(0, 0, 260, 300, 20, 'gra') + R(80, 110, 100, 150, 'vidro', False) + T('M130 110v150M80 180h100', 'gra2', 2),
        p={
            'cordame': P('M84 262V128Q84 102 130 96Q176 102 176 128V262', 'none', False, 'stroke="var(--m-gra)" stroke-width="12"') + P('M84 262V128Q84 102 130 96Q176 102 176 128V262', 'none', False, 'stroke="var(--m-gra2)" stroke-width="12" stroke-dasharray="3 5" opacity=".8"'),
            'no-manuelino': C(130, 96, 8, 'gra') + T('M122 92q8 10 16 0M122 100q8 -10 16 0', 'gra2', 1.4),
            'troncos': P('M70 270q6 -20 14 -8q4 -14 12 -2V280H70Z M190 270q-6 -20 -14 -8q-4 -14 -12 -2V280H190Z', 'gra') + T('M74 266l-8 -6M186 266l8 -6', 'verde', 2),
            'esfera': C(62, 82, 13, 'none', False, 'stroke="var(--m-gra2)" stroke-width="2"') + E(62, 82, 13, 5, 'none', False, 'stroke="var(--m-gra2)" stroke-width="1.6"') + T('M53 74l18 16M62 69v26', 'gra2', 1.4),
            'cruz-cristo': P('M198 106h8v-8h8v8h8v8h-8v8h-8v-8h-8Z', 'verm') + P('M204 108h4v-4h4v4h4v4h-4v4h-4v-4h-4Z', 'cal', False),
            'brasao': P(escudo_pt(130, 56, 22, 28), 'cal') + P(escudo_pt(130, 60, 14, 20), 'azul', False, 'opacity=".55"'),
            'pinaculo': pinaculo(84, 112, 34, 12) + pinaculo(176, 112, 34, 12) + pinaculo(130, 50, 22, 8),
        })

# ---------- portal românico (6)
esquema('romanico', '0 0 280 282', 270,
        n=[[140, 70], [162, 142], [40, 158], [40, 226], [118, 214], [36, 76]],
        a=[[140, 92], [150, 158], [70, 158], [70, 226], [110, 228], [62, 66]],
        h=[256, 270, 22],
        b=R(0, 50, 280, 220, 'gra') + juntas(0, 50, 280, 220, 13),
        p={
            'cachorro': R(0, 42, 280, 8, 'gra2') + ''.join(P(f'M{x} 50h10v10q-5 6 -10 0Z', 'gra2') for x in range(14, 270, 28)),
            'arquivolta': ''.join(T(f'M{140 - r} 172A{r} {r} 0 0 1 {140 + r} 172', 'gra2' if k % 2 else 'cpd', 12) for k, r in enumerate((80, 68, 56))) + T('M60 172A80 80 0 0 1 220 172', 'gra2', 2, 'stroke-dasharray="4 4"'),
            'timpano': P('M90 172A50 50 0 0 1 190 172Z', 'cpd') + cruz(140, 164, 26, 'gra2', 3),
            'capitel': ''.join(P(f'M{x - 8} 164h16l-3 8h-10Z', 'cpd') for x in (64, 82, 198, 216)),
            'colunelo': ''.join(R(x - 4, 172, 8, 98, 'cpd') for x in (64, 82, 198, 216)),
            'ombreira': R(90, 172, 12, 98, 'gra2') + R(178, 172, 12, 98, 'gra2') + R(102, 172, 76, 98, 'mad'),
        })

# ---------- coreto (6)
esquema('coreto', '0 0 280 262', 240,
        n=[[250, 214], [96, 176], [44, 130], [140, 56], [170, 12], [140, 252]],
        a=[[226, 214], [110, 190], [64, 136], None, [148, 18], [140, 238]],
        h=[260, 240, 20],
        b='',
        p={
            'embasamento': P('M50 240V200H230V240Z', 'gra') + juntas(50, 200, 180, 40, 13),
            'gradeamento': R(54, 182, 172, 4, 'ferro', False) + T(''.join(f'M{x} 186v14' for x in range(58, 224, 6)), 'ferro', 1.2),
            'coluna': ''.join(R(x - 2, 90, 4, 92, 'ferro', False) for x in (60, 106, 174, 220)) + ''.join(P(f'M{x - 6} 96q6 -8 12 0', 'none', False, 'stroke="var(--m-ferro)" stroke-width="1.2"') for x in (60, 106, 174, 220)),
            'cobertura': P('M40 92L140 30L240 92Z', 'agua', True, 'fill-opacity=".9"') + T('M40 92' + ''.join(f'q5 6 10 0' for _ in range(20)), 'ferro', 1.2) + T('M140 30L90 92M140 30L190 92', 'ferro', .8),
            'cata-vento': T('M140 30V8', 'ferro', 1.6) + P('M140 10l12 4-12 4Z', 'ferro', False) + C(140, 30, 3, 'ouro', False),
            'escadaria': R(120, 230, 40, 10, 'gra2') + R(124, 220, 32, 10, 'gra2') + R(128, 210, 24, 10, 'gra2'),
        })



# ================================================================ LOTE 5
# ---------- estação (7)
esquema('estacao', '0 0 320 248', 206,
        n=[[150, 196], [212, 98], [168, 168], [60, 140], [262, 70], [40, 232], [292, 20]],
        a=[[150, 182], [200, 110], [160, 152], [78, 146], [244, 80], None, [276, 34]],
        h=[100, 190, 11],
        b=R(0, 206, 320, 42, 'gra2', False, 'opacity=".5"'),
        p={
            'cais': R(0, 190, 260, 16, 'gra') + T('M0 190h260', 'cal', 2, 'stroke-dasharray="6 4"'),
            'pala': P('M10 112H250L240 124H20Z', 'ferro', True, 'fill-opacity=".85"') + T(''.join(f'M{x} 124v66' for x in (30, 90, 150, 210, 240)), 'ferro', 2) + T('M20 124' + ''.join('q5 5 10 0' for _ in range(22)), 'ferro', 1),
            'bilheteira': R(150, 136, 26, 24, 'vidro', False, 'stroke="var(--m-mad)" stroke-width="2"') + R(150, 158, 26, 4, 'mad') + TX(163, 132, 'bilhetes', 6, 'var(--ink)'),
            'azulejo': R(40, 128, 40, 56, 'cal', True) + R(44, 132, 32, 48, 'azul', False, 'opacity=".55"') + R(196, 128, 40, 56, 'cal', True) + R(200, 132, 32, 48, 'azul', False, 'opacity=".55"') + T('M48 160q12 -14 24 0M204 160q12 -14 24 0', 'cal', 1.4),
            'relogio': T('M252 112v-26', 'ferro', 1.4) + C(252, 80, 9, 'cal', True, 'stroke="var(--m-ferro)" stroke-width="2"') + T('M252 80v-6M252 80l4 2', 'ferro', 1.2),
            'carris': T('M0 220h320M0 236h320', 'ferro', 2.4) + T(''.join(f'M{x} 216v24' for x in range(6, 320, 14)), 'mad', 3, 'opacity=".7"'),
            'caixa-agua': R(282, 70, 4, 136, 'ferro', False) + R(300, 70, 4, 136, 'ferro', False) + R(272, 36, 40, 34, 'ferro', True, 'fill-opacity=".8"') + T('M286 120l14 30M300 120l-14 30', 'ferro', 1),
        },
        f='')
ESQ['estacao']['b'] = R(20, 100, 236, 90, 'cal') + telhas(14, 262, 82, 18) + cantaria(20, 100, 6, 90) + cantaria(250, 100, 6, 90) + R(0, 206, 320, 42, 'gra2', False, 'opacity=".5"') + P(arcoporta(100, 140, 22, 50), 'mad')

# ---------- tribunal (7)
esquema('tribunal', '0 0 340 260', 238,
        n=[[130, 22], [64, 68], [40, 150], [30, 248], [312, 80], [312, 214], [312, 136]],
        a=[[108, 34], [80, 82], [56, 152], [56, 234], [296, 96], [290, 196], [290, 136]],
        h=[20, 238, 10],
        b=R(56, 100, 156, 120, 'cal') + R(56, 100, 156, 120, 'gra', False, 'opacity=".25"') + P(arcoporta(122, 150, 24, 70), 'mad'),
        p={
            'justica': R(126, 50, 16, 8, 'gra') + E(134, 40, 5, 10, 'cpd') + C(134, 28, 3.4, 'cpd') + T('M124 34h20M124 34l-3 6h6zM144 34l-3 6h6z', 'bronze', 1) + T('M134 42v-18', 'bronze', .8),
            'frontao': P('M48 96L134 58L220 96Z', 'gra') + P('M64 92L134 66L204 92Z', 'cal'),
            'coluna': ''.join(R(x - 6, 104, 12, 116, 'gra') + R(x - 8, 98, 16, 6, 'gra') + R(x - 8, 220, 16, 4, 'gra') for x in (72, 104, 164, 196)),
            'escadaria': R(44, 224, 180, 7, 'gra2') + R(36, 231, 196, 7, 'gra2'),
            'sala-audiencias': R(240, 70, 92, 168, 'cpd', False, 'opacity=".45"') + R(240, 70, 92, 168, 'none', False, 'stroke="var(--ink)" stroke-dasharray="3 2"') + TX(286, 64, 'por dentro', 7),
            'teia': R(244, 186, 84, 4, 'mad') + T(''.join(f'M{x} 190v18' for x in range(248, 328, 6)), 'mad', 1.6) + R(244, 208, 84, 3, 'mad'),
            'estrado': R(250, 128, 72, 30, 'mad') + R(244, 120, 84, 8, 'mad') + ''.join(C(x, 112, 4, 'ink', False, 'fill="var(--ink)"') for x in (272, 286, 300)) + P(escudo_pt(286, 80, 12, 16), 'ouro'),
        })

# ---------- teatro (7): a sala vista do palco para a boca de cena
esquema('teatro', '0 0 320 262', None,
        n=[[250, 28], [120, 110], [160, 196], [74, 210], [160, 246], [30, 64], [196, 14]],
        a=[[230, 48], None, None, [96, 210], None, [52, 76], [176, 22]],
        b=R(0, 0, 320, 262, 'verm', False, 'opacity=".25"'),
        p={
            'camarotes': ''.join(R(6, y, 46, 30, 'verm', True, 'fill-opacity=".6"') + R(268, y, 46, 30, 'verm', True, 'fill-opacity=".6"') + T(f'M6 {y + 18}h46M268 {y + 18}h46', 'ouro', 2) for y in (50, 90, 130)),
            'boca-cena': P('M54 200V60Q160 14 266 60V200H246V76Q160 38 74 76V200Z', 'ouro') + T('M74 76Q160 38 246 76', 'bronze', 1.4) + P(escudo_pt(160, 40, 14, 16), 'cal'),
            'pano-boca': P('M74 76Q160 38 246 76V176H74Z', 'verm') + T(''.join(f'M{x} {60 if 110 < x < 210 else 76}V176' for x in range(84, 244, 12)), 'telha', 1.4) + T('M74 92Q160 70 246 92', 'ouro', 2),
            'palco': P('M60 176H260L270 200H50Z', 'mad'),
            'fosso-orquestra': P('M50 200H270V214H50Z', 'poche', False, 'opacity=".8"') + ''.join(C(x, 208, 1.6, 'ouro', False) for x in range(70, 260, 18)),
            'plateia': ''.join(T(f'M{30 + k * 4} {222 + k * 10}H{290 - k * 4}', 'verm', 6) for k in range(4)),
            'lustre': T('M160 0v8', 'ouro', 1) + P('M146 10h28l-6 10h-16Z', 'ouro') + ''.join(C(x, 22, 1.6, 'cal', False) for x in (150, 156, 164, 170)),
        })

# ---------- mercado (6)
esquema('mercado', '0 0 320 248', 222,
        n=[[24, 140], [160, 14], [72, 168], [150, 210], [110, 238], [196, 86]],
        a=[[44, 140], [160, 32], [90, 176], [150, 196], [130, 226], [178, 90]],
        h=[300, 222, 11],
        b=R(20, 120, 280, 102, 'cal', False, 'opacity=".9"'),
        p={
            'estrutura-ferro': P('M14 120L160 60L306 120Z', 'agua', True, 'fill-opacity=".5"') + T('M20 120V222M300 120V222M90 92V222M230 92V222M160 64V222', 'ferro', 2.4) + T('M20 120L160 64L300 120M60 104l40 16M220 104l40 16', 'ferro', 1.4),
            'lanternim': R(130, 40, 60, 20, 'vidro', True) + P('M124 42L160 28L196 42Z', 'ferro') + T('M140 40v20M150 40v20M170 40v20M180 40v20', 'ferro', .8),
            'bancas': ''.join(R(x, 166, 50, 18, 'mad') + ''.join(C(x + 8 + 9 * k, 162, 4, ['telha', 'verde', 'ouro', 'verm', 'verde'][k], False) for k in range(5)) for x in (36, 112, 236)),
            'azulejo': R(20, 190, 280, 18, 'cal', True) + T(''.join(f'M{x} 199l5 -5 5 5 -5 5Z' for x in range(24, 296, 12)), 'azul', 1.2),
            'gradeamento': R(140, 208, 40, 14, 'cal', False) + T(''.join(f'M{x} 222v-40' for x in range(142, 180, 5)) + 'M140 182h40M140 198h40', 'ferro', 1.2),
            'relogio': C(160, 92, 12, 'cal', True, 'stroke="var(--m-ferro)" stroke-width="2.4"') + T('M160 92v-8M160 92l5 3', 'ferro', 1.4),
        })

# ---------- rocha gravada (6)
esquema('rupestre', '0 0 320 232', None,
        n=[[24, 92], [90, 76], [236, 40], [286, 196], [146, 186], [120, 128]],
        a=[[40, 106], [100, 96], [224, 66], [266, 182], [156, 166], None],
        b=R(0, 0, 320, 232, 'verde', False, 'opacity=".3"') + erva(0, 320, 228, 12),
        p={
            'painel-rocha': P('M20 140Q40 40 160 34Q290 30 306 120Q300 210 160 214Q40 214 20 140Z', 'gra') + T('M50 70q40 -20 90 -10M210 190q40 -10 70 -40', 'gra2', 1.2),
            'picotado': T('M84 100q10 -14 24 -10q14 -2 20 6l6 -8M94 106v14M120 106v14', 'poche', 2.4, 'stroke-dasharray="1 2.4"'),
            'inciso': T('M210 76q10 -12 26 -8q14 0 18 8M218 80v16M244 80v16M254 76l8 -10', 'poche', .9),
            'covinhas': ''.join(C(x, y, 3.2, 'poche', False, 'opacity=".75"') for x, y in ((250, 176), (262, 168), (270, 182), (256, 190), (280, 170))),
            'sobreposicao': T('M126 168q14 -10 30 -6q12 2 16 10M134 172v12M162 172v12', 'poche', 1.6) + T('M138 158l22 22M160 158l-22 22', 'verm', 1.2, 'opacity=".7"'),
            'figura-animal': P('M98 132q18 -12 40 -6q14 2 18 10q-4 6 -10 6h-38q-8 -2 -10 -10Z', 'poche', False, 'opacity=".75"') + T('M106 140v14M140 140v14M154 128l10 -12M150 126q6 -10 14 -10', 'poche', 2),
        })

# ---------- santuário de escadório (8)
esquema('santuario', '0 0 300 300', 286,
        n=[[206, 170], [64, 196], [40, 124], [176, 270], [60, 90], [86, 40], [22, 30], [276, 76]],
        a=[[180, 176], [92, 196], [72, 132], [152, 258], [90, 98], [110, 54], [36, 46], [258, 86]],
        b=P('M0 286L120 100H300V286Z', 'verde', False, 'opacity=".4"'),
        p={
            'terreiro': R(80, 96, 140, 14, 'terra'),
            'escadorio': ''.join(P(f'M{150 - w / 2} {y}h{w}v6h-{w}Z', 'gra', True) for w, y in ((60, 110), (64, 128), (68, 146), (72, 164), (76, 182), (80, 200), (84, 218), (88, 236), (92, 254), (96, 272)))
                         + T('M150 110V280', 'gra2', .8, 'stroke-dasharray="2 2"'),
            'patamar': R(92, 190, 116, 8, 'cal', True) + R(88, 244, 124, 8, 'cal', True),
            'via-sacra': ''.join(R(x, y, 16, 14, 'cal') + P(f'M{x - 2} {y}l10 -7 10 7Z', 'telha') for x, y in ((64, 130), (64, 182), (220, 130), (220, 182))),
            'chafariz': R(140, 252, 20, 12, 'gra') + E(150, 264, 18, 4, 'gra') + T('M150 252q2 6 0 10', 'agua', 1.6),
            'torre-sineira': ''.join(R(x, 44, 18, 52, 'cal') + P(f'M{x - 2} 44l11 -14 11 14Z', 'telha') + P(vao(x + 5, x + 13, 54, 64), 'vidro', False) for x in (112, 170)) + R(130, 58, 40, 38, 'cal') + P('M126 60L150 40L174 60Z', 'telha') + cruz(150, 40, 10),
            'casa-romeiros': R(10, 64, 50, 32, 'cal') + P('M6 66L35 50L64 66Z', 'telha') + ''.join(R(x, 74, 6, 8, 'vidro', False) for x in (18, 30, 42)),
            'ex-voto': R(246, 30, 46, 50, 'cal', True, 'rx="3"') + R(250, 34, 38, 34, 'agua', False, 'opacity=".45"') + C(262, 50, 5, 'azul', False) + R(274, 52, 10, 12, 'mad', False) + T('M252 72h34M252 76h24', 'ink', .6),
        })

# ---------- monumento comemorativo (6)
esquema('estatua', '0 0 260 322', 300,
        n=[[170, 40], [28, 228], [196, 238], [196, 176], [130, 252], [236, 290]],
        a=[[146, 52], [56, 236], [168, 238], [156, 176], [130, 236], [214, 294]],
        h=[18, 300, 20],
        b='',
        p={
            'pedestal': P('M90 280V140H170V280Z', 'gra') + R(80, 130, 100, 10, 'gra') + R(78, 280, 104, 10, 'gra') + R(70, 290, 120, 10, 'gra2'),
            'estatua': P('M118 130L122 70Q130 60 138 70L142 130Z', 'bronze') + C(130, 54, 8, 'bronze') + T('M122 80L104 60', 'bronze', 5) + T('M138 84l12 18', 'bronze', 5),
            'alegoria': P('M50 280q4 -40 20 -44q14 0 18 20l2 24Z', 'bronze') + C(68, 228, 6, 'bronze') + T('M78 240l14 -14', 'bronze', 3),
            'baixo-relevo': R(100, 150, 60, 50, 'gra2') + P('M108 194q8 -24 16 -10q8 -18 16 -4q8 -10 12 14Z', 'gra') + C(116, 176, 3, 'gra', False) + C(138, 172, 3, 'gra', False),
            'epigrafe': T('M106 222h48M112 232h36M110 242h40', 'poche', 1.8),
            'gradeamento': T('M40 300H220' + ''.join(f'M{x} 300v-18' for x in range(44, 220, 8)) + 'M40 286H220', 'ferro', 1.2),
        })

# ---------- barragem (7)
esquema('barragem', '0 0 320 248', None,
        n=[[160, 20], [184, 150], [82, 62], [300, 110], [184, 100], [210, 232], [56, 136]],
        a=[[160, 40], None, [100, 74], [284, 124], [170, 108], [196, 218], [72, 150]],
        b=R(0, 0, 320, 248, 'ceu1', False) + P('M0 70L40 60V248H0Z M320 70L280 60V248H320Z', 'gra2'),
        p={
            'albufeira': R(0, 34, 320, 40, 'agua') + ondas(0, 320, 50),
            'paredao': P('M40 74Q160 90 280 74L250 220H70Z', 'gra') + T('M60 120Q160 132 260 120M66 170Q160 180 254 170', 'gra2', 1),
            'coroamento': P('M36 68Q160 84 284 68V76Q160 92 36 76Z', 'cal') + T('M40 68Q160 84 280 68', 'ferro', 1),
            'descarregador': P('M262 76L284 76L300 200L272 200Z', 'cal') + T('M268 80q10 50 18 116M276 80q10 50 18 116', 'agua', 2),
            'comporta': R(170, 92, 28, 18, 'ferro') + T('M178 92v18M190 92v18', 'gra', 1),
            'central': R(170, 210, 56, 28, 'cal') + P('M166 212L198 198L230 212Z', 'telha') + R(184, 222, 12, 16, 'mad') + T('M150 238q20 -6 50 0', 'agua', 2),
            'escada-peixe': ''.join(R(48 + k * 6, 110 + k * 14, 18, 10, 'agua', True) for k in range(6)),
        })

# ---------- correios (6)
esquema('correios', '0 0 330 252', 228,
        n=[[160, 98], [306, 152], [86, 214], [222, 214], [28, 30], [186, 30]],
        a=[[160, 112], [296, 170], [100, 196], [222, 196], None, [168, 48]],
        h=[260, 228, 12],
        b=R(60, 70, 200, 158, 'cal') + telhas(56, 264, 56, 14) + cantaria(60, 70, 6, 158) + cantaria(254, 70, 6, 158),
        p={
            'letreiro': R(110, 104, 100, 16, 'verm') + TX(160, 115.5, 'CORREIOS', 9, 'var(--m-cal)'),
            'marco-correio': R(290, 170, 18, 58, 'verm', True, 'rx="4"') + E(299, 170, 11, 5, 'verm') + R(294, 184, 10, 2, 'poche', False) + C(299, 200, 3, 'ouro', False),
            'balcao': R(72, 160, 80, 60, 'piso', False, 'stroke="var(--ink)" stroke-dasharray="3 2"') + R(76, 194, 72, 22, 'mad') + R(76, 190, 72, 4, 'gra') + C(110, 180, 4, 'ink', False, 'fill="var(--ink)"'),
            'apartados': R(176, 160, 76, 60, 'piso', False, 'stroke="var(--ink)" stroke-dasharray="3 2"') + ''.join(R(184 + 12 * i, 168 + 12 * j, 10, 10, 'bronze', True) for i in range(5) for j in range(4)),
            'telegrafo': T('M20 228V20M10 30h20M10 40h20', 'mad', 2.4) + T('M30 30Q60 40 64 74M30 40Q60 50 62 80', 'ferro', .8) + ''.join(C(x, y, 1.6, 'cal', True) for x in (12, 28) for y in (30, 40)),
            'relogio': C(160, 50, 13, 'cal', True, 'stroke="var(--m-gra)" stroke-width="3"') + T('M160 50v-8M160 50l5 3', 'ferro', 1.4),
        })

# ---------- termas (6)
esquema('termas', '0 0 340 262', 238,
        n=[[46, 222], [90, 134], [30, 70], [236, 22], [180, 170], [262, 204]],
        a=[[62, 214], [96, 152], [50, 92], [236, 44], None, [252, 188]],
        h=[140, 238, 9],
        b='',
        p={
            'parque-termal': R(0, 196, 340, 42, 'verde', False, 'opacity=".45"') + arvore(150, 200, 14) + arvore(200, 196, 12) + arvore(320, 200, 12) + T('M0 230q170 -10 340 0', 'terra', 4, 'opacity=".6"'),
            'nascente': P('M20 238V206a26 26 0 0 1 52 0V238Z', 'gra') + P('M30 238V210a16 16 0 0 1 32 0V238Z', 'poche', False) + R(34, 224, 24, 14, 'agua', False) + T('M46 212v10', 'agua', 2),
            'buvete': P('M70 160L96 140L122 160Z', 'ferro') + R(74, 160, 4, 40, 'ferro', False) + R(114, 160, 4, 40, 'ferro', False) + E(96, 196, 16, 5, 'gra') + R(92, 178, 8, 18, 'gra'),
            'balneario-termal': R(10, 92, 80, 40, 'cal') + P('M6 94L50 76L94 94Z', 'telha') + ''.join(P(vao(x, x + 10, 104, 120), 'vidro', False) for x in (18, 36, 54, 72)),
            'grande-hotel': R(170, 40, 150, 120, 'cal') + R(166, 34, 158, 6, 'gra') + P('M166 34L245 14L324 34Z', 'telha') + ''.join(janela(x, y, 12, 16, 2) for x in range(182, 312, 22) for y in (52, 82, 112)) + R(234, 136, 22, 24, 'mad'),
            'coreto': P('M236 176L262 160L288 176Z', 'ferro') + R(240, 176, 2, 22, 'ferro', False) + R(282, 176, 2, 22, 'ferro', False) + R(236, 198, 52, 8, 'gra'),
        })

# ---------- túmulo (6): túmulo gótico num arcossólio
esquema('tumulo', '0 0 320 262', None,
        n=[[160, 22], [160, 248], [150, 98], [286, 132], [94, 228], [244, 216]],
        a=[[160, 40], [160, 232], [150, 120], [262, 140], [110, 214], [230, 206]],
        b=R(0, 0, 320, 262, 'cal', False) + juntas(0, 0, 320, 262, 18, 'gra') + R(0, 250, 320, 12, 'piso', False),
        p={
            'arcossolio': P('M40 250V120A120 90 0 0 1 280 120V250H262V122A102 76 0 0 0 58 122V250Z', 'gra') + T('M58 122A102 76 0 0 1 262 122', 'gra2', 2, 'stroke-dasharray="6 3"'),
            'arca': R(70, 160, 180, 80, 'gra') + R(66, 152, 188, 10, 'gra2') + T('M90 170v60M230 170v60M110 176q10 -8 20 0M190 176q10 -8 20 0', 'gra2', 1.2),
            'jacente': P('M80 152q4 -18 16 -18h140q10 0 10 18Z', 'cpd') + C(92, 136, 9, 'cpd') + T('M112 142h100M150 140v-8', 'gra2', 1),
            'animal-pes': P('M236 152q-2 -14 8 -16q8 -2 10 6q6 0 6 10Z', 'cpd') + C(250, 132, 4, 'cpd'),
            'epitafio': R(100, 210, 120, 20, 'cpd', True) + T('M108 216h104M108 222h90M108 228h96', 'poche', .8),
            'brasao': P(escudo_pt(160, 172, 26, 32), 'cal') + P(escudo_pt(160, 176, 18, 24), 'verm', False, 'opacity=".6"'),
        })

# ---------- talha dourada (8)
esquema('talha', '0 0 280 322', None,
        n=[[140, 300], [36, 28], [24, 200], [86, 160], [54, 98], [140, 250], [140, 30], [208, 140]],
        a=[[140, 280], [64, 52], [46, 200], [74, 172], [74, 106], [140, 232], [140, 50], [190, 140]],
        b=R(0, 0, 280, 322, 'cal', False),
        p={
            'talha': P('M30 290V70H250V290H214V110H66V290Z', 'ouro') + T('M38 280q8 -10 16 0t16 0M210 280q8 -10 16 0t16 0M40 90q10 -8 20 0M220 90q10 -8 20 0', 'bronze', 1.2),
            'folha-ouro': C(56, 56, 22, 'ouro', True, 'stroke-dasharray="3 2"') + T('M42 48l10 4M50 62l14 -6M44 58l20 6', 'cal', 1.2, 'opacity=".8"') + TX(56, 84, 'folha de ouro', 6.4),
            'coluna-torsa': coluna_torsa(58, 120, 280, 18) + coluna_torsa(222, 120, 280, 18),
            'parras': T('M50 130q8 10 16 0M50 170q8 10 16 0M214 150q8 10 16 0', 'verde', 2) + ''.join(C(x, y, 2.4, 'verm', False) for x, y in ((58, 140), (54, 144), (62, 144), (58, 180), (222, 160), (218, 164), (226, 164))),
            'putti': ''.join(C(x, 104, 6, 'cpd') + P(f'M{x - 12} 102q6 -8 10 2M{x + 12} 102q-6 -8 -10 2', 'cal', True) for x in (78, 202)),
            'trono': ''.join(R(140 - w / 2, y, w, 9, 'ouro') for w, y in ((70, 268), (58, 259), (46, 250), (34, 241), (22, 232))) + C(140, 222, 7, 'ouro'),
            'dossel': P('M86 70Q140 30 194 70V82H86Z', 'ouro') + P('M100 82q10 10 20 0q10 10 20 0q10 10 20 0q10 10 20 0q10 10 14 0', 'verm', True),
            'sanefa': P('M70 112H210V124q-10 10 -20 0q-10 10 -20 0q-10 10 -20 0q-10 10 -20 0q-10 10 -20 0q-10 10 -20 0q-10 10 -20 0Z', 'verm') + T('M70 116h140', 'ouro', 2),
        },
        f=P('M114 220V140a26 26 0 0 1 52 0V220Z', 'mad', True, 'opacity=".55"'))

# ---------- tetos (6)
esquema('teto', '0 0 340 248', None,
        n=[[60, 112], [206, 124], [186, 98], [26, 192], [312, 118], [210, 200]],
        a=[[70, 86], [206, 146], [196, 108], [40, 176], None, [196, 186]],
        b=R(0, 0, 340, 248, 'cal', False) + TX(70, 236, 'em corte', 7) + TX(206, 236, 'visto de baixo', 7),
        p={
            'masseira': P('M10 170V120L40 60H100L130 120V170H120V124L94 72H46L20 124V170Z', 'mad') + T('M40 60v12M100 60v12M70 60v12', 'ouro', 1.4),
            'caixotoes': R(150, 60, 112, 112, 'cpd') + T(''.join(f'M{150 + 28 * k} 60v112M150 {60 + 28 * k}h112' for k in range(1, 4)), 'gra2', 3),
            'florao': ''.join(C(164 + 28 * i, 74 + 28 * j, 4, 'ouro') for i in range(4) for j in range(4)),
            'sanca': P('M10 170Q22 170 22 182V200H10Z M130 170Q118 170 118 182V200H130Z', 'gra'),
            'quadratura': R(276, 60, 58, 112, 'agua', False, 'opacity=".55"') + P('M276 60L300 90H310L334 60M276 172L300 142H310L334 172', 'none', False, 'stroke="var(--m-gra2)" stroke-width="1.2"') + R(300, 90, 10, 52, 'ceu1', False) + C(305, 116, 4, 'cal', False),
            'estuque': R(146, 180, 120, 14, 'cal', True) + T('M150 187' + ''.join('q5 -6 10 0t10 0' for _ in range(5)) + '', 'gra2', 1.2),
        })



# ================================================================ LOTE 6
# ---------- mosaico romano (6)
_ent = ''.join(f'M{x} 40q6 -6 12 0t12 0' for x in range(44, 256, 24))
esquema('mosaico', '0 0 300 262', None,
        n=[[150, 252], [184, 190], [150, 74], [22, 130], [56, 130], [90, 118]],
        a=[[150, 236], [196, 168], None, [32, 140], [52, 150], [90, 100]],
        b=R(0, 0, 300, 262, 'piso', False),
        p={
            'mosaico': R(14, 14, 272, 222, 'cal', True),
            'orla': P('M14 14h272v222H14Z M26 26h248v198H26Z', 'telha', False, 'fill-rule="evenodd"'),
            'entrancado': P('M30 30h240v190H30Z M44 44h212v162H44Z', 'ferro', False, 'fill-rule="evenodd" opacity=".85"') + T(''.join(f'M{x} 37q7 -6 14 0t14 0' for x in range(32, 262, 28)) + ''.join(f'M{x} 213q7 -6 14 0t14 0' for x in range(32, 262, 28)), 'ouro', 2.4)
                          + T(''.join(f'M37 {y}q-6 7 0 14t0 14' for y in range(46, 196, 28)) + ''.join(f'M263 {y}q-6 7 0 14t0 14' for y in range(46, 196, 28)), 'ouro', 2.4),
            'no-salomao': ''.join(R(x, y, 34, 34, 'cal', False) + T(f'M{x + 6} {y + 17}q11 -16 22 0t-22 0M{x + 17} {y + 6}q16 11 0 22t0 -22', 'azul', 2.4) for x, y in ((50, 50), (216, 50), (50, 166), (216, 166))),
            'emblema': R(104, 66, 92, 118, 'agua', True, 'fill-opacity=".45"') + P('M120 140q30 -26 60 0q-30 20 -60 0Z', 'azul') + P('M180 140l12 -10v20Z', 'azul') + C(132, 136, 2, 'cal', False) + T('M114 172q36 -10 72 0', 'azul', 1.4),
            'tesselas': C(210, 154, 20, 'cal', True, 'stroke-dasharray="3 2"') + ''.join(R(196 + 6 * i, 142 + 6 * j, 5, 5, ['telha', 'azul', 'cal', 'ouro', 'ferro'][(i * 2 + j) % 5], False) for i in range(5) for j in range(4)),
        })

# ---------- ponte de ferro (7)
_trel = ''.join(f'M{x} 96L{x + 14} 150M{x + 14} 96L{x} 150' for x in range(64, 278, 14))
esquema('ponte-ferro', '0 0 340 236', 200,
        n=[[170, 180], [120, 128], [170, 74], [52, 186], [306, 36], [24, 108], [92, 70]],
        a=[[170, 160], [130, 140], [170, 92], [72, 178], [306, 56], [34, 128], [96, 88]],
        h=[20, 92, 6],
        b=R(0, 170, 340, 66, 'agua', False) + ondas(0, 340, 190) + ondas(10, 330, 210) + P('M0 92L50 100V236H0Z M340 92L290 100V236H340Z', 'terra', False),
        p={
            'encontro': R(14, 100, 46, 136, 'gra') + juntas(14, 100, 46, 136, 12) + R(280, 100, 46, 136, 'gra') + juntas(280, 100, 46, 136, 12),
            'arco-metalico': T('M64 200Q170 40 276 200', 'ferro', 6) + T('M80 200Q170 70 260 200', 'ferro', 3),
            'trelica': T(_trel, 'ferro', 1, 'opacity=".7"') + T('M60 96h220M60 108h220', 'ferro', 2.4),
            'tabuleiro': R(14, 92, 312, 6, 'terra') + T('M14 92h312', 'ferro', 1),
            'pilar': R(60, 108, 10, 92, 'ferro') + R(270, 108, 10, 92, 'ferro') + T('M60 120l10 14M70 120l-10 14M270 120l10 14M280 120l-10 14', 'gra', 1),
            'rebites': C(306, 30, 18, 'ferro', True, 'stroke-dasharray="3 2" fill-opacity=".3"') + ''.join(C(296 + 10 * i, 22 + 10 * j, 2.4, 'gra', True) for i in range(3) for j in range(2)),
            'guarda': T('M14 92V80h312v12' + ''.join(f'M{x} 80v12' for x in range(18, 326, 8)), 'ferro', 1),
        })

# ---------- lagar de azeite (7)
esquema('lagar', '0 0 340 248', None,
        n=[[30, 222], [70, 140], [190, 168], [152, 90], [292, 110], [256, 238], [54, 50]],
        a=[[50, 210], [82, 160], [176, 168], [152, 106], [272, 124], [256, 222], [70, 70]],
        b=R(0, 0, 340, 248, 'cal', False) + R(0, 224, 340, 24, 'piso', False) + juntas(0, 0, 340, 224, 24, 'gra'),
        p={
            'fornalha': R(40, 66, 50, 50, 'gra') + P(vao(56, 74, 90, 116), 'poche', False) + P('M60 112q5 -12 10 0', 'verm', False) + R(56, 40, 18, 26, 'gra') + C(80, 30, 6, 'cal', False, 'opacity=".5"'),
            'pio': E(80, 214, 62, 14, 'gra') + E(80, 208, 50, 8, 'terra', False) + R(18, 208, 124, 16, 'gra', False),
            'galgas': R(78, 150, 4, 60, 'mad', False) + P('M60 196L64 168H96L100 196Z', 'gra') + T('M80 150h50', 'mad', 4),
            'capachos': ''.join(E(180, y, 26, 4, 'terra') for y in range(150, 208, 7)),
            'prensa': R(150, 108, 60, 10, 'mad') + R(154, 118, 6, 106, 'mad') + R(200, 118, 6, 106, 'mad') + T('M180 108V60', 'ferro', 4) + T('M168 72h24', 'ferro', 3) + R(150, 208, 60, 14, 'gra'),
            'vara-lagar': T('M210 100L330 138', 'mad', 8) + R(310, 140, 8, 60, 'mad') + E(314, 206, 14, 10, 'gra'),
            'tarefas': ''.join(R(x, 214, 28, 22, 'gra') + R(x + 2, 216, 24, 6, 'ouro', False) for x in (230, 264)),
        })

# ---------- forno comunitário (6)
esquema('forno', '0 0 320 248', 214,
        n=[[40, 120], [150, 186], [92, 132], [226, 30], [248, 150], [290, 168]],
        a=[[60, 130], [130, 188], [104, 152], [214, 46], [236, 160], [278, 186]],
        h=[300, 214, 18],
        b='',
        p={
            'forno-comunitario': R(40, 120, 160, 94, 'gra') + juntas(40, 120, 160, 94, 12) + P('M34 122L120 82L206 122Z', 'telha'),
            'abobada': P('M60 196Q60 140 120 140Q180 140 180 196Z', 'telha', True, 'fill-opacity=".8"') + P('M70 196Q70 152 120 152Q170 152 170 196Z', 'poche', False, 'opacity=".75"') + P('M90 196q10 -10 20 0q10 -14 20 0', 'verm', False),
            'boca-forno': P('M108 196V184a12 10 0 0 1 24 0V196Z', 'ferro') + R(100, 196, 40, 6, 'gra'),
            'chamine': R(210, 62, 30, 58, 'cal') + R(206, 50, 38, 12, 'cal') + T('M212 56h26' + ''.join(f'M{x} 50v12' for x in range(212, 240, 6)), 'gra2', 1) + T('M216 90q9 -10 18 0M216 104q9 -10 18 0', 'gra2', 1),
            'pa-forno': T('M224 214L262 110', 'mad', 2.4) + E(264, 104, 7, 12, 'mad', True, 'transform="rotate(20 264 104)"'),
            'amassadeira': P('M268 214V186H312V214Z', 'mad') + P('M264 186h52l-4 -8h-44Z', 'mad') + E(290, 182, 18, 3, 'cal', False),
        })

# ---------- fonte de mergulho (6)
esquema('mergulho', '0 0 300 262', 236,
        n=[[150, 26], [100, 132], [52, 200], [244, 190], [150, 250], [196, 80]],
        a=[[150, 44], [118, 140], [76, 196], [214, 210], [150, 232], [176, 86]],
        h=[22, 236, 18],
        b='',
        p={
            'fonte-mergulho': P('M70 236V100L150 54L230 100V236Z', 'gra') + cruz(150, 54, 16),
            'cantaria': juntas(70, 100, 160, 136, 12) + R(70, 96, 160, 6, 'gra2'),
            'arco': P(arcoq(108, 116, 84, 120), 'poche', False, 'opacity=".85"') + T('M108 236V166Q108 116 150 116Q192 116 192 166V236', 'gra2', 6),
            'nicho': P('M140 104V86a10 10 0 0 1 20 0V104Z', 'vidro') + E(150, 96, 3, 7, 'cpd'),
            'degraus': ''.join(R(126 - k * 4, 196 + k * 10, 48 + k * 8, 10, 'gra2') for k in range(4)),
            'tanque': R(118, 226, 64, 10, 'agua') + ondas(118, 182, 230, 1, 10),
        })

# ---------- praça de touros (7): planta
esquema('touros', '0 0 340 300', None,
        n=[[170, 150], [258, 120], [92, 70], [290, 46], [210, 14], [196, 232], [228, 284]],
        a=[None, [244, 130], [110, 86], [270, 66], [182, 26], [176, 242], [202, 276]],
        b=R(0, 0, 340, 300, 'chao', False, 'opacity=".4"'),
        p={
            'bancadas': C(170, 146, 130, 'gra') + T(''.join(f'M{170 + r} 146a{r} {r} 0 1 0 -{2 * r} 0a{r} {r} 0 1 0 {2 * r} 0' for r in range(96, 130, 6)), 'gra2', 1),
            'trincheira': C(170, 146, 92, 'terra') ,
            'barreira': C(170, 146, 84, 'none', False, 'stroke="var(--m-verm)" stroke-width="6"'),
            'arena': C(170, 146, 80, 'ouro', False, 'opacity=".55"') + C(170, 146, 30, 'none', False, 'stroke="var(--m-cal)" stroke-width="1.2" stroke-dasharray="3 3"'),
            'presidencia': R(150, 10, 40, 14, 'verm') + R(154, 12, 32, 6, 'ouro', False),
            'toril': R(160, 222, 20, 12, 'mad'),
            'curros': R(130, 276, 80, 20, 'gra2') + T('M150 276v20M170 276v20M190 276v20', 'mad', 2),
        })

# ---------- casa de brasileiro (7)
_azb = ('<defs><pattern id="pbraz" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="12" height="12" fill="var(--m-cal)"/>'
        '<path d="M6 0L12 6L6 12L0 6Z" fill="var(--m-verde)" opacity=".7"/><circle cx="6" cy="6" r="2" fill="var(--m-ouro)"/></pattern></defs>')
esquema('brasileiro', '0 0 320 282', 236,
        n=[[150, 268], [210, 30], [110, 72], [26, 66], [68, 134], [100, 226], [300, 170]],
        a=[[150, 250], [194, 44], [120, 90], [46, 78], [88, 140], [110, 240], [290, 150]],
        h=[256, 236, 14],
        b='',
        p={
            'torna-viagem': R(40, 100, 200, 136, 'cal') + R(0, 236, 320, 46, 'verde', False, 'opacity=".35"'),
            'azulejo': _azb + R(40, 100, 200, 136, 'url(#pbraz)', True) + ''.join(janela(x, 120, 22, 40, 3) for x in (64, 129, 194)) + janela(64, 180, 22, 40, 3) + janela(194, 180, 22, 40, 3) + P(arcoporta(128, 170, 24, 66), 'mad', True, 'stroke="var(--m-gra)" stroke-width="3"'),
            'platibanda': R(36, 86, 208, 14, 'cal') + T(''.join(f'M{x} 88v10' for x in range(42, 240, 7)), 'gra2', 2) + R(36, 84, 208, 3, 'gra'),
            'fogareu': ''.join(R(x - 4, 74, 8, 10, 'gra') + P(f'M{x - 5} 74q5 -16 10 0Z', 'verm') for x in (40, 140, 240)),
            'mirante': R(176, 46, 40, 40, 'cal') + R(180, 52, 32, 22, 'vidro', False) + P('M170 48L196 30L222 48Z', 'telha') + T('M196 30v-8', 'ferro', 1.2),
            'gradeamento': R(0, 236, 320, 4, 'gra') + T('M0 220h320' + ''.join(f'M{x} 220v16' for x in range(4, 320, 6)), 'ferro', 1),
            'palmeira': T('M290 236Q284 190 292 150', 'mad', 5) + ''.join(T(f'M292 150q{dx} {dy} {dx * 2} {dy + 14}', 'verde', 3) for dx, dy in ((-16, -10), (16, -10), (-12, -18), (12, -18), (0, -22))),
        })

# ---------- Arte Nova (6)
esquema('artenova', '0 0 260 322', 300,
        n=[[226, 296], [52, 40], [208, 222], [150, 168], [226, 254], [174, 90]],
        a=[[208, 296], [74, 52], [180, 220], [130, 168], [208, 262], [140, 94]],
        h=[244, 300, 18],
        b='',
        p={
            'arte-nova': P('M30 300V60Q130 20 230 60V300Z', 'cal'),
            'linha-curva': T('M30 60Q80 30 100 54Q120 76 130 44Q140 76 160 54Q180 30 230 60', 'mad', 4) + T('M40 70q20 -10 30 6t30 -2', 'verde', 2),
            'azulejo': ''.join(R(x, 240, 18, 18, 'cal', True) + P(f'M{x + 9} {242}q8 7 0 14q-8 -7 0 -14Z', 'verde', False) + C(x + 9, 249, 2.4, 'ouro', False) for x in range(36, 226, 20)),
            'vitral': P('M104 210V150Q104 120 130 120Q156 120 156 150V210Z', 'vidro', True, 'stroke="var(--m-mad)" stroke-width="3"') + P('M110 200q20 -40 40 0', 'none', False, 'stroke="var(--m-verde)" stroke-width="3"') + C(130, 146, 8, 'ouro', False, 'opacity=".8"') + C(124, 168, 4, 'verm', False) + C(138, 172, 4, 'azul', False),
            'ferro-forjado': T('M90 222H170' + ''.join(f'M{x} 222q-6 -10 0 -20' for x in range(96, 170, 10)) + 'M90 202H170', 'ferro', 1.6),
            'carranca': P('M118 84q12 -20 24 0q2 14 -12 20q-14 -6 -12 -20Z', 'gra') + C(125, 86, 1.6, 'poche', False) + C(135, 86, 1.6, 'poche', False) + T('M114 82q-10 -8 -16 4M146 82q10 -8 16 4', 'verde', 2),
        },
        f=P(arcoporta(116, 262, 28, 38), 'mad'))

# ---------- padrão (7)
esquema('padrao', '0 0 220 322', 300,
        n=[[170, 70], [150, 30], [150, 206], [168, 128], [180, 300], [150, 254], [30, 286]],
        a=[[134, 84], [118, 36], [126, 206], [140, 124], [130, 290], [118, 254], [56, 290]],
        h=[196, 300, 26],
        b='',
        p={
            'plinto': R(66, 276, 88, 24, 'gra') + R(56, 294, 108, 6, 'gra2'),
            'fuste': R(98, 150, 24, 126, 'gra') + T('M104 154v120M116 154v120', 'gra2', .7),
            'padrao': R(88, 92, 44, 58, 'gra') + R(84, 88, 52, 6, 'gra'),
            'brasao': P(escudo_pt(110, 100, 26, 34), 'cal') + ''.join(R(x, y, 5, 6, 'azul', False) for x, y in ((107, 106), (100, 114), (107, 114), (114, 114), (107, 122))) + P(escudo_pt(110, 100, 26, 34) + escudo_pt(110, 104, 18, 26), 'verm', False, 'fill-rule="evenodd"'),
            'cruz-cristo': P('M104 88V40h12v48Z M92 52h36v12H92Z', 'gra') + P('M107 46h6v36h-6Z M96 55h28v6H96Z', 'verm', False),
            'esfera': C(110, 206, 11, 'none', False, 'stroke="var(--m-gra2)" stroke-width="2"') + E(110, 206, 11, 4, 'none', False, 'stroke="var(--m-gra2)" stroke-width="1.4"') + T('M102 199l16 14', 'gra2', 1.4),
            'epigrafe': T('M74 282h72M80 288h60M76 294h68', 'poche', 1.2),
        })

# ---------- cemitério antigo (7)
esquema('cemiterio', '0 0 340 262', 236,
        n=[[170, 252], [86, 56], [170, 98], [30, 150], [290, 236], [240, 180], [300, 46]],
        a=[[170, 236], [106, 72], None, [50, 166], [270, 222], [258, 196], [286, 64]],
        h=[322, 236, 10],
        b=R(0, 140, 340, 96, 'verde', False, 'opacity=".3"') + T('M0 236h140M200 236h140', 'gra', 6),
        p={
            'cipreste': ''.join(P(f'M{x} 196q-10 -40 0 -110q10 70 0 110Z', 'verde') for x in (106, 234)),
            'capela-cemiterio': R(146, 116, 48, 60, 'cal') + P('M140 118L170 92L200 118Z', 'telha') + cruz(170, 92, 12) + P(arcoporta(162, 146, 16, 30), 'mad'),
            'jazigo': R(30, 166, 40, 44, 'gra') + P('M26 168L50 150L74 168Z', 'gra') + P(arcoporta(44, 182, 12, 28), 'ferro') + R(80, 176, 30, 34, 'gra2') + P('M78 178L95 164L112 178Z', 'gra2'),
            'campa': ''.join(R(x, 222, 30, 8, 'gra') + R(x + 12, 202, 6, 20, 'gra') + R(x + 8, 208, 14, 4, 'gra') for x in (230, 280)),
            'epitafio': R(240, 176, 34, 22, 'cal', True) + T('M244 182h26M244 188h20M244 194h24', 'poche', .8),
            'ossario': R(282, 60, 40, 36, 'gra') + P('M278 62L302 46L326 62Z', 'telha') + R(294, 72, 16, 12, 'poche', False),
            'portao': R(140, 196, 10, 40, 'gra') + R(190, 196, 10, 40, 'gra') + C(145, 192, 5, 'gra') + C(195, 192, 5, 'gra') + T(''.join(f'M{x} 236v-36' for x in range(154, 188, 5)) + 'M150 206h40M150 220h40', 'ferro', 1.1),
        })

# ---------- Guarda Fiscal (6)
esquema('guarda-fiscal', '0 0 340 256', 214,
        n=[[110, 96], [196, 156], [74, 54], [306, 140], [322, 230], [40, 240]],
        a=[[120, 116], [178, 150], [92, 66], [300, 160], [316, 210], [60, 230]],
        h=[260, 214, 14],
        b=P('M0 200Q170 180 340 196V214H0Z', 'verde', False, 'opacity=".4"'),
        p={
            'caserna': R(60, 124, 150, 90, 'cal') + telhas(56, 214, 110, 16) + janela(80, 144, 16, 24, 2.4) + janela(176, 144, 16, 24, 2.4) + P(arcoporta(124, 164, 22, 50), 'mad'),
            'brasao': P(escudo_pt(160, 134, 12, 16), 'cal') + P(escudo_pt(160, 136, 8, 12), 'verde', False, 'opacity=".6"'),
            'mastro': T('M100 110V30', 'ferro', 2) + P('M100 32h26v16h-26Z', 'verde') + R(100, 32, 10, 16, 'verm', False),
            'guarita': R(290, 166, 22, 48, 'cal') + P('M286 168L301 150L316 168Z', 'telha') + R(296, 178, 10, 14, 'vidro', False),
            'marco-fronteira': R(318, 216, 12, 24, 'gra') + TX(324, 230, 'P', 6, 'var(--ink)'),
            'carreiro': T('M0 248Q60 230 120 240T240 236T340 244', 'terra', 3, 'stroke-dasharray="5 4"'),
        })

# ---------- atalaia (6)
esquema('atalaia', '0 0 240 300', 282,
        n=[[188, 160], [196, 262], [160, 150], [56, 128], [184, 74], [160, 30]],
        a=[[146, 170], [158, 266], [130, 152], [96, 130], [148, 80], [124, 36]],
        h=[30, 282, 12],
        b=P('M0 282Q120 270 240 282V300H0Z', 'gra2'),
        p={
            'atalaia': R(84, 88, 72, 166, 'gra') + juntas(84, 88, 72, 166, 11),
            'alambor': P('M74 282L84 250H156L166 282Z', 'gra2'),
            'porta-alta': P(arcoporta(110, 136, 20, 30), 'mad') + T('M114 166L108 250M126 166L132 250' + ''.join(f'M{111 - k * .7:.1f} {176 + k * 12}h{19 + k * 1.4:.1f}' for k in range(7)), 'mad', 1.4),
            'seteira': R(98, 120, 4, 22, 'poche', False) + R(138, 196, 4, 22, 'poche', False),
            'ameias': merloes(84, 156, 88, 10, 10, 5),
            'fogo-sinal': P('M108 78q12 -40 24 0q-4 -14 -12 -20q-6 14 -12 20Z', 'verm') + P('M114 78q6 -20 12 0Z', 'ouro') + C(124, 40, 8, 'cal', False, 'opacity=".4"') + C(130, 24, 6, 'cal', False, 'opacity=".3"'),
        })

# ---------- mina antiga (7)
esquema('mina', '0 0 340 248', 120,
        n=[[150, 26], [100, 166], [276, 222], [214, 152], [52, 54], [206, 70], [310, 64]],
        a=[[134, 40], [120, 170], [256, 206], [214, 170], [64, 82], [204, 88], [300, 92]],
        h=[180, 120, 6],
        b=R(0, 120, 340, 128, 'terra', False, 'opacity=".75"') + T('M0 150q80 6 160 0t180 4M0 190q90 -6 180 2t160 -4', 'mad', .8, 'opacity=".5"'),
        p={
            'castelete': T('M106 120L130 40L154 120M118 80h24M112 100h36', 'ferro', 3) + C(130, 40, 8, 'none', False, 'stroke="var(--m-ferro)" stroke-width="2.4"') + T('M130 48v72', 'ferro', 1),
            'poco-mina': R(122, 120, 16, 104, 'poche', False) + T('M130 120v100', 'ferro', 1) + R(124, 200, 12, 10, 'mad'),
            'galeria-mina': R(138, 210, 190, 16, 'poche', False, 'rx="6"') + T('M140 222h186', 'ferro', 1) + T(''.join(f'M{x} 210v16' for x in range(160, 326, 30)), 'mad', 2),
            'vagoneta': P('M196 172h36l-4 14h-28Z', 'ferro') + C(204, 188, 3, 'gra') + C(224, 188, 3, 'gra') + T('M180 192h70', 'ferro', 1.4) + P('M200 172q16 -10 28 0Z', 'gra2', False),
            'casa-maquinas': R(30, 84, 56, 36, 'telha', True, 'fill-opacity=".85"') + P('M26 86L58 66L90 86Z', 'telha') + R(76, 48, 8, 36, 'telha') + T('M86 96L126 46', 'ferro', 1),
            'lavaria': P('M170 120V92H230V120Z M170 92L200 80L230 92Z', 'cal', True) + ''.join(R(176 + 16 * k, 98, 10, 8, 'vidro', False) for k in range(3)) + T('M230 112q20 10 40 8', 'agua', 2),
            'escombreira': P('M270 120L310 80L340 120Z', 'gra2'),
        })



# ================================================================ LOTE 7
# ---------- gruta (7): corte do terreno calcário
esquema('gruta', '0 0 340 252', 60,
        n=[[30, 22], [106, 50], [110, 168], [180, 120], [270, 140], [210, 240], [146, 112]],
        a=[[50, 52], [112, 70], None, [190, 108], [262, 160], [210, 224], [150, 132]],
        b=R(0, 60, 340, 192, 'cpd', False) + T('M0 90q80 -6 170 0t170 -2M0 120q90 6 180 0t160 2', 'gra2', .8, 'opacity=".6"'),
        p={
            'carsico': P('M0 60Q40 50 60 60T120 56T180 62T240 54T340 60V70H0Z', 'gra') + ''.join(P(f'M{x} 60l6 -10 6 10Z', 'gra2') for x in (24, 152, 214, 290)),
            'algar': P('M100 60h18l-4 70h-10Z', 'poche', False, 'opacity=".85"'),
            'sala-gruta': P('M40 210Q30 130 110 120Q220 104 300 140Q330 200 300 220H40Z', 'poche', False, 'opacity=".82"'),
            'estalactite': ''.join(P(f'M{x} {y}l4 22 4 -22Z', 'cal') for x, y in ((150, 124), (176, 120), (196, 118), (220, 120))) + ''.join(P(f'M{x} 220l4 -18 4 18Z', 'cal') for x in (160, 186, 226)),
            'coluna-gruta': P('M258 126q8 40 0 94h16q-8 -54 0 -94Z', 'cal'),
            'rio-subterraneo': P('M40 220H300V232H40Z', 'agua') + ondas(44, 296, 226, 1, 12),
            'morcegos': ''.join(P(f'M{x} {y}q4 -4 6 0q2 -4 6 0q-4 6 -6 4q-2 2 -6 -4Z', 'ink', False, 'fill="var(--m-ferro)"') for x, y in ((130, 132), (144, 138), (122, 142))),
        })

# ---------- árvore notável (6)
esquema('arvore', '0 0 300 300', 252,
        n=[[42, 70], [150, 14], [118, 196], [226, 220], [70, 288], [250, 262]],
        a=[[70, 82], [150, 34], [140, 196], [178, 214], [100, 272], [250, 246]],
        h=[40, 252, 13],
        b='',
        p={
            'arvore-notavel': C(150, 100, 96, 'verde', False, 'opacity=".25"') + TX(150, 228, '', 1),
            'copa': C(150, 92, 70, 'verde') + C(100, 110, 44, 'verde', False, 'opacity=".9"') + C(204, 112, 44, 'verde', False, 'opacity=".9"') + C(150, 60, 40, 'verde', False, 'opacity=".75"'),
            'tronco-arvore': P('M134 252Q140 200 136 150L120 130M164 252Q160 200 164 150L182 128M136 150h28', 'mad', True) + P('M132 252Q140 200 138 150H162Q160 200 168 252Z', 'mad'),
            'pap': E(150, 230, 22, 5, 'none', False, 'stroke="var(--m-verm)" stroke-width="2" stroke-dasharray="3 2"') + TX(184, 214, '1,30 m', 7, 'var(--acc)'),
            'raizes': T('M132 252q-30 10 -60 30M140 254q-10 16 -20 34M160 254q10 16 24 30M168 252q30 8 60 26', 'mad', 3, 'opacity=".75"'),
            'aneis': C(250, 262, 24, 'terra', True) + T(''.join(f'M{250 + r} 262a{r} {r} 0 1 0 -{2 * r} 0a{r} {r} 0 1 0 {2 * r} 0' for r in (6, 11, 16, 20)), 'mad', 1),
        })

# ---------- menir (7)
esquema('menir', '0 0 300 282', 252,
        n=[[60, 120], [176, 62], [72, 160], [186, 160], [70, 264], [180, 272], [262, 196]],
        a=[[90, 120], [146, 70], [104, 156], [150, 160], [100, 256], [150, 260], [250, 214]],
        h=[22, 252, 26],
        b='',
        p={
            'menir': P('M98 252Q90 140 116 40Q150 30 162 60Q172 160 160 252Z', 'gra'),
            'granito': ''.join(C(x, y, 1.6, 'gra2', False) for x, y in ((112, 90), (130, 120), (146, 80), (124, 200), (150, 220), (138, 170), (120, 240), (152, 150))) + R(128, 252, 40, 0.1, 'gra'),
            'covinhas': ''.join(C(x, y, 3, 'poche', False, 'opacity=".7"') for x, y in ((128, 64), (140, 72), (134, 82))),
            'serpentiforme': T('M114 130q8 10 0 20t0 20t0 20', 'poche', 2.4),
            'baculo': T('M146 186V146q0 -10 8 -10q6 2 4 8', 'poche', 2.4),
            'calcos': P('M88 252l8 -10 12 10Z M152 252l10 -12 10 12Z', 'gra2'),
            'alinhamento': ''.join(P(f'M{x} 252q-2 -{h} 6 -{h}q8 0 6 {h}Z', 'gra2') for x, h in ((216, 40), (240, 30), (262, 22), (282, 16))),
        })

# ---------- cromeleque (6): planta com o nascer do sol
esquema('cromeleque', '0 0 330 260', None,
        n=[[30, 150], [190, 214], [160, 150], [232, 108], [296, 54], [110, 244]],
        a=[[56, 150], [176, 198], None, [214, 118], [282, 70], [124, 226]],
        b=R(0, 0, 330, 260, 'verde', False, 'opacity=".35"') + erva(0, 330, 256, 15),
        p={
            'cromeleque': ''.join(E(160 + 92 * math.cos(math.radians(a)), 140 + 66 * math.sin(math.radians(a)), 7, 5, 'gra') for a in range(0, 360, 20)),
            'menir': E(176, 192, 10, 7, 'gra2'),
            'recinto': E(160, 140, 80, 56, 'terra', False, 'opacity=".35"'),
            'alinhamento': T('M100 166L290 70', 'ouro', 1.4, 'stroke-dasharray="4 4"'),
            'nascer-sol': C(300, 64, 14, 'ouro', False) + T(''.join(f'M{300 + 18 * math.cos(math.radians(a)):.1f} {64 + 18 * math.sin(math.radians(a)):.1f}L{300 + 24 * math.cos(math.radians(a)):.1f} {64 + 24 * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 45)), 'ouro', 1.6),
            'covinhas': E(124, 214, 10, 7, 'gra') + ''.join(C(x, y, 1.6, 'poche', False) for x, y in ((120, 212), (126, 216), (128, 210))),
        })

# ---------- metro (6)
esquema('metro', '0 0 340 300', 60,
        n=[[52, 16], [68, 92], [170, 120], [262, 104], [40, 268], [250, 196], [100, 186]],
        a=[[70, 40], [86, 100], None, [246, 118], [60, 254], [236, 214], [116, 196]],
        b=R(0, 60, 340, 240, 'terra', False, 'opacity=".5"') + R(10, 100, 320, 50, 'piso', True) + R(10, 160, 320, 120, 'piso', True),
        p={
            'entrada-metro': R(40, 38, 60, 6, 'ferro') + T('M42 44v16M98 44v16', 'ferro', 2) + R(60, 26, 20, 12, 'verm') + TX(70, 35, 'M', 9, 'var(--m-cal)'),
            'escada-rolante': P('M60 60L120 130H132L72 60Z', 'ferro', True, 'fill-opacity=".6"') + T(''.join(f'M{64 + k * 6} {66 + k * 7}h10' for k in range(9)), 'cal', 1),
            'atrio': R(130, 106, 190, 38, 'cal', False, 'opacity=".55"'),
            'cancelas': ''.join(R(x, 120, 6, 24, 'ferro') + P(f'M{x + 6} 128h8v4h-8Z', 'verm', False) for x in (236, 256, 276)),
            'cais': R(10, 240, 320, 12, 'gra') + T('M10 240h320', 'ouro', 2, 'stroke-dasharray="6 4"'),
            'carruagem': R(150, 194, 176, 44, 'cal', True, 'rx="8"') + ''.join(R(x, 204, 22, 16, 'vidro', False) for x in (164, 196, 228, 260, 292)) + R(150, 228, 176, 4, 'azul', False),
            'azulejo': R(14, 166, 120, 64, 'cal', True) + T(''.join(f'M{x} 170l10 20 10 -20M{x} 226l10 -20 10 20' for x in range(18, 128, 20)), 'azul', 1.4),
        })

# ---------- quiosque (6)
esquema('quiosque', '0 0 300 262', 236,
        n=[[60, 210], [150, 24], [86, 140], [150, 200], [262, 132], [270, 196]],
        a=[[96, 214], [150, 44], [116, 140], None, [240, 136], [252, 214]],
        h=[18, 236, 18],
        b='',
        p={
            'quiosque': P(polig(150, 214, 52, 8, 22.5), 'gra', True) + R(102, 120, 96, 104, 'verde', True, 'fill-opacity=".85"'),
            'cupula': P('M96 120Q150 40 204 120Z', 'verde') + T('M150 58V40', 'ferro', 1.6) + C(150, 38, 3.4, 'ouro', False) + T('M110 108q40 -50 80 0', 'ouro', 1),
            'ferro-forjado': T('M104 124' + ''.join('q6 8 12 0' for _ in range(8)) + 'M104 120V224M196 120V224', 'ferro', 1.4),
            'balcao': R(118, 170, 64, 30, 'mad') + R(116, 166, 68, 4, 'gra') + R(124, 146, 52, 20, 'vidro', False),
            'toldo': P('M196 140L260 156V164H196Z', 'verm') + T('M206 141v20M218 144v20M230 147v18M242 150v15', 'cal', 2.4),
            'esplanada': E(258, 210, 18, 3, 'ferro') + R(256, 210, 4, 22, 'ferro', False) + R(234, 216, 8, 20, 'mad', False) + R(274, 216, 8, 20, 'mad', False),
        })

# ---------- império do Espírito Santo (7)
esquema('imperio', '0 0 320 262', 236,
        n=[[108, 160], [230, 100], [150, 206], [176, 52], [196, 172], [272, 140], [40, 190]],
        a=[[124, 170], [214, 112], [150, 188], [160, 62], [168, 172], [258, 156], [56, 204]],
        h=[300, 236, 16],
        b='',
        p={
            'imperio': R(100, 110, 120, 126, 'cal') + R(100, 110, 8, 126, 'azul', False) + R(212, 110, 8, 126, 'azul', False) + P(vao(124, 196, 150, 236), 'poche', False, 'opacity=".75"'),
            'platibanda': P('M94 112V92Q160 60 226 92V112Z', 'cal') + T('M94 92Q160 60 226 92', 'azul', 4) + T('M108 100h104', 'verm', 2),
            'coroa': P('M132 210l4 -18 8 8 6 -12 6 12 8 -8 4 18Z', 'ouro') + R(132, 210, 36, 8, 'ouro') + C(150, 184, 3, 'ouro', False),
            'pomba': P('M168 70q8 -10 16 -4q6 -6 12 0q-6 4 -10 4q-6 6 -18 0Z', 'cal'),
            'cetro': T('M170 216V170', 'ouro', 2.4) + C(170, 166, 4, 'ouro'),
            'despensa': R(232, 156, 60, 80, 'cal') + P('M228 158L262 138L296 158Z', 'telha') + R(254, 196, 16, 40, 'mad'),
            'sopas': E(46, 220, 22, 6, 'cal') + P('M26 218q20 18 40 0Z', 'cal') + T('M36 206q4 -8 0 -14M46 204q4 -8 0 -14M56 206q4 -8 0 -14', 'gra2', 1.2) + R(14, 226, 64, 4, 'mad'),
        })

# ---------- praia (7)
esquema('praia', '0 0 340 248', 150,
        n=[[56, 104], [212, 104], [124, 150], [196, 196], [322, 236], [272, 116], [320, 96]],
        a=[[70, 128], [212, 122], [130, 166], None, [310, 222], [272, 134], [318, 118]],
        b=R(0, 150, 340, 98, 'agua', False),
        p={
            'arriba': P('M0 60Q40 50 80 70L100 248H0Z', 'terra') + T('M10 90h60M14 130h66M18 170h70', 'mad', .8, 'opacity=".6"'),
            'duna': P('M150 160Q190 110 240 140Q270 120 300 160Z', 'ouro', True, 'opacity=".75"') + erva(170, 280, 150, 12),
            'passadico': P('M100 176L160 160H172L112 176Z', 'mad') + T('M108 176l52 -16M114 176l52 -16', 'mad', .8),
            'areal': P('M90 176Q200 156 340 176V214Q200 194 90 214Z', 'ouro', False, 'opacity=".6"'),
            'mare': ondas(90, 340, 220, 2.5, 18, 'cal') + ondas(100, 340, 234, 2.5, 18, 'cal') + T('M100 214Q220 196 340 212', 'cal', 1.4, 'stroke-dasharray="3 3"'),
            'nadador-salvador': R(262, 150, 4, 26, 'mad', False) + R(276, 150, 4, 26, 'mad', False) + R(258, 138, 26, 12, 'verm') + P('M256 138L271 128L286 138Z', 'verm'),
            'bandeira-praia': T('M312 176V120', 'ferro', 1.6) + P('M312 122h16v12h-16Z', 'verde'),
        })

# ---------- miradouro (6)
esquema('miradouro', '0 0 340 248', 196,
        n=[[300, 232], [200, 230], [70, 222], [100, 168], [190, 104], [310, 62]],
        a=[[280, 216], [200, 212], [72, 202], [108, 150], [190, 122], [300, 76]],
        h=[300, 210, 10],
        b='',
        p={
            'horizonte': P('M0 82Q60 74 120 80T240 76T340 82V92H0Z', 'agua', False, 'opacity=".7"') + T('M0 82h340', 'gra2', .8, 'stroke-dasharray="2 4"'),
            'plano-medio': P('M0 92Q80 80 160 104T340 96V150H0Z', 'verde', False, 'opacity=".55"') + casinhas([(140, 112), (156, 116), (172, 112), (190, 118)], 8, 6),
            'primeiro-plano': P('M0 150Q100 140 200 160T340 150V196H0Z', 'verde', False, 'opacity=".85"') + arvore(60, 170, 12) + arvore(100, 176, 10),
            'miradouro': R(0, 196, 340, 52, 'gra', False) + lajes(0, 340, 196, 248, 26),
            'guarda': T('M0 196h340' + ''.join(f'M{x} 196v-14' for x in range(6, 340, 10)) + 'M0 182h340', 'ferro', 1.4),
            'mesa-orientacao': E(72, 204, 22, 6, 'gra') + R(68, 206, 8, 20, 'gra') + T('M56 204l32 0M72 198v12', 'ferro', 1),
        })

# ---------- serra (6)
esquema('serra', '0 0 340 242', None,
        n=[[270, 44], [230, 22], [314, 92], [170, 104], [210, 196], [40, 128]],
        a=[[262, 64], [240, 44], [300, 110], [170, 124], None, [60, 144]],
        b=R(0, 0, 340, 242, 'ceu1', False),
        p={
            'vertente': P('M0 242L90 90L170 130L260 54L340 120V242Z', 'verde', False, 'opacity=".6"') + P('M260 54L340 120V242H260Z', 'verde', False, 'opacity=".35"'),
            'cume': P('M246 64L260 54L274 64Z', 'gra') + C(260, 56, 18, 'ouro', False, 'opacity=".18"'),
            'marco-geodesico': R(256, 38, 8, 16, 'cal', True) + R(254, 32, 12, 6, 'verm', False),
            'portela': T('M150 120L170 130L190 118', 'terra', 4) + T('M120 170Q150 140 170 130', 'terra', 2, 'stroke-dasharray="3 3"'),
            'vale': P('M90 242Q160 170 230 242Z', 'agua', False, 'opacity=".35"') + T('M120 242Q160 200 200 242', 'agua', 2),
            'socalcos': T(''.join(f'M{14 + k * 6} {200 - k * 18}h{60 - k * 6}' for k in range(5)), 'mad', 2.4) + T(''.join(f'M{14 + k * 6} {196 - k * 18}h{60 - k * 6}' for k in range(5)), 'verde', 2),
        })

# ---------- lagoa (6)
esquema('lagoa', '0 0 340 248', 100,
        n=[[30, 66], [176, 160], [276, 86], [318, 160], [220, 222], [170, 196]],
        a=[[46, 104], [176, 178], [262, 104], [302, 176], [220, 206], None],
        b=R(0, 100, 340, 148, 'verde', False, 'opacity=".45"'),
        p={
            'lagoa': E(170, 176, 140, 50, 'agua') + ondas(80, 260, 180, 1.5, 14),
            'canicos': T(''.join(f'M{x} 168q-2 -40 4 -64' for x in range(20, 80, 6)), 'verde', 1.6) + ''.join(E(x + 4, 104, 2, 6, 'mad', False) for x in range(20, 80, 12)),
            'nenufar': ''.join(E(x, y, 9, 4, 'verde', True) for x, y in ((160, 178), (186, 186), (176, 168))) + C(176, 167, 3, 'cal', False),
            'aves-aquaticas': ''.join(P(f'M{x} {y}q8 -8 16 0q-8 6 -16 0Z M{x + 14} {y - 2}l4 -6', 'cal', True) for x, y in ((240, 164), (262, 172))) + T('M250 80q6 -6 12 0q6 -6 12 0M280 92q5 -5 10 0q5 -5 10 0', 'ink', 1.2),
            'observatorio-aves': R(296, 176, 36, 30, 'mad') + P('M292 178L314 162L336 178Z', 'mad') + R(302, 186, 24, 4, 'poche', False),
            'passadico': T('M200 236L320 206', 'mad', 6) + T(''.join(f'M{200 + k * 12} {236 - k * 3}v8' for k in range(10)), 'mad', 1.4),
        })

# ---------- prisão antiga (6): o panóptico visto de cima
def _asa(ang, conteudo):
    return f'<g transform="rotate({ang} 150 124)">{conteudo}</g>'
esquema('prisao', '0 0 340 248', None,
        n=[[40, 40], [44, 226], [196, 20], [196, 150], [300, 236], [318, 22]],
        a=[[66, 112], [64, 206], [164, 44], [168, 134], [290, 216], [310, 44]],
        b=R(0, 0, 340, 248, 'chao', False, 'opacity=".5"'),
        p={
            'cadeia': ''.join(_asa(g, R(176, 110, 96, 28, 'gra')) for g in (0, 90, 180, 270)),
            'cela-prisao': _asa(270, T(''.join(f'M{x} 110v28' for x in range(188, 272, 10)), 'poche', 1.4) + T('M176 124h96', 'cal', 1.6)),
            'panoptico': C(150, 124, 26, 'cal', True) + C(150, 124, 9, 'gra') + T(''.join(f'M150 124L{150 + 36 * math.cos(math.radians(a)):.1f} {124 + 36 * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 90)), 'verm', .8, 'stroke-dasharray="2 2"'),
            'patio-recreio': R(244, 168, 80, 58, 'terra', False, 'opacity=".55"') + T('M244 168h80v58h-80z', 'gra', 3),
            'grades': R(20, 176, 50, 40, 'cal', True) + T('M26 176v40M34 176v40M42 176v40M50 176v40M58 176v40M64 176v40M20 190h50M20 204h50', 'ferro', 1.4),
            'guarita': C(318, 50, 8, 'cal') + P('M308 50l10 -8 10 8Z', 'telha'),
        })

# ---------- biblioteca (6)
esquema('biblioteca', '0 0 340 262', None,
        n=[[36, 14], [26, 170], [56, 130], [130, 250], [118, 180], [196, 196]],
        a=[[60, 30], [44, 182], [72, 120], [140, 230], [104, 198], [180, 210]],
        b=R(0, 0, 340, 262, 'cal', False) + R(0, 236, 340, 26, 'piso', False),
        p={
            'biblioteca': P('M10 40Q170 0 330 40V236H10Z', 'mad', False, 'opacity=".2"'),
            'estante': ''.join(R(x, 140, 70, 96, 'mad') + ''.join(R(x + 4 + i * 6, 146 + j * 22, 5, 18, ['verm', 'azul', 'verde', 'ouro', 'telha'][(i + j) % 5], False) for i in range(10) for j in range(4)) for x in (14, 256)),
            'galeria-livros': R(10, 100, 320, 8, 'mad') + T('M10 100' + ''.join(f'M{x} 100v-14' for x in range(14, 330, 8)) + 'M10 86h320', 'ouro', 1.2) + ''.join(R(x, 46, 60, 40, 'mad', True, 'fill-opacity=".7"') for x in (20, 260)),
            'mesa-leitura': R(110, 214, 120, 8, 'mad') + R(116, 222, 6, 14, 'mad') + R(218, 222, 6, 14, 'mad') + R(150, 206, 14, 8, 'cal', True),
            'globo': C(97, 206, 10, 'agua') + T('M87 206h20M97 196v20', 'verde', 1.2) + T('M97 216v14M89 230h16', 'mad', 2),
            'livro-antigo': P('M160 214q14 -10 28 0v-6q-14 -10 -28 0Z', 'cpd') + P('M174 208v6', 'none', False, 'stroke="var(--m-mad)"') + R(160, 208, 28, 2, 'verm', False),
        })


# ================================================================ LOTE 8 (19 nov 2026): esquemas novos pela contagem de termos
# (ferramentas/esquemas_novos_2026_11_19.py): frontaria, parede, poderes, cenas, aldeia, placa, cidade romana, ermida
def figura(x, y, cor, s=1.0, aur=False, cab='cpd'):
    """figura de pé, de túnica: x ao centro, y nos pés"""
    t = P(f'M{x - 9 * s:g} {y:g}L{x - 5 * s:g} {y - 24 * s:g}Q{x:g} {y - 27 * s:g} {x + 5 * s:g} {y - 24 * s:g}L{x + 9 * s:g} {y:g}Z', cor)
    a = C(x, y - 29 * s, 6.5 * s, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1.6"') if aur else ''
    return t + a + C(x, y - 29 * s, 4.6 * s, cab)


def ajoelhada(x, y, cor, s=1.0, aur=False):
    """figura de joelhos, virada para a direita"""
    t = P(f'M{x - 8 * s:g} {y:g}Q{x - 9 * s:g} {y - 14 * s:g} {x - 3 * s:g} {y - 18 * s:g}L{x + 4 * s:g} {y - 17 * s:g}L{x + 3 * s:g} {y - 8 * s:g}L{x + 9 * s:g} {y:g}Z', cor)
    a = C(x, y - 23 * s, 6 * s, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1.4"') if aur else ''
    return t + a + C(x, y - 23 * s, 4.2 * s, 'cpd')


def coroa(x, y, w=10):
    return P(f'M{x - w / 2:g} {y:g}l-1 -{w * .6:g}l{w * .3:g} {w * .3:g}l{w * .2:g}-{w * .45:g}l{w * .2:g} {w * .45:g}l{w * .3:g}-{w * .3:g}l-1 {w * .6:g}Z', 'ouro')


def casa(x, y, w, h, tel='telha', parede='cal'):
    """casinha de frente: x, y do canto de baixo à esquerda"""
    return R(x, y - h, w, h, parede) + P(f'M{x - 2:g} {y - h:g}L{x + w / 2:g} {y - h - w * .4:g}L{x + w + 2:g} {y - h:g}Z', tel) + R(x + w / 2 - 2.5, y - 7, 5, 7, 'mad', False)


def _rnd(i):
    """números pseudo-aleatórios fixos (o desenho sai sempre igual)"""
    return (math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1


# ---------- frontaria (9): frontaria de igreja com galilé
_arco3 = [(108, 232, 34), (153, 232, 34), (198, 232, 34)]
esquema('frontaria', '0 0 340 330', 300,
        n=[[26, 176], [116, 40], [26, 104], [314, 140], [314, 206], [314, 262], [26, 232], [26, 286], [314, 172]],
        a=[[72, 176], [140, 86], [74, 114], [258, 136], [234, 208], [240, 262], [160, 244], [156, 260], [192, 164]],
        h=[290, 300, 14],
        p={
            'frontaria': R(70, 124, 200, 176, 'cal') + cantaria(70, 130, 10, 170) + cantaria(260, 130, 10, 170) + R(64, 124, 212, 6, 'gra'),
            'empena': P('M64 124L170 56L276 124Z', 'cal') + T('M64 124L170 56L276 124', 'gra', 5) + C(170, 98, 9, 'vidro', False, 'stroke="var(--m-gra)" stroke-width="3"') + cruz(170, 56, 18),
            'voluta': ''.join(C(x, 112, 7, 'gra') + T(f'M{x} 112m-3.5 0a3.5 3.5 0 1 1 3.5 3.5', 'gra2', 1.3) for x in (78, 262))
                      + T('M84 106Q98 102 100 92M256 106Q242 102 240 92', 'gra', 3.4),
            'modilhao': ''.join(P(f'M{x} 130h6v4q-3 5 -6 0Z', 'gra') for x in range(84, 258, 14)),
            'balaustrada': R(100, 210, 140, 4, 'gra') + R(100, 198, 140, 3, 'gra') + ''.join(P(f'M{x} 210q-2 -3 0 -5q2 -2 0 -4h4q-2 2 0 4q2 2 0 5Z', 'gra') for x in range(104, 238, 8)),
            'galile': R(100, 214, 140, 86, 'gra') + juntas(100, 214, 140, 86, 12) + ''.join(P(arcoq(x, y, w, 68), 'gra2') for x, y, w in _arco3),
            'ogiva': P(arcoq(153, 232, 34, 68), 'poche', False, 'opacity=".55"') + P(arcoq(153, 232, 34, 68), 'none', False, 'stroke="var(--m-verm)" stroke-width="2.6"'),
            'lintel': R(158, 262, 24, 38, 'mad') + T('M170 262v38', 'ferro', .8) + R(155, 256, 30, 7, 'gra'),
            'janela-geminada': R(148, 144, 44, 4, 'gra') + P(arcoporta(152, 150, 16, 34), 'vidro') + P(arcoporta(172, 150, 16, 34), 'vidro')
                               + R(168, 152, 4, 32, 'gra') + R(148, 184, 44, 4, 'gra'),
        })

# ---------- parede (9): nove amostras de parede
_PX, _PY = (14, 122, 230), (16, 110, 204)


def _painel(k):
    return _PX[k % 3], _PY[k // 3]


def _alvenaria(x, y):
    s = R(x, y, 96, 84, 'cal')
    i = 0
    for yy in range(0, 84, 14):
        xx = -(_rnd(yy) * 10)
        while xx < 96:
            w = 12 + _rnd(i) * 16; i += 1
            x0, x1 = max(0, xx + 1.5), min(96, xx + w - 1.5)
            if x1 - x0 > 4:
                s += P(f'M{x + x0:.1f} {y + yy + 2 + _rnd(i) * 2:.1f}L{x + x1:.1f} {y + yy + 1.5:.1f}L{x + x1 - 1:.1f} {y + yy + 12.5:.1f}L{x + x0 + 1:.1f} {y + yy + 12:.1f}Z',
                       ['gra', 'gra2', 'cpd'][i % 3], False)
            xx += w
    return s


def _blocos(x, y, cor, h, w, junta='cal', fino=1.2):
    s = R(x, y, 96, 84, junta)
    for j, yy in enumerate(frange(0, 84, h)):
        off = (w / 2) if j % 2 else 0
        for xx in frange(-off, 96, w):
            x0, x1 = max(0, xx + fino / 2), min(96, xx + w - fino / 2)
            if x1 - x0 > 0 and min(h, 84 - yy) - fino > 0:  # sem retângulos de largura negativa nas pontas
                s += R(x + x0, y + yy + fino / 2, x1 - x0, min(h, 84 - yy) - fino, cor, False)
    return s


def _taipa(x, y):
    s = R(x, y, 96, 84, 'terra') + T(''.join(f'M{x} {y + yy}h96' for yy in (21, 42, 63)), 'mad', .9, 'opacity=".55"')
    s += T(''.join(f'M{x + 2} {y + yy}q12 -1 24 0t24 0t24 0t22 0' for yy in (7, 14, 28, 35, 49, 56, 70, 77)), 'cpd', .6, 'opacity=".7"')
    return s + ''.join(R(x + xx, y + yy - 2, 4, 3, 'poche', False) for xx in (14, 46, 78) for yy in (21, 63))


def _xisto(x, y):
    s = R(x, y, 96, 84, 'ferro')
    for j, yy in enumerate(frange(0, 84, 5)):
        xx = -_rnd(j) * 20
        while xx < 96:
            w = 14 + _rnd(j * 7 + int(xx + 30)) * 22
            lw = min(96, xx + w) - max(0, xx + .8) - .8
            if lw > 0:
                s += R(x + max(0, xx + .8), y + yy + .6, lw, 3.8, ['gra2', 'vidro', 'terra'][int(_rnd(j + int(xx + 40)) * 3)], False)
            xx += w
    return s


def _basalto(x, y):
    s = _blocos(x, y, 'poche', 21, 32, 'cal', 2.4)
    return s + ''.join(C(x + 6 + _rnd(i) * 84, y + 4 + _rnd(i + 99) * 76, .9, 'ferro', False) for i in range(30))


def _granito(x, y):
    s = _blocos(x, y, 'gra', 28, 48, 'gra2', 1.6)
    return s + ''.join(C(x + 3 + _rnd(i) * 90, y + 3 + _rnd(i + 50) * 78, .8, ['ferro', 'cal'][i % 2], False) for i in range(70))


def _anca(x, y):
    s = R(x, y, 96, 84, 'cal') + T(f'M{x} {y + 42}h96', 'gra', .6)
    return s + C(x + 48, y + 42, 22, 'piso') + ''.join(E(x + 48 + 12 * math.cos(math.radians(a)), y + 42 + 12 * math.sin(math.radians(a)), 9, 4, 'cpd', True,
                                                       f'transform="rotate({a} {x + 48 + 12 * math.cos(math.radians(a)):.1f} {y + 42 + 12 * math.sin(math.radians(a)):.1f})"') for a in range(0, 360, 45)) + C(x + 48, y + 42, 5, 'gra')


_PAREDES = {
    'alvenaria': _alvenaria, 'cantaria': lambda x, y: _blocos(x, y, 'gra', 21, 40, 'gra2', 1.4),
    'taipa': _taipa, 'adobe': lambda x, y: _blocos(x, y, 'terra', 14, 30, 'cpd', 2.2),
    'xisto': _xisto, 'granito': _granito, 'calcario': lambda x, y: _blocos(x, y, 'cpd', 21, 48, 'cal', .9),
    'anca': _anca, 'basalto': _basalto,
}
esquema('parede', '0 0 340 304', None,
        n=[[_painel(k)[0] + 10, _painel(k)[1] + 10] for k in range(9)],
        b=R(0, 0, 340, 304, 'piso', False),
        p={k: f(*_painel(i)) + R(*_painel(i), 96, 84, 'none', True) for i, (k, f) in enumerate(_PAREDES.items())})

# ---------- poderes (9): quem mandava na terra, em mapa
esquema('poderes', '0 0 340 300', None,
        n=[[124, 22], [124, 74], [26, 268], [26, 160], [314, 126], [314, 286], [314, 20], [314, 84], [26, 60]],
        a=[[156, 30], [158, 76], [56, 236], [78, 196], [234, 140], [270, 262], [278, 46], [292, 96], [56, 74]],
        b=R(0, 0, 340, 300, 'verde', False, 'opacity=".22"') + T('M14 296Q90 250 170 256T330 236', 'agua', 5, 'opacity=".7"')
          + T('M170 74L80 200M170 74L210 160M170 74L262 222M170 74L274 70M170 74L66 96', 'gra2', 1.2, 'stroke-dasharray="3 3"')
          + R(40, 70, 44, 40, 'gra') + merloes(40, 84, 70, 6, 6, 4) + R(52, 54, 18, 16, 'gra') + merloes(52, 70, 54, 5, 5, 1.5)
          + P(vao(56, 68, 100, 110), 'mad'),
        p={
            'rei': P('M150 52h40l-3 -8h-34z', 'mad') + figura(170, 52, 'verm', .9) + coroa(170, 22, 12),
            'foral': R(150, 60, 40, 26, 'cpd') + T('M155 67h30M155 72h30M155 77h22', 'mad', .8) + C(186, 86, 4.5, 'verm') + T('M150 60q-4 2 0 4M190 60q4 2 0 4', 'cpd', 2),
            'concelho': P('M40 250L50 196L120 194L128 252Z', 'chao', True, 'stroke-dasharray="3 2"') + casa(54, 214, 18, 14) + casa(98, 212, 16, 13) + casa(60, 246, 16, 12) + casa(100, 248, 18, 14),
            'pelourinho': R(80, 232, 10, 4, 'gra') + R(83, 206, 4, 26, 'gra') + C(85, 202, 4.5, 'gra'),
            'senhorio': R(200, 128, 22, 40, 'gra') + merloes(200, 222, 128, 5, 5, 3.5) + T('M211 123v-16', 'ferro', 1.2) + P('M211 107h12l-3 4 3 4h-12z', 'azul') + casa(224, 168, 22, 14, 'telha', 'cal'),
            'couto': P('M232 214L292 196L330 236L300 290L226 280Z', 'cpd', False, 'opacity=".5"') + T('M232 214L292 196L330 236L300 290L226 280Z', 'mad', 1.4, 'stroke-dasharray="5 3"')
                     + ''.join(R(x - 2.5, y - 6, 5, 7, 'gra') for x, y in ((232, 214), (292, 196), (330, 236), (300, 290), (226, 280)))
                     + R(250, 230, 40, 22, 'cal') + P('M248 230L270 216L292 230Z', 'telha') + R(286, 214, 10, 38, 'cal') + P('M285 214L291 204L297 214Z', 'telha') + cruz(270, 216, 8),
            'ordens': P(escudo_pt(278, 30, 22, 26), 'cal') + T('M278 32v20M270 40h16', 'verm', 4),
            'comenda': P('M236 50Q300 34 334 60L330 118Q280 126 242 108Z', 'ouro', False, 'opacity=".28"') + T('M236 50Q300 34 334 60L330 118Q280 126 242 108Z', 'verm', 1.2, 'stroke-dasharray="4 3"')
                       + T(''.join(f'M{x} 86l6 -10l6 10' for x in (252, 300)), 'verde', 2) + R(270, 70, 26, 24, 'gra') + merloes(270, 296, 70, 4, 4, 2.6),
            'alcaide': T('M76 54v-26', 'ferro', 1.2) + P('M76 28l-3 6h6z', 'ferro') + figura(70, 54, 'azul', .55) + P('M66.5 36.5a3.5 4 0 0 1 7 0Z', 'ferro'),
        })

# ---------- cenas (8): retábulo com as cenas que mais se repetem
_cx, _cy = (46, 130, 214), (52, 136)


def _quadro(i, j):
    return R(_cx[i], _cy[j], 80, 76, 'piso') + R(_cx[i], _cy[j] + 62, 80, 14, 'chao', False)


esquema('cenas', '0 0 340 320', None,
        n=[[56, 62], [140, 62], [224, 62], [56, 146], [140, 146], [224, 146], [56, 230], [34, 18]],
        a=[None] * 7 + [[88, 30]],
        b=R(0, 0, 340, 320, 'cal', False) + P('M30 48Q170 -14 310 48Z', 'ouro') + R(30, 46, 280, 230, 'ouro') + R(36, 278, 268, 12, 'ouro')
          + coluna_torsa(38, 52, 210, 10) + coluna_torsa(302, 52, 210, 10)
          + ''.join(_quadro(i, j) for i in range(3) for j in range(2)) + R(46, 220, 248, 50, 'piso'),
        p={
            'anunciacao': figura(68, 124, 'cal', .95) + P('M60 104q-12 -8 -10 -24q8 8 12 18Z', 'cal') + ajoelhada(106, 124, 'azul', .95, True)
                          + R(84, 116, 6, 8, 'bronze') + T('M87 116v-16', 'verde', 1.2) + C(87, 98, 2.6, 'cal') + C(86, 64, 3, 'cal') + T('M86 67l8 22M86 67l14 18', 'ouro', .8),
            'visitacao': P('M136 178h18v-22h-18z', 'gra', True, 'opacity=".5"') + P('M190 178h14v-26h-14z', 'gra', True, 'opacity=".5"') + figura(162, 124, 'azul', .95, True) + figura(176, 124, 'verm', .95, True),
            'natividade': P('M220 84L254 64L288 84', 'none', False, 'stroke="var(--m-mad)" stroke-width="3"') + T('M224 84v40M284 84v40', 'mad', 2)
                          + ajoelhada(232, 124, 'azul', .85, True) + ajoelhada(278, 124, 'mad', .85, True)
                          + P('M246 124l4 -12h12l4 12Z', 'mad') + E(256, 110, 7, 3.4, 'cal') + C(251, 109, 2.6, 'cpd') + P('M256 58l2 4 4 0-3 3 1 4-4-2-4 2 1-4-3-3 4 0z', 'ouro', False),
            'adoracao-magos': P('M52 208h26v-14h-26z', 'mad') + figura(64, 196, 'azul', .9, True) + C(72, 182, 3.2, 'cpd') + figura(92, 208, 'verm', .8) + coroa(92, 182, 8)
                              + figura(106, 208, 'verde', .8) + coroa(106, 182, 8) + figura(119, 208, 'ouro', .8, False, 'mad') + coroa(119, 182, 8)
                              + P('M100 146l2 4 4 0-3 3 1 4-4-2-4 2 1-4-3-3 4 0z', 'ouro', False),
            'calvario': P('M130 212Q170 176 210 212Z', 'terra', False) + T('M170 200v-58M160 158h20M148 204v-36M142 176h12M192 204v-36M186 176h12', 'mad', 3)
                        + figura(156, 212, 'azul', .62, True) + figura(184, 212, 'verm', .62, True),
            'pieta': P('M226 212q0 -40 30 -44q30 4 30 44Z', 'azul') + C(256, 164, 5, 'cpd') + C(256, 164, 7.4, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1.6"')
                     + P('M232 192q24 -10 48 -2l-2 6q-22 -6 -44 2Z', 'cal') + C(232, 192, 3.6, 'cpd'),
            'ultima-ceia': R(64, 250, 212, 10, 'mad') + R(70, 260, 4, 8, 'mad') + R(266, 260, 4, 8, 'mad')
                           + ''.join(P(f'M{x - 6} 250l2 -10h8l2 10Z', ['verm', 'azul', 'verde', 'ouro'][k % 4]) + C(x, 236, 3.6, 'cpd') for k, x in enumerate(list(range(76, 166, 15)) + list(range(184, 274, 15))))
                           + P('M164 250l2 -12h8l2 12Z', 'verm') + C(170, 234, 4, 'cpd') + C(170, 234, 6.4, 'none', False, 'stroke="var(--m-ouro)" stroke-width="1.6"'),
            'evangelistas': ''.join(C(x, 30, 9, 'azul') for x in (110, 146, 194, 230))
                            + P('M106 34q4 -9 8 0Z', 'cal') + C(110, 26, 2.6, 'cpd') + T('M104 28l-4 -4M116 28l4 -4', 'cal', 1.4)
                            + C(146, 30, 5, 'ouro') + C(146, 30, 3, 'bronze')
                            + P('M189 32q5 -6 10 0v3h-10z', 'terra') + T('M189 27l-3 -3M199 27l3 -3', 'cal', 1.4)
                            + P('M222 30q8 -6 8 -1q0 -5 8 1q-8 2 -8 6q0 -4 -8 -6Z', 'cpd'),
        })

# ---------- aldeia (8): a paisagem à volta de uma aldeia da serra
esquema('aldeia', '0 0 340 282', 112,
        n=[[18, 120], [18, 262], [324, 150], [92, 268], [26, 196], [250, 250], [170, 22], [314, 30]],
        a=[[44, 138], [56, 252], [300, 168], [110, 236], [64, 200], [222, 220], [170, 70], [282, 66]],
        h=[150, 228, 3.4],
        b=P('M0 112L0 90Q60 60 120 84Q180 30 250 70Q300 50 340 70V112Z', 'terra', False, 'opacity=".5"') + R(0, 112, 340, 170, 'verde', False, 'opacity=".25"')
          + casa(120, 222, 18, 14, 'gra2', 'gra') + casa(142, 218, 16, 13, 'gra2', 'gra') + casa(164, 222, 18, 15, 'gra2', 'gra') + casa(186, 214, 15, 12, 'gra2', 'gra')
          + casa(132, 200, 14, 11, 'gra2', 'gra') + casa(170, 198, 14, 11, 'gra2', 'gra') + T('M120 230q60 6 120 -2', 'chao', 4),
        p={
            'souto': ''.join(arvore(x, y, 11) + C(x - 4, y - 16, 1.4, 'mad', False) + C(x + 3, y - 13, 1.4, 'mad', False) for x, y in ((38, 152), (62, 146), (86, 156), (50, 172), (78, 176), (104, 170))),
            'lameiro': P('M0 282V236Q60 224 120 240Q170 252 200 282Z', 'verde', False, 'opacity=".7"') + T('M0 262Q70 246 120 262T200 282', 'agua', 3)
                       + ''.join(E(x, y, 6, 3.4, 'mad', True) + C(x + 6, y - 2, 2, 'mad', False) for x, y in ((40, 246), (70, 252))) + erva(10, 180, 274, 14),
            'socalcos': ''.join(P(f'M{230 + k * 6} {130 + k * 16}H340V{146 + k * 16}H{236 + k * 6}Z', 'verde', False, 'opacity=".6"') + T(f'M{230 + k * 6} {146 + k * 16}H340', 'gra2', 2.6) for k in range(5)),
            'eira': E(112, 236, 20, 6, 'gra') + T('M96 236h32M104 232l16 8M120 232l-16 8', 'gra2', .7) + P('M106 234l6 -10l6 10Z', 'cpd'),
            'espigueiro': R(56, 188, 34, 12, 'gra') + R(60, 200, 4, 10, 'gra') + R(82, 200, 4, 10, 'gra') + R(58, 199, 8, 2, 'gra2') + R(80, 199, 8, 2, 'gra2')
                          + T(''.join(f'M{x} 188v12' for x in range(60, 90, 4)), 'gra2', .8) + P('M54 188L73 180L92 188Z', 'gra2') + cruz(73, 180, 8),
            'forno-comunitario': R(208, 214, 30, 14, 'gra') + P('M208 214q15 -16 30 0Z', 'gra') + P(vao(219, 227, 222, 228), 'poche') + T('M232 204q-4 -6 0 -12q4 -6 0 -12', 'gra2', 1.4, 'opacity=".7"'),
            'baldio': P('M100 84Q180 30 250 70L250 100Q180 96 110 100Z', 'terra', False, 'opacity=".55"') + T(''.join(f'M{x} {90 - (x % 13)}l3 -5l3 5' for x in range(120, 240, 11)), 'verm', 1, 'opacity=".7"')
                      + ''.join(E(x, 88, 4, 2.2, 'cal', True) for x in (150, 162, 200)),
            'branda': P('M250 70Q300 50 340 70V100H250Z', 'verde', False, 'opacity=".35"') + ''.join(R(x, 72, 9, 7, 'gra') + P(f'M{x - 1} 72l5.5 -5l5.5 5Z', 'gra2') for x in (270, 284, 296)),
        })

# ---------- placa (7): o que quer dizer a classificação
_PL = [('mn', 'MN', 'ouro'), ('iip', 'IIP', 'azul'), ('iim', 'IIM', 'verde'), ('em-vias', 'EV', 'gra2'), ('inventariado', 'Inv.', 'cal')]
esquema('placa', '0 0 340 290', None,
        n=[[200, 38 + 50 * i] for i in range(5)] + [[22, 22], [22, 270]],
        a=[[216, 38 + 50 * i] for i in range(5)] + [[44, 52], [70, 210]],
        b=R(0, 0, 186, 290, 'chao', False) + T('M0 150H186M110 0V290', 'cal', 10) + casinhas([(14, 20), (30, 30), (140, 18), (160, 34), (16, 250), (140, 250), (160, 232)], 12, 9)
          + R(78, 128, 24, 46, 'poche', False) + R(70, 142, 40, 12, 'poche', False) + C(90, 128, 12, 'poche', False) + TX(90, 196, 'monumento', 8, 'var(--ink)')
          + R(196, 0, 144, 290, 'piso', False),
        p={**{k: R(222, 22 + 50 * i, 106, 32, c, True, 'rx="5"' + (' stroke-dasharray="4 3"' if k == 'em-vias' else '')) + TX(275, 43 + 50 * i, t, 13, 'var(--ink)' if c in ('cal', 'gra2') else 'var(--m-cal)')
              for i, (k, t, c) in enumerate(_PL)},
           'zep': P('M20 60Q60 28 130 40Q176 70 170 150Q174 236 120 262Q50 270 22 220Q6 150 20 60Z', 'verde', False, 'opacity=".25"')
                  + T('M20 60Q60 28 130 40Q176 70 170 150Q174 236 120 262Q50 270 22 220Q6 150 20 60Z', 'verde', 2.4, 'stroke-dasharray="7 4"'),
           'zona-geral': C(90, 150, 60, 'ouro', False, 'opacity=".15"') + C(90, 150, 60, 'none', False, 'stroke="var(--m-ouro)" stroke-width="2" stroke-dasharray="3 3"') + T('M90 150h60', 'bronze', 1) + TX(120, 146, '50 m', 8, 'var(--ink)'),
           })

# ---------- cidade romana (8): planta de uma cidade romana à beira-mar
_ins = ''.join(R(x, y, 34, 30, 'gra2', False, 'opacity=".45"') for x in range(30, 270, 42) for y in range(26, 270, 38) if not (130 < x < 220 and 60 < y < 170))
esquema('cidade-romana', '0 0 340 300', None,
        n=[[124, 132], [124, 92], [20, 152], [26, 286], [210, 286], [326, 286], [210, 120], [20, 18]],
        a=[[150, 130], [158, 98], [36, 150], [52, 252], [236, 254], [312, 252], [196, 140], [40, 30]],
        b=R(0, 0, 340, 300, 'terra', False, 'opacity=".35"') + P('M300 0Q284 150 304 300H340V0Z', 'agua', False) + ondas(306, 340, 60) + ondas(300, 340, 180)
          + _ins + P('M22 18H286L296 284H22Z', 'none', False, 'stroke="var(--m-poche)" stroke-width="3"'),
        p={
            'forum': R(144, 108, 52, 46, 'piso') + T(''.join(f'M{x} 112v38' for x in range(150, 194, 8)), 'gra2', 1.6, 'stroke-dasharray="1.6 4"'),
            'templo-romano': R(156, 70, 28, 34, 'cal') + R(160, 74, 20, 22, 'gra') + ''.join(C(x, 101, 1.6, 'gra2', False) for x in range(158, 184, 5)) + R(156, 104, 28, 4, 'gra'),
            'cardo-decumano': T('M170 18V284', 'cpd', 6) + T('M22 160H296', 'cpd', 6) + T('M170 18V284M22 160H296', 'mad', .6, 'opacity=".5"'),
            'calcada': C(52, 236, 26, 'gra2') + ''.join(P(polig(52 + dx, 236 + dy, 6.5, 6, 12 * k), 'gra', True) for k, (dx, dy) in enumerate(
                ((-13, -10), (0, -12), (13, -10), (-16, 3), (-3, 0), (10, 2), (-10, 15), (4, 14), (17, 14), (20, -2)))) + T('M70 218L120 166', 'gra2', 1, 'stroke-dasharray="2 2"'),
            'termas': R(214, 196, 60, 44, 'cal') + R(220, 202, 22, 16, 'agua') + C(258, 210, 9, 'agua') + R(220, 222, 48, 12, 'agua', True, 'opacity=".7"'),
            'cetaria': ''.join(R(306, y, 14, 12, 'agua', True, 'fill-opacity=".9"') + R(322, y, 12, 12, 'agua', True) for y in (200, 216, 232)) + R(304, 198, 32, 48, 'none', True),
            'criptoportico': T('M140 104V158H200V104', 'poche', 3, 'stroke-dasharray="6 3"') + T('M140 104h60', 'poche', 3, 'stroke-dasharray="6 3"'),
            'aqueduto': T('M4 4L24 18L140 26', 'agua', 3) + T(''.join(f'M{x} {22 + (x - 24) * .07:.1f}v8' for x in range(30, 140, 10)), 'gra2', 1.4) + T('M4 4L24 18', 'gra2', 1.4),
        })

# ---------- ermida (8): ermida no monte, em dia de romaria
esquema('ermida', '0 0 340 270', 232,
        n=[[170, 104], [40, 146], [120, 92], [20, 256], [24, 168], [96, 256], [320, 150], [270, 140]],
        a=[[180, 160], [96, 178], [128, 124], [56, 240], [50, 196], [110, 200], [300, 200], [282, 172]],
        h=[226, 232, 11],
        b=P('M0 232Q120 210 220 220Q290 226 340 232V270H0Z', 'chao', False) + arvore(240, 226, 14) + arvore(330, 226, 12),
        p={
            'ermida': R(126, 158, 92, 74, 'cal') + P('M122 158L170 128L222 158Z', 'telha') + R(196, 182, 8, 14, 'vidro', False)
                      + cantaria(126, 158, 6, 74) + cantaria(212, 158, 6, 74),
            'alpendre': P('M80 176L126 168V178L80 186Z', 'telha') + R(84, 186, 4, 46, 'mad') + R(110, 182, 4, 50, 'mad') + R(80, 228, 46, 4, 'gra') + P(arcoporta(116, 190, 10, 42), 'mad'),
            'sineira': R(118, 120, 16, 24, 'cal') + P('M116 120l10 -8l10 8Z', 'gra') + P(arcoporta(121, 124, 10, 14), 'poche', False, 'opacity=".25"') + sino(126, 126, 8) + R(118, 144, 16, 14, 'cal'),
            'adro': R(0, 232, 126, 8, 'gra') + lajes(0, 126, 232, 240, 18) + R(0, 226, 6, 6, 'gra'),
            'cruzeiro': R(38, 222, 26, 5, 'gra') + R(42, 217, 18, 5, 'gra') + R(49, 182, 4, 35, 'gra') + R(43, 190, 16, 4, 'gra'),
            'ex-voto': ''.join(R(x, y, 5, 6, c, True) for x, y, c in ((92, 196, 'cpd'), (100, 192, 'ouro'), (98, 202, 'cal'), (92, 206, 'cpd'))),
            'casa-romeiros': R(254, 198, 72, 34, 'cal') + P('M250 198L290 186L330 198Z', 'telha') + ''.join(R(x, 214, 7, 18, 'mad', False) for x in (262, 282, 302)) + ''.join(R(x, 204, 6, 6, 'vidro', False) for x in (272, 292, 314)),
            'romaria': T('M236 170V226M332 168V226', 'mad', 1.6) + T('M236 172Q284 190 332 170', 'ferro', .6)
                       + ''.join(P(f'M{x} {172 + 18 * (1 - ((x - 284) / 48) ** 2):.1f}l4 7l4 -7Z', ['verm', 'azul', 'ouro', 'verde'][k % 4], False) for k, x in enumerate(range(240, 328, 9))),
        })


def traco(id_):
    """desenho «só o traço» (palavras.js, campo 7) feito a partir do desenho a cores, para os esquemas que não têm traço
    próprio no esquemas_desenhos.py (lote 8 em diante): tira as cores e deixa as linhas"""
    e = ESQ[id_]
    corpo = e['b'] + ''.join(e['p'].values()) + e['f']
    corpo = re.sub(r'<(?!text)(\w+)([^>]*)>', lambda m: '<' + m.group(1) + re.sub(r' (fill|stroke|class|fill-opacity)="[^"]*"', '', m.group(2)) + '>', corpo)
    return (e['v'], f'<g fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round">{corpo}</g>',
            [tuple(x) for x in e['n']])

# ---------------------------------------------------------------- saída
def main():
    corpo = json.dumps(ESQ, ensure_ascii=False, separators=(',', ':'))
    cab = ('// Desenhos a cores dos esquemas «Ler um monumento» (nova geração, 19 nov 2026). Gerado por ferramentas/esquemas_cor.py: '
           'não editar à mão. Desenhos próprios do De Caminho, licença CC BY 4.0.\n')
    (raiz / 'esqcor.js').write_text(cab + 'const ESQCOR = ' + corpo + ';\n', encoding='utf-8')
    # confere com o palavras.js: o mesmo número de peças e de números, pela ordem dos elementos
    s = (raiz / 'palavras.js').read_text(encoding='utf-8')
    PAL = json.loads(s[s.index('{'):s.rindex('}') + 1])
    EID = {e[0]: e for e in PAL['e']}
    for k, v in ESQ.items():
        el = EID[k][5]
        assert len(v['n']) == len(el), (k, len(v['n']), len(el))
        assert not v['a'] or len(v['a']) == len(el), k
        falta = [x for x in el if x not in v['p']]
        assert not falta, (k, falta)
    print(f'esqcor.js: {len(ESQ)} de {len(EID)} esquemas a cores, {len(corpo) // 1024} KB. Faltam: {" ".join(x for x in EID if x not in ESQ)}')


if __name__ == '__main__':
    main()
