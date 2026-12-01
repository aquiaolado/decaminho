# -*- coding: utf-8 -*-
"""Gera os dados da página a partir de cronologia.tsv (fonte única desde 26/11/2026).

python build3.py   (na pasta dados/) -> reescreve a linha `const ev=...;` de ../index.html
Colunas: id, epoca, data, ano, titulo, texto, desenho, essencial, cronologias (D,W,P,G),
pag_em_datas, livros, nota.
livros: "M1 217, 219; OM1 44; HG 155-139 a.C.; DE 183"  (ver LEIA-ME para as chaves).
"""
import csv, json, re, io
rows = list(csv.DictReader(open('cronologia.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
ids = [r['id'] for r in rows]
assert len(ids) == len(set(ids)), 'ids repetidos'
# imagens livres da Commons (imagens.tsv, imagens.py): [ficheiro, autor, licença, página da Commons]
IM = {}
# imagens automáticas recusadas à mão (uma por linha: id)
FORA = set(l.strip() for l in open('imagens_fora.txt', encoding='utf-8')) if __import__('os').path.exists('imagens_fora.txt') else set()
import os
if os.path.exists('imagens.tsv'):
    for r in csv.DictReader(open('imagens.tsv', encoding='utf-8'), delimiter='	', quoting=csv.QUOTE_NONE):
        if os.path.exists('../img/%s.jpg' % r['id']): IM[r['id']] = ['img/%s.jpg' % r['id'], r['autor'], r['licenca'], r['commons']]
# artigos e ficheiros demasiado gerais para servirem de imagem a um momento
AFORA = re.compile(r'^(Lista|História d|Historiografia|Arte d|Demografia|Geografia|Economia|Cronologia|Interior d)|\d+[–-]\d+ ')
FFORA = re.compile(r'(?i)satellite|skyline|skyscraper|collage|colagem|panorama|banco_de_portugal|aerial|montage')
import unicodedata, collections
def _n(s): return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
_STOP = set('de do da dos das e o a os as em i ii iii iv v vi'.split())
_COMUNS = set('soares ferreira almeida costa silva sousa santos carvalho pereira gomes rodrigues martins braga lopes nunes mendes oliveira'.split())
_DF = collections.Counter()
_TX = {}
for r in rows:
    _TX[r['id']] = _n(r['titulo'] + ' ' + r['texto']); _DF.update(set(re.findall(r'[a-z0-9]+', _TX[r['id']])))
def aceita(idm, artigo):
    """O artigo encontrado na procura automática tem mesmo a ver com o momento?"""
    txt = _TX.get(idm, ''); a = _n(re.sub(r'\s*\(.*?\)', '', artigo))
    at = [w for w in re.findall(r'[a-z0-9]+', a) if w not in _STOP]
    tt = set(re.findall(r'[a-z0-9]+', txt))
    if not at: return False
    ov = sum(1 for w in at if w in tt)
    if re.match(r'^\w+ [ivx]+ de portugal$', a) and at[0] in tt: return True   # reis: «D. Duarte» -> Duarte I de Portugal
    if at[-1] in tt and len(at) >= 2 and _DF[at[-1]] < 150 and at[-1] not in _COMUNS: return True  # apelido distintivo
    if any(w in tt and _DF[w] < 15 and len(w) >= 5 for w in at): return True
    return ov >= 2 or (a in txt and (len(at) > 1 or _DF[at[0]] < 40))
# imagens escolhidas à mão na Commons (imagens_mao.tsv, 29/11/2026: procura com commons_procura.py no PC do Paulo); servidas pela Commons
if os.path.exists('imagens_mao.tsv'):
    for r in csv.DictReader(open('imagens_mao.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        IM[r['id']] = [r['thumb'], r['autor'], r['licenca'], r['commons']]
ACEITES = []
# imagens automáticas (imagens_auto.py): miniatura servida pela Commons
if os.path.exists('imagens_auto.tsv'):
    for r in csv.DictReader(open('imagens_auto.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['ficheiro'] and r['id'] not in IM and r['id'] not in FORA and not AFORA.search(r['artigo']) and not FFORA.search(r['ficheiro']) and aceita(r['id'], r['artigo']): IM[r['id']] = ['img/%s.jpg' % r['id'] if os.path.exists('../img/%s.jpg' % r['id']) else r['thumb'], r['autor'], r['licenca'], r['commons']]; ACEITES.append((r['id'], r['thumb']))
# imagens pelo título (imagens_titulo.py, 29/11/2026): para os que ficavam só com o retrato do rei
if os.path.exists('imagens_titulo.tsv'):
    for r in csv.DictReader(open('imagens_titulo.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['ficheiro'] and r['id'] not in IM and r['id'] not in FORA and not FFORA.search(r['ficheiro']): IM[r['id']] = ['img/%s.jpg' % r['id'] if os.path.exists('../img/%s.jpg' % r['id']) else r['thumb'], r['autor'], r['licenca'], r['commons']]; ACEITES.append((r['id'], r['thumb']))
io.open('imagens_auto_aceites.tsv', 'w', encoding='utf-8', newline='\n').write(''.join('%s\t%s\n' % x for x in ACEITES))
# sem imagem própria: retrato de quem reinava ou presidia nesse ano (reinados.tsv, reinados.py), como contexto
import bisect
REI = []
if os.path.exists('reinados.tsv'):
    rimg = {}
    if os.path.exists('reinados_img.tsv'):
        for r in csv.DictReader(open('reinados_img.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            if os.path.exists('../img/rei_%s.jpg' % r['ano']): rimg[r['ano']] = ['img/rei_%s.jpg' % r['ano'], r['autor'], r['licenca'], r['commons'], r['legenda']]
    # várias imagens por reinado (reis_imagens.tsv, 30/11/2026): alternam de momento para momento, para não repetir sempre o mesmo retrato
    RVAR = collections.defaultdict(list)
    if os.path.exists('reis_imagens.tsv'):
        for r in csv.DictReader(open('reis_imagens.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['thumb'].startswith('https://'): RVAR[r['ano']].append([r['thumb'], r['autor'], r['licenca'], r['commons'], r['legenda']])
    REI = [(int(l.split('\t')[0]), ([rimg[l.split('\t')[0]]] if l.split('\t')[0] in rimg else []) + RVAR.get(l.split('\t')[0], [])) for l in open('reinados.tsv', encoding='utf-8') if l.strip()]
    REI.sort(key=lambda x: x[0])
_ROT = collections.Counter()
for r in sorted(rows, key=lambda r: int(r['ano'])):
    if r['id'] not in IM and REI and int(r['ano']) >= REI[0][0]:
        k = bisect.bisect_right([a for a, _ in REI], int(r['ano'])) - 1
        if REI[k][1]: IM[r['id']] = REI[k][1][_ROT[k] % len(REI[k][1])]; _ROT[k] += 1
# segunda imagem, lado a lado (imagens_par.tsv, 30/11/2026): quando o momento junta ou opõe duas pessoas
IM2 = {}
if os.path.exists('imagens_par.tsv'):
    for r in csv.DictReader(open('imagens_par.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['thumb1'].startswith('https://') and r['thumb2'].startswith('https://'):
            IM[r['id']] = [r['thumb1'], r['autor1'], r['licenca1'], r['commons1'], '', r['nome1']]
            IM2[r['id']] = [r['thumb2'], r['autor2'], r['licenca2'], r['commons2'], '', r['nome2']]
# fichas desenvolvidas (fichas.tsv: id<TAB>texto, parágrafos separados por « ¶ »), escritas de raiz
FX = {}
if os.path.exists('fichas.tsv'):
    for l in io.open('fichas.tsv', encoding='utf-8'):
        if '\t' in l and not l.startswith('id\t'):
            a, b = l.rstrip('\n').split('\t', 1); FX[a] = [x.strip() for x in b.split(' ¶ ') if x.strip()]
ev = []
for r in rows:
    pg = int(r['pag_em_datas']) if r['pag_em_datas'] else None
    ev.append([int(r['epoca']), r['data'], r['titulo'], r['texto'], r['desenho'], pg,
               int(r['ano']), int(r['essencial'] or 0), r['cronologias'],
               r['livros'].replace('~', ''), r['nota'], {'auto': 1, 'a confirmar': 2}.get(r.get('estado') or '', 0)] + ([IM.get(r['id']), FX.get(r['id']), IM2[r['id']]] if r['id'] in IM2 else [IM.get(r['id']), FX[r['id']]] if r['id'] in FX else [IM[r['id']]] if r['id'] in IM else []))
order = sorted(range(len(ev)), key=lambda i: (ev[i][6], ev[i][0]))
ev = [ev[i] for i in order]
POS = {rows[i]['id']: n for n, i in enumerate(order)}   # id -> posição na lista ordenada
js = 'const ev=' + json.dumps(ev, ensure_ascii=False) + ';'
# domínios (1/12/2026, dominios.py): um algarismo por momento, na ordem de ev
from dominios import dominio
_DR = {r['id']: dominio(r['titulo'], r['texto'], r['desenho'], r['id']) for r in rows}
js += '\nconst DOM="' + ''.join(str(_DR[rows[i]['id']]) for i in order) + '";'
# séries temáticas (series.tsv, 30/11/2026): percursos guiados; os momentos vão como posições em ev
SER = []
if os.path.exists('series.tsv'):
    for r in csv.DictReader(open('series.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        m = [x for x in r['momentos'].split()]
        falta = [x for x in m if x not in POS]
        assert not falta, ('série %s: ids que não existem' % r['id'], falta)
        SER.append([r['id'], r['grupo'], r['titulo'], r['periodo'], r['intro'], r['fecho'], r['seguintes'].split(), sorted(POS[x] for x in m)])
js += '\nconst SERIES=' + json.dumps(SER, ensure_ascii=False) + ';'
# Europa e mundo (europa.tsv, 30/11/2026): faixa por baixo da linha do tempo e bloco «Entretanto, lá fora» na ficha
EU = []
if os.path.exists('europa.tsv'):
    for r in csv.DictReader(open('europa.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        lk = r['liga'].split()
        falta = [x for x in lk if x not in POS]
        assert not falta, ('europa %s: ids portugueses que não existem' % r['id'], falta)
        EU.append([int(r['ano']), r['data'], r['titulo'], r['texto'], r['regiao'], [POS[x] for x in lk], r['nota_liga'], r['comparar'], r['livros'].replace('~', ''), {'auto': 1, 'a confirmar': 2}.get(r['estado'] or '', 0)])
    EU.sort(key=lambda x: x[0])
js += '\nconst EU=' + json.dumps(EU, ensure_ascii=False) + ';'
js += '\nconst DOMEU="' + ''.join(str(dominio(u[2], u[3])) for u in EU) + '";'
p = '../index.html'
h = io.open(p, encoding='utf-8').read()
h = re.sub(r'^const (SERIES|EU|DOM|DOMEU)=.*;\n', '', h, flags=re.M)
h2, n = re.subn(r'^const ev=\[\[.*?\]\];$', lambda m: js, h, count=1, flags=re.M | re.S)
assert n == 1
io.open(p, 'w', encoding='utf-8', newline='\n').write(h2)
print(len(ev), 'momentos')
