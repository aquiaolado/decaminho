#!/usr/bin/env python3
"""Segundo passo de imagens_titulo.py (29 nov 2026, o Paulo reparou na «Sé de Lisboa» com o retrato de D. Afonso Henriques).
Títulos que são nomes de sítios ou edifícios feitos de palavras gerais («Sé de Lisboa», «Torre dos Clérigos») escapavam ao
primeiro passo. Aqui, para os momentos que ficaram sem imagem em imagens_titulo.tsv, experimenta o título à letra
(sem o artigo inicial) como artigo da pt.wikipedia quando todas as palavras que contam têm maiúscula, e também
«Sé de X», «Mosteiro de X», etc. tirados do texto. Usa a imagem principal do artigo se for livre.
Correr depois de imagens_titulo.py: python imagens_titulo2.py  (reescreve as linhas vazias em imagens_titulo.tsv)."""
import csv, io, re, time
import imagens_titulo as T   # reaproveita api, meta, LIVRE, bom_ficheiro... (o import corre o passo 1, que já está feito e retoma)

EDIF = r"(?:Sé|Mosteiro|Convento|Igreja|Basílica|Capela|Castelo|Torre|Paço|Palácio|Ponte|Aqueduto|Teatro|Universidade|Colégio|Hospital|Praça|Fortaleza|Forte|Real Fábrica|Biblioteca|Museu|Estação|Jardim|Panteão|Santuário|Ermida|Cartuxa|Colégio)"
NOME = r"(?:\s+(?:de|da|do|dos|das|e|d')?\s*[A-ZÀ-Ý][\wÀ-ÿ'’.-]*)+"

linhas = [l.rstrip('\n').split('\t') for l in io.open(T.SAI, encoding='utf-8')]
rows = {r['id']: r for r in T.rows}
vazios = [p[0] for p in linhas[1:] if not p[1]]
cand = {}
for i in vazios:
    r = rows[i]; t = re.sub(r'^(O|A|Os|As|Um|Uma)\s+', '', r['titulo'].strip())
    c = []
    ws = [w for w in re.findall(r"[\wÀ-ÿ]+", t) if T.norm(w) not in T.STOP]
    if len(ws) >= 2 and all(w[0].isupper() for w in ws): c.append(t)
    for m in re.finditer(EDIF + NOME, r['titulo'] + '. ' + r['texto']): c.append(m.group(0).strip())
    if c: cand[i] = list(dict.fromkeys(c))
todos = sorted({x for v in cand.values() for x in v})
print(len(vazios), 'sem imagem;', len(cand), 'com nome de sítio;', len(todos), 'títulos a experimentar', flush=True)
EX = {}
for k in range(0, len(todos), 50):
    r = T.api(T.WP, action='query', titles='|'.join(todos[k:k + 50]), prop='pageimages|pageprops', piprop='name', redirects=1)
    q = r.get('query', {}); mp = {x['from']: x['to'] for x in q.get('normalized', []) + q.get('redirects', [])}
    pgs = {p['title']: p for p in q.get('pages', [])}
    for t in todos[k:k + 50]:
        tt = t
        for _ in range(3): tt = mp.get(tt, tt)
        p = pgs.get(tt)
        if p and not p.get('missing') and 'disambiguation' not in (p.get('pageprops') or {}) and p.get('pageimage'):
            EX[t] = (p['title'], p['pageimage'])
    time.sleep(0.2)
novos = {}
for i, cs in cand.items():
    for c in cs:
        if c in EX and T.bom_ficheiro(EX[c][1]):
            m = T.serve(EX[c][1])
            if m:
                f = EX[c][1].replace(' ', '_'); T.usos[f] += 1
                novos[i] = [i, f, m[1].replace('\t', ' '), m[0], m[2], m[3], EX[c][0], 'sitio']; break
out = io.open(T.SAI, 'w', encoding='utf-8', newline='\n')
for p in linhas: out.write('\t'.join(novos.get(p[0], p)) + '\n')
out.close()
print(len(novos), 'momentos ganharam imagem de sítio/edifício')
