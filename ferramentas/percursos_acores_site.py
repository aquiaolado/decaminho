#!/usr/bin/env python3
"""Percursos pedestres oficiais dos Açores no site (1 dez 2026): ficha própria como os restantes (percurso/#ac-…).

Fonte: serviço WFS da IDEiA (Governo dos Açores; Direção Regional do Turismo), «uso sem condições»; recolha do portátil no ramo
dados/regioes-turismo (recolha-turismo/saida/percursos-oficiais/acores/*.geojson). Os traçados vêm das camadas pp_*/Percursos_*;
o nome descritivo vem do ponto de início (pi_*), porque os traçados só têm o código (PRC06SMI). Escreve percursos/t/ac-<código>.json
e junta as linhas ao percursos/indice.json (sem tocar nos outros). Idempotente: apaga os ac-… anteriores.
    python3 ferramentas/percursos_acores_site.py <pasta percursos-oficiais>
Depois python3 ferramentas/titulos_site.py não é preciso (não gera páginas): o percurso/ lê o índice.
"""
import glob, json, pathlib, re, sys
raiz = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz / 'ferramentas'))
import natureza_para_comum as N  # noqa: E402
from percursos_site import Linha, ordenar, estimar, js_obj, TOL, PERTO_M, PERTO_X, MAX_AO_LONGO  # noqa: E402

ILHA = {'41': 'Santa Maria', '42': 'São Miguel', '43': 'Terceira', '44': 'Graciosa', '45': 'São Jorge', '46': 'Pico', '47': 'Faial', '48': 'Flores', '49': 'Corvo'}
CONC = {'4101': 'Vila do Porto', '4201': 'Lagoa', '4202': 'Nordeste', '4203': 'Ponta Delgada', '4204': 'Povoação', '4205': 'Ribeira Grande', '4206': 'Vila Franca do Campo',
        '4301': 'Angra do Heroísmo', '4302': 'Praia da Vitória', '4401': 'Santa Cruz da Graciosa', '4501': 'Calheta', '4502': 'Velas', '4601': 'Lajes do Pico',
        '4602': 'Madalena', '4603': 'São Roque do Pico', '4701': 'Horta', '4801': 'Lajes das Flores', '4802': 'Santa Cruz das Flores', '4901': 'Corvo'}
FONTE = 'Governo dos Açores, IDEiA (uso sem condições)'


def titulo(s):
    s = (s or '').strip().lower()
    return re.sub(r"(^|[\s\-/(])([a-zà-ú])", lambda m: m.group(1) + m.group(2).upper(), s).replace(' Da ', ' da ').replace(' Do ', ' do ').replace(' De ', ' de ').replace(' Das ', ' das ').replace(' Dos ', ' dos ').replace(' E ', ' e ')


def main():
    pasta = pathlib.Path(sys.argv[1]) / 'acores'
    pontos, trilhos = {}, {}
    for f in sorted(glob.glob(str(pasta / '*.geojson'))):
        for ft in json.load(open(f, encoding='utf-8'))['features']:
            g, p = ft['geometry'], ft['properties']
            if g['type'] == 'Point': pontos.setdefault(p['codigo'], (p, g['coordinates']))
            else:
                t = trilhos.setdefault(p['codigo'], {'p': p, 'segs': []})
                lines = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
                for l in lines:
                    seg = [(c[1], c[0]) for c in l]
                    if len(seg) > 1 and seg not in t['segs']: t['segs'].append(seg)
    M = js_obj('locais.js')['d']; PQ = js_obj('porque.js')['q']; LD = js_obj('lendas.js'); EX = js_obj('extras.js'); XT = EX['t']
    HI = js_obj('historias.js')['h']
    VAI = {'miradouro', 'cascata', 'arvore_notavel', 'praia_fluvial', 'geossitio', 'jardim', 'museu'}
    grelha = {}
    def pôr(k, it, la, lo): grelha.setdefault((k, int(la * 20), int(lo * 20)), []).append(it)
    for m in M: pôr('m', m, m[1], m[2])
    for x in EX['d']:
        if XT[x[3]] in VAI: pôr('x', x, x[1], x[2])
    for h in HI: pôr('h', h, h[2], h[3])
    def cand(k, cx):
        for i in range(int(cx[0] * 20) - 1, int(cx[2] * 20) + 2):
            for j in range(int(cx[1] * 20) - 1, int(cx[3] * 20) + 2): yield from grelha.get((k, i, j), [])
    out = raiz / 'percursos' / 't'
    for f in out.glob('ac-*.json'): f.unlink()
    linhas = []
    for cod, t in sorted(trilhos.items()):
        p = t['p']; pi = pontos.get(cod)
        segs = t['segs']
        ini = tuple(pi[1][::-1]) if pi else segs[0][0]
        partes = ordenar(segs, ini)
        simp = [[[N.r5(q[0]), N.r5(q[1])] for q in N.dp(pt, TOL)] for pt in partes]
        simp = [s for s in simp if len(s) > 1]
        L = Linha(simp)
        km = N.num(p.get('distancia')) if hasattr(N, 'num') else None
        m_ = re.search(r'\d+(?:[.,]\d+)?', str(p.get('distancia') or ''))
        km = float(m_.group(0).replace(',', '.')) if m_ else round(L.total, 1)
        circ = p.get('forma') == 'CIR'
        h = re.match(r'(\d+)h(\d*)', str(p.get('duracao') or ''))
        dur = int(h.group(1)) * 60 + int(h.group(2) or 0) if h else estimar(km, 0)[0]
        dif = estimar(km, 0)[1]
        lats = [q[0] for s in simp for q in s]; lons = [q[1] for s in simp for q in s]
        cx = [min(lats), min(lons), max(lats), max(lons)]
        ao, vistos = [], set()
        for m in cand('m', cx):
            d, k = L.perto(m[1], m[2])
            if d > PERTO_M or (m[0], round(m[1], 3)) in vistos: continue
            vistos.add((m[0], round(m[1], 3)))
            o = {'k': round(k, 2), 'g': 'm', 'n': m[0], 'la': m[1], 'lo': m[2], 'c': m[5], 'd': round(d * 1000)}
            if m[6]: o['img'] = m[6]
            if m[8]:
                o['q'] = m[8]
                if m[8] in PQ: o['p'] = PQ[m[8]]
                if m[8] in LD['q']: o['lg'] = [[LD['l'][i]['t'], LD['l'][i]['r']] for i in LD['q'][m[8]][:2]]
            ao.append(o)
        for e in cand('x', cx):
            d, k = L.perto(e[1], e[2])
            if d > PERTO_X: continue
            o = {'k': round(k, 2), 'g': 'x', 't': XT[e[3]], 'n': e[0], 'la': e[1], 'lo': e[2], 'd': round(d * 1000)}
            if len(e) > 6 and e[6]: o['i'] = e[6]
            ao.append(o)
        for hh in cand('h', cx):
            d, k = L.perto(hh[2], hh[3])
            if d > min(.4, (hh[4] or 400) / 1000): continue
            ao.append({'k': round(k, 2), 'g': 'h', 'n': hh[0], 'r': hh[1], 'la': hh[2], 'lo': hh[3]})
        if len(ao) > MAX_AO_LONGO:
            ao = sorted(ao, key=lambda o: (0 if 'p' in o else 1) if o['g'] == 'm' else 2)[:MAX_AO_LONGO]
        ao.sort(key=lambda o: o['k'])
        ilha = ILHA.get(str(p.get('ilha')), ''); cc = str(p.get('concelho') or '')
        conc = CONC.get(cc, cc if not cc.isdigit() else '')
        desc = titulo(pi[0].get('descricao')) if pi else ''
        nome = f'{cod}: {desc}' if desc else cod
        pid = 'ac-' + cod.lower()
        onde = ', '.join(v for v in (conc, ilha) if v)
        reg = {'id': pid, 'onde': onde, 'n': nome, 'ref': cod, 'km': km, 'c': circ, 'dur': dur, 'dif': dif, 'ini': [round(ini[0], 5), round(ini[1], 5)],
               'cx': cx, 'l': simp, 'a': ao, 'fonte': FONTE, 'op': p.get('entidade_proponente') or 'Direção Regional do Turismo'}
        (out / (pid + '.json')).write_text(json.dumps(reg, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        linhas.append([pid, nome, reg['ini'][0], reg['ini'][1], km, 1 if circ else 0, dur, dif, sum(1 for o in ao if o['g'] == 'm'), cod, conc or ilha])
    f = raiz / 'percursos' / 'indice.json'
    I = json.loads(f.read_text(encoding='utf-8'))
    I['d'] = [r for r in I['d'] if not r[0].startswith('ac-')] + linhas
    I['d'].sort(key=lambda r: r[1].lower())
    f.write_text(json.dumps(I, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'{len(linhas)} percursos dos Açores; {sum(1 for l in linhas if l[8])} com património ao longo.')


if __name__ == '__main__':
    main()
