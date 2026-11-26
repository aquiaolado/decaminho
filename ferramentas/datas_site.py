#!/usr/bin/env python3
"""«Neste dia» e as datas da História de Portugal (26 nov 2026, pedido do Paulo: «faz tudo o que puderes» com o livro
«História de Portugal em Datas», coord. António Simões Rodrigues).

O livro é privado e nunca entra no Git: na base comum (asfeiras comum/datas_historia.json) só há factos datados escritos
por nós (cerca de 800), ligados a concelhos e a alguns monumentos. Ferramentas de extração e estado em
/mnt/project-files/historias/historia-em-datas/ (pasta do projeto).

Correr:  python3 ferramentas/datas_site.py ../asfeiras
  1. copia comum/datas_historia.json para dados/montras/ (o montras_site.py lê-o para as páginas das terras);
  2. grava datas.js (página neste-dia/, jogo «Antes ou depois?» e o cartão «Aconteceu aqui» da ficha);
  3. põe ou atualiza o cartão «Aconteceu em …» nas páginas terras/<concelho>/ já geradas (entre <!--datas--> e
     <!--/datas-->), igual ao que o montras_site.py passa a gerar.
Depois: python3 ferramentas/versao_locais.py
"""
import html, json, pathlib, re, shutil, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
COPIA = raiz / 'dados' / 'montras' / 'datas_historia.json'
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'


def curto(s):
    s = str(s or '')
    if len(s) <= 70: return s
    c = re.search(r',| incluindo| compreendendo| constituído', s)
    return s[:c.start()] if c and 15 < c.start() < 70 else re.sub(r'\s+\S*$', '', s[:67]) + '…'


def quando(f):
    """«1 de dezembro de 1640», «1640» ou «20 a.C.»."""
    a = f['ano']
    ano = f'{-a} a.C.' if a < 0 else str(a)
    if f.get('ano2'): ano += f'–{f["ano2"]}'
    if f.get('dia'):
        m, d = map(int, f['dia'].split('-'))
        return f'{d} de {MESES[m - 1]} de {ano}'
    return ano


def bloco_terra(conc, factos, pre='../../', maximo=8):
    """Cartão «Aconteceu em …» para a página do concelho (usado aqui e no montras_site.py)."""
    fs = [f for f in factos if conc in f.get('concelhos', [])]
    if not fs: return ''
    e = lambda s: html.escape(str(s), quote=False)
    fs.sort(key=lambda f: (f['ano'], f.get('dia') or ''))
    if len(fs) > maximo:  # espalhados pelo tempo: o primeiro, o último e os outros a intervalos
        passo = (len(fs) - 1) / (maximo - 1)
        fs = [fs[round(i * passo)] for i in range(maximo)]
    li = ''.join(f'<li><b>{e(quando(f))}</b> · {e(f["t"])}</li>' for f in fs)
    n = sum(1 for f in factos if conc in f.get('concelhos', []))
    mais = f' <a href="{pre}neste-dia/#terra={e(slug(conc))}">Ver as {n} datas</a>.' if n > maximo else f' <a href="{pre}neste-dia/">O que aconteceu neste dia</a>.'
    return (f'<!--datas--><div class="card mt"><b>Aconteceu em {e(conc)}</b><p class="note" style="margin:6px 0 8px">Datas da História de '
            f'Portugal que passaram por aqui.{mais}</p><ul class="ml">{li}</ul></div><!--/datas-->')


def main():
    asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras')
    origem = asf / 'comum' / 'datas_historia.json'
    COPIA.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, COPIA)
    d = json.loads(origem.read_text(encoding='utf-8'))
    F = d['factos']
    lug = {l['id']: l for l in json.loads((asf / 'comum' / 'lugares_patrimonio.json').read_text(encoding='utf-8'))['lugares']}
    terras = {p.name for p in (raiz / 'terras').iterdir() if p.is_dir()}
    concs = sorted({c for f in F for c in f.get('concelhos', [])})
    ci = {c: i for i, c in enumerate(concs)}
    lids = sorted({i for f in F for i in f.get('lugares', [])})
    li = {x: i for i, x in enumerate(lids)}
    L = []
    for x in lids:
        l = lug[x]
        u = slug(curto(l['nome'])) + '-' + slug(l['concelho'])
        q = re.match(r'pat-(Q\d+)', x)
        L.append([q.group(1) if q else '', curto(l['nome']), f'locais/{u}/' if (raiz / 'locais' / u).is_dir() else ''])
    # 26 nov 2026: centro de cada concelho (concelhos.js), para «Perto de mim» na página neste-dia/
    cs = (raiz / 'concelhos.js').read_text(encoding='utf-8'); cs = json.JSONDecoder().raw_decode(cs[cs.index('{'):])[0]['c']
    cpos = {norm(x[0]): (x[2], x[3]) for x in cs}
    # 26 nov 2026: acontecimentos com dia certo nos monumentos (comum/datas_monumentos.json, ferramentas/datas_monumentos.py)
    dm = asf / 'comum' / 'datas_monumentos.json'
    EV = json.loads(dm.read_text(encoding='utf-8'))['eventos'] if dm.exists() else []
    mq = sorted({e['q'] for e in EV if e.get('q')}); mi = {q: i for i, q in enumerate(mq)}
    lq = {}
    for l in lug.values():
        if l.get('wikidata'): lq.setdefault(l['wikidata'], l)
    ML = []
    for q in mq:
        l = lq[q]; u = slug(curto(l['nome'])) + '-' + slug(l['concelho'])
        # [qid, nome, concelho, lat, lon, 1 se tem página locais/<slug(nome)>-<slug(concelho)>/ (o endereço calcula-se no navegador)]
        ML.append([q, curto(l['nome']), l['concelho'], round(l['lat'], 4), round(l['lon'], 4)] + ([1] if (raiz / 'locais' / u).is_dir() else []))
    cl = sorted({e['t'] for e in EV if e['k'] == 'c'}); cli = {t: i for i, t in enumerate(cl)}
    E = []
    for e in EV:
        t = cli[e['t']] if e['k'] == 'c' else e['t']
        E.append([e['dia'], e['ano'], t, e['k'], mi[e['q']]] if e.get('q') else [e['dia'], e['ano'], t, e['k'], -1, round(e['lat'], 4), round(e['lon'], 4)])
    js = {'v': d.get('versao', 1), 'fonte': 'História de Portugal em Datas (coord. A. Simões Rodrigues): factos reescritos pelo De Caminho',
          'c': [[c, slug(c) if slug(c) in terras else ''] + list(cpos.get(norm(c), ())) for c in concs], 'l': L,
          'fm': 'Monumentos: as nossas histórias (CC BY 4.0) e a Wikidata (CC0)', 'm': ML, 'cl': cl, 'e': E,
          'f': [[f['ano'], f.get('dia', ''), f['t'], [ci[c] for c in f.get('concelhos', [])], [li[x] for x in f.get('lugares', [])]] +
                ([f['ano2']] if f.get('ano2') else []) for f in F]}
    (raiz / 'datas.js').write_text('// Datas da História de Portugal (factos escritos pelo De Caminho a partir da cronologia «História de Portugal em Datas»). '
                                   'Gerado por ferramentas/datas_site.py a partir de comum/datas_historia.json (asfeiras): não editar à mão.\n'
                                   'const DATAS = ' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    # cartão nas páginas das terras já geradas
    n = 0
    for c in concs:
        p = raiz / 'terras' / slug(c) / 'index.html'
        if not p.exists(): continue
        s = p.read_text(encoding='utf-8')
        b = bloco_terra(c, F)
        if '<!--datas-->' in s:
            s2 = re.sub(r'<!--datas-->.*?<!--/datas-->', lambda m: b, s, flags=re.S)
        else:
            for marca in ('<div class="card" id="semlugar">', '<h3>Para começar</h3>', '<h3>'):
                if marca in s:
                    s2 = s.replace(marca, b + '\n' + marca, 1); break
            else:
                continue
        if s2 != s:
            p.write_text(s2, encoding='utf-8'); n += 1
    print(len(F), 'factos,', sum(1 for f in F if f.get('dia')), 'com dia,', len(concs), 'concelhos,', len(L), 'monumentos;',
          n, 'páginas de terras atualizadas; datas.js', len((raiz / 'datas.js').read_bytes()) // 1024, 'KB')


if __name__ == '__main__':
    main()
