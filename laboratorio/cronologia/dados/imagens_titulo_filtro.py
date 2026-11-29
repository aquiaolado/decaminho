#!/usr/bin/env python3
"""Limpeza de imagens_titulo.tsv (29/11/2026), depois de rever uma amostra à mão:
- artigos de uma só palavra (Estrela, Idílio, Oriente) só valem se a Wikidata disser que são uma pessoa ou um lugar com coordenadas;
- artigos de conceitos gerais com minúscula («Reforma agrária», «Junta militar») não valem;
- na procura livre, o artigo tem de ter os nomes do título todos (até dois): «Mariana» não serve para «Mariana Vitória»;
- ficheiros da Commons que são barcos, capturas de ecrã, etc. não valem.
Correr depois de imagens_titulo.py e imagens_titulo2.py; depois build3.py."""
import io, re, json, time, urllib.parse, urllib.request
import imagens_titulo as T
L = [l.rstrip('\n').split('\t') for l in io.open(T.SAI, encoding='utf-8')]
rows = {r['id']: r for r in T.rows}
def palavras(a): return [w for w in re.findall(r'[\wÀ-ÿ]+', re.sub(r'\s*\(.*?\)', '', a)) if T.norm(w) not in T.STOP]
uma = sorted({p[6] for p in L[1:] if p[1] and p[7] in ('titulo', 'procura', 'sitio') and len(palavras(p[6])) == 1})
qid = {}
for i in range(0, len(uma), 50):
    r = T.api(T.WP, action='query', titles='|'.join(uma[i:i + 50]), prop='pageprops', ppprop='wikibase_item', redirects=1)
    q = r.get('query', {}); mp = {x['from']: x['to'] for x in q.get('normalized', []) + q.get('redirects', [])}
    pp = {p['title']: (p.get('pageprops') or {}).get('wikibase_item') for p in q.get('pages', [])}
    for t in uma[i:i + 50]: qid[t] = pp.get(mp.get(t, t))
ok = set()
ids = sorted({v for v in qid.values() if v})
for i in range(0, len(ids), 50):
    r = T.api('https://www.wikidata.org/w/api.php', action='wbgetentities', ids='|'.join(ids[i:i + 50]), props='claims')
    for k, e in (r.get('entities') or {}).items():
        c = e.get('claims', {})
        humano = any(((s.get('mainsnak', {}).get('datavalue') or {}).get('value') or {}).get('id') == 'Q5' for s in c.get('P31', []))
        if humano or 'P625' in c: ok.add(k)
    time.sleep(0.3)
SAIR = re.compile(r'(?i)barco|boat|ship_|captura_de_tela|screenshot|poster|cartaz')
n = 0
for p in L[1:]:
    if not p[1]: continue
    r = rows[p[0]]; mau = False
    if p[7] in ('titulo', 'procura', 'sitio') and len(palavras(p[6])) == 1 and qid.get(p[6]) not in ok: mau = True
    if p[7] == 'sitio' and any(w[0].islower() for w in palavras(p[6])): mau = True
    if p[7] == 'procura':
        rs = [w for w in T.nomes(r['titulo']) if T.raro(w)]
        a = {T.norm(w) for w in palavras(p[6])}
        if sum(1 for w in rs if T.norm(w) in a) < min(2, len(rs)): mau = True
    if SAIR.search(p[1]): mau = True
    if mau: p[1:] = [''] * 7; n += 1
io.open(T.SAI, 'w', encoding='utf-8', newline='\n').write(''.join('\t'.join(p) + '\n' for p in L))
print(n, 'tiradas;', sum(1 for p in L[1:] if p[1]), 'ficam')
