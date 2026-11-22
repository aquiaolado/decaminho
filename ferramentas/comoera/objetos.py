#!/usr/bin/env python3
"""Desenhos dos objetos «Como era» (grupo objetos): escreve objetos.json ao lado.

Cada chave "obj/<id>" tem v (viewBox 0 0 160 160), c=None, b (fundo), p (peças), n (números).
Cores só por variáveis de material (var(--m-…)); contorno class="ln". Desenhos próprios, CC BY 4.0.
Correr:  python3 desenhos/objetos.py
"""
import json, math, pathlib

aqui = pathlib.Path(__file__).resolve().parent
LN = 'class="ln"'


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


def corda(d, cor, w=2.2):
    """traço grosso com contorno (fio, cabo): contorno escuro por baixo, cor por cima"""
    return T(d, 'poche', w + 1.6) + T(d, cor, w)


def chama(x, y, h=16, w=8):
    """chama: x, y da base"""
    return (P(f'M{x:g} {y:g}c{-w * .7:g} 0 {-w * .7:g} {-h * .45:g} {-w * .15:g} {-h * .7:g}c{w * .1:g} {-h * .12:g} {w * .15:g} {-h * .22:g} {w * .15:g} {-h * .3:g}c{w * .5:g} {h * .3:g} {w * .75:g} {h * .55:g} {w * .55:g} {h * .8:g}C{x + w * .4:g} {y - h * .05:g} {x + w * .2:g} {y:g} {x:g} {y:g}Z', 'fogo')
            + E(x, y - h * .25, w * .18, h * .18, 'palha', False))


def pessoa(x, y, h=70, cor='pano', braco=None):
    """pessoa simples de pé: x ao centro, y dos pés, h altura"""
    k = h / 70
    s = R(x - 7 * k, y - 22 * k, 5 * k, 22 * k, 'ferro', False) + R(x + 2 * k, y - 22 * k, 5 * k, 22 * k, 'ferro', False)
    s += P(f'M{x - 11 * k:g} {y - 20 * k:g}L{x - 8 * k:g} {y - 50 * k:g}H{x + 8 * k:g}L{x + 11 * k:g} {y - 20 * k:g}Z', cor)
    s += C(x, y - 58 * k, 8 * k, 'pele')
    return s


def nuvem(x, y, k=1, cor='cal'):
    return f'<g transform="translate({x:g} {y:g}) scale({k:g})">' + P('M-22 8a9 9 0 0 1 2 -17a12 12 0 0 1 21 -7a11 11 0 0 1 20 6a8 8 0 0 1 1 18Z', cor, True, 'vector-effect="non-scaling-stroke"') + '</g>'


def raios(cx, cy, r0, r1, n, a0=0, a1=360):
    d = ''
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(n - (0 if a1 - a0 >= 360 else 1), 1))
        d += f'M{cx + r0 * math.cos(a):.1f} {cy + r0 * math.sin(a):.1f}L{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f}'
    return d


OBJ = {}


def obj(id, b, p, n):
    OBJ['obj/' + id] = {'v': '0 0 160 160', 'c': None, 'b': b, 'p': p, 'n': n}


# ------------------------------------------------------------------ 1. roca e fuso
p = {}
p['roca'] = (T('M38 154L62 22', 'poche', 6.4) + T('M38 154L62 22', 'mad', 4.6)
             + E(41, 136, 4, 2.4, 'mad') + E(45, 118, 4.2, 2.4, 'mad'))
p['fibra'] = (P('M50 62c-12 -2 -14 -16 -4 -20c-4 -12 8 -20 16 -14c6 -10 22 -6 20 6c10 2 10 16 0 20c2 10 -14 14 -20 8c-6 6 -16 2 -12 0Z', 'lan')
              + T('M54 30c2 8 0 18 4 28M64 28c-2 10 2 20 0 32M48 44c8 2 20 0 30 4', 'gra2', .8, 'opacity=".7"'))
p['fio'] = corda('M78 50C96 60 104 64 112 76', 'cal', 2) + corda('M107 92l18 -4M106 98l20 -4M107 104l18 -4', 'cal', 1.8)
p['fuso'] = (P('M116 70l2 -4l2 4l2 16c6 6 7 18 2 26l-2 32h-4l-2 -32c-5 -8 -4 -20 2 -26Z', 'cpd')
             + E(118, 140, 6, 2.5, 'mad') + T('M108 96l20 -4M108 102l20 -4', 'cal', 1.4))
obj('roca-fuso', T('M20 156H140', 'gra2', .8, 'opacity=".5"'), p,
    {'roca': [26, 104], 'fuso': [144, 114], 'fibra': [92, 24], 'fio': [100, 52]})

# ------------------------------------------------------------------ 2. tear
b = (R(24, 14, 8, 140, 'mad') + R(128, 14, 8, 140, 'mad') + R(20, 14, 120, 10, 'mad')
     + R(28, 100, 104, 6, 'mad') + R(36, 106, 88, 16, 'cal') + T('M36 110h88M36 114h88M36 118h88', 'azul', 1.2, 'opacity=".6"')
     + R(28, 122, 104, 6, 'mad'))
p = {}
teia = R(36, 26, 88, 68, 'cal', True, 'fill-opacity=".25"')
teia += T(''.join(f'M{x:g} 26V100' for x in range(39, 124, 4)), 'lan', 1.3)
teia += T(''.join(f'M{x:g} 26V100' for x in range(39, 124, 4)), 'poche', .35)
p['teia'] = R(32, 24, 96, 6, 'mad') + teia
p['pente'] = (T('M36 84V58M124 84V58', 'mad', 3) + R(32, 54, 96, 6, 'mad') + R(32, 82, 96, 7, 'mad')
              + T(''.join(f'M{x:g} 60V82' for x in range(37, 124, 3)), 'gra2', .8))
p['lancadeira'] = (P('M60 72C70 64 110 64 122 72C110 80 70 80 60 72Z', 'mad')
                   + P('M76 70h28v4h-28z', 'palha') + T('M60 72L42 72', 'cal', 1.4))
p['pedais'] = (P('M34 136L96 142L96 148L34 142Z', 'mad') + P('M64 140L126 134L126 140L64 146Z', 'mad')
               + T('M50 128V138M110 128V137', 'gra2', 1.2))
obj('tear', b, p, {'teia': [14, 44], 'lancadeira': [146, 70], 'pedais': [146, 140], 'pente': [14, 86]})

# ------------------------------------------------------------------ 3. candeia de azeite
b = R(70, 6, 20, 6, 'gra2') + C(80, 9, 2, 'ferro')
p = {}
p['gancho'] = (T('M80 10c-10 0 -10 12 0 12V60', 'poche', 4.6) + T('M80 10c-10 0 -10 12 0 12V60', 'ferro', 3)
               + T('M80 58L58 82M80 58L102 82', 'ferro', 1.6) + C(80, 60, 3, 'ferro'))
p['deposito'] = (P('M38 84C38 112 62 116 80 116C98 116 118 110 132 88L120 84Z', 'ferro')
                 + E(79, 85, 41, 6, 'gra2') + E(79, 86, 36, 4, 'palha', False, 'opacity=".9"'))
p['torcida'] = P('M118 88L130 74l4 2L124 92Z', 'cal') + T('M120 86l10 -12', 'gra2', .8)
p['chama'] = chama(132, 74, 30, 14) + T('M146 50a22 22 0 0 0 -6 -14M118 42a22 22 0 0 1 8 -10', 'fogo', 1.4, 'opacity=".7"')
obj('candeia', b, p, {'deposito': [80, 132], 'torcida': [146, 96], 'gancho': [58, 30], 'chama': [148, 66]})

# ------------------------------------------------------------------ 4. candeeiro a petróleo
p = {}
p['deposito'] = (P('M70 138h20l6 12H64Z', 'bronze') + P('M80 92C56 94 52 130 72 138H88C108 130 104 94 80 92Z', 'agua', True, 'fill-opacity=".7"')
                 + P('M58 122C62 132 70 136 72 136H88C92 136 100 130 102 122Z', 'palha', False, 'opacity=".75"')
                 + T('M66 104c-4 6 -5 14 -3 20', 'cal', 1.6, 'opacity=".8"'))
p['chamine'] = (P('M72 88V78C64 70 66 58 72 52V40H88V52C94 58 96 70 88 78V88Z', 'agua', True, 'fill-opacity=".35"')
                + T('M75 44V52C70 58 69 68 75 76', 'cal', 1.4, 'opacity=".9"'))
p['torcida'] = (R(66, 84, 28, 8, 'bronze') + C(101, 88, 5, 'bronze') + T('M96 88h-2', 'bronze', 2)
                + R(76, 76, 8, 8, 'cal') + chama(80, 76, 18, 9))
p['abajur'] = (P('M66 30L94 30L124 52L36 52Z', 'cal') + P('M36 52H124l-2 3H38Z', 'verde')
               + T('M66 30L94 30', 'verde', 2) + T('M50 46L74 32M110 46L86 32', 'gra2', .6, 'opacity=".6"'))
obj('candeeiro', '', p, {'deposito': [128, 118], 'torcida': [124, 86], 'chamine': [110, 64], 'abajur': [140, 32]})

# ------------------------------------------------------------------ 5. arca
p = {}
p['tampa'] = (P('M30 70L26 20H136L140 70Z', 'mad') + P('M33 66L30 25H132L135 66Z', 'terra', False, 'opacity=".5"')
              + T('M29 37H134M28 52H136', 'poche', .6, 'opacity=".5"'))
p['dentro'] = (P('M20 82L30 70H140L130 82Z', 'noite')
               + R(38, 64, 42, 7, 'cal') + R(40, 57, 38, 7, 'azul') + R(42, 50, 34, 7, 'cal')
               + T('M38 67.5h42M42 53.5h34', 'azul', 1, 'opacity=".6"')
               + P('M86 76c0 -10 8 -14 16 -14s16 4 16 14Z', 'terra') + T('M94 68l4 -3M102 66l4 -2M110 68l2 -3', 'mad', 1)
               + P('M120 76l2 -12h8l2 12Z', 'gra') + E(126, 64, 5, 1.6, 'gra'))
p['madeira'] = (R(20, 82, 110, 58, 'mad') + P('M130 82L140 70V128L130 140Z', 'mad') + P('M130 82L140 70V128L130 140Z', 'poche', False, 'opacity=".25"')
                + R(26, 96, 44, 36, 'terra', True, 'fill-opacity=".35"') + R(80, 96, 44, 36, 'terra', True, 'fill-opacity=".35"')
                + T('M30 104c8 4 28 4 36 0M84 104c8 4 28 4 36 0M30 124c8 -4 28 -4 36 0M84 124c8 -4 28 -4 36 0', 'poche', .6, 'opacity=".5"')
                + R(22, 140, 12, 8, 'mad') + R(116, 140, 12, 8, 'mad'))
p['fechadura'] = (P('M66 82h18v18l-9 6l-9 -6Z', 'ferro') + C(75, 90, 2.6, 'noite', False) + P('M74 91h2l1 6h-4Z', 'noite', False)
                  + T('M84 98c6 4 8 10 6 16', 'ferro', 1.4) + C(92, 118, 5, 'ferro') + C(92, 118, 2, 'mad', False))
obj('arca', '', p, {'tampa': [150, 40], 'fechadura': [104, 110], 'madeira': [12, 116], 'dentro': [12, 62]})

# ------------------------------------------------------------------ 6. masseira
p = {}
p['caixa'] = (P('M14 80L118 80L108 122L24 122Z', 'mad') + P('M14 80L22 70H112L118 80Z', 'noite')
              + T('M18 92H114M21 106H111', 'poche', .6, 'opacity=".45"')
              + R(26, 122, 7, 28, 'mad') + R(99, 122, 7, 28, 'mad') + R(30, 138, 72, 4, 'mad'))
p['massa'] = (P('M22 78C24 54 44 50 56 52C70 54 78 62 80 78Z', 'cpd')
              + T('M34 64c4 -4 10 -5 14 -3M46 70c4 -3 10 -3 14 0', 'gra2', 1, 'opacity=".7"'))
p['pano'] = (P('M66 78C66 58 76 50 90 50C104 50 114 58 116 78L110 84L100 80L90 86L80 80L70 84Z', 'cal')
             + T('M74 58L72 82M84 52V84M96 52L98 82M106 56L110 80', 'verm', 1.6, 'opacity=".75"')
             + T('M70 64H112M68 74H114', 'verm', 1.2, 'opacity=".6"'))
p['tampo'] = (P('M120 150L128 150L150 40L142 40Z', 'mad') + T('M127 145L146 46', 'terra', 1.2, 'opacity=".6"'))
obj('masseira', T('M8 150H156', 'gra2', .8, 'opacity=".5"'), p,
    {'caixa': [10, 104], 'massa': [42, 40], 'pano': [96, 36], 'tampo': [150, 26]})

# ------------------------------------------------------------------ 7. escudela
p = {}
p['aba'] = (P('M34 56C26 50 14 52 12 58C14 66 26 68 36 64Z', 'terra') + E(22, 59, 3.5, 2.2, 'noite', False)
            + P('M126 56C134 50 146 52 148 58C146 66 134 68 124 64Z', 'terra') + E(138, 59, 3.5, 2.2, 'noite', False))
p['bojo'] = (P('M32 60C32 84 50 100 62 102L60 108H100L98 102C110 100 128 84 128 60Z', 'terra')
             + E(80, 60, 48, 12, 'terra') + E(80, 61, 42, 9, 'palha')
             + T('M42 78c10 10 26 14 38 14', 'cal', 1.4, 'opacity=".5"'))
p['colher'] = (T('M96 58L146 24', 'poche', 6) + T('M96 58L146 24', 'cpd', 4.4) + E(90, 62, 10, 6, 'cpd', True, 'transform="rotate(-34 90 62)"'))
p['material'] = (P('M20 140C18 128 30 120 42 122C54 120 62 130 58 142Z', 'terra') + T('M28 130c4 -2 8 -2 12 0', 'mad', 1, 'opacity=".6"')
                 + R(76, 124, 34, 20, 'mad') + E(110, 134, 6, 10, 'cpd') + E(110, 134, 3, 5.5, 'none', True)
                 + P('M124 144l6 -16h16l6 16Z', 'gra') + T('M130 132h16', 'cal', 1.2))
obj('escudela', '', p, {'bojo': [142, 88], 'aba': [22, 40], 'material': [68, 152 - 10], 'colher': [150, 46]})
OBJ['obj/escudela']['n']['material'] = [66, 132]

# ------------------------------------------------------------------ 8. fogareiro de barro
p = {}
p['porta'] = P('M66 142V128a14 12 0 0 1 28 0V142Z', 'noite') + E(80, 140, 10, 2.5, 'gra', False) + T('M72 136l3 -2M84 135l4 -1', 'fogo', 1.2)
p['boca'] = (P('M30 64C30 56 130 56 130 64C130 74 30 74 30 64Z', 'terra') + E(80, 64, 38, 7, 'noite')
             + T('M40 68c20 6 60 6 80 0', 'mad', .8, 'opacity=".5"'))
p['grelha'] = (P('M56 100H104L108 104H52Z', 'ferro') + T(''.join(f'M{x:g} 101.5h2' for x in range(58, 102, 6)), 'noite', 1.6))
p['carvao'] = (C(68, 94, 5, 'ferro') + C(80, 92, 6, 'ferro') + C(92, 95, 4.5, 'ferro') + C(74, 86, 4, 'ferro')
               + C(88, 87, 4, 'ferro') + C(80, 94, 2.4, 'fogo', False) + C(70, 95, 1.6, 'fogo', False) + C(90, 89, 1.6, 'fogo', False)
               + C(70, 60, 5, 'ferro') + C(82, 58, 6, 'ferro') + C(94, 61, 5, 'ferro')
               + C(82, 58, 3, 'fogo', False) + C(70, 61, 2, 'fogo', False) + C(94, 61, 2, 'fogo', False)
               + T('M74 48c-2 -4 2 -6 0 -10M86 46c-2 -4 2 -6 0 -10', 'gra2', 1, 'opacity=".7"'))
b = (P('M34 66L44 144H116L126 66Z', 'terra') + P('M50 80H110V108H50Z', 'noite') + T('M50 80H110V108H50Z', 'mad', 1.4)
     + T('M38 90c30 6 54 6 84 0', 'mad', .8, 'opacity=".4"'))
obj('fogareiro', b, {'porta': p['porta'], 'grelha': p['grelha'], 'carvao': p['carvao'], 'boca': p['boca']},
    {'boca': [18, 62], 'grelha': [140, 102], 'carvao': [80, 24], 'porta': [140, 134]})

# ------------------------------------------------------------------ 9. cântaro
p = {}
p['barro'] = (P('M46 58C14 70 12 110 30 136C34 144 42 150 52 150H58C68 150 76 144 80 136C98 110 96 70 64 58Z', 'terra')
              + T('M26 92c18 6 40 6 58 0M24 104c20 6 42 6 62 0', 'cal', 1.2, 'opacity=".6"')
              + T('M30 80c-6 14 -6 30 0 44', 'cal', 2, 'opacity=".4"'))
p['gargalo'] = (P('M46 60V34L40 26H70L64 34V60Z', 'terra') + E(55, 26, 15, 3.5, 'terra') + E(55, 26, 11, 2.2, 'noite', False))
p['asa'] = T('M64 36C92 34 96 60 80 80', 'poche', 7.6) + T('M64 36C92 34 96 60 80 80', 'terra', 5.6)
rod = pessoa(126, 150, 92, 'pano')
rod += T('M118 98L110 70L118 44', 'pele', 4) + T('M134 98L140 72', 'pele', 4)
rod += E(126, 45, 13, 4.5, 'cal') + T('M115 45c4 -2 8 2 12 -1s8 2 11 0', 'verm', 1.2)
rod += P('M120 41C108 36 110 20 120 18V14H132V18C142 20 144 36 132 41Z', 'terra')
p['rodilha'] = rod
obj('cantaro', '', p, {'gargalo': [22, 30], 'asa': [104, 44], 'barro': [50, 116], 'rodilha': [148, 52]})

# ------------------------------------------------------------------ 10. almotolia
p = {}
p['pega'] = T('M104 66C150 62 150 120 110 128', 'poche', 7.6) + T('M104 66C150 62 150 120 110 128', 'gra', 5.6)
p['corpo'] = (P('M60 62H104L116 142H48Z', 'gra') + E(82, 62, 22, 5, 'gra') + E(82, 142, 34, 5, 'gra2')
              + T('M54 98H110M51 120H113', 'gra2', 1) + T('M64 70L56 136', 'cal', 2.4, 'opacity=".7"'))
p['bico'] = (P('M62 82L16 34L22 30L66 74Z', 'gra') + T('M58 78L20 36', 'cal', 1, 'opacity=".7"'))
p['tampa'] = (P('M15 33L23 25L29 17L19 13Z', 'gra') + C(23, 29, 2.4, 'gra2') + P('M76 58C76 50 88 50 88 58Z', 'gra2') + C(82, 50, 2.5, 'gra2'))
obj('almotolia', '', {'pega': p['pega'], 'bico': p['bico'], 'corpo': p['corpo'], 'tampa': p['tampa']},
    {'bico': [50, 44], 'pega': [148, 96], 'corpo': [82, 106], 'tampa': [36, 10]})
OBJ['obj/almotolia']['n']['tampa'] = [40, 14]

# ------------------------------------------------------------------ 11. braseira
b = T('M32 34V150M128 34V150', 'mad', 4)
p = {}
p['estrado'] = (P('M20 128C20 142 140 142 140 128V136C140 150 20 150 20 136Z', 'mad') + E(80, 128, 60, 14, 'mad')
                + E(80, 128, 46, 9, 'terra', True, 'fill-opacity=".5"')
                + T('M36 124L50 136M124 124L110 136M80 114V119M80 137V142', 'poche', .7, 'opacity=".6"'))
p['bacia'] = (P('M48 112C50 132 110 132 112 112Z', 'bronze') + E(80, 112, 34, 7, 'bronze')
              + T('M46 112c-6 -2 -8 4 -4 6M114 112c6 -2 8 4 4 6', 'bronze', 2.4) + T('M58 122c10 4 34 4 44 0', 'ouro', 1.4))
p['cinza'] = (P('M52 112C56 98 104 98 108 112C96 116 64 116 52 112Z', 'gra') + C(68, 108, 2.2, 'fogo', False)
              + C(84, 104, 2.6, 'fogo', False) + C(96, 109, 2, 'fogo', False) + C(76, 111, 1.6, 'fogo', False)
              + T('M70 94c-2 -4 2 -6 0 -9M90 94c-2 -4 2 -6 0 -9', 'gra2', 1, 'opacity=".6"'))
p['manta'] = (E(80, 26, 64, 9, 'verm') + P('M16 26C14 50 18 66 22 76L36 72L50 78L66 72L80 78L94 72L110 78L124 72L138 76C142 66 146 50 144 26Z', 'verm')
              + T('M34 34C32 50 34 62 36 72M58 36C56 50 58 64 58 76M80 36V78M102 36C104 50 102 64 102 76M126 34C128 50 126 62 124 72', 'poche', .7, 'opacity=".35"')
              + T('M18 66c40 8 84 8 124 0', 'palha', 2.4, 'opacity=".8"'))
obj('braseira', b, p, {'bacia': [132, 108], 'cinza': [80, 88], 'estrado': [148, 146], 'manta': [150, 48]})
OBJ['obj/braseira']['n']['estrado'] = [80, 151]

# ------------------------------------------------------------------ 12. ferro de engomar a carvão
p = {}
p['caixa'] = (P('M14 134H142V100H52C34 102 20 116 14 134Z', 'ferro') + R(12, 134, 132, 6, 'gra2')
              + T('M24 124C30 112 42 106 52 106', 'gra', 1.2, 'opacity=".6"'))
p['respiros'] = ''.join(C(x, 118, 3.4, 'noite') + C(x, 118, 1.6, 'fogo', False) for x in range(62, 136, 14))
p['tampa'] = (P('M46 98C52 84 60 80 70 80H140V96H52Z', 'ferro') + T('M50 99H140', 'fogo', 1.6)
              + C(138, 92, 3.5, 'gra2') + P('M40 92l10 -4l4 10l-8 4Z', 'gra2') + T('M70 80l-2 -6M120 80l2 -6', 'ferro', 3))
p['pega'] = (T('M64 76L60 40M126 76L128 40', 'poche', 5) + T('M64 76L60 40M126 76L128 40', 'ferro', 3.4)
             + R(54, 26, 80, 15, 'mad') + T('M60 32h68', 'terra', 1.2, 'opacity=".6"'))
obj('ferro-carvao', '', {'caixa': p['caixa'], 'respiros': p['respiros'], 'tampa': p['tampa'], 'pega': p['pega']},
    {'caixa': [24, 106], 'tampa': [150, 74], 'respiros': [99, 150], 'pega': [94, 12]})

# ------------------------------------------------------------------ 13. socos e tamancos
p = {}
p['sola'] = P('M18 98C22 112 34 120 50 120H106V104C92 106 60 108 42 106C30 104 22 102 18 98Z', 'cpd') + R(84, 104, 22, 18, 'cpd') \
    + T('M36 112c20 2 44 2 66 0', 'terra', 1, 'opacity=".7"')
p['gaspea'] = (P('M20 98C20 82 42 70 62 70L70 76C80 80 96 82 104 76L106 104C90 106 60 108 42 106C30 104 22 102 20 98Z', 'mad')
               + E(86, 76, 18, 4, 'noite') + T('M30 92c10 -8 22 -12 36 -12', 'terra', 1.4, 'opacity=".6"'))
p['pregos'] = (P('M30 120H106V126H40C34 126 30 124 30 120Z', 'ferro')
               + ''.join(C(x, 104, 2, 'gra') for x in (28, 40, 54, 68, 82, 96)))
tq = pessoa(134, 150, 84, 'azul')
tq += R(122, 112, 24, 6, 'mad', True)  # avental
tq += T('M126 98L112 80', 'pele', 4) + T('M112 80L108 66', 'mad', 3) + R(102, 60, 14, 7, 'ferro', True, 'transform="rotate(-20 109 63)"')
tq += T('M142 98L150 112', 'pele', 4) + P('M140 112h18v8h-18z', 'cpd')
p['tamanqueiro'] = tq
obj('socos', T('M8 150H154', 'gra2', .8, 'opacity=".5"'), {'sola': p['sola'], 'gaspea': p['gaspea'], 'pregos': p['pregos'], 'tamanqueiro': p['tamanqueiro']},
    {'sola': [12, 118], 'gaspea': [52, 54], 'pregos': [66, 142], 'tamanqueiro': [134, 32]})

# ------------------------------------------------------------------ 14. arado
b = (R(0, 136, 160, 24, 'terra', False) + T('M0 136H160', 'mad', 1)
     + T('M6 146h20M40 152h24M110 150h30', 'mad', 1, 'opacity=".5"') + T('M108 112L116 132', 'mad', 4))
p = {}
p['relha'] = P('M72 136L98 128L102 136L98 142Z', 'ferro') + P('M96 126H138V136H96Z', 'mad')
p['rabica'] = (T('M134 132L148 60', 'poche', 6.6) + T('M134 132L148 60', 'mad', 5) + T('M140 64h14', 'poche', 6) + T('M140 64h14', 'mad', 4.4))
p['temao'] = T('M120 126C100 100 70 84 38 72', 'poche', 6.6) + T('M120 126C100 100 70 84 38 72', 'mad', 5) + C(38, 72, 3, 'ferro')
canga = P('M6 70V44C6 34 18 28 34 28C50 28 62 34 62 44V70H52a8 8 0 0 0 -16 0H32a8 8 0 0 0 -16 0Z', 'cpd')
canga += C(22, 46, 5, 'verm') + C(46, 46, 5, 'verm') + C(34, 40, 3.4, 'azul') + T('M12 56h44', 'verm', 1.6) + T('M10 62h48', 'verde', 1.2)
p['canga'] = canga
obj('arado', b, {'temao': p['temao'], 'relha': p['relha'], 'rabica': p['rabica'], 'canga': p['canga']},
    {'relha': [80, 150], 'rabica': [132, 46], 'temao': [74, 106], 'canga': [34, 14]})

# ------------------------------------------------------------------ 15. foice
p = {}
p['lamina'] = (P('M60 112C26 92 22 46 56 28C82 14 112 22 122 44C106 32 84 30 68 40C46 54 50 88 68 104Z', 'gra')
               + T('M64 100C50 86 50 56 70 44C84 36 102 36 116 42', 'cal', 1.2, 'opacity=".8"')
               + T(''.join(f'M{70 - 14 * math.cos(math.radians(a)) + 0:.1f} {72 - 34 * math.sin(math.radians(a)):.1f}l-2 1' for a in range(-60, 1, 15)), 'poche', .6))
p['cabo'] = P('M58 108L70 104L64 150L52 150Z', 'mad') + T('M56 140h10M56 128h10', 'terra', 1, 'opacity=".6"') + R(55, 104, 16, 6, 'ferro', True, 'transform="rotate(-16 63 107)"')
mol = ''.join(T(f'M{x:g} 150L{x + (x - 130) * .4:g} 70', 'palha', 2) for x in range(118, 144, 4))
mol += T(''.join(f'M{x:g} 150L{x + (x - 130) * .4:g} 70' for x in range(118, 144, 4)), 'mad', .4)
mol += ''.join(E(x + (x - 130) * .4, 62, 3.4, 9, 'palha', True, f'transform="rotate({(x - 130) * 2:g} {x + (x - 130) * .4:g} 62)"') for x in range(118, 144, 4))
mol += R(114, 118, 32, 6, 'palha') + T('M114 121h32', 'mad', 1)
p['molho'] = mol
ded = T('M84 156L102 112', 'pano', 9) + C(104, 106, 8, 'pele')
ded += ''.join(R(108, 96 + 6 * i, 12, 5, 'cpd') for i in range(3))
p['dedeiras'] = ded
obj('foice', '', {'molho': p['molho'], 'lamina': p['lamina'], 'cabo': p['cabo'], 'dedeiras': p['dedeiras']},
    {'lamina': [26, 30], 'cabo': [38, 138], 'dedeiras': [88, 92], 'molho': [150, 40]})

# ------------------------------------------------------------------ 16. relógio de sol
b = R(56, 130, 28, 22, 'gra') + R(50, 150, 40, 6, 'gra2')
p = {}
mo = R(20, 44, 100, 88, 'gra') + R(24, 48, 92, 80, 'gra', True, 'fill-opacity="0"')
mo += T(raios(70, 54, 10, 62, 13, 0, 180).replace('L', 'L'), 'gra2', 1)
mo += T('M28 54H112', 'gra2', 1)
mo += ''.join(C(70 + 52 * math.cos(math.radians(a)), 54 + 52 * math.sin(math.radians(a)), 1.4, 'poche', False) for a in range(15, 166, 30))
p['mostrador'] = mo
p['data'] = (R(50, 112, 40, 14, 'cal', True) + T('M57 116v7M62 116h5l-3 7M76 116h-5v3.2h4.5v3.8h-4.5M83 123v-7l-4 5h6', 'poche', 1.1))
p['ponteiro'] = (T('M70 54L94 90', 'poche', .9, 'opacity=".45"') + P('M70 54L94 90', 'none', False, 'stroke="var(--m-gra2)" stroke-width="5" stroke-opacity=".55" stroke-linecap="round"')
                 + T('M70 54L70 92', 'poche', 4.6) + T('M70 54L70 92', 'ferro', 3) + C(70, 54, 3, 'ferro'))
p['nuvens'] = C(124, 28, 14, 'ouro') + T(raios(124, 28, 17, 23, 8), 'ouro', 2) + nuvem(128, 36, 1.1, 'cal')
obj('relogio-sol', b, p, {'mostrador': [10, 86], 'ponteiro': [84, 64], 'data': [104, 120], 'nuvens': [148, 60]})

# ------------------------------------------------------------------ 17. bacio e cadeira-retrete
p = {}
cad = R(16, 22, 8, 62, 'mad') + R(80, 22, 8, 62, 'mad') + R(16, 22, 72, 10, 'mad') + R(24, 40, 56, 30, 'terra', True, 'fill-opacity=".5"')
cad += P('M16 84H88L96 76H24Z', 'mad') + E(56, 80, 18, 3, 'noite')
cad += R(16, 84, 72, 46, 'mad') + R(24, 92, 56, 34, 'noite') + R(16, 130, 8, 20, 'mad') + R(80, 130, 8, 20, 'mad')
cad += P('M88 84L96 76V122L88 130Z', 'mad') + P('M88 84L96 76V122L88 130Z', 'poche', False, 'opacity=".25"')
p['cadeira'] = cad
p['bacia'] = P('M30 108C32 124 74 124 76 108Z', 'cal') + E(53, 108, 23, 5, 'cal') + T('M30 110h46', 'azul', 1.6)
p['bacio'] = (P('M104 126C104 152 146 152 146 126Z', 'cal') + E(125, 126, 22, 5, 'cal') + E(125, 126, 18, 3.4, 'noite', False)
              + T('M106 128h38', 'azul', 1.6) + T('M146 132c8 0 8 10 0 10', 'cal', 3.6) + T('M146 132c8 0 8 10 0 10', 'poche', .6))
p['urinol'] = (P('M110 92C104 84 108 74 118 72L126 52L132 54L128 74C138 78 138 90 130 94Z', 'agua', True, 'fill-opacity=".8"')
               + E(129, 52, 5, 2.2, 'agua', True, 'transform="rotate(20 129 52)"') + T('M114 86c0 -6 4 -10 8 -10', 'cal', 1.4, 'opacity=".7"'))
obj('bacio', T('M6 150H156', 'gra2', .8, 'opacity=".5"'), p,
    {'bacio': [150, 112], 'cadeira': [52, 12], 'bacia': [52, 140], 'urinol': [148, 60]})
OBJ['obj/bacio']['n']['bacio'] = [125, 112 - 0]

# ------------------------------------------------------------------ 18. máquina de costura
b = (R(8, 66, 144, 8, 'mad') + P('M36 66V54H44V36C44 28 52 24 60 24H116C124 24 130 30 130 38V66H118V40H58V66Z', 'ferro')
     + C(132, 46, 9, 'gra2') + R(110, 74, 6, 72, 'ferro', False) + R(54, 74, 6, 72, 'ferro', False)
     + T('M57 100L113 100M57 120L113 120', 'ferro', 2) + T('M70 64h20', 'ouro', 1.2))
p = {}
p['agulha'] = (R(36, 30, 14, 24, 'ferro') + R(40, 54, 4, 8, 'gra') + T('M42 62V68', 'gra2', 1.4) + T('M44 54V66', 'gra2', 1)
               + R(36, 66, 14, 0.1, 'none', False) + T('M30 66h22', 'cal', 1.6) + T('M50 24L50 16', 'gra2', 1) + R(46, 10, 8, 8, 'cal'))
p['gaveta'] = (R(10, 74, 40, 50, 'mad') + T('M10 90.5H50M10 107H50', 'poche', .8) + C(30, 82, 2, 'ouro') + C(30, 98.5, 2, 'ouro') + C(30, 115, 2, 'ouro'))
p['roda'] = (C(126, 104, 22, 'none') + C(126, 104, 22, 'ferro', False, 'fill-opacity="0" stroke="var(--m-ferro)" stroke-width="4"')
             + T(raios(126, 104, 3, 20, 6), 'ferro', 2) + C(126, 104, 3.4, 'gra2') + T('M144 92L138 48', 'mad', 1.4) + T('M122 82L128 50', 'mad', 1.4))
p['pedal'] = (P('M60 136H112L116 146H56Z', 'ferro') + T('M66 141h44', 'gra2', 1) + T('M104 138L120 116', 'gra2', 2))
obj('maquina-costura', b, {'gaveta': p['gaveta'], 'roda': p['roda'], 'pedal': p['pedal'], 'agulha': p['agulha']},
    {'agulha': [22, 40], 'pedal': [86, 128], 'roda': [150, 132], 'gaveta': [30, 140]})

# ------------------------------------------------------------------ 19. telefonia
p = {}
p['caixa'] = (P('M26 146V60C26 24 50 12 80 12C110 12 134 24 134 60V146Z', 'mad') + R(22, 142, 116, 6, 'mad')
              + T('M32 140V62C32 30 54 18 80 18C106 18 128 30 128 62V140', 'terra', 1, 'opacity=".6"'))
p['altifalante'] = (P('M42 92V60C42 38 58 28 80 28C102 28 118 38 118 60V92Z', 'lan')
                    + T('M60 92V40M80 92V30M100 92V40M42 70H118', 'mad', 3))
p['mostrador'] = (R(44, 98, 72, 18, 'palha') + T(''.join(f'M{x:g} 100v5' for x in range(50, 112, 6)), 'mad', .8)
                  + T('M84 99v16', 'verm', 1.4) + T('M50 111h58', 'mad', .6, 'opacity=".6"'))
p['botoes'] = (C(54, 130, 8, 'ferro') + C(54, 130, 3, 'gra2', False) + C(106, 130, 8, 'ferro') + C(106, 130, 3, 'gra2', False))
obj('telefonia', '', p, {'caixa': [146, 34], 'botoes': [80, 131], 'mostrador': [146, 107], 'altifalante': [80, 62]})

# ------------------------------------------------------------------ 20. televisão a preto e branco
b = R(18, 40, 114, 74, 'mad') + R(20, 42, 110, 70, 'terra', False, 'opacity=".25"')
p = {}
p['ecra'] = (R(26, 48, 78, 58, 'gra2', True, 'rx="10"') + R(30, 52, 70, 50, 'gra', False, 'rx="8"')
             + C(64, 70, 7, 'gra2', False) + P('M52 100C52 86 76 86 76 100Z', 'gra2', False)
             + T('M30 60h70M30 76h70M30 92h70', 'cal', .6, 'opacity=".5"') + T('M34 58c4 -4 10 -5 14 -4', 'cal', 2, 'opacity=".8"'))
p['botoes'] = (C(118, 62, 6, 'ferro') + C(118, 80, 6, 'ferro') + T('M112 92h12M112 96h12M112 100h12M112 104h12', 'poche', .8))
p['antena'] = (E(75, 38, 12, 4, 'cal') + P('M66 38C66 30 84 30 84 38Z', 'ferro')
               + T('M72 32L40 4M78 32L118 6', 'poche', 2.6) + T('M72 32L40 4M78 32L118 6', 'gra', 1.4) + C(40, 4, 2, 'gra') + C(118, 6, 2, 'gra'))
p['movel'] = (R(12, 114, 126, 8, 'mad') + P('M24 122L16 152M126 122L134 152', 'none', False, 'stroke="var(--m-mad)" stroke-width="5" stroke-linecap="round"')
              + R(22, 136, 106, 5, 'mad') + P('M40 114h70v5c-4 4 -6 4 -10 0c-4 4 -6 4 -10 0c-4 4 -6 4 -10 0c-4 4 -6 4 -10 0c-4 4 -6 4 -10 0c-4 4 -6 4 -10 0c-4 4 -6 4 -10 0Z', 'cal'))
obj('televisao', b, {'movel': p['movel'], 'ecra': p['ecra'], 'botoes': p['botoes'], 'antena': p['antena']},
    {'ecra': [65, 30], 'antena': [140, 24], 'botoes': [148, 80], 'movel': [148, 136]})
OBJ['obj/televisao']['n']['ecra'] = [65, 77]

# ------------------------------------------------------------------ 21. bicicleta
roda = lambda cx, cy: (C(cx, cy, 27, 'none', False, 'stroke="var(--m-ferro)" stroke-width="4"') + C(cx, cy, 24, 'none', False, 'stroke="var(--m-gra2)" stroke-width="1"')
                       + T(raios(cx, cy, 2, 24, 12), 'gra2', .5) + C(cx, cy, 2.5, 'gra2'))
b = (roda(34, 116) + roda(126, 116)
     + T('M76 118L64 66M64 66L114 66M76 118L114 66M76 118L34 116M34 116L64 66M114 66L126 116M114 66L110 54M100 50L118 50', 'azul', 3.4)
     + P('M56 62h18l-2 -5h-14Z', 'ferro'))
p = {}
p['grade'] = (T('M20 82H62M34 116L26 82M34 116L42 82', 'gra2', 2) + P('M18 82L22 60H64L62 82Z', 'palha')
              + T('M22 68h40M21 75h41M30 60v22M40 60v22M50 60v22', 'terra', 1, 'opacity=".8"'))
p['corrente'] = (C(76, 118, 9, 'none', False, 'stroke="var(--m-ferro)" stroke-width="2.6" stroke-dasharray="2 1.4"')
                 + T('M76 109L34 112M76 127L34 120', 'ferro', 2.4, 'stroke-dasharray="2 1.4"') + C(34, 116, 4.5, 'none', False, 'stroke="var(--m-ferro)" stroke-width="2.4"'))
p['pedais'] = T('M76 118L86 136M76 118L66 100', 'gra2', 3.4) + R(80, 135, 14, 5, 'ferro') + R(58, 97, 14, 5, 'ferro')
p['farol'] = (P('M118 56h12a6 6 0 0 1 0 12h-12Z', 'cal') + E(131, 62, 3, 6, 'palha') + P('M134 56L156 48V76L134 68Z', 'palha', False, 'opacity=".45"')
              + R(128, 88, 6, 10, 'gra2', True, 'transform="rotate(-20 131 93)"'))
obj('bicicleta', b, {'grade': p['grade'], 'corrente': p['corrente'], 'pedais': p['pedais'], 'farol': p['farol']},
    {'pedais': [100, 146], 'corrente': [54, 138], 'farol': [146, 34], 'grade': [40, 46]})

# ------------------------------------------------------------------ 22. telefone de disco
b = P('M36 136L46 80C48 74 112 74 114 80L124 136Z', 'ferro') + R(30, 134, 100, 8, 'ferro')
p = {}
p['fio'] = (corda('M30 64C14 72 22 80 10 86C24 90 12 98 26 102C12 108 24 114 30 120', 'ferro', 2.2)
            + corda('M124 138C140 146 146 130 150 150', 'ferro', 2.2) + R(140, 146, 18, 10, 'gra'))
p['auscultador'] = (P('M30 58C30 50 40 46 50 50L110 50C120 46 130 50 130 58L130 66C120 70 110 64 110 64H50C50 64 40 70 30 66Z', 'ferro')
                    + E(30, 62, 7, 10, 'ferro') + E(130, 62, 7, 10, 'ferro') + T('M50 54H110', 'gra2', 1.2, 'opacity=".7"'))
p['disco'] = (C(80, 108, 22, 'cal') + ''.join(C(80 + 15 * math.cos(math.radians(a)), 108 + 15 * math.sin(math.radians(a)), 3.4, 'ferro', False) for a in range(-60, 230, 30))
              + C(80, 108, 7, 'gra') + P('M98 120l6 4', 'none', False, 'stroke="var(--m-gra2)" stroke-width="2"'))
p['campainha'] = (P('M120 30C120 14 146 14 146 30Z', 'bronze') + R(118, 30, 30, 3, 'bronze') + C(133, 35, 2.4, 'ferro')
                  + T('M112 18a16 16 0 0 1 4 -10M154 18a16 16 0 0 0 -4 -10M108 26a22 22 0 0 1 2 -16', 'bronze', 1.6))
obj('telefone-disco', b, {'campainha': p['campainha'], 'fio': p['fio'], 'auscultador': p['auscultador'], 'disco': p['disco']},
    {'disco': [80, 108], 'auscultador': [80, 34], 'campainha': [100, 14], 'fio': [10, 116]})


# ------------------------------------------------------------------ verificar e escrever
def verifica():
    cont = json.loads((aqui.parent / 'conteudo' / 'objetos.json').read_text())
    for o in cont['objetos']:
        k = 'obj/' + o['id']
        x = OBJ[k]
        ids = [q['id'] for q in o['pecas']]
        assert set(ids) == set(x['p']) == set(x['n']), (k, ids, list(x['p']))
        pts = [x['n'][i] for i in ids]
        for i, (a, b_) in enumerate(pts):
            assert 8.5 <= a <= 151.5 and 8.5 <= b_ <= 151.5, (k, ids[i], a, b_)
            for j in range(i):
                d = math.dist(pts[i], pts[j])
                assert d >= 18, (k, ids[i], ids[j], d)


if __name__ == '__main__':
    verifica()
    (aqui / 'objetos.json').write_text(json.dumps(OBJ, ensure_ascii=False, separators=(',', ':')))
    print(len(OBJ), 'desenhos')
