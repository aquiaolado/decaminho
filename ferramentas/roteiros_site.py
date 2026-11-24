#!/usr/bin/env python3
"""Dados das páginas leves de roteiro e de sítio (24 nov 2026, estratégia de crescimento, bloco 5 e 6).

As ligações partilhadas (ida, passeio, sábado, «Quero ver», «Fui ali») e os autocolantes QR abrem r/ e s/, páginas PHP
leves que não carregam o locais.js. Para mostrar nomes, fotos e o «porquê parar» precisam de uma tabela pequena,
partida em 100 pedaços pelo fim do código (r/d/NN.json), para cada pedido ler só uns 40 KB.

Código de cada sítio: o QID da Wikidata, ou S + número do SIPA (o mesmo do contar.php?l=).
Cada linha: [nome, concelho, lat, lon, foto (Commons), página própria (locais/…/ ou ''), porquê parar (até 220 car.), classificação]
Também copia as camadas e as dicas publicadas de comum/interpretacoes.json (asfeiras, ao lado) para r/d/interp.json.
Correr depois do paginas_site.py (lê os endereços das páginas dos locais):  python3 ferramentas/roteiros_site.py
"""
import json, pathlib, re

raiz = pathlib.Path(__file__).resolve().parent.parent


def ler(js):
    s = (raiz / js).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def codigo(r):
    if len(r) > 8 and re.fullmatch(r'Q\d+', str(r[8] or '')): return r[8]
    if len(r) > 13 and re.fullmatch(r'\d+', str(r[13] or '')): return 'S' + r[13]
    return ''


def curto(s, n=220):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    if len(s) <= n: return s
    c = s[:n]
    p = max(c.rfind('. '), c.rfind('! '), c.rfind('? '))
    return c[:p + 1] if p > 80 else re.sub(r'\s+\S*$', '', c) + '…'


def main():
    R = ler('locais.js')['d']
    PQ = ler('porque.js')
    # endereço das páginas próprias: cada página de local tem a ligação «../../#ver=lat,lon» para o mapa
    pag = {}
    for f in (raiz / 'locais').glob('*/index.html'):
        m = re.search(r'#ver=(-?[\d.]+),(-?[\d.]+)"', f.read_text(encoding='utf-8'))
        if m: pag[(round(float(m[1]), 5), round(float(m[2]), 5))] = f'locais/{f.parent.name}/'
    partes = {f'{i:02d}': {} for i in range(100)}
    n = com_pag = 0
    for r in R:
        c = codigo(r)
        if not c: continue
        nome = PQ.get('n', {}).get(r[8]) if r[8] else None
        pq = (PQ.get('q', {}).get(r[8]) if r[8] else '') or PQ.get('c', {}).get(f'{r[1]},{r[2]}', '')
        u = pag.get((round(r[1], 5), round(r[2], 5)), '')
        com_pag += bool(u)
        partes[c[-2:].rjust(2, '0')][c] = [nome or r[0], r[4], r[1], r[2], r[6] or '', u, curto(pq), r[5] or '']
        n += 1
    d = raiz / 'r' / 'd'
    d.mkdir(parents=True, exist_ok=True)
    for k, v in partes.items():
        (d / f'{k}.json').write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    # camada 2 e peças (comum/interpretacoes.json do asfeiras): só o que está publicado chega ao site
    fi = raiz.parent / 'asfeiras' / 'comum' / 'interpretacoes.json'
    I = json.loads(fi.read_text(encoding='utf-8')) if fi.exists() else {'sitios': {}}
    pub = {}
    for c, v in I.get('sitios', {}).items():
        cam = [k for k in v.get('camadas', []) if k.get('estado') == 'publicado']
        pe = [k for k in v.get('pecas', []) if k.get('estado', 'publicado') == 'publicado']
        di = [{'texto': k.get('texto', ''), 'assina': k.get('assina', ''), 'data': k.get('data', '')} for k in v.get('dicas', []) if k.get('estado') == 'publicado'][-8:]  # dicas de quem lá foi (24 nov 2026)
        if cam or pe or di: pub[c] = {'camadas': cam, 'pecas': pe, 'dicas': di}
    (d / 'interp.json').write_text(json.dumps({'sitios': pub}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'{len(pub)} sítios com camada de quem cuida ou legendas de peças (r/d/interp.json)')
    print(f'{n} sítios com código ({com_pag} com página própria) em r/d/00..99.json')


if __name__ == '__main__':
    main()
