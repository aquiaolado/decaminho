#!/usr/bin/env python3
"""Recados de voz por WhatsApp (24 nov 2026, estratégia de crescimento, bloco 10; ideia do Paulo, secção 4.4).

PREPARADO, AINDA SEM NÚMERO: o número de WhatsApp Business do De Caminho é do Paulo. Quando existir, põe-se em
NUMERO (abaixo) e no kit/; até lá este script só corre em ensaio.

Corre no portátil (o Whisper é gratuito e corre lá; nada vai para a nuvem):
  1. No WhatsApp Business, em cada conversa com um recado: ⋮ › Mais › Exportar conversa › Incluir multimédia. Guarda o .zip
     (ou a pasta) em recados/entrada/ deste repositório (a pasta não vai para o Git: está no .gitignore).
  2. python3 ferramentas/recados_whatsapp.py [--modelo small] [--ensaio]
     - lê cada exportação (_chat.txt + áudios .opus), tira o nome de quem mandou e a data;
     - transcreve cada áudio com o Whisper (pacote faster-whisper ou openai-whisper, o que houver instalado), em português;
     - procura o sítio pelo nome dito no início («Igreja de São Tiago, em Encourados») nos locais do site (locais.js);
     - faz a versão «telefone antigo» com o ffmpeg (banda de 300 a 3400 Hz, um pouco de saturação e ruído) e guarda também o original;
     - grava a fila de revisão em recados/fila.json e os áudios em recados/audio/ (original) e audio/entidades/ (versão para o site).
  3. Revisão semanal (o Claude ou o Paulo, em lote): ver recados/fila.json, corrigir o sítio e o texto, tirar telefones e nomes de
     terceiros sem autorização, e passar os aprovados para comum/interpretacoes.json do asfeiras com estado «publicado»
     (python3 ferramentas/recados_whatsapp.py --publicar ../asfeiras faz isso para os que têm "aprovado": true).
Regras: a autorização vai na resposta automática (RESPOSTA, abaixo) e fica guardada com o recado; quem não quiser a voz publicada
pode pedir a voz Raquel com o mesmo texto ("so_texto": true). Nada comercial disfarçado.
"""
import argparse, json, re, shutil, subprocess, sys, unicodedata, zipfile, datetime
from pathlib import Path

NUMERO = ''  # ex.: '+351 9xx xxx xxx' (do Paulo; ainda não existe)
RESPOSTA = ('Olá! Obrigado por ajudar a contar a história da sua terra no De Caminho (decaminho.pt). '
            'Diga no início o nome do sítio e da terra (por exemplo: «Igreja de São Tiago, em Encourados»). Pode falar de improviso ou ler um texto. '
            'Ideias: o santo e a festa, o que reparar, horário e missa, como ver por dentro. '
            'Ao enviar o recado autoriza a sua publicação no De Caminho, com o nome da sua entidade e licença CC BY 4.0. '
            'Se preferir que a sua voz não apareça, diga-o: lemos o mesmo texto com a voz do site. '
            'Por favor não diga telefones nem nomes de outras pessoas sem a autorização delas.')

raiz = Path(__file__).resolve().parent.parent
REC = raiz / 'recados'


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', str(s or '').lower()).encode('ascii', 'ignore').decode())).strip()


def locais():
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    R = json.loads(s[s.index('{'):s.rindex('}') + 1])['d']
    out = []
    for r in R:
        c = r[8] if r[8] and str(r[8]).startswith('Q') else ('S' + str(r[13]) if len(r) > 13 and str(r[13]).isdigit() else '')
        if c: out.append((c, r[0], r[4], norm(r[0]), norm(r[4])))
    return out


def achar(texto, L):
    """O sítio pelo começo do recado: melhor nome com a terra dita; devolve (código, nome, concelho, confiança)."""
    t = norm(texto[:240])
    if not t: return None
    pal = set(t.split()); melhor = None
    for c, n, conc, nn, nc in L:
        p = [w for w in nn.split() if len(w) > 2 and w not in ('igreja', 'capela', 'de', 'do', 'da', 'dos', 'das', 'paroquial', 'matriz')]
        if not p: continue
        hit = sum(1 for w in p if w in pal) / len(p)
        if hit < .6: continue
        s = hit + (.6 if nc and nc in t else 0) + (.2 if nn in t else 0)
        if not melhor or s > melhor[3]: melhor = (c, n, conc, round(s, 2))
    return melhor


def transcrever(f, modelo):
    try:
        from faster_whisper import WhisperModel
        m = transcrever.m = getattr(transcrever, 'm', None) or WhisperModel(modelo, device='cpu', compute_type='int8')
        seg, _ = m.transcribe(str(f), language='pt', vad_filter=True)
        return ' '.join(x.text.strip() for x in seg).strip()
    except ImportError:
        pass
    try:
        import whisper
        m = transcrever.w = getattr(transcrever, 'w', None) or whisper.load_model(modelo)
        return m.transcribe(str(f), language='pt')['text'].strip()
    except ImportError:
        sys.exit('Falta o Whisper: pip install faster-whisper (gratuito; corre no portátil).')


def telefone_antigo(src, dst):
    """Som de rádio/telefone antigo; o original fica guardado à parte."""
    filtro = "highpass=f=300,lowpass=f=3400,acompressor=threshold=-18dB:ratio=4,volume=1.6,aeval='val(0)*0.96+0.02*sin(2*PI*50*t)':c=same"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-af', filtro, '-ac', '1', '-ar', '22050', '-b:a', '48k', str(dst)], check=True)


LINHA = re.compile(r'^\[?(\d{1,2})[/.](\d{1,2})[/.](\d{2,4}),? (\d{1,2}:\d{2})(?::\d{2})?\]? ?[-–]? ?([^:]+): (.*)$')


def ler_exportacao(p):
    """Pasta ou .zip do WhatsApp -> [(remetente, data, ficheiro de áudio, texto escrito à volta)]."""
    tmp = None
    if p.suffix == '.zip':
        tmp = REC / 'tmp' / p.stem; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
        with zipfile.ZipFile(p) as z: z.extractall(tmp)
        p = tmp
    chat = next(iter(p.glob('*.txt')), None); out = []
    if not chat: return out, tmp
    for l in chat.read_text(encoding='utf-8', errors='replace').splitlines():
        m = LINHA.match(l.replace('‎', '').strip())
        if not m: continue
        d, mth, a, hora, quem, msg = m.groups(); a = ('20' + a) if len(a) == 2 else a
        aud = re.search(r'([\w-]+\.(opus|ogg|m4a|mp3|aac))', msg)
        if aud and (p / aud.group(1)).exists():
            out.append({'quem': quem.strip(), 'data': f'{a}-{int(mth):02d}-{int(d):02d} {hora}', 'audio': p / aud.group(1)})
        elif out and not aud and out[-1]['quem'] == quem.strip():
            out[-1]['texto_escrito'] = (out[-1].get('texto_escrito', '') + ' ' + msg).strip()
    return out, tmp


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--modelo', default='small'); ap.add_argument('--ensaio', action='store_true', help='não transcreve nem converte: só mostra o que encontrou')
    ap.add_argument('--publicar', metavar='ASFEIRAS', help='passa os aprovados da fila para comum/interpretacoes.json')
    a = ap.parse_args()
    fila_f = REC / 'fila.json'
    fila = json.loads(fila_f.read_text(encoding='utf-8')) if fila_f.exists() else {'recados': []}
    if a.publicar:
        fi = Path(a.publicar) / 'comum' / 'interpretacoes.json'; I = json.loads(fi.read_text(encoding='utf-8')); n = 0
        for r in fila['recados']:
            if not r.get('aprovado') or r.get('publicado') or not r.get('c'): continue
            s = I.setdefault('sitios', {}).setdefault(r['c'], {'camadas': [], 'pecas': []})
            s['camadas'].append({'entidade': r.get('entidade') or r['quem'], 'tipo': r.get('tipo_entidade', 'outro'), 'texto': r['texto'], 'audio': None if r.get('so_texto') else r['audio_site'],
                                 'licenca': 'CC BY 4.0', 'estado': 'publicado', 'recebido': r['data'][:10], 'revisto': datetime.date.today().isoformat(), 'contacto_confirmado': 'whatsapp', 'fonte': 'recado de voz'})
            r['publicado'] = datetime.date.today().isoformat(); n += 1
        fi.write_text(json.dumps(I, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'); fila_f.write_text(json.dumps(fila, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{n} recados publicados em {fi}. Depois: ferramentas/roteiros_site.py no site (copia para r/d/interp.json).'); return
    L = locais(); ja = {r['id'] for r in fila['recados']}
    (REC / 'audio').mkdir(parents=True, exist_ok=True); (raiz / 'audio' / 'entidades').mkdir(parents=True, exist_ok=True)
    novos = 0
    for p in sorted((REC / 'entrada').glob('*')):
        recs, tmp = ler_exportacao(p)
        for r in recs:
            rid = norm(r['quem']).replace(' ', '-')[:30] + '-' + re.sub(r'\D', '', r['data'])
            if rid in ja: continue
            if a.ensaio: print('encontrado:', r['quem'], r['data'], r['audio'].name); continue
            texto = transcrever(r['audio'], a.modelo)
            sitio = achar(texto, L) or achar(r.get('texto_escrito', ''), L)
            orig = REC / 'audio' / f'{rid}{r["audio"].suffix}'; shutil.copy2(r['audio'], orig)
            site = raiz / 'audio' / 'entidades' / f'{rid}.mp3'; telefone_antigo(orig, site)
            fila['recados'].append({'id': rid, 'quem': r['quem'], 'data': r['data'], 'texto': texto, 'texto_escrito': r.get('texto_escrito', ''),
                                    'c': sitio[0] if sitio else '', 'sitio': f'{sitio[1]} ({sitio[2]})' if sitio else '', 'confianca': sitio[3] if sitio else 0,
                                    'audio_original': str(orig.relative_to(raiz)), 'audio_site': site.name, 'autorizacao': 'resposta automática: ' + RESPOSTA[:80] + '…',
                                    'entidade': '', 'tipo_entidade': 'outro', 'so_texto': False, 'aprovado': False})
            ja.add(rid); novos += 1
        if tmp: shutil.rmtree(tmp, ignore_errors=True)
    if not a.ensaio:
        fila_f.write_text(json.dumps(fila, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{novos} recados novos na fila ({len(fila["recados"])} no total): {fila_f}')


if __name__ == '__main__':
    main()
