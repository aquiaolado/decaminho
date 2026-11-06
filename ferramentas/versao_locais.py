#!/usr/bin/env python3
"""Atualiza a versão do locais.js no index.html e no sw.js (6 nov 2026).

O locais.js fica guardado no telemóvel (cache do browser e do sw.js) e só é descarregado de novo quando
a versão muda. Correr sempre que o locais.js mudar:  python3 ferramentas/versao_locais.py
"""
import hashlib, pathlib, re

raiz = pathlib.Path(__file__).resolve().parent.parent
v = hashlib.sha1((raiz / 'locais.js').read_bytes()).hexdigest()[:10]
for nome in ('index.html', 'sw.js'):
    f = raiz / nome
    s = f.read_text(encoding='utf-8')
    s2 = re.sub(r'locais\.js\?v=[0-9a-z]+', 'locais.js?v=' + v, s)
    if s2 != s:
        f.write_text(s2, encoding='utf-8')
print('locais.js versão', v)
