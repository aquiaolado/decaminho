#!/usr/bin/env python3
"""Gera o contos.js do site: uma história curta por monumento («historiazita», pedido do Paulo a 18 nov 2026).

Fonte: comum/historias_monumento.json do asfeiras (cópia de trabalho em /mnt/project-files/historias/historias.json).
Tom de guia ao lado (VoiceMap): abertura na 1.ª pessoa, um episódio, fim com algo para olhar. Lendas marcadas.
Correr:
    python3 ferramentas/contos_site.py ../asfeiras/comum/historias_monumento.json
e depois python3 ferramentas/versao_locais.py.
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
src = json.load(open(sys.argv[1], encoding='utf-8'))
src = src['historias'] if isinstance(src, dict) else src
out, mais, chave_de, factos = {}, {}, {}, {}
# 20 nov 2026: várias histórias por monumento. A primeira tem 'lugar' sem «#»; as outras «lugar#2», «lugar#3»…
for h in sorted(src, key=lambda h: '#' in h['lugar']):
    item = [h['titulo'], h['texto'], 1 if h.get('lenda') else 0, h.get('fontes', [])]
    if '#' in h['lugar']:
        k = chave_de.get(h['lugar'].split('#')[0])
        if k: mais.setdefault(k, []).append((h['lugar'], item))
        continue
    chave = h['q'] if h['q'] not in out else h['q'] + '|' + h['nome']
    out[chave] = item; chave_de[h['lugar']] = chave
    # 22 nov 2026: 1–2 factos dos livros de história (Mattoso, História Religiosa…), escritos por nós, com a obra
    if h.get('factos'): factos[chave] = [[f['t'], f['f']] for f in h['factos']]
mais = {k: [it for _, it in sorted(v, key=lambda x: int(x[0].split('#')[1]))] for k, v in mais.items()}
js = ('// Histórias curtas dos monumentos do De Caminho. Gerado por ferramentas/contos_site.py a partir de '
      'comum/historias_monumento.json (asfeiras): não editar à mão. Textos próprios, licença CC BY 4.0.\n'
      'const CONTOS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n'
      'const CONTOS_MAIS = ' + json.dumps(mais, ensure_ascii=False, separators=(',', ':')) + ';\n'
      'const CONTOS_FACTOS = ' + json.dumps(factos, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'contos.js').write_text(js, encoding='utf-8')
print(len(out) + sum(map(len, mais.values())), 'histórias', len(out), 'monumentos', len(factos), 'com factos dos livros', len(js) // 1024, 'KB')
