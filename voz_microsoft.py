#!/usr/bin/env python3
"""Grava o «porquê parar» com uma voz neural da Microsoft (edge-tts, gratuito), no portátil do Paulo (17 nov 2026).
    pip install edge-tts
    python voz_microsoft.py voz-textos.json saida [pt-PT-RaquelNeural]
Salta os ficheiros que já existem (pode parar-se e retomar). Uma gravação de cada vez, com uma pausa curta."""
import asyncio, json, pathlib, sys, time
import edge_tts

textos = json.load(open(sys.argv[1], encoding='utf-8'))
saida = pathlib.Path(sys.argv[2]); saida.mkdir(exist_ok=True)
voz = sys.argv[3] if len(sys.argv) > 3 else 'pt-PT-RaquelNeural'

async def main():
    feitos = falhas = 0
    for i, t in enumerate(textos):
        f = saida / (t['qid'] + '.mp3')
        if f.exists() and f.stat().st_size > 1000: continue
        for tent in range(4):
            try:
                await edge_tts.Communicate(t['texto'], voz, rate='-5%').save(str(f))
                if f.stat().st_size > 1000: feitos += 1; break
            except Exception as e:
                print('erro', t['qid'], e); await asyncio.sleep(5 * (tent + 1))
        else:
            falhas += 1
        await asyncio.sleep(0.4)
        if i % 100 == 0: print(i, 'de', len(textos), flush=True)
    print('feitos', feitos, 'falhas', falhas, 'total na pasta', len(list(saida.glob('*.mp3'))))
asyncio.run(main())
