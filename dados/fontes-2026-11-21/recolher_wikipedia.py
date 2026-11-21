#!/usr/bin/env python3
"""Recolha da Wikipédia (pt) para os locais sem texto próprio (21 nov 2026, pedido do Paulo: «Sim faz»).
Corre no portátil (a nuvem não chega à Wikipédia). Lê lista-wikipedia.json, grava wikipedia.jsonl (um artigo por linha:
qid, wp, texto simples do artigo inteiro) e valmor.txt (artigo «Prémio Valmor»). Retoma onde parou. ~1 pedido/segundo.
Licença dos textos: CC BY-SA. Servem só como fonte de factos; os textos do site são escritos por nós.
Uso: python recolher_wikipedia.py"""
import json, os, time, urllib.parse, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'decaminho-recolha/1.0 (projeto pessoal; 1 pedido/s)'}
def artigo(titulo):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1, 'format': 'json', 'titles': titulo})
    for t in range(4):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request('https://pt.wikipedia.org/w/api.php?' + q, headers=UA), timeout=60))
            pg = next(iter(j['query']['pages'].values()))
            return pg.get('extract', '') or ''
        except Exception:
            time.sleep(5 * (t + 1))
    return None
L = json.load(open(os.path.join(AQUI, 'lista-wikipedia.json'), encoding='utf-8'))
saida = os.path.join(AQUI, 'wikipedia.jsonl')
feitos = set()
if os.path.exists(saida):
    for l in open(saida, encoding='utf-8'):
        try: feitos.add(json.loads(l)['wp'])
        except Exception: pass
with open(saida, 'a', encoding='utf-8') as f:
    for i, x in enumerate(L):
        if x['wp'] in feitos: continue
        tx = artigo(urllib.parse.unquote(x['wp']).replace('_', ' '))
        if tx is None: continue
        f.write(json.dumps({'qid': x['qid'], 'wp': x['wp'], 't': tx}, ensure_ascii=False) + '\n'); f.flush()
        feitos.add(x['wp'])
        if i % 100 == 0: print(i, len(L), flush=True)
        time.sleep(1)
v = artigo('Prémio Valmor')
if v: open(os.path.join(AQUI, 'valmor.txt'), 'w', encoding='utf-8').write(v)
print('feito', len(feitos))
