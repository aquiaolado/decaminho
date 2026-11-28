#!/usr/bin/env python3
"""Descarrega para ../img/<id>.jpg as miniaturas das imagens automáticas aceites pelo build3.py
(imagens_auto_aceites.tsv), para a página não depender da Commons. Depois correr de novo build3.py."""
import io, pathlib, time, urllib.request
from PIL import Image
D = pathlib.Path(__file__).resolve().parent
IMG = D.parent / 'img'
UA = {'User-Agent': 'decaminho-cronologia/1.0 (https://decaminho.pt)'}
n = 0
for l in io.open(D / 'imagens_auto_aceites.tsv', encoding='utf-8'):
    idm, url = l.rstrip('\n').split('\t')
    f = IMG / (idm + '.jpg')
    if f.exists(): continue
    url = url.replace('thumb.wikimedia.org', 'upload.wikimedia.org').split('?')[0]
    for t in range(4):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())).convert('RGB')
            im.thumbnail((440, 330)); im.save(f, 'JPEG', quality=68, optimize=True, progressive=True); n += 1; break
        except Exception as e:
            time.sleep(5 * (t + 1))
    time.sleep(0.3)
print(n, 'descarregadas')
