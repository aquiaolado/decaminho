#!/usr/bin/env python3
"""Desenho do próprio monumento (19 nov 2026): tira das descrições as peças da fachada de cada igreja ou capela
(torres, sineira, frontão, portal, óculo ou rosácea, galilé, naves, pináculos, azulejo, material, estilo) e grava
só esses códigos em desenhos.js. O site (monumento.js) desenha a fachada a partir deles.

Fontes: as fichas de apoio (excertos dos livros, uso interno: daqui só saem códigos, nunca texto) e os artigos do
site (artigos.js, textos próprios). Correr:  python3 ferramentas/desenhos_monumentos.py [fichas.jsonl]
"""
import json, pathlib, re, sys, ast

raiz = pathlib.Path(__file__).resolve().parent.parent
fichas = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/fichas-apoio/fichas.jsonl')
TIPO = re.compile(r'igreja|capela|ermida|matriz|santu[aá]rio|convento|mosteiro|\bs[eé]\b|bas[ií]lica', re.I)
# código: expressão (procura-se no texto todo, sem acentos a mais)
F = [
    ('t2', r'duas torres|torres sineiras|ladead[ao] por (duas )?torres|flanquead[ao] por (duas )?torres|torres (gémeas|simétricas)'),
    ('t1', r'torre sineira|torre do campan[aá]rio|torre dos sinos|torre (adossada|lateral|quadrangular)'),
    ('sin', r'sineira em empena|campan[aá]rio (de|em) empena|(?<!torre )sineira\b|campan[aá]rio(?! da torre)'),
    ('ftri', r'front[aã]o triangular'),
    ('fcur', r'front[aã]o (curvo|contracurvado|recortado|de volutas|interrompido|cimbrado|ondulado)'),
    ('ros', r'ros[aá]cea'),
    ('ocu', r'[oó]culo'),
    ('aogi', r'arco (ogival|quebrado|apontado)|portal ogival|ogivas?\b'),
    ('apl', r'arco (de volta perfeita|pleno|redondo)|volta perfeita'),
    ('arq', r'arquivoltas'),
    ('gal', r'galil[eé]|alpendre|nartex'),
    ('n3', r'tr[eê]s naves'),
    ('pin', r'pin[aá]culos|cogulhos|fogar[eé]us|coruch[eé]us'),
    ('azu', r'fachada[^.]{0,60}azulej|azulej[^.]{0,40}fachada|revestid[ao] (a|de) azulej'),
    ('pil', r'pilastras|cunhais'),
    ('nic', r'nicho'),
    ('jan', r'janel(a|as|[oõ]es)'),
    ('rom', r'rom[aâ]nic'), ('got', r'g[oó]tic'), ('man', r'manuelin'), ('bar', r'barroc|rococ'), ('ren', r'renascen|maneirist'),
    ('gra', r'granito|cantaria'), ('cal', r'caiad|rebocad'),
]
ARQ = {'t2', 't1', 'sin', 'ftri', 'fcur', 'ros', 'ocu', 'aogi', 'apl', 'arq', 'gal', 'n3', 'pin', 'azu', 'nic'}

def codigos(txt):
    c = [k for k, r in F if re.search(r, txt, re.I)]
    if 't2' in c and 't1' in c: c.remove('t1')
    m = re.search(r'torre[^.]{0,70}?\b(esquerd|direit)', txt, re.I)
    if 't1' in c and m and m.group(1).lower().startswith('esq'): c.append('te')
    if 'ftri' in c and 'fcur' in c: c.remove('ftri')
    if 'ros' in c and 'ocu' in c: c.remove('ocu')
    return c

def artigos():
    t = (raiz / 'artigos.js').read_text(encoding='utf-8')
    return json.loads(t[t.index('{'):t.rindex('}') + 1])

def main():
    A, txt, tipo = artigos(), {}, {}
    for k, v in A.items():
        q = k.split('|')[0]
        if re.fullmatch(r'Q\d+', q): txt[q] = txt.get(q, '') + ' ' + (v[0] if isinstance(v, list) else str(v))
    if fichas.exists():
        for l in fichas.open(encoding='utf-8'):
            d = json.loads(l); q = d.get('id', '').replace('pat-', '')
            if not re.fullmatch(r'Q\d+', q): continue
            t = d.get('temos') or {}
            if isinstance(t, str):
                try: t = ast.literal_eval(t)
                except Exception: t = {}
            tipo[q] = (t.get('nome', '') + ' ' + (t.get('tipo') or '')) if isinstance(t, dict) else ''
            lv = ' '.join(x.get('texto', '') for x in (d.get('livros') or []) if isinstance(x, dict))
            if lv: txt[q] = txt.get(q, '') + ' ' + lv
    else:
        print('Aviso: sem fichas de apoio; só os artigos.')
    # o tipo também vem do locais.js (para os que só têm artigo)
    L = (raiz / 'locais.js').read_text(encoding='utf-8')
    for m in re.finditer(r'\["([^"]*)",[-\d.]+,[-\d.]+,"([^"]*)"[^\]]*?"(Q\d+)"', L):
        tipo.setdefault(m.group(3), m.group(1) + ' ' + m.group(2))
    out = {}
    for q, t in txt.items():
        if not TIPO.search(tipo.get(q, '')): continue
        c = codigos(t)
        if len(ARQ.intersection(c)) >= 2:
            k = 'cap' if re.search(r'capela|ermida', tipo.get(q, ''), re.I) else 'igr'
            out[q] = '.'.join([k] + c)
    # correções de quem esteve no local («Está diferente?», ferramentas/desenhos_correcoes.py): valem mais do que as descrições
    cc = raiz / 'dados' / 'desenhos-correcoes.csv'
    if cc.exists():
        import csv
        for r in csv.DictReader(cc.open(encoding='utf-8', newline='')):
            out[r['qid']] = r['codigo'] + '.foto'
    (raiz / 'desenhos.js').write_text('// Peças da fachada de cada igreja e capela, tiradas das descrições (só códigos). Gerado por ferramentas/desenhos_monumentos.py: não editar à mão.\nconst DESENHOS = '
                                      + json.dumps(dict(sorted(out.items())), ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print('desenhos.js:', len(out), 'monumentos com desenho próprio')

main()
