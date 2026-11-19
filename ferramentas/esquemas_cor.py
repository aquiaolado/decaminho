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
