#!/usr/bin/env python3
"""Gera o lendas.js do site a partir da base comum (12 nov 2026).

A base comum das lendas é o comum/lendas.json do repositório asfeiras (formato em docs/decaminho/lendas.md).
Só entram as lendas com resumo nosso (estado «escrita»); `x` é o texto completo, quando o há (21 nov 2026). Correr:
    python3 ferramentas/lendas_site.py ../asfeiras/comum/lendas.json
e depois python3 ferramentas/versao_locais.py (atualiza a versão do locais.js e do lendas.js).
"""
import json, pathlib, re, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^uniao (das|de) freguesias (de|do|da|dos|das) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

src = json.load(open(sys.argv[1], encoding='utf-8'))['lendas']
L, Q, F = [], {}, {}
for l in src:
    if l.get('estado') != 'escrita' or not l.get('resumo'):
        continue
    f0 = l['fontes'][0]
    fonte = f0['obra'] + (f", p. {f0['pagina']}" if f0.get('pagina') else '')
    i = len(L)
    L.append({'t': l['titulo'], 'r': l['resumo'], 'f': fonte, 'u': f0.get('url', ''), 'g': l.get('ligacao', '')})
    if l.get('texto'):  # a lenda contada por inteiro (21 nov 2026); o resumo fica para os cartões e a voz
        L[-1]['x'] = l['texto']
    for p in l['lugares']:
        m = re.match(r'pat-(Q\d+)$', p)
        if m:
            Q.setdefault(m.group(1), []).append(i)
    if not l['lugares'] and l.get('freguesia'):
        F.setdefault(norm(l['freguesia']) + '|' + norm(l['concelho']), []).append(i)
out = ('// Lendas do De Caminho. Gerado por ferramentas/lendas_site.py a partir de comum/lendas.json (base comum): '
       'não editar à mão.\nconst LENDAS = ' + json.dumps({'l': L, 'q': Q, 'f': F}, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'lendas.js').write_text(out, encoding='utf-8')
print(len(L), 'lendas;', len(Q), 'locais;', len(F), 'freguesias')
