#!/usr/bin/env python3
"""Voz gravada do De Caminho (17 nov 2026, teste com 20 locais).

Lê com uma voz neural livre de Portugal (Piper, voz «tugão», dados CC0) os textos já preparados pelo voz.js
(romanos, abreviaturas e pronúncia resolvidos) e grava audio/<QID>.mp3, com meio segundo de silêncio à entrada
e pausas entre frases. O audio/indice.json diz ao site que locais têm voz gravada (e a versão de cada ficheiro).
Sem custo: o Piper corre no computador (pip install piper-tts) e o modelo descarrega-se uma vez, do GitHub:
  https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_PT-tugao-medium.tar.bz2

    python3 ferramentas/audio_voz.py textos.json caminho/para/pt_PT-tugao-medium.onnx

textos.json: [{"qid": "Q736692", "texto": "…"}, …] (texto já normalizado pelo voz.js).
"""
import hashlib, json, re, pathlib, subprocess, sys, tempfile, wave
from piper import PiperVoice, SynthesisConfig

raiz = pathlib.Path(__file__).resolve().parent.parent
textos = json.load(open(sys.argv[1], encoding='utf-8'))
voz = PiperVoice.load(sys.argv[2])
cfg = SynthesisConfig(length_scale=1.08, noise_scale=0.6, noise_w_scale=0.75)  # um pouco mais devagar e mais claro
pasta = raiz / 'audio'; pasta.mkdir(exist_ok=True)
ind_p = pasta / 'indice.json'
indice = json.load(open(ind_p)) if ind_p.exists() else {}
taxa = voz.config.sample_rate

for t in textos:
    pcm = bytearray(int(taxa * 0.5) * 2)  # meio segundo de silêncio à entrada
    for frase in re.split(r'(?<=[.!?;])\s+', t['texto']):
        if not frase.strip(): continue
        for bloco in voz.synthesize(frase, syn_config=cfg):
            pcm += bloco.audio_int16_bytes
        pcm += bytearray(int(taxa * (0.3 if frase.rstrip().endswith(';') else 0.5)) * 2)  # pausa entre frases
    with tempfile.NamedTemporaryFile(suffix='.wav') as w:
        with wave.open(w.name, 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(taxa); f.writeframes(bytes(pcm))
        mp3 = pasta / (t['qid'] + '.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w.name, '-ac', '1', '-b:a', '48k', str(mp3)], check=True)
    indice[t['qid']] = hashlib.sha1(mp3.read_bytes()).hexdigest()[:8]
    print(t['qid'], round(len(pcm) / 2 / taxa, 1), 's')

json.dump(indice, open(ind_p, 'w'), separators=(',', ':'))
print(len(indice), 'locais com voz gravada')
