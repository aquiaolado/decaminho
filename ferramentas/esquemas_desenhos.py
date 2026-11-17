"""Desenhos dos esquemas «Ler um monumento» acrescentados a 17 nov 2026 (lotes A a F).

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

# ---------- Lote D (tipos de edifício mais representados, 17 nov 2026) ----------
# quinta: solar, capela-privativa, portao, adega, lagar, eira, pombal
D['quinta'] = ('0 0 340 270', g(
    p('M10 256H330', 'opacity=".5"'),
    p('M110 110H230V180H110z'), p('M104 110L170 84L236 110'), p('M126 124h16v20h-16zM162 124h16v20h-16zM198 124h16v20h-16zM126 152h16v20h-16zM198 152h16v20h-16z', 'stroke-width="1.4"'), p('M162 180v-24h16v24'),
    p('M40 130H90V180H40z'), p('M36 130L65 108L94 130'), p('M65 108v-16M59 98h12'), p('M57 180v-18a8 8 0 0 1 16 0v18'),
    p('M10 240H150M190 240H330'), p('M10 228H150M190 228H330', 'opacity=".5"'), p('M146 244V200h8v44M186 244V200h8v44'), p('M154 210a16 16 0 0 1 32 0'), p('M160 240V214M166 240V210M172 240V210M178 240V214', 'stroke-width="1.3"'),
    p('M244 140H320V180H244z'), p('M240 140L282 124L324 140'), '<circle cx="262" cy="166" r="8"/><circle cx="282" cy="166" r="8"/><circle cx="302" cy="166" r="8"/>',
    p('M250 196H310V226H250z'), p('M246 196L280 184L314 196'), p('M256 206h48M300 200v22', 'stroke-width="1.4"'),
    '<ellipse cx="80" cy="210" rx="46" ry="13"/>', p('M42 210h76M80 199v22', 'stroke-width="1.2" opacity=".6"'),
    p('M290 124V68M318 124V68'), '<ellipse cx="304" cy="68" rx="14" ry="5"/>', p('M288 68L304 48L320 68'), p('M296 84h4M308 84h4M296 98h4M308 98h4M302 112h4', 'stroke-width="2.4"')),
    [(170, 100), (50, 118), (170, 256), (282, 148), (230, 212), (80, 232), (276, 60)])

# centro (planta): cerca, porta-vila, rua-direita, rossio, igreja-matriz, misericordia, pacos-concelho, pelourinho, judiaria
_jud = ''.join(f'M{x} {y}h{w}v14h-{w}z' for x, y, w in ((222, 182, 18), (244, 182, 22), (270, 184, 16), (224, 200, 26), (254, 200, 14), (272, 202, 16), (228, 218, 20), (252, 218, 24)))
D['centro'] = ('0 0 320 290', g(
    p('M160 14C260 14 306 80 306 150C306 220 250 266 160 266C70 266 14 220 14 150C14 80 60 14 160 14Z', 'stroke-width="4" opacity=".75"'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x, y in ((60, 50), (260, 50), (300, 150), (20, 150), (64, 246), (256, 246))),
    p('M136 258h12v22h-12zM172 258h12v22h-12z'), p('M148 268h24', 'stroke-dasharray="3 3"'),
    p('M152 258L146 162M168 258L162 162'),
    p('M116 112H204V162H116z', 'stroke-dasharray="5 4"'),
    p('M150 40h20v20h22v14h-22v30h-20v-30h-22v-14h22z'),
    p('M82 120h30v28h-30z'), p('M97 126v12M92 131h10', 'stroke-width="1.5"'),
    p('M208 118h34v30h-34z'), p('M218 118v-10h14v10'),
    '<circle cx="160" cy="137" r="8"/>', f'<circle cx="160" cy="137" r="2.5" {F}/>',
    p(_jud, 'stroke-width="1.4"'),
    p('M40 120h30v20h-30zM44 160h34v18h-34zM70 196h30v18h-30zM110 196h28v16h-28zM190 70h30v20h-30zM96 70h30v20h-30z', 'stroke-width="1.2" opacity=".5"')),
    [(46, 84), (196, 270), (134, 214), (128, 176), (196, 52), (97, 106), (225, 104), (182, 130), (256, 166)])

# museu (planta): bilheteira, percurso, sala-exposicao, vitrina, legenda-peca, reserva, restauro
D['museu'] = ('0 0 320 240', g(
    p('M10 10H310V230H10z'), p('M10 230h0M40 230h34', 'stroke="#fff" stroke-width="5"'), p('M40 222v8M74 222v8', 'stroke-width="1.2"'),
    p('M84 10V170M84 200V230'), p('M236 10V110M236 130V230', 'stroke-dasharray="6 4"'),
    p('M22 184h44v12h-44z'), '<circle cx="44" cy="204" r="5"/>',
    p('M57 222C57 170 100 190 112 150S170 40 190 100S210 190 150 206S100 220 98 222', 'stroke-dasharray="2 6" stroke-width="3"'), p('M104 218l-6 4 7 3', 'stroke-width="2.4"'),
    p('M130 60h44v40h-44z'), p('M146 94q-6-10 0-22h12q6 12 0 22z', 'stroke-width="1.4"'),
    p('M178 104h22v12h-22z'), p('M182 108h14M182 112h10', 'stroke-width="1"'),
    p('M90 140h20v60h-20zM210 30h16v60h-16z', 'opacity=".6"'),
    p('M246 24h54M246 46h54M246 68h54M246 90h54'), p('M256 18v6M276 18v6M262 40v6M288 40v6M252 62v6M282 62v6', 'stroke-width="3"'),
    p('M250 170h46v26h-46z'), p('M254 196v14M292 196v14'), p('M286 170V146l-14-6'), p('M266 140l12 6-6 6z', 'stroke-width="1.5"')),
    [(44, 174), (74, 160), (150, 130), (152, 48), (214, 124), (268, 104), (272, 214)])

# estatua: estatua, alegoria, pedestal, baixo-relevo, epigrafe, gradeamento
D['estatua'] = ('0 0 260 320', g(
    '<circle cx="130" cy="58" r="9"/>', p('M122 70h16l5 50h-26z'), p('M124 120l-2 20M136 120l2 20'), p('M138 76l18-24M122 76l-8 28'), p('M112 140h36'),
    p('M44 222q-10 18-6 40h24q6-20-6-40z'), '<circle cx="50" cy="212" r="7"/>', p('M56 222l18-14'), '<circle cx="78" cy="202" r="6"/>',
    p('M90 150H170V250H90z'), p('M84 140h92v10h-92z'), p('M76 250h108v14H76z'), p('M60 264h140v12H60z'),
    p('M98 160h64v32h-64z'), '<circle cx="114" cy="170" r="3.5"/><circle cx="130" cy="168" r="3.5"/><circle cx="146" cy="170" r="3.5"/>', p('M114 174v12M130 172v14M146 174v12M110 180h8M140 180h12', 'stroke-width="1.4"'),
    p('M102 208h56M106 218h48M112 228h36', 'stroke-width="1.4"'),
    p('M20 304H240M20 284H240'), p(''.join(f'M{x} 304V276l-3 5M{x} 276l3 5' for x in range(28, 240, 16)), 'stroke-width="1.4"')),
    [(160, 46), (28, 236), (182, 236), (176, 176), (130, 242), (230, 294)])

# barragem: albufeira, paredao, coroamento, descarregador, comporta, central, escada-peixe
D['barragem'] = ('0 0 320 245', g(
    p('M0 70L60 70L110 206M320 70L260 70L210 206', 'opacity=".55"'),
    p(ondas(0, 320, 28, 3, 24), 'opacity=".6"'), p(ondas(10, 310, 42, 3, 30), 'opacity=".5"'), p(ondas(20, 300, 56, 3, 26), 'opacity=".4"'),
    p('M60 72Q160 112 260 72'), p('M60 72L110 204Q160 218 210 204L260 72'), p('M90 120Q160 150 230 120M100 160Q160 186 220 160', 'opacity=".4"'),
    p('M58 64Q160 104 262 64'),
    p('M244 82L282 208M258 78L298 208'), p('M252 110h16M262 140h16M272 170h16', 'stroke-width="1.4"'),
    p('M150 92h20v16h-20z'), p('M146 92V80h28v12', 'stroke-width="1.4"'),
    p('M130 210h60v26h-60z'), p('M126 210l34-12 34 12'), p('M140 220h8v8h-8zM172 220h8v8h-8z', 'stroke-width="1.3"'),
    p('M68 92h10v12h10v12h10v12h10v12h10v12h10v12h10', 'stroke-width="1.6"'), p(ondas(196, 320, 230, 3, 22), 'opacity=".6"')),
    [(160, 20), (184, 150), (82, 54), (300, 120), (184, 98), (210, 230), (66, 128)])

# correios: letreiro, marco-correio, balcao, apartados, telegrafo, relogio
D['correios'] = ('0 0 330 250', g(
    p('M10 236H320', 'opacity=".5"'),
    p('M60 72H260V236H60z'), p('M50 72L160 34L270 72'),
    p('M84 82H236V102H84z'), p('M100 92h20M128 92h64M200 92h20', 'stroke-width="3"'),
    p('M286 236V178a12 12 0 0 1 24 0V236z'), p('M292 188h12', 'stroke-width="2.6"'), p('M286 204h24', 'stroke-width="1.2"'),
    p('M74 120h56v84H74z'), p('M78 176h48v12h-48zM84 188v16M120 188v16', 'stroke-width="1.6"'), '<circle cx="96" cy="166" r="5"/>',
    p('M190 120h56v84h-56z'), p(grelha(190, 120, 246, 204, 12), 'stroke-width="1.2"'),
    p('M144 236V176a16 16 0 0 1 32 0V236'),
    p('M28 236V60M18 70h20M18 82h20'), p('M38 70Q50 80 60 76M38 82Q50 92 60 88', 'stroke-width="1.2"'), p('M18 70Q4 90 0 96M18 82Q6 98 0 106', 'stroke-width="1.2"'),
    '<circle cx="160" cy="56" r="13"/>', p('M160 56V48M160 56l6 4', 'stroke-width="1.6"')),
    [(160, 112), (298, 162), (102, 212), (218, 212), (28, 46), (186, 46)])

# fabrica: chamine-fabrica, shed, casa-maquinas, caldeira-vapor, levada, armazem, bairro-operario
_shed = 'M128 210V120' + 'l20-26v26' * 7
D['fabrica'] = ('0 0 350 250', g(
    p('M34 214L42 30h18l8 184'), p('M40 70h22M38 120h26M37 170h28', 'stroke-width="1.4"'), p('M40 30h22', 'stroke-width="4"'),
    p(_shed + 'V210'), p(''.join(f'M{148 + 20 * i} 96v18' for i in range(7)), 'stroke-width="1.2" opacity=".6"'),
    p('M72 120H128V214H72z'), p('M72 120l28-16 28 16'), p('M86 170V140a14 14 0 0 1 28 0v30', 'stroke-width="1.4"'),
    p('M84 186h32a8 8 0 0 1 0 16h-32a8 8 0 0 1 0-16z'), p('M84 194H66', 'stroke-width="2.4"'),
    p(ondas(0, 350, 230, 3, 22), 'opacity=".7"'), p(ondas(10, 340, 242, 3, 26), 'opacity=".4"'),
    p('M270 130H336V214H270z'), p('M266 130l37-20 37 20'), p('M290 214v-30h26v30'),
    p(''.join(f'M{x} 90V72l11-10 11 10V90' for x in range(200, 330, 26)), 'stroke-width="1.4" opacity=".7"'),
    p('M10 214H340', 'opacity=".6"')),
    [(22, 60), (198, 140), (100, 104), (100, 176), (300, 236), (312, 196), (240, 54)])

# termas: nascente, buvete, balneario-termal, grande-hotel, parque-termal, coreto
D['termas'] = ('0 0 340 260', g(
    p('M150 34H322V124H150z'), p('M146 34l12-14h156l12 14'), p(grelha(150, 34, 322, 124, 22), 'stroke-width="1" opacity=".55"'), p('M222 124v-20h28v20'),
    p('M18 84H140V144H18z'), p('M14 84h130'), p(''.join(f'M{x} 144v-28a10 10 0 0 1 20 0v28' for x in (26, 54, 82, 110)), 'stroke-width="1.5"'),
    p('M62 220V180h56v40'), p('M56 180q34-34 68 0z'), p('M90 146v-6'), p('M84 200h12v-8', 'stroke-width="1.6"'), p('M82 210h8v6h-8z', 'stroke-width="1.3"'),
    p('M14 246q20-14 40 0'), p('M26 236q-4-8 0-14q4-8 0-14M38 236q-4-8 0-14q4-8 0-14', 'stroke-width="1.4"'), p(ondas(10, 70, 246, 2, 14), 'opacity=".6"'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="11"/><path d="M{x} {y + 11}v14"/>' for x, y in ((156, 160), (178, 196), (150, 220), (310, 160))),
    p('M130 252Q200 230 330 250', 'stroke-dasharray="4 4" opacity=".6"'),
    p('M220 230V190M290 230V190M244 230V190M266 230V190', 'stroke-width="1.5"'), p('M214 230h82'), p('M210 190L255 164L300 190z'), p('M255 164v-8')),
    [(46, 214), (90, 130), (40, 70), (236, 22), (190, 170), (255, 210)])

# ---------- Lote E (pormenores) ----------
# coluna: base-coluna, fuste, capitel, dorica, jonica, corintia, entablamento, arquitrave, friso, cornija
_fl = lambda cx: ''.join(f'M{cx + d} 102V248' for d in (-10, -4, 4, 10))
D['coluna'] = ('0 0 320 310', g(
    p('M14 28H306V44H14z'), p('M26 44H294V62H26z'), p(''.join(f'M{x} 44v18M{x + 6} 44v18' for x in range(40, 290, 30)), 'stroke-width="1.3"'), p('M26 62H294V80H26z'), p('M26 71H294', 'stroke-width="1.2"'),
    p('M50 248V102h40V248'), p('M44 80h52v10H44zM48 90q22 14 44 0'), p(_fl(70), 'stroke-width="1.1" opacity=".7"'),
    p('M142 248V102h36V248'), p('M136 82h48v8h-48z'), p(arco(140, 94, 8, 0, 359)), p(arco(180, 94, 8, 0, 359)), '<circle cx="140" cy="94" r="3"/><circle cx="180" cy="94" r="3"/>', p(_fl(160), 'stroke-width="1.1" opacity=".7"'),
    p('M136 248h48v8h-48zM132 256h56v10h-56z'),
    p('M232 248V102h36V248'), p('M226 80h48l-6 22h-36z'), p('M234 102q-6-8 0-16M266 102q6-8 0-16M250 102q-6-10 0-20q6 10 0 20M240 92q4-6 10-8M260 92q-4-6-10-8', 'stroke-width="1.4"'), p(_fl(250), 'stroke-width="1.1" opacity=".7"'),
    p('M226 248h48v8h-48zM222 256h56v10h-56z'),
    p('M10 266H310V280H10z')),
    [(196, 262), (160, 176), (200, 92), (70, 296), (160, 296), (250, 296), (300, 16), (110, 71), (110, 53), (80, 16)])

# abobada: abobada, berco, aresta, nervuras, fecho, misula, tramo
_bay = ''.join(f'M{x} 206Q{x} 162 {x + 50} 152Q{x + 100} 162 {x + 100} 206' for x in (20, 120, 220))
D['abobada'] = ('0 0 340 260', g(
    p('M20 110V90a40 40 0 0 1 80 0V110'), p('M42 98V82a26 26 0 0 1 52 0V98'), p('M20 90L42 82M100 90L94 82M60 50L68 56', 'stroke-width="1.4"'),
    p('M130 30H210V110H130z'), p('M130 30L210 110M210 30L130 110', 'stroke-width="1.2"'),
    p('M240 30H320V110H240z'), p('M240 30L320 110M320 30L240 110', 'stroke-width="6" opacity=".3"'), p('M240 30L320 110M320 30L240 110'), '<circle cx="280" cy="70" r="7"/>',
    p('M10 146H330M10 240H330'), p(_bay), p(''.join(f'M{x - 8} 206h16l-4 10h-8z' for x in (20, 120, 220, 320))), p('M120 226v6h100v-6', 'stroke-width="1.6"')),
    [(70, 174), (60, 124), (170, 124), (256, 50), (300, 90), (136, 222), (170, 250)])

# tumulo: arcossolio, arca, jacente, animal-pes, epitafio, brasao
D['tumulo'] = ('0 0 320 260', g(
    p('M40 244V120Q160 20 280 120V244'), p('M56 244V126Q160 44 264 126V244'),
    p('M70 170H250V244H70z'), p('M64 160H256V170H64z'),
    p('M76 150h20v10h-20z'), '<circle cx="92" cy="144" r="8"/>', p('M100 142Q170 132 228 146L230 160H100z'), p('M146 140l4-10 4 10', 'stroke-width="1.5"'),
    p('M232 160q2-20 18-18l6-8 3 10q6 6-2 16z'),
    p('M84 188h70M84 200h70M84 212h54', 'stroke-width="1.4"'),
    p(escudo(208, 206, 30, 38)), p('M193 198h30', 'stroke-width="1.4"'),
    p('M20 244H300', 'opacity=".5"')),
    [(160, 60), (160, 230), (150, 120), (268, 140), (100, 226), (236, 224)])

# talha: talha, folha-ouro, coluna-torsa, parras, putti, trono, dossel, sanefa
_tor = lambda x: f'M{x} 110V280M{x + 20} 110V280' + ''.join(f'M{x} {y}L{x + 20} {y + 12}' for y in range(114, 270, 12))
D['talha'] = ('0 0 280 320', g(
    p('M30 300V90Q140 10 250 90V300'),
    p(_tor(46)), p(_tor(214)),
    ''.join(f'<circle cx="{x}" cy="{y}" r="3.5"/>' for x in (44, 70, 212, 238) for y in (140, 180, 220, 260)),
    p('M80 280V120Q140 52 200 120V280'),
    p('M100 280h80M106 266h68M112 252h56M118 238h44M124 224h32M130 210h20'), p('M100 280L130 210M180 280L150 210', 'stroke-width="1.3"'), '<circle cx="140" cy="198" r="8"/>', p(raios(140, 198, 10, 16, range(0, 360, 30)), 'stroke-width="1.2"'),
    p('M110 62h60l-6 14h-48z'), p('M114 76v8M140 76v8M166 76v8', 'stroke-width="1.4"'),
    p('M86 112q14 14 27 0q14 14 27 0q14 14 27 0q14 14 27 0'),
    '<circle cx="56" cy="78" r="6"/><circle cx="224" cy="78" r="6"/>', p('M48 82q-10-8-12 4M64 82q10-8 12 4M216 82q-10-8-12 4M232 82q10-8 12 4', 'stroke-width="1.4"'),
    p('M100 40l3 6 6 3-6 3-3 6-3-6-6-3 6-3zM186 300l3 6 6 3-6 3-3 6-3-6-6-3 6-3z', 'stroke-width="1.2"'),
    p('M20 300H260', 'opacity=".5"')),
    [(140, 26), (88, 40), (36, 200), (82, 160), (56, 98), (140, 246), (140, 50), (196, 132)])

# teto: masseira, caixotoes, florao, sanca, quadratura, estuque
D['teto'] = ('0 0 340 245', g(
    p('M20 130V84M100 130V84'), p('M20 84L42 52H78L100 84'), p('M28 72L44 52M36 72L50 52M46 84V52M74 84V52', 'stroke-width="1.1" opacity=".6"'), p('M14 130H106', 'opacity=".5"'),
    p('M120 30H220V130H120z'), p(grelha(120, 30, 220, 130, 33), 'stroke-width="1.6"'),
    p(''.join(f'M{x + 6} {y + 6}h21v21h-21z' for x in (120, 153, 186) for y in (30, 63, 96)), 'stroke-width="1"'),
    '<circle cx="170" cy="80" r="5"/>', p(raios(170, 80, 6, 10, range(0, 360, 45)), 'stroke-width="1.3"'),
    p('M230 30H330V130H230z'), p('M254 54H306V106H254z'), p('M230 30L254 54M330 30L306 54M230 130L254 106M330 130L306 106'),
    '<circle cx="280" cy="80" r="14"/>', p('M272 84q4-8 10-4q6-6 10 2', 'stroke-width="1.3"'), p('M242 38v86M318 38v86', 'stroke-width="1" opacity=".5"'),
    p('M10 160H330'), p('M10 236V210Q10 160 60 160M330 236V210Q330 160 280 160'),
    p('M90 162q20 18 40 0q20 18 40 0q20 18 40 0q20 18 40 0', 'stroke-width="1.5"'), '<circle cx="170" cy="166" r="6"/>', p('M84 162l-6 10M256 162l6 10', 'stroke-width="1.4"')),
    [(60, 108), (206, 120), (186, 98), (30, 188), (300, 118), (210, 194)])

# mosaico: mosaico, tesselas, emblema, orla, entrancado, no-salomao
_no = lambda cx, cy: (f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="6" transform="rotate(45 {cx} {cy})"/>'
                      f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="6" transform="rotate(-45 {cx} {cy})"/>')
D['mosaico'] = ('0 0 300 260', g(
    p('M20 20H280V240H20z'), p('M36 36H264V224H36z'),
    p(''.join(f'M{x} 20l10 16l10-16' for x in range(20, 280, 20)) + ''.join(f'M{x} 240l10-16l10 16' for x in range(20, 280, 20)), 'stroke-width="1.2"'),
    p('M52 52H248V208H52z'), p('M64 64H236V196H64z'),
    p(ondas(52, 244, 58, 4, 16) + ondas(52, 244, 202, 4, 16), 'stroke-width="1.4"'),
    p('M60 58' + ''.join('q4 4 8 0t8 0' for _ in range(12)) + 'M60 202' + ''.join('q4 4 8 0t8 0' for _ in range(12)), 'stroke-width="1.2" opacity=".6"'),
    p('M110 90H190V170H110z'), p('M126 130q24-22 48 0q-24 22-48 0zM174 130l10-8v16z', 'stroke-width="1.6"'), '<circle cx="138" cy="127" r="2"/>',
    _no(88, 96), _no(212, 96), _no(88, 164), _no(212, 164),
    p(grelha(130, 176, 170, 194, 5), 'stroke-width=".9"'), p('M130 176H170V194H130z', 'stroke-width="1.2"')),
    [(150, 252), (184, 185), (150, 78), (28, 130), (58, 130), (88, 124)])

# sinos: corucheu, cata-vento, ventana, sino, badalo, relogio, escada-caracol
D['sinos'] = ('0 0 240 320', g(
    p('M70 304V140H170V304'), p('M66 140V80H174V140'), p('M62 80L120 34L178 80'),
    p('M120 34V10'), p('M106 18h28l-6-5M134 18l-6 5M106 18l-6-5v10z', 'stroke-width="1.6"'),
    p('M84 136V100a14 14 0 0 1 28 0V136'), p('M128 136V100a14 14 0 0 1 28 0V136'),
    p('M88 110q10-8 20 0l4 18h-28z'), p('M132 110q10-8 20 0l4 18h-28z', 'opacity=".55"'),
    p('M98 128v5'), '<circle cx="98" cy="136" r="3"/>',
    '<circle cx="120" cy="176" r="16"/>', p('M120 176V166M120 176l7 4', 'stroke-width="1.6"'),
    p('M170 304V156M196 304V156'), p('M166 156L183 132L200 156'), p(''.join(f'M170 {y}L196 {y - 12}' for y in range(180, 304, 24)), 'stroke-width="1.3"'),
    p('M108 304v-36a12 12 0 0 1 24 0v36'), p('M20 304H220', 'opacity=".5"')),
    [(92, 58), (150, 12), (148, 94), (78, 112), (100, 152), (148, 186), (214, 230)])

# ponte-ferro: arco-metalico, trelica, tabuleiro, pilar, rebites, encontro, guarda
D['ponte-ferro'] = ('0 0 340 235', g(
    p(ondas(0, 340, 206, 3, 24), 'opacity=".6"'), p(ondas(10, 330, 218, 3, 30), 'opacity=".35"'),
    p('M8 204V118H48V204'), p('M292 204V118H332V204'), p('M8 140H48M8 162H48M8 184H48M292 140H332M292 162H332M292 184H332', 'stroke-width="1.1" opacity=".6"'),
    p('M48 104H292M48 116H292'),
    p('M48 96H292'), p(''.join(f'M{x} 96v8' for x in range(56, 292, 16)) + ''.join(f'M{x} 96l8 8M{x + 8} 96l-8 8' for x in range(56, 284, 16)), 'stroke-width="1.1"'),
    p('M86 200Q170 90 254 200'), p('M100 200Q170 110 240 200'),
    p('M100 156L112 116L124 136L136 116L148 126L160 116L172 122L184 116L196 126L208 116L220 136L232 116L242 156', 'stroke-width="1.3"'),
    p('M74 204V116M86 204V116M254 204V116M266 204V116'), p('M74 140h12M74 170h12M254 140h12M254 170h12', 'stroke-width="1.2"'),
    ''.join(f'<circle cx="80" cy="{y}" r="1.8" {F}/>' for y in range(124, 200, 10)),
    '<circle cx="300" cy="66" r="22" stroke-dasharray="3 3"/>', p('M288 56h24v20h-24z', 'stroke-width="1.3"'), ''.join(f'<circle cx="{x}" cy="{y}" r="2.6" {F}/>' for x in (294, 306) for y in (61, 71)), p('M284 82L268 104', 'stroke-dasharray="2 3" stroke-width="1.2"')),
    [(170, 160), (130, 140), (160, 92), (60, 180), (300, 30), (28, 108), (90, 84)])

# ---------- Lote F (extra) ----------
# lagar: pio, galgas, capachos, prensa, vara-lagar, tarefas, fornalha
D['lagar'] = ('0 0 340 245', g(
    p('M10 226H330', 'opacity=".5"'),
    '<ellipse cx="80" cy="194" rx="52" ry="14"/>', p('M28 194v20q52 22 104 0v-20'),
    '<ellipse cx="68" cy="166" rx="9" ry="28"/><ellipse cx="96" cy="166" rx="9" ry="28"/>', p('M82 126V194M68 166h28M82 130L150 112', 'stroke-width="1.6"'),
    ''.join(f'<ellipse cx="190" cy="{y}" rx="28" ry="5"/>' for y in (172, 180, 188, 196, 204)),
    p('M152 210V108M228 210V108'), p('M158 164h64', 'stroke-width="3"'),
    p('M140 116L320 142'), p('M138 108v16', 'stroke-width="3"'), p('M310 142V196'), p('M306 150l8 4M306 160l8 4M306 170l8 4M306 180l8 4', 'stroke-width="1.2"'), p('M294 196h32v24h-32z'),
    p('M228 214h14M244 206h22v18h-22zM270 206h20v18h-20z'), p(ondas(246, 290, 214, 1.5, 10), 'stroke-width="1.2"'),
    p('M20 100V56a24 24 0 0 1 48 0V100z'), p('M34 98q-4-10 4-16q0 8 6 4q4 6-2 12', 'stroke-width="1.4"'), p('M30 70h28', 'stroke-width="1.2"'), p('M44 32V10', 'stroke-width="3"')),
    [(40, 216), (82, 152), (190, 160), (152, 94), (272, 124), (256, 234), (78, 64)])

# forno: forno-comunitario, boca-forno, abobada, chamine, pa-forno, amassadeira
D['forno'] = ('0 0 320 245', g(
    p('M10 226H310', 'opacity=".5"'),
    p('M30 226V100H232V226'), p('M22 100L131 50L240 100'),
    p('M60 226V164H190V226'), p('M70 164Q125 84 180 164'), p(grelha(60, 164, 190, 226, 16), 'stroke-width=".9" opacity=".45"'),
    p('M110 164V148a15 15 0 0 1 30 0V164'), p('M116 160q4-8 8-2q4-8 8 2', 'stroke-width="1.3"'),
    p('M190 78V36h20v46'), p('M196 30q4-6 0-12q-4-6 0-12', 'stroke-width="1.3" opacity=".6"'),
    p('M206 224L218 112'), p('M212 118l-6-14h24l-6 14z'),
    p('M246 176l6 20h52l6-20z'), p('M252 196v28M304 196v28'), p('M260 186h36', 'stroke-width="1.3"')),
    [(70, 120), (150, 176), (98, 132), (226, 48), (230, 150), (278, 166)])

# mergulho: fonte-mergulho, arco, cantaria, degraus, tanque, nicho
D['mergulho'] = ('0 0 300 260', g(
    p('M40 236V116L150 44L260 116V236'),
    p('M80 236V146Q150 72 220 146V236'),
    p('M40 140H80M220 140H260M40 166H80M220 166H260M40 192H80M220 192H260M40 218H80M220 218H260M60 116V140M240 116V140M60 166V192M240 166V192M70 140V166M230 140V166', 'stroke-width="1.1" opacity=".7"'),
    p('M86 176h128M92 186h116M98 196h104'),
    p(ondas(100, 200, 214, 3, 20)), p(ondas(104, 196, 226, 2, 16), 'opacity=".5"'),
    p('M138 96V80a12 12 0 0 1 24 0V96z'), p('M150 90V78M145 82h10', 'stroke-width="1.4"'),
    p('M20 236H280', 'opacity=".5"')),
    [(150, 30), (106, 132), (60, 204), (232, 184), (150, 246), (184, 84)])

# touros (planta): arena, barreira, trincheira, bancadas, presidencia, toril, curros
D['touros'] = ('0 0 340 300', g(
    '<circle cx="170" cy="140" r="68"/>', '<circle cx="170" cy="140" r="74" stroke-width="4"/>', '<circle cx="170" cy="140" r="84" stroke-dasharray="4 4"/>',
    '<circle cx="170" cy="140" r="126"/>', p(raios(170, 140, 88, 124, range(0, 360, 15)), 'stroke-width="1.1" opacity=".6"'),
    p(''.join(arco(170, 140, r, 0, 359.9) for r in (98, 110)), 'stroke-width="1" opacity=".45"'),
    p('M150 6h40v20h-40z'), p('M146 6l24-6 24 6', 'stroke-width="1.5"'),
    p('M160 212h20v14h-20z'), p('M170 212v14', 'stroke-width="1.2"'),
    p('M132 270h76v24h-76z'), p('M157 270v24M182 270v24'), p('M170 226V270', 'stroke-dasharray="3 3"')),
    [(140, 120), (232, 120), (100, 72), (270, 50), (210, 16), (196, 226), (226, 282)])

# brasileiro: torna-viagem, mirante, platibanda, fogareu, azulejo, gradeamento, palmeira
D['brasileiro'] = ('0 0 320 280', g(
    p('M10 264H310', 'opacity=".5"'),
    p('M60 264V112H240V264'),
    p('M54 112H246V96H54z'), p(''.join(f'M{x} 98v12' for x in range(66, 240, 10)), 'stroke-width="1.1"'),
    p('M126 96V54H174V96'), p('M120 54h60l-30-18z'), p('M136 66h10v18h-10zM154 66h10v18h-10z', 'stroke-width="1.3"'),
    ''.join(f'<path d="M{x - 6} 96v-6h12v6M{x - 4} 90q-4-10 4-14q8 4 4 14"/><path d="M{x} 76q-3-6 0-10q3 4 0 10" stroke-width="1.3"/>' for x in (58, 242)),
    p(''.join(f'M{x} {y}l7 7l-7 7l-7-7z' for x in range(76, 230, 14) for y in (124, 210, 238) if not (110 < x < 190 and y > 200)), 'stroke-width=".9" opacity=".7"'),
    p('M82 150h28v46h-28zM190 150h28v46h-28z'), p('M132 264V170a18 18 0 0 1 36 0V264'),
    p('M76 196h40M184 196h40'), p(''.join(f'M{x} 196v-14' for x in list(range(80, 116, 6)) + list(range(188, 224, 6))), 'stroke-width="1.2"'), p('M76 182h40M184 182h40', 'stroke-width="1.2"'),
    p('M284 264Q278 200 290 140'), p('M290 140q-26-6-36 10M290 140q-20-18-36-10M290 140q6-24 22-28M290 140q20-6 28 10M290 140q4 20-6 30', 'stroke-width="1.6"')),
    [(150, 250), (194, 50), (110, 82), (42, 76), (68, 138), (100, 214), (306, 190)])

# artenova: arte-nova, linha-curva, ferro-forjado, vitral, azulejo, carranca
D['artenova'] = ('0 0 260 320', g(
    p('M40 300V70Q70 40 100 52Q130 10 160 52Q190 40 220 70V300'),
    p('M100 52Q130 30 160 52', 'stroke-width="1.3"'), p('M54 90Q80 60 110 80M206 90Q180 60 150 80', 'stroke-width="1.4"'),
    p('M84 210V120Q130 80 176 120V210z'), p('M130 100V210M84 160H176M130 150q-26-24-20-46M130 150q26-24 20-46M110 190q20-20 40 0', 'stroke-width="1.2"'), '<circle cx="130" cy="150" r="10" stroke-width="1.4"/>',
    p('M76 214h108'), p('M80 214v20M180 214v20M76 234h108'), p('M96 234q-4-14 8-14q8 2 4 10M124 234q-6-16 6-18q12 2 6 12M156 234q-4-14 8-14q8 2 4 10', 'stroke-width="1.4"'),
    p('M50 246H210V262H50z'), p(''.join(f'M{x} 262q-6-10 0-16q6 6 0 16' for x in range(62, 210, 20)), 'stroke-width="1.1"'),
    p('M108 300V280q22-24 44 0v20'),
    '<circle cx="130" cy="96" r="9"/>', p('M126 94h1M133 94h1M126 100q4 3 8 0', 'stroke-width="1.6"'),
    p('M20 300H240', 'opacity=".5"')),
    [(220, 300), (70, 46), (196, 226), (150, 180), (220, 254), (152, 92)])

# padrao: padrao, cruz-cristo, esfera, brasao, epigrafe, fuste, plinto
D['padrao'] = ('0 0 220 320', g(
    p('M86 280V146h28v134'), p('M76 146V94h48v52z'), p('M72 94h56M72 146h56'),
    p(escudo(100, 120, 30, 36)), quinas(100, 117, 5),
    p('M100 90V30'), p('M92 30h16l-4 8 14-4v12l-14-4 4 8h-16l4-8-14 4V34l14 4z', 'stroke-width="1.6"'),
    '<circle cx="100" cy="206" r="13"/>', '<ellipse cx="100" cy="206" rx="13" ry="5"/>', p('M90 198L110 214M100 193v26', 'stroke-width="1.2"'),
    p('M58 280h84v14H58zM44 294h112v14H44z'), p('M66 286h68', 'stroke-width="1"'), p('M52 300h96', 'stroke-width="1"'),
    p('M10 308H210', 'opacity=".5"')),
    [(150, 70), (126, 36), (126, 206), (140, 120), (172, 300), (126, 252), (30, 290)])

# cemiterio: portao, cipreste, capela-cemiterio, jazigo, campa, epitafio, ossario
D['cemiterio'] = ('0 0 340 260', g(
    p('M10 62H330', 'opacity=".55"'),
    p('M144 120V60H196V120'), p('M140 60L170 36L200 60'), p('M170 36V20M164 26h12'), p('M160 120v-24a10 10 0 0 1 20 0v24'),
    p('M240 62H320V122H240z'), p(grelha(240, 62, 320, 122, 15), 'stroke-width="1.2"'),
    p('M30 144V106L48 92L66 106V144z'), p('M80 144V106L98 92L116 106V144z'), p('M42 144v-22h12v22M92 144v-22h12v22', 'stroke-width="1.3"'), p('M48 92v-8M98 92v-8', 'stroke-width="1.4"'),
    p('M126 150q-12-40 0-90q12 50 0 90zM214 150q-12-40 0-90q12 50 0 90z'),
    p('M232 214h44l10 16h-44zM280 180h36l8 14h-36z'), p('M238 214V194a10 10 0 0 1 20 0v20'), p('M243 202h10M243 208h8', 'stroke-width="1.1"'), p('M296 180v-14M291 172h10', 'stroke-width="1.6"'),
    p('M10 244H138M202 244H330'), p('M138 250V186h12v64M190 250V186h12v64'), p('M150 200q20-14 40 0'), p('M156 244V198M164 244V194M172 244V192M180 244V194M186 244V198', 'stroke-width="1.3"')),
    [(170, 230), (106, 60), (170, 104), (48, 160), (260, 238), (232, 184), (280, 50)])

# ---------- Lote G (tipos que ainda faltavam, 17 nov 2026) ----------
# hospital: portaria, roda-expostos, enfermaria, altar, botica, claustro
D['hospital'] = ('0 0 340 255', g(
    p('M10 232V92H330V232'), p('M4 92L170 52L336 92'), p('M90 92V232M250 92V232'), p('M250 164H330'),
    p('M34 232V196a16 16 0 0 1 32 0V232'), p('M28 180h44', 'stroke-width="1.4"'), p('M40 172h20', 'stroke-width="2.6"'),
    '<circle cx="76" cy="206" r="9"/>', p('M67 206h18', 'stroke-width="1.4"'),
    ''.join(f'<path d="M{x} 206h26v10h-26zM{x} 206v-10M{x + 2} 202h7"/><path d="M{x} 216v14M{x + 26} 216v14" stroke-width="1.3"/>' for x in (98, 130, 162, 194)),
    p(''.join(f'M{x} 150v-24a8 8 0 0 1 16 0v24' for x in (102, 136, 170, 204)), 'stroke-width="1.4"'),
    p('M226 142h20v56h-20z'), p('M236 150v20M229 157h14', 'stroke-width="1.5"'), p('M222 204h28v26h-28z'),
    p('M256 112h68M256 132h68M256 152h68'), ''.join(f'<path d="M{x} {y}v-10h8v10z" stroke-width="1.3"/>' for x in (262, 278, 294, 310) for y in (112, 132, 152)),
    p(''.join(f'M{x} 232V208a8 8 0 0 1 16 0V232' for x in (258, 276, 294, 312)), 'stroke-width="1.5"'), p('M254 192h72', 'stroke-width="1.2"')),
    [(50, 160), (76, 226), (150, 112), (236, 128), (290, 100), (290, 246)])

# guarda-fiscal: caserna, brasao, mastro, guarita, marco-fronteira, carreiro
D['guarda-fiscal'] = ('0 0 340 255', g(
    p('M0 104Q60 74 120 98T240 82T340 100', 'opacity=".45"'),
    p('M10 222H330', 'opacity=".55"'),
    p('M80 222V122H240V222'), p('M72 122L160 100L248 122'), p('M100 140h22v26h-22zM198 140h22v26h-22zM100 180h22v26h-22zM198 180h22v26h-22z', 'stroke-width="1.4"'), p('M146 222v-40h28v40'),
    p(escudo(160, 160, 16, 20), 'stroke-width="1.5"'),
    p('M50 222V56'), p('M50 60h32l-7 10 7 10H50', 'stroke-width="1.6"'), '<circle cx="50" cy="54" r="3"/>',
    p('M262 222V172h26v50'), p('M258 172l17-16 17 16'), p('M268 186h14v14h-14z', 'stroke-width="1.3"'),
    p('M300 240v-26q7-6 14 0v26z'), p('M304 220v12M304 220h4a3 3 0 0 1 0 6h-4', 'stroke-width="1.4"'),
    p('M6 250Q70 214 130 242T250 236', 'stroke-dasharray="5 5" stroke-width="2.4"')),
    [(110, 96), (184, 158), (96, 62), (300, 160), (326, 222), (60, 236)])

# atalaia: atalaia, alambor, porta-alta, seteira, ameias, fogo-sinal
D['atalaia'] = ('0 0 240 300', g(
    p('M0 292Q120 254 240 292', 'opacity=".55"'),
    p('M80 262V84H160V262'), p('M70 272L80 232H160L170 272'), p(ameias(80, 160, 84, 10, 12, 5.6)),
    p('M112 172V150a8 8 0 0 1 16 0V172'), p('M98 266L110 174M110 268L122 176'), p('M101 244l11 1M104 222l11 1M107 200l11 1', 'stroke-width="1.3"'),
    p('M98 118v16M142 118v16M142 196v16', 'stroke-width="3"'),
    p('M110 72q-6-14 4-22q2 8 6 4q6 10 0 18'), p('M126 40q-8-10 0-18q8-10 0-20', 'stroke-width="1.4" opacity=".6"')),
    [(184, 150), (192, 258), (146, 160), (66, 128), (178, 72), (150, 34)])

# mina: castelete, poco-mina, galeria-mina, vagoneta, casa-maquinas, lavaria, escombreira
D['mina'] = ('0 0 340 245', g(
    p('M0 120H340'), p(''.join(f'M{x} 128l-8 8' for x in range(20, 340, 24)), 'stroke-width="1" opacity=".4"'),
    p('M98 120L120 42L142 120'), p('M106 92h28M112 66h16', 'stroke-width="1.5"'), '<circle cx="120" cy="40" r="10"/>',
    p('M114 120V232M126 120V232'), p('M120 40V120', 'stroke-width="1" stroke-dasharray="3 3"'),
    p('M126 176H306M126 194H306M20 212H114M20 228H114'), p('M130 190H300', 'stroke-dasharray="6 4" stroke-width="1.1"'),
    p(''.join(f'M{x} 176v18' for x in (160, 240, 290)) + 'M40 212v16M80 212v16', 'stroke-width="1.6"'),
    p('M196 188l4-12h26l4 12z'), '<circle cx="204" cy="190" r="3"/><circle cx="222" cy="190" r="3"/>',
    p('M30 120V82H82V120'), p('M26 82l30-14 30 14'), p('M82 92L111 44', 'stroke-width="1.2"'),
    p('M168 120V96H200V108H226V120'), p('M164 96l18-10 18 10'), p('M206 108v-10h16v10', 'stroke-width="1.3"'),
    p('M240 120Q284 64 334 120'), p('M262 110q10-6 20 0M282 96q10-6 18 2', 'stroke-width="1.1" opacity=".5"')),
    [(150, 40), (100, 160), (272, 210), (214, 160), (56, 60), (200, 76), (300, 72)])

# gruta: carsico, algar, sala-gruta, estalactite, coluna-gruta, rio-subterraneo, morcegos
D['gruta'] = ('0 0 340 250', g(
    p('M0 40' + ''.join('l10-8l10 8' for _ in range(17))),
    p('M74 40V108M92 40V104'),
    p('M40 112Q58 92 74 108M92 104Q160 82 220 96Q300 104 306 140Q316 182 256 192Q160 204 64 184Q30 160 40 112Z'),
    p(''.join(f'M{x} {y}l4 {h}l4-{h}' for x, y, h in ((140, 92, 22), (156, 90, 14), (170, 90, 26), (186, 92, 16), (200, 94, 12))), 'stroke-width="1.6"'),
    p(''.join(f'M{x} {y}l4-{h}l4 {h}' for x, y, h in ((146, 196, 14), (168, 197, 20), (190, 196, 10))), 'stroke-width="1.6"'),
    p('M234 98q8 40 0 92h16q-8-50 0-92'),
    p('M50 214Q150 238 330 210'), p(ondas(80, 300, 228, 2.5, 20), 'opacity=".7"'), p('M120 196q6 10 0 20', 'stroke-dasharray="3 3"'),
    p('M100 110q4-5 8 0q4-5 8 0l-8 5zM116 120q4-5 8 0q4-5 8 0l-8 5z', 'stroke-width="1.3"')),
    [(30, 22), (106, 60), (110, 158), (178, 130), (266, 146), (210, 242), (140, 120)])

# arvore: arvore-notavel, copa, tronco-arvore, pap, raizes, aneis
D['arvore'] = ('0 0 300 300', g(
    ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in ((150, 70, 40), (104, 94, 34), (196, 94, 34), (124, 128, 30), (176, 128, 30), (150, 112, 30))),
    p('M130 252Q136 190 124 152M170 252Q164 190 176 152'), p('M146 160L132 120M156 160L172 116', 'stroke-width="1.6"'),
    p('M8 252H292', 'opacity=".55"'),
    p('M130 252Q100 266 56 276M140 254Q130 274 112 292M160 254Q176 276 200 288M170 252Q206 262 246 264', 'stroke-dasharray="4 4" stroke-width="1.6"'),
    '<ellipse cx="150" cy="222" rx="24" ry="6" stroke-dasharray="3 3"/>', p('M196 252V222M192 222h8M192 237h4', 'stroke-width="1.4"'),
    p('M66 22H234'), p('M66 22l8-5M66 22l8 5M234 22l-8-5M234 22l-8 5', 'stroke-width="1.4"'),
    ''.join(f'<circle cx="262" cy="278" r="{r}" stroke-width="1.2"/>' for r in (4, 9, 13, 18))),
    [(42, 70), (150, 12), (150, 194), (216, 226), (70, 290), (234, 260)])

# menir: menir, covinhas, serpentiforme, baculo, calcos, granito, alinhamento
D['menir'] = ('0 0 300 280', g(
    p('M8 252H292', 'opacity=".55"'),
    p('M118 252Q108 120 140 40Q172 40 180 120Q188 200 178 252Z'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="3"/>' for x, y in ((146, 64), (156, 72), (142, 82), (160, 90))),
    p('M134 110q8 8 0 16q-8 8 0 16q8 8 0 16q-8 8 0 16', 'stroke-width="1.6"'),
    p('M164 206V150a8 8 0 0 0-14-4', 'stroke-width="1.8"'),
    p('M110 252q2-10 12-8q6 2 4 8M170 252q2-12 12-10q8 2 6 10', 'stroke-width="1.6"'),
    ''.join(f'<circle cx="{x}" cy="{y}" r="1.2" {F}/>' for x, y in ((128, 200), (136, 214), (144, 228), (150, 206), (132, 232), (158, 236), (162, 222), (124, 180), (172, 180))),
    p('M214 252q-4-40 8-48q10 8 6 48zM244 252q-3-30 6-36q8 6 5 36zM270 252q-2-22 5-26q6 4 4 26z'),
    p('M180 230H294', 'stroke-dasharray="3 5" stroke-width="1.2"'), p(arco(286, 252, 8, 180, 360)), p(raios(286, 252, 11, 16, (200, 230, 270, 310, 340)), 'stroke-width="1.2"')),
    [(98, 120), (176, 62), (116, 150), (186, 160), (100, 264), (148, 268), (250, 196)])

# cromeleque: cromeleque, menir, recinto, alinhamento, nascer-sol, covinhas
def _pedra(x, y, h, w=6):
    return f'M{x - w:.0f} {y:.0f}q-1-{h:.0f} {w:.0f}-{h:.0f}q{w + 1:.0f} 0 {w:.0f} {h:.0f}z'
_crom = ''.join(_pedra(160 + 120 * math.cos(math.radians(a)), 170 + 50 * math.sin(math.radians(a)), 16 + 9 * (math.sin(math.radians(a)) + 1))
                for a in range(0, 360, 20) if a not in (80, 100))
D['cromeleque'] = ('0 0 330 260', g(
    p('M0 92H330', 'opacity=".5"'), p('M0 92Q60 74 110 90T220 84', 'opacity=".35"'),
    p(_crom),
    p(_pedra(160, 228, 46, 10), 'stroke-width="2.4"'),
    '<ellipse cx="160" cy="170" rx="96" ry="36" stroke-dasharray="4 5" opacity=".6"/>',
    p('M160 170L292 88', 'stroke-dasharray="6 4" stroke-width="1.4"'),
    p(arco(296, 92, 12, 180, 360)), p(raios(296, 92, 16, 24, (195, 225, 270, 315, 345)), 'stroke-width="1.4"'),
    p(_pedra(84, 250, 32, 9)), ''.join(f'<circle cx="{x}" cy="{y}" r="2.4"/>' for x, y in ((82, 230), (88, 238), (80, 242)))),
    [(30, 150), (186, 206), (160, 160), (226, 118), (296, 58), (110, 240)])

# ---------- Lote H (17 nov 2026) ----------
# metro: entrada-metro, escada-rolante, atrio, cancelas, cais, carruagem, azulejo
D['metro'] = ('0 0 340 300', g(
    p('M0 40H340', 'stroke-width="3"'),
    p('M30 40V14'), p('M20 2h20v14H20z'), p('M24 13V5l6 5 6-5v8', 'stroke-width="1.4"'),
    p('M44 40L104 100M60 40L120 100'), p(''.join(f'M{44 + 8 * i} {40 + 8 * i}h10' for i in range(1, 8)), 'stroke-width="1.2"'),
    p('M90 100H330M90 140H330'), p('M330 100V140', 'opacity=".5"'),
    p('M226 140V122M240 140V122M254 140V122M268 140V122'), p('M226 128h8M240 128h8M254 128h8', 'stroke-width="3"'),
    p('M300 140L250 196'), p('M316 140L266 196'),
    p('M10 290V206Q170 150 330 206V290'),
    p('M10 236H170V248H10z'), p('M10 236h160', 'stroke-width="3"'),
    p('M180 200H322V240H180z'), p(''.join(f'M{x} 208h20v14h-20z' for x in (190, 222, 254, 286)), 'stroke-width="1.3"'), '<circle cx="200" cy="246" r="5"/><circle cx="300" cy="246" r="5"/>', p('M176 254H330', 'stroke-width="1.4"'),
    p('M40 196h72v28H40z'), p(''.join(f'M{x} {y}l6 6-6 6-6-6z' for x in (52, 70, 88, 104) for y in (198, 210)), 'stroke-width=".9"')),
    [(52, 16), (68, 76), (170, 120), (247, 110), (40, 262), (250, 186), (76, 182)])

# quiosque: quiosque, cupula, ferro-forjado, balcao, toldo, esplanada
D['quiosque'] = ('0 0 300 260', g(
    p('M10 222H290', 'opacity=".55"'),
    p('M110 222V122H190V222'), p('M104 122H196'), p('M106 122Q150 52 194 122'), p('M150 66V50'), '<circle cx="150" cy="46" r="4"/>',
    p('M130 122v100M170 122v100', 'stroke-width="1.2"'),
    p('M110 132q8 0 10 8q-6 0-6-6M190 132q-8 0-10 8q6 0 6-6M130 132q8 0 10 8M170 132q-8 0-10 8', 'stroke-width="1.4"'),
    p('M116 158h68v26h-68z'), p('M112 184h76', 'stroke-width="3"'),
    p('M190 132L252 152L250 162L190 146'), p('M196 148q4 6 8 0q4 6 8 0q4 6 8 0q4 6 8 0q4 6 8 0q4 6 8 0', 'stroke-width="1.3"'),
    p('M226 196h32M242 196v26M234 222h16M262 222v-24h8M218 222v-24h-8', 'stroke-width="1.6"'),
    p('M36 196h32M52 196v26M44 222h16M76 222v-24h-6M28 222v-24h6', 'stroke-width="1.6"')),
    [(92, 204), (150, 30), (100, 140), (150, 202), (262, 140), (270, 186)])

# imperio: imperio, platibanda, coroa, pomba, cetro, despensa, sopas
D['imperio'] = ('0 0 320 260', g(
    p('M10 236H310', 'opacity=".55"'),
    p('M90 236V120H210V236'), p('M84 120H216'), p('M90 120Q98 96 118 102Q136 70 150 72Q164 70 182 102Q202 96 210 120'),
    p('M102 236V200a10 10 0 0 1 20 0V236M178 236V200a10 10 0 0 1 20 0V236'),
    p('M128 196V146a22 22 0 0 1 44 0V196z'),
    p('M138 176l2-14 6 8 4-12 4 12 6-8 2 14z'), p('M138 180h24', 'stroke-width="1.6"'), '<circle cx="150" cy="152" r="2.4"/>',
    p('M142 64q8-10 16 0l-8 4zM150 64v-6', 'stroke-width="1.6"'),
    p('M166 188V154', 'stroke-width="2.4"'), '<circle cx="166" cy="152" r="2.6"/>',
    p('M224 236V168H292V236'), p('M218 168l40-18 40 18'), p('M248 236v-30h20v30'),
    p('M14 214h64M22 214v22M70 214v22'), p('M24 214a8 6 0 0 1 16 0M48 214a8 6 0 0 1 16 0', 'stroke-width="1.4"'), p('M32 204q-3-5 0-9M56 204q-3-5 0-9', 'stroke-width="1.1" opacity=".6"')),
    [(108, 160), (230, 112), (150, 210), (176, 56), (186, 168), (258, 140), (46, 190)])

# praia: arriba, duna, passadico, areal, mare, nadador-salvador, bandeira-praia
D['praia'] = ('0 0 340 245', g(
    p('M0 56L56 60L74 112L88 196H0'), p('M10 80l20 4M14 110l30 2M8 150l40 4', 'stroke-width="1.1" opacity=".55"'),
    p('M88 150Q128 116 168 146Q208 118 252 146Q290 130 340 144'), p('M120 136v-8M126 134l4-8M200 134v-8M206 136l4-8M280 136v-8', 'stroke-width="1.2"'),
    p('M110 182L180 140'), p(''.join(f'M{110 + 7 * i} {182 - 4.2 * i:.0f}l5 6' for i in range(10)), 'stroke-width="1.2"'),
    p('M88 196H340', 'opacity=".55"'),
    p(ondas(80, 340, 210, 3, 26)), p(ondas(90, 340, 224, 3, 30), 'opacity=".55"'), p('M300 196v-6M296 194l4-4 4 4M320 210v6M316 212l4 4 4-4', 'stroke-width="1.3"'),
    p('M256 196L262 160M288 196L282 160M256 160h32v-14h-32z'), p('M250 146l22-10 22 10'),
    p('M304 196V124'), p('M304 126l22 8-22 8', 'stroke-width="1.6"')),
    [(56, 120), (212, 112), (124, 152), (196, 184), (322, 234), (272, 124), (318, 112)])

# miradouro: miradouro, guarda, mesa-orientacao, primeiro-plano, plano-medio, horizonte
D['miradouro'] = ('0 0 340 245', g(
    p('M0 80Q60 62 120 76T240 66T340 82', 'opacity=".5"'), p(arco(280, 74, 10, 180, 360), 'opacity=".6"'),
    p('M0 140Q120 118 340 134M0 150Q130 128 340 144'),
    p(''.join(f'M{x} 122v-10l6-5 6 5v10' for x in range(150, 230, 14)), 'stroke-width="1.3"'), p('M232 122V96h8v26', 'stroke-width="1.3"'),
    '<circle cx="60" cy="166" r="14"/><circle cx="282" cy="166" r="16"/>', p('M60 180v18M282 182v16'),
    p('M110 196l20-16 20 16M156 196l18-14 18 14', 'stroke-width="1.6"'),
    p('M10 200H330M10 212H330'), p(''.join(f'M{x} 200v12' for x in range(20, 330, 14)), 'stroke-width="1.1"'),
    p('M40 236V222'), p('M22 222l36-8 4 8-36 8z'), p('M10 236H330', 'opacity=".55"')),
    [(300, 228), (200, 226), (72, 214), (100, 166), (190, 98), (310, 62)])

# serra: cume, marco-geodesico, vertente, portela, vale, socalcos
D['serra'] = ('0 0 340 240', g(
    p('M0 200L70 112L120 70L170 122L200 104L250 50L300 116L340 152'),
    p('M246 50V30h8v20'), p('M244 30l6-8 6 8'),
    p(''.join(f'M{x} {y}l12 14' for x, y in ((262, 70), (272, 84), (282, 98), (292, 112), (270, 92), (282, 108))), 'stroke-width="1.1" opacity=".6"'),
    p('M170 122q-4 10 2 16', 'stroke-dasharray="3 3"'),
    p(''.join(f'M{x} {y}h22' for x, y in ((22, 176), (34, 162), (46, 148), (58, 134), (70, 120))), 'stroke-width="1.4"'),
    p(ondas(60, 300, 214, 3, 24), 'opacity=".6"'), p(''.join(f'M{x} 202v-10l6-5 6 5v10' for x in (150, 166, 182)), 'stroke-width="1.3"'), p('M0 202H340', 'opacity=".45"')),
    [(270, 44), (230, 24), (314, 92), (170, 104), (210, 196), (40, 128)])

# lagoa: lagoa, canicos, nenufar, aves-aquaticas, observatorio-aves, passadico
D['lagoa'] = ('0 0 340 245', g(
    '<ellipse cx="170" cy="130" rx="130" ry="50"/>', p(ondas(90, 250, 120, 2, 20) + ondas(110, 230, 140, 2, 20), 'opacity=".5"'),
    p(''.join(f'M{x} 150Q{x - 4} 110 {x + 2} 80' for x in (36, 46, 56, 66)), 'stroke-width="1.4"'), ''.join(f'<ellipse cx="{x + 2}" cy="80" rx="3" ry="8"/>' for x in (36, 56)),
    ''.join(f'<path d="M{x} {y}a8 4 0 1 1 6 3z" stroke-width="1.3"/>' for x, y in ((150, 152), (176, 148), (200, 156), (130, 140))),
    p('M256 120v-24M262 120v-22M256 96q2-14 12-16l8 4-10 2q-4 6-4 12', 'stroke-width="1.6"'), p('M200 112q8-6 16 0q-8 4-16 0zM214 108l4-4', 'stroke-width="1.4"'),
    p('M270 216V196M310 216V196M264 196h52v-22h-52z'), p('M262 174l28-12 28 12'), p('M274 184h32', 'stroke-width="3"'),
    p('M180 236L270 206M192 240L278 212'), p(''.join(f'M{186 + 9 * i} {236 - 3 * i}l3 5' for i in range(10)), 'stroke-width="1.1"')),
    [(170, 192), (30, 66), (176, 166), (276, 86), (318, 160), (220, 220)])

# prisao: cadeia, grades, cela-prisao, panoptico, patio-recreio, guarita
def _asa(cx, cy, a, r0=16, r1=86, w=11):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    pts = [(cx + r0 * c - w * s, cy + r0 * s + w * c), (cx + r1 * c - w * s, cy + r1 * s + w * c),
           (cx + r1 * c + w * s, cy + r1 * s - w * c), (cx + r0 * c + w * s, cy + r0 * s - w * c)]
    celas = ''.join(f'M{cx + r * c - w * s:.1f} {cy + r * s + w * c:.1f}L{cx + r * c + w * s:.1f} {cy + r * s - w * c:.1f}' for r in range(28, r1, 10))
    return pol([(round(x, 1), round(y, 1)) for x, y in pts]), celas
_asas = [_asa(250, 130, a) for a in (-90, -18, 54, 126, 198)]
D['prisao'] = ('0 0 340 245', g(
    p('M20 226V100H140V226'), p('M14 100L80 70L146 100'), p('M34 116h20v24H34zM106 116h20v24h-20z', 'stroke-width="1.4"'), p('M66 226v-34h28v34'),
    p('M30 160h26v32H30zM104 160h26v32h-26z'), p('M37 160v32M43 160v32M49 160v32M111 160v32M117 160v32M123 160v32M30 176h26M104 176h26', 'stroke-width="1.3"'),
    p('M168 36H332V226H168z', 'stroke-width="3"'), ''.join(f'<circle cx="{x}" cy="{y}" r="7"/>' for x in (168, 332) for y in (36, 226)),
    ''.join(p(a) for a, _ in _asas), p(''.join(c for _, c in _asas), 'stroke-width="1"'),
    '<circle cx="250" cy="130" r="16"/>', f'<circle cx="250" cy="130" r="4" {F}/>',
    p('M270 170L300 200L318 168', 'stroke-dasharray="4 4"')),
    [(80, 58), (60, 206), (210, 50), (226, 150), (300, 184), (318, 22)])

# biblioteca: biblioteca, estante, galeria-livros, mesa-leitura, globo, livro-antigo
_lom = lambda y0, y1: ''.join(f'M{x} {y1}V{y0 + (x * 7) % 9}' for x in range(18, 324, 6))
D['biblioteca'] = ('0 0 340 260', g(
    p('M10 244V20H330V244'), p('M10 20Q170 -6 330 20', 'opacity=".5"'),
    p('M14 40H326M14 76H326M14 112H326'), p(_lom(42, 76) + _lom(78, 112), 'stroke-width="1" opacity=".75"'),
    p('M10 126H330M10 118H330'), p(''.join(f'M{x} 118v8' for x in range(18, 330, 10)), 'stroke-width="1.1"'),
    p('M14 150H326M14 186H326M14 222H326'), p(_lom(152, 186) + _lom(188, 222), 'stroke-width="1" opacity=".75"'),
    p('M110 214h110v8H110zM118 222v22M212 222v22'),
    p('M140 214q12-8 24 0q12-8 24 0', 'stroke-width="1.6"'), p('M164 214v-6', 'stroke-width="1.2"'),
    '<circle cx="282" cy="196" r="18"/>', '<ellipse cx="282" cy="196" rx="8" ry="18" stroke-width="1.2"/>', p('M264 196h36', 'stroke-width="1.2"'), p('M282 214v20M270 244l12-10 12 10')),
    [(36, 10), (30, 168), (60, 140), (130, 236), (306, 176), (166, 196)])
