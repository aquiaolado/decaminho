#!/usr/bin/env python3
"""Põe no site a voz gravada (17 nov 2026): converte os MP3 de uma pasta (um por local, <QID>.mp3) para MP3 mono
a 24 kbps (chega para a fala e ocupa metade) em audio/, e refaz o audio/indice.json com a versão de cada ficheiro.
    python3 ferramentas/audio_importar.py pasta_com_mp3 [--limpar] [--contos]
--limpar apaga primeiro os MP3 antigos de audio/. Precisa do ffmpeg.
--contos (19 nov 2026): as histórias curtas dos monumentos, gravadas com ferramentas/voz_contos_textos.js, vão para
audio/contos/ (um ficheiro por história, <chave>.mp3), com o seu próprio indice.json."""
import hashlib, json, pathlib, subprocess, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
orig = pathlib.Path(sys.argv[1]); pasta = raiz / 'audio' / ('contos' if '--contos' in sys.argv else ''); pasta.mkdir(exist_ok=True)
if '--limpar' in sys.argv:
    for f in pasta.glob('*.mp3'): f.unlink()
for f in sorted(orig.glob('Q*.mp3')):
    d = pasta / f.name
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(f), '-ac', '1', '-ar', '24000', '-b:a', '24k', str(d)], check=True)
indice = {f.stem: hashlib.sha1(f.read_bytes()).hexdigest()[:8] for f in sorted(pasta.glob('Q*.mp3'))}
json.dump(indice, open(pasta / 'indice.json', 'w'), separators=(',', ':'))
print(len(indice), 'histórias' if '--contos' in sys.argv else 'locais', 'com voz gravada;', round(sum(f.stat().st_size for f in pasta.glob('*.mp3')) / 1e6, 1), 'MB')
