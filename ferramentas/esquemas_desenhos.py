"""Desenhos dos esquemas «Ler um monumento» acrescentados a 17 nov 2026 (lotes A e B).

Cada entrada: id → (viewBox, svg só com traço, [posição de cada número], pela ordem dos elementos em comum/esquemas.json).
Desenhos próprios do De Caminho (CC BY 4.0), no mesmo estilo de traço dos sete primeiros (palavras_site.py).
Usado por palavras_site.py.
"""
import math

L = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'
F = 'fill="currentColor" stroke="none"'


def g(*partes):
    return f'<g {L}>' + ''.join(partes) + '</g>'


def p(d, extra=''):
    return f'<path d="{d}"{(" " + extra) if extra else ""}/>'


def pol(pts, fechar=True):
    return 'M' + ' L'.join(f'{x:g} {y:g}' for x, y in pts) + (' Z' if fechar else '')


def arco(cx, cy, r, a0=180, a1=360):
    """arco de circunferência de a0 a a1 graus (0 = direita, 270 = cima, sentido dos ponteiros no ecrã)"""
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    grande = 1 if (a1 - a0) % 360 > 180 else 0
    return f'M{x0:.1f} {y0:.1f}A{r} {r} 0 {grande} 1 {x1:.1f} {y1:.1f}'


def raios(cx, cy, r0, r1, angs):
    return ''.join(f'M{cx + r0 * math.cos(math.radians(a)):.1f} {cy + r0 * math.sin(math.radians(a)):.1f}'
                   f'L{cx + r1 * math.cos(math.radians(a)):.1f} {cy + r1 * math.sin(math.radians(a)):.1f}' for a in angs)


def ameias(x0, x1, y, h=8, w=10, gap=8):
    d, x = '', x0
    while x + w <= x1 + .1:
        d += f'M{x} {y}v-{h}h{w}v{h}'
        x += w + gap
    return d


def grelha(x0, y0, x1, y1, passo):
    d = ''.join(f'M{x} {y0}V{y1}' for x in range(int(x0 + passo), int(x1), passo))
    return d + ''.join(f'M{x0} {y}H{x1}' for y in range(int(y0 + passo), int(y1), passo))


def ondas(x0, x1, y, a=4, w=20):
    d, x = f'M{x0} {y}', x0
    while x < x1:
        d += f'q{w / 4:g} -{a} {w / 2:g} 0t{w / 2:g} 0'
        x += w
    return d


def escudo(cx, cy, w, h):
    return f'M{cx - w / 2:g} {cy - h / 2:g}H{cx + w / 2:g}V{cy + h / 2 - w / 2:g}a{w / 2:g} {w / 2:g} 0 0 1 -{w:g} 0Z'


def quinas(cx, cy, s=6):
    return ''.join(f'<rect x="{cx + dx - s / 2:g}" y="{cy + dy - s * .6:g}" width="{s:g}" height="{s * 1.2:g}" rx="1"/>'
                   for dx, dy in ((0, -s * 1.5), (-s * 1.3, 0), (0, 0), (s * 1.3, 0), (0, s * 1.5)))


D = {}

# ---------- Lote A ----------
# ponte: tabuleiro, guarda, arco, aduela, chave-arco, talhamar, pegao, olhal
D['ponte'] = ('0 0 320 215', g(
    p(ondas(0, 320, 192, 3, 24), 'opacity=".6"'), p(ondas(10, 300, 204, 3, 30), 'opacity=".35"'),
    p('M10 76L160 50L310 76'), p('M10 62L160 36L310 62'), p('M10 62v14M310 62v14'),
    p('M10 76V188M310 76V188'),
    p('M28 188V158a38 38 0 0 1 76 0V188'), p('M120 188V140a40 40 0 0 1 80 0V188'), p('M216 188V158a38 38 0 0 1 76 0V188'),
    p(arco(160, 140, 52)), p(raios(160, 140, 40, 52, range(195, 346, 15))),
    p('M155 99l-2-11h14l-2 11z'),
    p('M104 188V160l8-14 8 14V188'), p('M200 188V160l8-14 8 14V188'),
    '<circle cx="112" cy="118" r="7"/><circle cx="208" cy="118" r="7"/>'),
    [(232, 92), (60, 46), (66, 166), (113, 98), (160, 70), (112, 172), (208, 172), (112, 132)])

# aqueduto: aqueduto, arcada, pilar, caleira, respiradouro, mae-dagua, chafariz
_arcs = ''.join(f'M{x} 215V88a18 18 0 0 1 36 0V215' for x in range(22, 230, 50))
D['aqueduto'] = ('0 0 320 235', g(
    p('M0 222H320', 'opacity=".5"'), p('M8 40H252V64H8z'), p('M14 52H246', 'stroke-dasharray="5 4" opacity=".7"'),
    p('M8 64V215H252V64'), p(_arcs), p('M150 40V24h16v16M146 24l12-10 12 10'),
    p('M252 46h56v120h-56'), p('M246 46l34-22 34 22'), p('M268 166v-26h24v26'),
    p('M262 200h40v18h-40z'), p('M282 200v-14'), p('M282 186h-8v6', 'stroke-width="1.6"'), p('M274 194v8', 'stroke-dasharray="2 3"')),
    [(36, 150), (87, 108), (65, 175), (110, 52), (158, 8), (280, 110), (230, 205)])

# chafariz: espaldar, remate, brasao, carranca, bica, tanque, bebedouro
D['chafariz'] = ('0 0 270 260', g(
    p('M50 200V66H210V200'), p('M44 66H216'), p('M50 66L130 32L210 66'), '<circle cx="130" cy="22" r="7"/>',
    p('M60 66v-10h8v10M192 66v-10h8v10'), p(escudo(130, 100, 28, 34)), p('M130 85v28M118 98h24'),
    '<circle cx="130" cy="148" r="13"/>', p('M124 145h2M134 145h2M125 154c3 2 7 2 10 0'),
    p('M130 161v10'), p('M130 171c0 8 0 16 0 22', 'stroke-dasharray="3 3"'),
    p('M36 200H224V236H36z'), p('M42 212H218', 'stroke-dasharray="6 4" opacity=".6"'),
    p('M224 216H262V236H224'), p('M228 224H258', 'stroke-dasharray="4 3" opacity=".6"')),
    [(84, 168), (150, 22), (172, 100), (100, 148), (148, 182), (90, 228), (246, 206)])

# azulejo: silhar, cercadura, barra, cartela, figura-avulsa, azulejo-padrao, registo
_pad = ''.join(f'M{x + 9.5} {y}l9.5 9.5-9.5 9.5-9.5-9.5z' for x in range(15, 196, 19) for y in range(150, 207, 19))
_avl = ''.join(f'<circle cx="{x + 10}" cy="{y + 10}" r="2.5"/>' for x in range(225, 300, 20) for y in range(15, 90, 20) if (x + y) % 40 == 0)
D['azulejo'] = ('0 0 320 240', g(
    p('M15 15H205V122H15z'), p('M27 27H193V110H27z'), p(''.join(f'M{x} 15v12M{x} 110v12' for x in range(35, 195, 16)), 'opacity=".55"'),
    p('M40 92q30-8 60 0t60 0t30 0', 'opacity=".7"'), p('M80 88l12-34 8 34M92 54l20 20H92M70 88h50l-8 8H78z'),
    p('M84 108c4-6 48-6 52 0v12c-4 6-48 6-52 0z'), p('M96 114h28', 'opacity=".7"'),
    p('M15 128H205V138H15z'), p(''.join(f'M{x} 128l5 10' for x in range(18, 205, 10)), 'opacity=".55"'),
    p('M15 144H205V225H15z'), p(grelha(15, 144, 205, 225, 19), 'opacity=".35"'), p(_pad, 'opacity=".7"'),
    p('M225 15H305V95H225z'), p(grelha(225, 15, 305, 95, 20), 'opacity=".4"'), _avl,
    p('M238 128H292V196H238z'), p('M232 128L265 108L298 128'), '<circle cx="265" cy="146" r="7"/>', p('M253 186c0-18 5-28 12-28s12 10 12 28z'),
    p('M246 204h38', 'opacity=".7"')),
    [(36, 185), (196, 70), (110, 133), (110, 100), (265, 55), (176, 185), (265, 220)])

# solar: brasao, portal, sacada, cunhal, beiral, escadaria, alpendre, sobrado, loja, capela-privativa
D['solar'] = ('0 0 340 240', g(
    p('M0 228H340', 'opacity=".5"'), p('M40 228V82H260V228'), p('M30 82H270L246 52H54z'), p(''.join(f'M{x} 82v5' for x in range(36, 268, 8)), 'opacity=".6"'),
    p('M40 82h9V228H40M251 82h9V228'), p('M49 154H251', 'opacity=".5"'),
    p(escudo(150, 66, 18, 22)),
    p('M132 228V188a18 18 0 0 1 36 0V228'), p('M126 228V186a24 24 0 0 1 48 0V228', 'opacity=".55"'),
    p('M138 146V102h24v44'), p('M128 146h44v5h-44z'), p('M128 146v-14h44v14'), p('M134 132v14M142 132v14M150 132v14M158 132v14M166 132v14', 'stroke-width="1.4"'),
    p('M70 96h24v34H70zM206 96h24v34h-24z'), p('M74 186h14v16H74zM212 186h14v16h-14z'),
    p('M260 82H330L320 70H262'), p('M260 154H330'), p('M282 154V88M314 154V88'),
    p('M330 228l-8-8h-6l-8-8h-6l-8-8h-6l-8-8h-6l-8-8h-6l-8-8h-6l-8-8'), p('M330 228V154'),
    p('M2 228V128H38V228'), p('M0 128L20 104L40 128'), p('M20 104V90M14 96h12'), p('M14 228V204a6 6 0 0 1 12 0V228')),
    [(150, 40), (150, 206), (190, 124), (44, 120), (100, 66), (296, 205), (298, 120), (100, 140), (100, 210), (20, 160)])

# brasao: escudo, esquartelado, quinas, bordadura, elmo, paquife, timbre, coronel
_cast = ''.join(f'M{x - 4} {y + 3}v-6h2v2h2v-2h2v2h2v-2h2v6z' for x, y in ((66, 140), (66, 175), (66, 210), (174, 140), (174, 175), (174, 210), (120, 260)))
D['brasao'] = ('0 0 240 300', g(
    p(escudo(120, 190, 120, 140)), p(escudo(120, 190, 96, 116)), p(_cast, 'stroke-width="1.3"'),
    p('M120 132V248M72 186H168'), quinas(96, 160), p('M126 140l36 40', 'stroke-width="1.5"'),
    p('M84 200l3 7h7l-6 4 2 7-6-4-6 4 2-7-6-4h7zM106 220l2 5h5l-4 3 1 5-4-3-4 3 1-5-4-3h5z', 'stroke-width="1.3"'),
    p('M136 230v-24h20v24M136 206v-5h4v3h4v-3h4v3h4v-3h4v5', 'stroke-width="1.4"'),
    p('M98 104c0-26 10-40 22-40s22 14 22 40z'), p('M104 82h32M104 90h32', 'stroke-width="1.4"'), p('M120 64v40', 'stroke-width="1.4"'),
    p('M98 92c-30 0-44 22-40 60 8-14 14-22 26-22-10 10-14 22-12 34 8-14 16-22 26-24'),
    p('M142 92c30 0 44 22 40 60-8-14-14-22-26-22 10 10 14 22 12 34-8-14-16-22-26-24'),
    p('M112 62c-6-8-4-18 2-24l4 6 4-10 4 10 4-6c6 6 8 16 2 24z'),
    p('M92 120l-4-14 12 6 8-10 6 10 6-10 8 10 12-6-4 14z')),
    [(150, 250), (148, 160), (96, 140), (66, 228), (120, 76), (52, 128), (120, 30), (162, 112)])

# farol: cupula, lanterna, optica, varandim, torre-farol, casa-faroleiro
D['farol'] = ('0 0 240 290', g(
    p('M0 272q30-10 60-4t60 4 60-6 60 2', 'opacity=".5"'), p('M94 270L105 92H135L146 270'),
    p('M100 130H140M98 170H142M96 210H144', 'opacity=".55"'), p('M117 270v-24a3 3 0 0 1 6 0v24'),
    p('M86 92H154'), p('M90 92V80H150V92'), p('M98 80v12M106 80v12M114 80v12M122 80v12M130 80v12M138 80v12M146 80v12', 'stroke-width="1.3"'),
    p('M104 80V48H136V80'), p('M112 48v32M128 48v32', 'stroke-width="1.3"'), p('M104 48a16 12 0 0 1 32 0'), p('M120 36V22'), '<circle cx="120" cy="38" r="2.5"/>',
    p('M114 56h12M112 62h16M114 68h12', 'stroke-width="1.3"'), p('M100 62H40M140 62H200M100 56L48 36M140 56l52-20', 'stroke-dasharray="4 5" opacity=".7"'),
    p('M150 270V228H224V270'), p('M144 230L187 204L230 230'), p('M162 244h14v12h-14zM196 244h14v26h-14')),
    [(120, 18), (88, 54), (152, 72), (164, 92), (78, 180), (196, 214)])

# moinho-vento: capelo, mastro, velas, buzios, rabo, mo, tremonha
_ang = [i * 45 - 22.5 for i in range(8)]
_ext = [(130 + 86 * math.cos(math.radians(a)), 92 + 86 * math.sin(math.radians(a))) for a in _ang]
_vel = ''.join(f'M130 92L{x:.0f} {y:.0f}' for x, y in _ext)
_pano = ''.join(p(f'M{130 + 20 * math.cos(math.radians(a)):.0f} {92 + 20 * math.sin(math.radians(a)):.0f}L{_ext[i][0]:.0f} {_ext[i][1]:.0f}'
                  f'L{130 + 62 * math.cos(math.radians(a + 26)):.0f} {92 + 62 * math.sin(math.radians(a + 26)):.0f}Z', 'opacity=".75"')
                for i, a in enumerate(_ang) if i % 2 == 0)
_cord = ' '.join(f'{x:.0f} {y:.0f}' for x, y in _ext + _ext[:1])
D['moinho-vento'] = ('0 0 260 300', g(
    p('M0 280H260', 'opacity=".5"'), p('M98 280V118H162V280'), p('M90 118L130 72L170 118Z'),
    p('M120 280V256a10 10 0 0 1 20 0V280'), p('M124 136h12v14h-12z'),
    p(_vel), _pano, f'<polyline points="{_cord}" stroke-width="1" opacity=".6"/>',
    ''.join(f'<circle cx="{(_ext[i][0] + _ext[(i + 1) % 8][0]) / 2:.0f}" cy="{(_ext[i][1] + _ext[(i + 1) % 8][1]) / 2:.0f}" r="3.5"/>' for i in range(0, 8, 2)),
    '<circle cx="130" cy="92" r="7"/>', p('M164 104L232 270M226 270h14'),
    p('M106 230V170H154V230', 'stroke-dasharray="3 4" opacity=".7"'), p('M112 212h36v7h-36zM112 220h36v7h-36z'), p('M116 182h28l-10 18h-8z')),
    [(130, 60), (148, 92), (54, 140), (196, 12), (220, 226), (88, 216), (90, 184)])

# moinho-agua: acude, levada, roda-de-agua, carreto, mo, tremonha
D['moinho-agua'] = ('0 0 320 240', g(
    p(ondas(0, 320, 214, 3, 24), 'opacity=".6"'), p('M8 214V188H64V214'), p('M14 188c4-6 10-6 14 0s10 6 14 0 10-6 16 0', 'opacity=".6"'),
    p('M64 170H150M64 180H140'), p('M70 175H136', 'stroke-dasharray="5 4" opacity=".6"'), p('M150 170c6 2 8 8 8 14', 'stroke-dasharray="3 3"'),
    '<circle cx="178" cy="172" r="40"/><circle cx="178" cy="172" r="6"/>', p(raios(178, 172, 6, 40, range(0, 360, 45))),
    p(raios(178, 172, 40, 50, range(0, 360, 30))),
    p('M196 214V92H306V214'), p('M188 94L251 52L314 94'), p('M178 172H226', 'stroke-dasharray="4 3"'),
    '<circle cx="232" cy="172" r="15"/>', p(raios(232, 172, 15, 20, range(0, 360, 30)), 'stroke-width="1.5"'), p('M248 172H264V132', 'stroke-dasharray="4 3"'),
    p('M196 150H306', 'opacity=".5"'), p('M244 130h44v7h-44zM244 138h44v7h-44z'), p('M250 104h32l-10 20h-12z')),
    [(36, 200), (100, 160), (150, 214), (232, 196), (296, 140), (296, 110)])

# forte: baluarte, cortina, revelim, fosso, guarita, troneira, paiol, praca-armas
_star = [(122, 90), (122, 78), (50, 50), (78, 122), (90, 122), (90, 178), (78, 178), (50, 250), (122, 222), (122, 210), (178, 210), (178, 222),
         (250, 250), (222, 178), (210, 178), (210, 122), (222, 122), (250, 50), (178, 78), (178, 90)]
_fos = [(150 + (x - 150) * 1.22, 150 + (y - 150) * 1.22) for x, y in _star]
D['forte'] = ('0 0 300 300', g(
    p(pol(_star)), p(pol(_fos), 'stroke-dasharray="6 5" opacity=".7"'), p('M120 234L150 276L180 234Z'),
    p('M144 210v-8h12v8'), ''.join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in ((56, 56), (244, 56), (56, 244), (244, 244))),
    p('M80 118h6M80 182h6M214 118h6M214 182h6M118 80v6M182 80v6M118 214v6M182 214v6', 'stroke-width="3"'),
    p('M176 104h22v16h-22z'), p('M176 104l11-7 11 7'), p('M112 132H164V184H112z', 'stroke-dasharray="3 4" opacity=".6"')),
    [(72, 72), (150, 90), (150, 252), (270, 150), (244, 34), (100, 118), (187, 128), (138, 160)])

# muralha: cerca, porta-vila, arco, nicho, cubelo, adarve, ameias, matacaes, barbaca
D['muralha'] = ('0 0 320 260', g(
    p('M0 244H320', 'opacity=".5"'), p('M0 84H90M230 84H320'), p(ameias(0, 90, 84)), p(ameias(232, 320, 84)), p('M0 244V84M320 244V84', 'opacity="0"'),
    p('M0 96H90M230 96H320', 'stroke-dasharray="4 4" opacity=".7"'),
    p('M90 244V64H130V244M190 244V64H230V244'), p(ameias(90, 130, 64)), p(ameias(190, 230, 64)), p('M100 64v180M220 64v180', 'opacity=".35"'),
    p('M130 244V94H190V244'), p(ameias(132, 190, 94)), p('M145 244V184a15 15 0 0 1 30 0V244'),
    p('M152 150V130a8 8 0 0 1 16 0V150z'), '<circle cx="160" cy="134" r="3"/>', p('M156 150c0-8 2-12 4-12s4 4 4 12'),
    p('M140 104h40v12h-40z'), p('M144 116v6M156 116v6M168 116v6M178 116v6', 'stroke-width="1.6"'),
    p('M0 244V204H80V244'), p(ameias(0, 80, 204, 6, 8, 6)), p('M20 120h1M60 150h1M260 130h1M290 170h1', 'stroke-width="3" opacity=".4"')),
    [(270, 160), (160, 214), (138, 180), (182, 138), (110, 160), (40, 108), (60, 66), (160, 84), (40, 226)])

# se (planta): torre-sineira, nave, naves-laterais, transepto, capela-mor, deambulatorio, absidiolo, catedra, claustro, sala-capitulo
_abs = ''.join(p(arco(130 + 45 * math.cos(math.radians(a)), 72 + 45 * math.sin(math.radians(a)), 9, a - 90, a + 90)) for a in (200, 270, 340))
D['se'] = ('0 0 270 320', g(
    p('M80 150V282H180V150'), p('M105 150V282M155 150V282', 'stroke-dasharray="2 8" stroke-width="3"'),
    p('M74 282h36v34H74zM150 282h36v34h-36z'), p('M52 120H208V150H52z'),
    p('M105 120V72a25 25 0 0 1 50 0V120'), p('M85 120V72a45 45 0 0 1 90 0V120'), _abs,
    '<rect x="125" y="88" width="10" height="8"/>', p('M192 168h62v80h-62z'), p('M206 182h34v52h-34z', 'opacity=".6"'),
    p('M210 132h40v32h-40'), p('M110 316h40', 'opacity=".5"')),
    [(92, 299), (130, 220), (92, 220), (66, 135), (130, 108), (176, 92), (130, 18), (130, 80), (223, 208), (230, 146)])

# ---------- Lote B ----------
# castro: cerca, fosso, casa-redonda, vestibulo, nucleo-familiar, arruamento, pedra-formosa
_casas = [(70, 90), (98, 70), (210, 76), (238, 100), (82, 160), (112, 182), (204, 170), (236, 150), (130, 100), (192, 112)]
D['castro'] = ('0 0 320 245', g(
    '<ellipse cx="160" cy="122" rx="150" ry="104" stroke-dasharray="7 5" opacity=".6"/>',
    '<ellipse cx="160" cy="122" rx="136" ry="92"/><ellipse cx="160" cy="122" rx="106" ry="70" opacity=".7"/>',
    p('M28 118H292M28 128H292M155 32V212M165 32V212', 'opacity=".55"'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="9"/>' for x, y in _casas),
    p('M98 61v-8h10v8', 'stroke-width="1.6"'), p('M224 140l26-6 6 30-26 10-12-14z', 'stroke-dasharray="3 3"'),
    p('M140 214h40v20h-40zM154 214a6 6 0 0 1 12 0', 'stroke-width="1.6"')),
    [(28, 60), (300, 50), (70, 90), (98, 46), (262, 182), (160, 138), (128, 228)])

# villa: peristilo, impluvio, triclinio, mosaico, tesselas, hipocausto, termas, pars-rustica
_col = ''.join(f'<circle cx="{x}" cy="{y}" r="2.6"/>' for x in range(118, 210, 15) for y in (98, 182)) + \
       ''.join(f'<circle cx="{x}" cy="{y}" r="2.6"/>' for x in (118, 208) for y in range(113, 182, 15))
D['villa'] = ('0 0 320 260', g(
    p('M100 86H226V256H100z'), p('M108 92H218V188H108z', 'opacity=".5"'), _col, p('M140 124h46v26h-46z', 'opacity=".7"'),
    p('M136 204h54v46h-54z'), p('M152 218h22v18h-22z'),
    p('M130 30h66v56h-66z'), '<circle cx="163" cy="58" r="16"/>', p(raios(163, 58, 6, 16, range(0, 360, 45)) + 'M147 58h32M163 42v32', 'stroke-width="1.3"'),
    '<circle cx="268" cy="44" r="30"/>', p(grelha(242, 20, 294, 70, 7), 'stroke-width="1.1" opacity=".75"'), p('M238 44H180', 'stroke-dasharray="3 3"'),
    p('M14 98h86v100H14z'), p('M14 140h86M56 98v42', 'opacity=".6"'), '<circle cx="35" cy="119" r="13"/>',
    ''.join(f'<rect x="{x}" y="{y}" width="5" height="5"/>' for x in range(22, 96, 12) for y in range(150, 192, 12)),
    p('M238 110h74v140h-74z'), ''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x in (254, 274, 294) for y in (130, 152)),
    p('M250 190h50v44h-50zM262 190v44', 'opacity=".7"')),
    [(162, 112), (163, 227), (113, 40), (163, 58), (268, 86), (58, 186), (40, 90), (276, 210)])

# via: via-romana, lajeado, guias, miliario, epigrafe, mansio
D['via'] = ('0 0 320 230', g(
    p('M0 72q50-16 100-6t110-4 110 6', 'opacity=".5"'), p('M38 226L148 70M282 226L172 70'),
    p('M60 196H260M78 170H242M96 145H224M112 122H208M126 102H194M138 86H182', 'opacity=".55"'),
    p('M110 196l-10 30M170 196l-6 30M140 170l-6 26M200 170l2 26M118 145l-6 25M180 145l4 25M150 122l-4 23M134 102l-4 20M170 102l2 20', 'opacity=".45"'),
    p('M42 220l10-14M64 189l9-13M86 158l8-12M278 220l-10-14M256 189l-9-13M234 158l-8-12', 'stroke-width="4"'),
    p('M236 206V114h22v92'), '<ellipse cx="247" cy="114" rx="11" ry="4"/>', p('M240 130h14M240 138h14M240 146h14M240 154h10', 'stroke-width="1.4"'), p('M230 206h34'),
    p('M28 106V82h58v24'), p('M24 84l33-16 33 16'), p('M48 106V94h14v12')),
    [(160, 210), (134, 160), (52, 196), (270, 180), (247, 142), (57, 52)])

# necropole: necropole, sepulturas-rocha, antropomorfica, lugar-cabeca, rebaixe, tampa
D['necropole'] = ('0 0 320 225', g(
    p('M20 120c-6-40 30-80 90-90s140-6 170 30 20 90-20 120-150 26-200 6-36-40-40-66z'),
    p('M74 110c0-10 6-14 14-14l78-4c6 0 10 6 10 12s-4 12-10 12l-78-2c-8 0-14-2-14-4z'),
    p('M60 108c0-9 5-12 10-12 6 0 10 4 10 12s-4 12-10 12c-5 0-10-3-10-12z'), p('M54 108c0-14 8-20 16-20h96c12 0 18 8 18 18s-6 20-18 20H70c-8 0-16-6-16-18z', 'stroke-dasharray="4 3" opacity=".7"'),
    p('M100 152l70-4 4 22-72 4z'), p('M200 80l40-2 2 16-42 2z'),
    p('M214 150l60-12 8 26-60 12z'), p('M222 160l50-10', 'stroke-width="1.2" opacity=".6"'),
    '<circle cx="296" cy="40" r="8"/>', p(raios(296, 40, 11, 16, range(0, 360, 45)), 'stroke-width="1.4"'), p('M184 106h80', 'stroke-dasharray="3 4" opacity=".6"')),
    [(36, 66), (136, 162), (124, 104), (70, 108), (110, 82), (248, 168)])

# cruzeiro: degraus, plinto, fuste, capitel, crucifixo, pieta
D['cruzeiro'] = ('0 0 220 320', g(
    p('M20 306h140v-14H30v-14h120v14M42 278v-14h96v14'), p('M72 264v-26h36v26z'), p('M82 238V112h16v126'),
    p('M74 112h32l-6-12H80z'), p('M90 100V22M66 44h48'), '<circle cx="90" cy="34" r="4"/>', p('M90 38v22M90 44l-18 -2M90 44l18 -2M90 60l-3 14M90 60l3 14', 'stroke-width="1.6"'),
    '<circle cx="174" cy="66" r="32" stroke-dasharray="4 4"/>', p('M112 56l30 4', 'stroke-dasharray="3 3"'),
    '<circle cx="174" cy="50" r="6"/>', p('M162 92c0-16 5-30 12-30s12 14 12 30z'), p('M156 82c10 4 26 4 36 0', 'stroke-width="1.6"')),
    [(140, 294), (90, 251), (60, 180), (120, 104), (124, 30), (174, 112)])

# alminhas: nicho, painel-almas, purgatorio, caixa-esmolas, lampadario
D['alminhas'] = ('0 0 220 285', g(
    p('M50 220V72H170V220'), p('M42 72L110 34L178 72Z'), p('M110 34V16M102 22h16'), p('M62 220V92a12 12 0 0 1 12-12h72a12 12 0 0 1 12 12V220', 'opacity=".6"'),
    p('M74 96H146V200H74z'), '<circle cx="110" cy="112" r="6"/>', p('M100 136c0-10 4-16 10-16s10 6 10 16z'),
    p('M74 200c4-12 8-4 12-14s6 6 10-4 8 6 12-6 6 8 10-4 6 8 10-4 8 6 10 4 4 4 4 4', 'opacity=".8"'),
    ''.join(f'<circle cx="{x}" cy="178" r="4"/>' for x in (86, 104, 122, 138)), p('M82 168l2 6M90 168l-2 6M134 168l2 6M142 168l-2 6', 'stroke-width="1.3"'),
    p('M40 220H180V270H40z'), p('M96 238h28v14H96z'), p('M102 245h16', 'stroke-width="2.6"'),
    p('M178 120h18v12'), p('M190 132h12v18h-12z'), p('M196 140v4', 'stroke-width="3"')),
    [(160, 210), (110, 150), (132, 192), (128, 262), (206, 112)])

# espigueiro: pe-espigueiro, mesa-espigueiro, fresta, remate, eira
D['espigueiro'] = ('0 0 320 245', g(
    p('M20 238L44 206H276L300 238Z'), p('M90 206l-14 32M160 206v32M230 206l14 32', 'opacity=".5"'),
    ''.join(f'<path d="M{x - 6} 206V170h12v36"/><path d="M{x - 15} 170h30v-7h-30z"/>' for x in (64, 124, 196, 256)),
    p('M42 163V84H278V163'), p(''.join(f'M{x} 90v66' for x in range(52, 274, 7)), 'stroke-width="1.2" opacity=".75"'),
    p('M42 84L160 58L278 84'), p('M36 86L160 56L284 86', 'opacity=".5"'), p('M42 84v-24M34 66h16'), p('M278 84v-20'), '<circle cx="278" cy="60" r="5"/>'),
    [(52, 188), (124, 154), (190, 120), (42, 44), (160, 226)])

# pombal: ferradura, meia-agua, poiso, ninho, cal
D['pombal'] = ('0 0 300 240', g(
    p('M0 220H300', 'opacity=".5"'), p('M40 220V100c40 14 80 18 110 18s70-4 110-18V220'), p('M30 98c44 16 82 22 120 22s76-6 120-22L254 70c-34 12-68 18-104 18S80 82 46 70Z'),
    p('M44 112c40 12 74 16 106 16s66-4 106-16', 'stroke-width="3"'),
    p('M70 150h80v56H70z', 'stroke-dasharray="4 4" opacity=".7"'), ''.join(f'<path d="M{x} {y}v-6a4 4 0 0 1 8 0v6z"/>' for x in range(76, 146, 14) for y in (166, 182, 198)),
    '<circle cx="250" cy="34" r="26" stroke-dasharray="3 4"/>', p('M238 46V30a12 12 0 0 1 24 0v16', 'stroke-width="3"'),
    p('M190 150c6 6 6 14 0 20M210 140c6 8 6 22 0 30', 'opacity=".4"')),
    [(250, 76), (150, 66), (210, 118), (110, 150), (230, 190)])

# orgao: caixa-orgao, tubos, trompetaria, consola, registos, fole
_tub = ''.join(f'<path d="M{x} {170 - h}v{h}M{x + 8} {170 - h}v{h}M{x} {170 - h}h8M{x} {160}l4 4 4-4"/>' for x, h in
               ((64, 70), (76, 60), (88, 52), (116, 104), (128, 112), (140, 104), (174, 52), (186, 60), (198, 70)))
D['orgao'] = ('0 0 280 300', g(
    p('M44 230V86l20-24H96l10-26h68l10 26h32l20 24V230Z'), p('M40 230H240'), _tub,
    p('M58 180h164M58 188h164', 'opacity=".6"'), p(''.join(f'M{x} 194l{(x - 140) // 3} 34' for x in range(80, 205, 12))),
    p('M100 240h80v24h-80zM104 248h72M104 256h72', 'stroke-width="1.4"'), p('M110 286h60v6h-60z'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="3"/>' for x in (88, 192) for y in (242, 252, 262)),
    p('M222 288l50-8-50-24z'), p('M228 270l36-4M228 280l40-4', 'stroke-width="1.3"')),
    [(140, 50), (132, 140), (100, 214), (140, 276), (76, 252), (262, 262)])

# manuelina: cordame, no-manuelino, troncos, esfera, cruz-cristo, brasao, pinaculo
_cord = ''.join(f'M{78 + i * 0} {120 + i * 12}l-6 8' for i in range(10)) + ''.join(f'M188 {120 + i * 12}l-6 8' for i in range(10)) + \
        ''.join(f'M{86 + i * 12} 112l-6 8' for i in range(9))
D['manuelina'] = ('0 0 260 300', g(
    p('M86 238V122H174V238Z'), p('M130 122V238', 'opacity=".55"'), p('M74 248V112H186V248'), p(_cord, 'stroke-width="1.4"'),
    p('M120 104c-8-10 12-18 10-4-2-14 18-6 10 4-6 6-14 6-20 0z'),
    p('M50 290V112l6-6M50 160l-10-6M50 210l-10 4M50 250l12-6'), p('M210 290V112l-6-6M210 160l10-6M210 210l10 4M210 250l-12-6'),
    '<circle cx="54" cy="84" r="16"/>', p('M38 84h32M54 68v32', 'stroke-width="1.4"'), '<ellipse cx="54" cy="84" rx="16" ry="6" stroke-width="1.4"/>',
    p('M206 70h8l-2 10h10v-8l10 4v10l-10 4v-8h-10l2 10h-8l2-10h-10v8l-10-4v-10l10-4v8h10z'),
    p(escudo(130, 74, 22, 26)), quinas(130, 70, 4),
    p('M130 52V22M124 46h12M126 36h8'), p('M130 18l-4 6h8z'), p('M76 300c10-14 24-14 34-8M184 300c-10-14-24-14-34-8', 'opacity=".6"')),
    [(84, 168), (130, 96), (40, 230), (54, 58), (216, 108), (156, 74), (148, 28)])

# romanico: arquivolta, timpano, capitel, colunelo, ombreira, cachorro
D['romanico'] = ('0 0 280 280', g(
    p('M20 40H260M20 50H260'), ''.join(f'<path d="M{x} 50v12h12V50"/><circle cx="{x + 6}" cy="56" r="2"/>' for x in range(30, 255, 30)),
    p('M70 262V156a70 70 0 0 1 140 0V262'), p('M84 262V156a56 56 0 0 1 112 0V262'), p('M98 262V156a42 42 0 0 1 84 0V262'),
    p('M104 156H176'), '<circle cx="140" cy="132" r="12"/>', p('M140 122v20M132 132h16', 'stroke-width="1.5"'),
    p('M104 262V156M176 262V156', 'stroke-width="2.6"'),
    ''.join(f'<path d="M{x - 6} 168h12l-2-12h-8z"/><path d="M{x} 168V262" stroke-width="5" opacity=".4"/>' for x in (77, 91, 189, 203)),
    p('M20 262H260', 'opacity=".5"'), p('M20 60V262M260 60V262', 'opacity=".4"')),
    [(140, 78), (162, 140), (60, 150), (60, 220), (118, 220), (36, 72)])

# coreto: embasamento, gradeamento, coluna, cobertura, cata-vento, escadaria
D['coreto'] = ('0 0 280 260', g(
    p('M40 190H240V228H40z'), p('M40 209H240M80 190v38M120 190v19M160 190v19M200 190v38', 'opacity=".5"'),
    p('M118 228h44v8h-44zM112 236h56v8h-56zM106 244h68v8h-68z'),
    p('M52 190V86M100 190V86M180 190V86M228 190V86'),
    p('M52 164H228M52 186H228'), ''.join(f'<ellipse cx="{x}" cy="175" rx="5" ry="8" stroke-width="1.3"/>' for x in (64, 76, 88, 112, 124, 136, 148, 160, 168, 192, 204, 216)),
    p('M36 86H244C226 70 196 58 174 48c-14-6-24-10-34-16-10 6-20 10-34 16-22 10-52 22-70 38z'),
    p(''.join(f'M{x} 86q5 8 10 0' for x in range(36, 244, 10)), 'stroke-width="1.3"'),
    p('M140 32V6M128 14h24M148 10l4 4-4 4', 'stroke-width="1.6"')),
    [(250, 218), (110, 175), (52, 130), (140, 66), (162, 10), (140, 238)])

# pacos: paços-concelho, torre-relogio, sineira, brasao, sacada, cadeia, pelourinho
D['pacos'] = ('0 0 320 260', g(
    p('M0 244H320', 'opacity=".5"'), p('M70 244V112H310V244'), p('M62 112H318L300 96H80z'), p('M70 178H310', 'opacity=".5"'),
    p('M168 96V40H212V96'), p('M162 40H218L190 18Z'), '<circle cx="190" cy="80" r="11"/>', p('M190 80v-7M190 80l5 3', 'stroke-width="1.5"'),
    p('M180 62V52a10 10 0 0 1 20 0V62z'), p('M186 60c0-6 2-8 4-8s4 2 4 8z', 'stroke-width="1.4"'),
    p(escudo(190, 124, 16, 18)),
    p('M176 172V140h28v32'), p('M168 172h44v5h-44zM168 172v-12h44v12'),
    p('M96 136h22v28H96zM258 136h22v28h-22z'), p('M98 196h22v28H98zM256 196h22v28h-22z'),
    p('M104 196v28M112 196v28M262 196v28M270 196v28', 'stroke-width="1.5"'), p('M176 244V206a14 14 0 0 1 28 0V244'),
    p('M10 244h40v-8H16v-8h28v8M26 228V160h8v68'), p('M24 160h12l-2-8h-8z'), p('M24 152v-16M36 152v-16M22 136h16', 'stroke-width="1.6"')),
    [(240, 128), (216, 80), (190, 4), (166, 124), (226, 162), (130, 210), (54, 196)])

# ---------- Lote C ----------
_azl = ''.join(f'M{x} {y}l4 4-4 4-4-4z' for x in range(136, 284, 12) for y in range(84, 240, 12))
# casa: beiral, platibanda, trapeira, sacada, janela-guilhotina, azulejo, cantaria, bandeira, cunhal
D['casa'] = ('0 0 300 260', g(
    p('M0 246H300', 'opacity=".5"'), p('M10 246V100H118V246'), p('M4 100H124L110 76H18Z'), p(''.join(f'M{x} 100v5' for x in range(8, 122, 8)), 'opacity=".6"'),
    p('M52 82V64h20v18M48 66l16-12 16 12'), p('M40 130h40v52H40zM40 156h40M53 130v52M67 130v52', 'stroke-width="1.5"'), p('M50 246v-40h22v40'),
    p('M124 246V70H292V246'), p('M120 52H296V70H120z'), p(''.join(f'M{x} 56v10' for x in range(130, 292, 9)), 'stroke-width="1.3"'),
    '<circle cx="132" cy="44" r="5"/><circle cx="284" cy="44" r="5"/>', p(_azl, 'stroke-width="1" opacity=".35"'),
    p('M182 150V98h52v52'), p('M174 150h68v5h-68zM174 150v-14h68v14'), p('M182 136v14M190 136v14M198 136v14M206 136v14M214 136v14M222 136v14M230 136v14', 'stroke-width="1.3"'),
    p('M140 100h28v40h-28zM248 100h28v40h-28z'), p('M140 186h28v34h-28z'), p('M134 180h40v46h-40z', 'stroke-width="3" opacity=".7"'),
    p('M188 246V180h40v66'), p('M188 180a20 16 0 0 1 40 0'), p(raios(208, 180, 2, 15, range(195, 346, 30)), 'stroke-width="1.3"'),
    p('M284 70h8V246h-8')),
    [(64, 116), (208, 40), (62, 48), (250, 168), (32, 168), (262, 196), (154, 232), (208, 162), (288, 110)])

# escola: plano-centenarios, portas-separadas, sala-aula, janelas-altas, recreio, sineta
D['escola'] = ('0 0 320 245', g(
    p('M30 216V110H290V216'), p('M24 110H296L270 82H50Z'), p('M128 94h64v12h-64z'), p('M140 100h40', 'stroke-width="1.2"'),
    p('M44 216V164h26v52M250 216V164h26v52'), p('M38 160h38l-4-8H42zM244 160h38l-4-8h-30z'),
    p('M92 124h40v64H92zM140 124h40v64h-40zM188 124h40v64h-40z'), p('M112 124v64M160 124v64M208 124v64M92 150h40M140 150h40M188 150h40', 'stroke-width="1.3"'),
    p('M160 82V66M152 66h16M154 66v-8h12v8'), p('M157 70c0-4 1.5-6 3-6s3 2 3 6z', 'stroke-width="1.3"'),
    p('M0 230H320', 'opacity=".5"'), p('M80 222h18v14H80zM98 222h18v14H98zM116 222h18v14h-18z', 'stroke-width="1.3" opacity=".8"'),
    '<circle cx="300" cy="186" r="16"/>', p('M300 202v28'),
    '<circle cx="56" cy="44" r="30" stroke-dasharray="4 4"/>', p('M38 30h36v18H38z'), p('M36 60h12v6M54 60h12v6M48 54h4', 'stroke-width="1.4"')),
    [(160, 116), (57, 196), (56, 86), (112, 200), (160, 224), (178, 60)])

# estacao: cais, pala, bilheteira, azulejo, relogio, carris, caixa-agua
D['estacao'] = ('0 0 320 245', g(
    p('M40 184V96H200V184'), p('M34 96H206L180 70H60Z'), p('M70 122h56v40H70z'), p(grelha(70, 122, 126, 162, 8), 'stroke-width="1" opacity=".5"'),
    p('M150 152v-24a10 10 0 0 1 20 0v24zM150 140h20'), p('M180 184V138h14v46'),
    p('M28 112H300'), p(''.join(f'M{x} 112q4 7 8 0' for x in range(28, 300, 8)), 'stroke-width="1.2"'), p('M222 112V184M290 112V184'),
    '<circle cx="240" cy="132" r="9"/>', p('M240 112v14M240 132v-5M240 132h4', 'stroke-width="1.4"'),
    p('M0 184H320M0 194H320'), p('M0 212H320M0 224H320'), p(''.join(f'M{x} 208v20' for x in range(6, 320, 14)), 'stroke-width="1.4" opacity=".6"'),
    p('M262 34h40v26h-40z'), p('M266 60l-4 52M298 60l4 52M268 80h28', 'stroke-width="1.6"')),
    [(120, 189), (150, 112), (160, 140), (98, 142), (258, 132), (60, 218), (282, 22)])

# tribunal: justica, frontao, coluna, escadaria, sala-audiencias, teia, estrado
D['tribunal'] = ('0 0 340 260', g(
    p('M40 214V96H240V214'), p('M60 96L140 52L220 96Z'), p('M52 96H228'),
    p('M140 64v20M128 70h24M128 70l-4 8h8zM152 70l-4 8h8zM140 64l-3-4h6z', 'stroke-width="1.5"'),
    ''.join(f'<path d="M{x} 104v104M{x + 12} 104v104M{x - 2} 104h16M{x - 2} 208h16"/>' for x in (82, 114, 154, 186)),
    p('M40 214H240M30 222H250M20 230H260M10 238H270'), p('M0 246H340', 'opacity=".5"'), p('M128 208v-40h24v40', 'opacity=".7"'),
    '<circle cx="292" cy="150" r="44"/>', p('M264 132h56v16h-56z'), p('M276 132v-8h32v8', 'stroke-width="1.4"'),
    p('M256 172h72'), p(''.join(f'M{x} 172v12' for x in range(262, 326, 8)), 'stroke-width="1.3"'), p('M256 184h72', 'stroke-width="1.3"'),
    p('M240 140L250 140', 'opacity="0"')),
    [(166, 70), (100, 76), (68, 160), (40, 238), (292, 98), (292, 196), (292, 120)])

# teatro: boca-cena, pano-boca, palco, fosso-orquestra, plateia, camarotes, lustre
_cam = ''.join(f'<path d="M{x} {y}v-22a10 8 0 0 1 20 0v22z" stroke-width="1.4"/>' for x in (12, 34) for y in (90, 130, 170)) + \
       ''.join(f'<path d="M{x} {y}v-22a10 8 0 0 1 20 0v22z" stroke-width="1.4"/>' for x in (266, 288) for y in (90, 130, 170))
D['teatro'] = ('0 0 320 260', g(
    p('M66 200V40H254V200'), p('M76 200V50H244V200'), p('M140 40c0-12 40-12 40 0', 'stroke-width="1.6"'), p(escudo(160, 30, 12, 14)),
    p('M80 54c30 30 50 30 80 0 30 30 50 30 80 0'), p(''.join(f'M{x} 66v104' for x in range(92, 236, 12)), 'stroke-width="1.2" opacity=".55"'), p('M80 170H240'),
    p('M60 200H260L246 172H74Z'), p('M74 200H246V214H74z'), p('M100 208v-6M120 208v-6M140 208v-6M180 208v-6M200 208v-6M220 208v-6', 'stroke-width="1.3"'),
    p('M40 226q120 14 240 0M30 240q130 16 260 0M24 254q136 16 272 0'),
    _cam, p('M8 196V44M318 196V44', 'opacity=".5"'),
    p('M160 0v10'), p('M146 14h28l-4 10h-20z'), p('M150 24l-4 6M160 24v8M170 24l4 6', 'stroke-width="1.3"')),
    [(250, 28), (120, 110), (160, 186), (90, 207), (160, 238), (44, 64), (186, 16)])

# mercado: estrutura-ferro, lanternim, bancas, azulejo, gradeamento, relogio
D['mercado'] = ('0 0 320 245', g(
    p('M14 100L160 50L306 100'), p('M120 64V40H200V64'), p('M114 40L160 26L206 40'), p('M128 44v16M140 44v16M152 44v16M168 44v16M180 44v16M192 44v16', 'stroke-width="1.3"'),
    ''.join(f'<path d="M{x} 100V210"/>' for x in (24, 80, 136, 184, 240, 296)),
    p(''.join(f'M{a} 120c10-14 26-20 {b - a} -20' for a, b in ((24, 80), (136, 184), (240, 296))), 'stroke-width="1.4"'),
    p('M40 100L80 70M120 100L80 70M200 100L240 70M280 100L240 70', 'stroke-width="1.4"'),
    '<circle cx="160" cy="82" r="10"/>', p('M160 82v-6M160 82h4', 'stroke-width="1.4"'),
    p('M40 168h80v8H40zM200 168h80v8h-80z'), p('M48 176v14M112 176v14M208 176v14M272 176v14', 'stroke-width="1.6"'),
    ''.join(f'<circle cx="{x}" cy="162" r="5"/>' for x in (54, 70, 86, 102, 214, 230, 246, 262)),
    p('M0 196H320V212H0z'), p(grelha(0, 196, 320, 212, 8), 'stroke-width=".9" opacity=".5"'),
    p('M0 236H320'), p(''.join(f'M{x} 236v-18l2-4 2 4' for x in range(6, 320, 10)), 'stroke-width="1.2"')),
    [(36, 140), (160, 14), (80, 152), (150, 204), (110, 226), (184, 82)])

# jardim (planta): alameda, buxo, lago, coreto, estatua, arvore-notavel, gradeamento
D['jardim'] = ('0 0 320 260', g(
    p('M10 10H310V250H10z'), p(''.join(f'M{x} 10v-4' for x in range(16, 310, 8)) + ''.join(f'M{x} 250v4' for x in range(16, 150, 8)) + ''.join(f'M{x} 250v4' for x in range(176, 310, 8)), 'stroke-width="1.3"'),
    p('M150 250V158M170 250V158'), ''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x in (138, 182) for y in range(170, 250, 20)),
    '<circle cx="160" cy="130" r="28"/>', '<circle cx="160" cy="130" r="4"/>', p(raios(160, 130, 7, 14, range(0, 360, 45)), 'stroke-width="1.2"'),
    p('M36 36h84v74H36zM36 150h84v74H36z'), p('M78 40c20 0 38 18 38 33s-18 33-38 33-38-18-38-33 18-33 38-33zM78 154c20 0 38 18 38 33s-18 33-38 33-38-18-38-33 18-33 38-33z', 'stroke-width="1.4"'),
    p(pol([(240 + 22 * math.cos(math.radians(a)), 70 + 22 * math.sin(math.radians(a))) for a in range(0, 360, 45)])), p('M240 70h1', 'stroke-width="4"'),
    p('M198 186h14v14h-14z'), '<circle cx="205" cy="193" r="3"/>',
    p('M262 176c18-6 34 8 30 24 10 10 0 30-18 26-10 14-34 8-34-8-16-6-12-30 4-32 2-8 10-12 18-10z')),
    [(160, 236), (78, 73), (160, 96), (240, 104), (205, 218), (266, 202), (296, 30)])

# rupestre: painel-rocha, picotado, inciso, covinhas, sobreposicao, figura-animal
D['rupestre'] = ('0 0 320 230', g(
    p('M10 190c-6-50 10-120 50-150s150-30 200-10 54 70 50 120-30 70-60 70H40c-20 0-28-10-30-30z'),
    p('M70 120c0-14 20-22 50-22s46 4 52 14l12-4 6-12 2 14-6 8c-2 8-8 12-14 12-6 16-6 26-4 34M80 136c-4 12-4 22-2 30M100 140v28M150 140v26M70 120c-4 6-4 14 0 20M178 98c4-10 12-14 20-12M184 100c6-6 14-6 18 0', 'stroke-dasharray="0.5 5" stroke-width="3.2"'),
    p('M124 150c4-12 18-18 34-16 8-10 16-16 24-14l-6 4c-6 0-10 6-12 12 4 4 4 10 0 14M132 152l-4 18M170 150l2 18M182 106c-12-10-24-8-30 2', 'stroke-width="1.3"'),
    p('M210 82c6-10 24-14 44-10 10-8 18-10 24-6l-4 6c4 6 2 12-4 14-6 12-24 14-40 10M216 88l-4 18M262 94l2 16M210 82c-6 0-10 4-12 10', 'stroke-width=".9"'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="4"/>' for x, y in ((228, 172), (246, 184), (264, 170), (250, 158))), p('M232 172l10 9M250 162l12 6', 'stroke-width="1.2"')),
    [(30, 96), (90, 92), (232, 60), (276, 192), (152, 170), (120, 112)])

# capela: adro, alpendre, portal, nicho, sineira, remate, fresta, cunhal
D['capela'] = ('0 0 300 270', g(
    p('M80 236V92H220V236'), p('M72 94L150 50L228 94'), p('M140 56V32h20v24'), p('M144 44a6 6 0 0 1 12 0v6h-12z', 'stroke-width="1.4"'),
    p('M150 32V14M142 20h16'), p('M140 120V100a10 10 0 0 1 20 0V120z'), '<circle cx="150" cy="104" r="3"/>',
    p('M104 100h6v24h-6z'), p('M80 92h8V236h-8M212 92h8V236h-8'),
    p('M56 150L150 128L244 150'), p('M64 150V236M110 150V236M190 150V236M236 150V236'),
    p('M132 236V196a18 18 0 0 1 36 0V236'),
    p('M40 236H260L290 264H10Z'), p('M60 250h180', 'opacity=".45"')),
    [(150, 256), (80, 160), (150, 214), (176, 108), (178, 40), (172, 16), (107, 140), (220, 120)])

# santuario: escadorio, patamar, via-sacra, chafariz, terreiro, torre-sineira, casa-romeiros, ex-voto
_lanc = ''.join(f'<path d="M{a} {y}L{b} {y + 34}M{a + 22} {y}L{b + 22} {y + 34}"/>' for a, b, y in ((116, 160, 108), (162, 116, 154), (116, 160, 200), (162, 116, 246)))
_deg = ''.join(f'M{a + (b - a) * t / 6:.0f} {y + 34 * t / 6:.0f}h22' for a, b, y in ((116, 160, 108), (162, 116, 154), (116, 160, 200), (162, 116, 246)) for t in range(1, 6))
D['santuario'] = ('0 0 300 300', g(
    p('M118 92V40H182V92'), p('M114 42L150 22L186 42'), p('M100 92V20h18v72M182 92V20h18v72'), p('M98 20l11-10 11 10M180 20l11-10 11 10'),
    p('M132 92V66a18 18 0 0 1 36 0V92'), p('M60 92H240V108H60z', 'opacity=".7"'),
    _lanc, p(_deg, 'stroke-width="1.2" opacity=".7"'),
    p('M100 142h100M100 188h100M100 234h100'), ''.join(f'<circle cx="150" cy="{y}" r="5"/>' for y in (142, 188, 234)),
    ''.join(f'<path d="M{x} {y}v-16h20v16zM{x - 2} {y - 16}l12-8 12 8"/>' for x in (54, 226) for y in (150, 196, 242)),
    p('M10 60h52v30H10z'), p('M6 62l30-12 30 12'), p('M18 72h8v8h-8zM34 72h8v8h-8z', 'stroke-width="1.3"'),
    p('M224 40h36v28h-36z'), p('M232 60l8-10 6 6 6-8', 'stroke-width="1.3"'), p('M222 54h-20', 'stroke-dasharray="3 3"'),
    p('M100 280h100', 'opacity=".5"')),
    [(184, 170), (88, 188), (64, 124), (150, 260), (80, 100), (109, 60), (36, 38), (276, 54)])

# convento (planta): convento, claustro, portaria, refeitorio, cozinha-conventual, celas, sala-capitulo, cerca-conventual
D['convento'] = ('0 0 300 290', g(
    p('M6 6H294V284H6z', 'stroke-dasharray="7 5" opacity=".6"'),
    p('M20 250V60H80V250'), p('M20 60a30 30 0 0 1 60 0'),
    p('M80 100H200V220H80z'), p('M100 120H180V200H100z'), p(''.join(f'M{x} 120v-4M{x} 200v4' for x in range(104, 180, 10)), 'stroke-width="1.3"'),
    p('M80 220H120V256H80z'), p('M100 256v10', 'stroke-width="3"'),
    p('M120 220H200V262H120z'), p('M200 220H244V262H200z'), p('M214 234h16v14h-16z', 'stroke-width="1.4"'),
    p('M200 130H244V172H200z'), p('M84 64H204V100H84z'), p(''.join(f'M{x} 64v36' for x in range(99, 204, 15)), 'stroke-width="1.3"'),
    p('M256 30v240M270 30v240M284 30v240', 'stroke-dasharray="2 6" stroke-width="3" opacity=".6"'), ''.join(f'<circle cx="263" cy="{y}" r="4"/>' for y in (60, 120, 180))),
    [(50, 150), (140, 160), (100, 238), (160, 241), (222, 241), (144, 82), (222, 151), (277, 210)])
