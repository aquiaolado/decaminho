#!/usr/bin/env python3
"""Junta ao index.html (const RAW) os locais dos Açores e da Madeira descarregados por wikidata_ilhas.py (5 nov 2026).

- Concelho e freguesia pelas coordenadas (CAOP 2020, @cartography/pt: municipalities.json e parishes.json), com o
  nome desambiguado como no asfeiras: «Calheta (Madeira)», «Calheta (Açores)», «Lagoa (Açores)».
- Classificação: a mais alta das que estão em vigor na Wikidata, escrita como no resto do catálogo; estado a partir dela.
- Desde 5 nov 2026 (pedido do Paulo) entram também os que só têm proteção natural (sítio Ramsar, árvore
  monumental), os sem classificação em vigor («Sem protecção legal») e as povoações inteiras.
- Não junta itens cujo QID já esteja no catálogo, nem nomes iguais a menos de 100 m de um local que já lá esteja.

Uso: python3 ferramentas/juntar_ilhas.py index.html ilhas.json municipalities.json parishes.json dados/ilhas-AAAA-MM-DD
Escreve o index.html no lugar e, na pasta indicada, locais-juntados.csv e locais-de-fora.csv.
"""
import csv, json, os, re, sys, urllib.parse
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corrigir_locais import norm, toks, km, frase, NOME, LAT, LON, QID  # mesmas regras da revisão

# Coordenadas erradas na Wikidata (5 nov 2026): três sítios Ramsar apontam para a Horta e Câmara de Lobos para o mar.
# Fajã dos Cubres: a da Lagoa da Fajã dos Cubres (Q1800460); parques das Flores e de Santa Maria: ponto aproximado no interior da ilha.
COORD_CERTAS = {'Q5431437': (38.64203, -27.966), 'Q17090631': (39.4100, -31.2150), 'Q16740229': (36.9830, -25.0900),
                'Q34799706': (32.6500, -16.9770)}
CLASSIF_EXTRA = {'Q1034530': 'Património geológico (IUGS)'}  # o rótulo só existe em inglês
NOMES_PT = {'Nature Park of Flores': 'Parque Natural das Flores', 'Nature Park of Santa Maria': 'Parque Natural de Santa Maria'}
GENERICOS = {'património cultural', 'edifício', 'construção', 'estrutura arquitetónica', 'obra arquitetónica'}
DISTRITOS_ILHAS = {'31', '32', '41', '42', '43', '44', '45', '46', '47', '48', '49'}  # dicofre: 3x Madeira, 4x Açores
AMBIGUOS = {'Calheta', 'Lagoa'}
POVOACOES = {'sede de município', 'cidade', 'vila', 'aldeia', 'localidade', 'freguesia de Portugal', 'município de Portugal'}


def peso(c):
    n = norm(c)
    if 'mundial' in n:
        return 6 if 'provisorio' not in n else 1
    if 'monumento nacional' in n:
        return 5
    if 'proposto' in n or 'vias' in n:
        return 1
    if 'interesse publico' in n or 'valor regional' in n or 'valor cultural regional' in n or 'regional' in n:
        return 4
    if 'municipal' in n or 'valor local' in n:
        return 3
    if 'quinta madeirense' in n or 'ramsar' in n or 'arvore monumental' in n:
        return 2
    if 'incluido' in n:
        return 0.5
    return 0


def classif_de(c):
    c = frase(c)
    c = re.sub(r'^Proposto a ', 'Em vias de classificação para ', c)
    return (c.replace('para imóvel de 1.º grau', 'como imóvel de 1.º grau')
             .replace('para imóvel de 2.º grau', 'como imóvel de 2.º grau')
             .replace('(açores)', '(Açores)').replace('Sítio ramsar', 'Sítio Ramsar').replace('(funchal)', '(Funchal)')
             .replace('(iugs)', '(IUGS)'))


def estado_de(c):
    n = norm(c)
    if 'vias' in n:
        return 'Em Vias de Classificação'
    if 'ramsar' in n or 'arvore monumental' in n:
        return 'Classificado'
    if n in ('patrimonio geologico (iugs)', 'sem proteccao legal', 'quinta madeirense', 'patrimonio mundial provisorio', 'incluido em sitio classificado'):
        return ''
    return 'Classificado'


def main(html_path, ilhas_path, mun_path, par_path, out_dir):
    linhas = open(html_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    raw = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))
    d = raw['d']
    n0 = len(d)
    qids = {r[QID] for r in d if r[QID]}

    par = [f for f in json.load(open(par_path))['features'] if f['properties']['reference'][:2] in DISTRITOS_ILHAS]
    mun = json.load(open(mun_path))['features']
    pg = [shape(f['geometry']) for f in par]
    mg = [shape(f['geometry']) for f in mun]
    ptree, mtree = STRtree(pg), STRtree(mg)

    def onde(lat, lon):
        p = Point(lon, lat)
        j = next((j for j in ptree.query(p) if pg[j].contains(p)), None)
        dist = 0 if j is not None else pg[int(ptree.nearest(p))].distance(p) * 111
        j = int(ptree.nearest(p)) if j is None else int(j)
        dic = par[j]['properties']['reference']
        # concelho: o município que contém a freguesia
        c = pg[j].representative_point()
        m = next((k for k in mtree.query(c) if mg[k].contains(c)), None)
        conc = mun[int(m if m is not None else mtree.nearest(c))]['properties']['name']
        if conc in AMBIGUOS:
            conc += ' (Madeira)' if dic.startswith('3') else ' (Açores)'
        conc = {'Calheta de São Jorge': 'Calheta (Açores)'}.get(conc, conc)
        return conc.replace('Corvo (Vila do Corvo)', 'Corvo'), par[j]['properties']['name'], dist, dic

    itens = json.load(open(ilhas_path, encoding='utf-8'))
    novos, fora = [], []
    for q, v in sorted(itens.items(), key=lambda kv: (kv[1]['regiao'], kv[1]['nome'][0])):
        nome = re.sub(r'\s+', ' ', v['nome'][0]).strip()
        nome = NOMES_PT.get(nome, nome)
        nome = nome[:1].upper() + nome[1:]
        cls = v.get('classif', []) or [CLASSIF_EXTRA.get(q, 'Sem protecção legal')]
        if q in COORD_CERTAS:
            v['lat'], v['lon'] = COORD_CERTAS[q]
        if q in qids:
            fora.append([q, nome, v['regiao'], 'já está no catálogo']); continue
        if re.fullmatch(r'Q\d+', nome) or not re.search('[a-zà-ú]', nome, re.I):
            fora.append([q, nome, v['regiao'], 'sem nome']); continue
        c = classif_de(max(cls, key=peso))
        tipos = [t for t in v.get('tipo', []) if t not in GENERICOS] or v.get('tipo', [''])
        conc, freg, dist, dic = onde(v['lat'], v['lon'])
        img = urllib.parse.unquote(v['img'][0].rsplit('/', 1)[-1]) if v.get('img') else ''
        wp = v['wp'][0].split('/wiki/', 1)[1] if v.get('wp') else ''
        r = [nome, round(v['lat'], 5), round(v['lon'], 5), tipos[0], conc, c, img, wp, q, '', estado_de(c), freg]
        alt = [a for a in v.get('alt', []) if norm(a) != norm(nome)]
        if alt:
            r.append('|'.join(alt))
        novos.append((r, dist, v['regiao'], dic))

    # duplicados: nome igual a menos de 100 m de um local já no catálogo ou já aceite
    aceites = []
    for r, dist, reg, dic in novos:
        dup = next((s for s in d + [a[0] for a in aceites]
                    if abs(s[LAT] - r[LAT]) < 0.01 and toks(s[NOME]) == toks(r[NOME]) and km(s, r) < 0.1), None)
        if dup:
            fora.append([r[QID], r[NOME], reg, f'duplicado de {dup[NOME]} ({dup[QID]}) a menos de 100 m']); continue
        aceites.append((r, dist, reg, dic))

    d.extend(a[0] for a in aceites)
    linhas[i_raw] = 'const RAW = ' + json.dumps(raw, ensure_ascii=False, separators=(',', ':')) + ';'
    open(html_path, 'w', encoding='utf-8').write('\n'.join(linhas))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'locais-juntados.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['qid', 'nome', 'regiao', 'concelho', 'freguesia', 'dicofre', 'tipo', 'classificacao', 'estado',
                    'km_fora_de_terra', 'lat', 'lon'])
        for r, dist, reg, dic in aceites:
            w.writerow([r[QID], r[NOME], reg, r[4], r[11], dic, r[3], r[5], r[10], round(dist, 2) if dist else '', r[LAT], r[LON]])
    with open(os.path.join(out_dir, 'locais-de-fora.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['qid', 'nome', 'regiao', 'motivo'])
        w.writerows(fora)
    print(f'{n0} locais antes, {len(aceites)} juntados, {len(fora)} de fora, {len(d)} agora')


if __name__ == '__main__':
    main(*sys.argv[1:6])
