#!/usr/bin/env python3
"""«Como era» (22 nov 2026): gera o comoera.js do site.

COMOERA = {v, m: módulos (de comum/comoera.json, asfeiras), d: desenhos com peças (ferramentas/comoera/*.json,
gerados pelos scripts *.py da mesma pasta), l: {s: {século: [nº de locais, [[nome, lat, lon], …]]}} para a linha do tempo,
contado a partir de locais.js e anos.js}.
Correr:  python3 ferramentas/comoera_site.py ../asfeiras/comum/comoera.json   (depois: python3 ferramentas/versao_locais.py)
"""
import json, math, pathlib, re, sys, collections

raiz = pathlib.Path(__file__).resolve().parent.parent
base = json.loads(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else raiz.parent / 'asfeiras/comum/comoera.json').read_text(encoding='utf-8'))

def js_obj(nome):
    s = (raiz / nome).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])

# desenhos
D = {}
for f in sorted((raiz / 'ferramentas/comoera').glob('*.json')):
    D.update(json.loads(f.read_text(encoding='utf-8')))
for k, x in D.items():
    x.setdefault('b', ''); x.setdefault('f', '')

# linha do tempo: locais por século (milénio antes de Cristo)
EST = [(r'\b(anta|dolmen|mamoa)', -3500), (r'\bmenir', -4000), (r'cromele', -4000), (r'\bcastro\b|citania', -400), (r'villa romana|\bvilla\b', 200)]
anos = js_obj('anos.js')['a']
loc = js_obj('locais.js')['d']
S = collections.defaultdict(list)
for r in loc:
    nome, la, lo, tipo = r[0], r[1], r[2], r[3]
    q = r[8] if len(r) > 8 else ''
    a = anos.get(q)
    a = a[0] if isinstance(a, list) else a
    if a is None:
        t = (nome + ' ' + (tipo or '')).lower()
        a = next((v for rx, v in EST if re.search(rx, t)), None)
    if a is None or a > 2026:
        continue
    s = -math.ceil(-a / 1000) if a < 0 else (a - 1) // 100 + 1
    if a < 0 and s == 0:
        s = -1
    peso = (2 if r[6] else 0) + (3 if 'Nacional' in (r[5] or '') else 1 if 'Interesse' in (r[5] or '') else 0)
    S[s].append((peso, nome, round(la, 5), round(lo, 5)))
L = {}
for s, v in S.items():
    v.sort(key=lambda x: -x[0])
    vistos, ex = set(), []
    for p, n, la, lo in v:
        if n in vistos:
            continue
        vistos.add(n); ex.append([n, la, lo])
        if len(ex) >= 4:
            break
    L[str(s)] = [len(v), ex]

out = {'v': base.get('data', ''), 'm': base['modulos'], 'd': D, 'l': {'s': L}}
txt = ('// «Como era» do De Caminho: 14 esquemas sobre como se vivia. Gerado por ferramentas/comoera_site.py a partir de comum/comoera.json (asfeiras): não editar à mão.\n'
       '// Textos e desenhos próprios (CC BY 4.0), escritos a partir de factos da História da Vida Privada em Portugal e da História de Portugal (dir. José Mattoso). Anos dos locais: Wikidata (CC0) ou estimados.\n'
       'const COMOERA = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'comoera.js').write_text(txt, encoding='utf-8')
# versão leve para a página principal (cartões nas fichas, Companhia, ida A→B): sem desenhos nem textos longos
leve = [{k: m[k] for k in ('id', 'titulo', 'subtitulo', 'aplica', 'na_viagem', 'meios') if k in m} for m in out['m']]
(raiz / 'comoera-leve.js').write_text('// «Como era», versão leve para a página principal. Gerado por ferramentas/comoera_site.py: não editar à mão.\n'
    'const COMOERA = ' + json.dumps({'v': out['v'], 'm': leve, 'd': {}, 'l': {'s': {}}}, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print('comoera.js', len(txt) // 1024, 'KB;', len(out['m']), 'módulos;', len(D), 'desenhos;', sum(v[0] for v in L.values()), 'locais com ano')
