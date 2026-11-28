#!/usr/bin/env python3
"""Guias de viagem -> base comum (28 nov 2026, programa 5 dos livros novos).

Entrada (privada, na pasta do projeto, feita por script a partir dos textos dos guias, que nunca vão para o Git):
  guias/novos.json     sítios citados nos guias que não tínhamos, localizados no OSM (Nominatim, ODbL) e verificados
  guias/roteiros.json  itinerários dos guias: as paragens de cada troço do livro que estão na base, na camada 2 ou em novos.json
Saída (no asfeiras, ao lado):
  comum/lugares_guias.json   camada 2 do De Caminho, tipo «Recomendado nos guias» (como «A câmara recomenda»)
  comum/roteiros_guias.json  roteiros de um dia (de carro) e passeios a pé; percurso, ordem, títulos e textos nossos
Uso: python3 ferramentas/guias_para_comum.py /mnt/project-files/guias/ ../asfeiras/comum/
"""
import json, math, re, sys, unicodedata, collections
D, COMUM = sys.argv[1], sys.argv[2]
def norm(s): return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
def slug(s):
    s = re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')
    return s if len(s) <= 60 else s[:60].rsplit('-', 1)[0]
def km(a, b): return math.hypot((a[0] - b[0]) * 110.57, (a[1] - b[1]) * 111.32 * math.cos(math.radians(a[0])))
LIVROS = {
 'evasao-lisboa-centro': 'Percursos de Evasão: Lisboa e Centro (DECO Proteste)', 'evasao-alentejo-algarve': 'Percursos de Evasão: Alentejo e Algarve (DECO Proteste)',
 'evasao-alentejo-algarve-antiga': 'Percursos de Evasão: Alentejo e Algarve, ed. anterior (DECO Proteste)', 'evasao-madeira-acores': 'Percursos de Evasão: Madeira e Açores (DECO Proteste)',
 'evasao-portugal-2001': 'Percursos de Evasão por terras de Portugal (DECO Proteste, 2001)', 'pedestres-algarve': 'Percursos Pedestres do Algarve',
 'transalentejo': 'TransAlentejo: percursos pedestres', 'terra-fria': 'Guia da Terra Fria Transmontana', 'fortalezas-raia': 'Rota das Fortalezas Abaluartadas da Raia',
 'castelos-tejo': 'Castelos do Tejo: roteiro templário', 'expresso-centro': 'Guia Expresso: Centro', 'melhor-alentejo': 'O Melhor do Alentejo',
 'madeira-2021': 'Guia da Madeira e Porto Santo (2021)', 'algarve-rotas': 'Algarve: rotas temáticas', 'guia-a-z': 'Guia Turístico de Portugal de A a Z (Círculo de Leitores, 1990)',
 'paisagens-habitats': 'Paisagens & Habitats de Portugal (ICN, 2000)', 'fim-de-semana': 'Percursos de Fim-de-Semana (Círculo de Leitores, 1992)'}
NOMES_TL = {'igreja': 'Igreja', 'capela': 'Capela', 'convento': 'Convento', 'castelo': 'Castelo ou fortaleza', 'torre': 'Torre', 'palacio': 'Palácio ou solar',
            'museu': 'Museu', 'ponte': 'Ponte', 'fonte': 'Fonte', 'pelourinho': 'Pelourinho', 'cruzeiro': 'Cruzeiro', 'arqueologia': 'Sítio arqueológico',
            'miradouro': 'Miradouro', 'praia': 'Praia', 'praia_fluvial': 'Praia fluvial', 'cascata': 'Cascata', 'lagoa': 'Lagoa', 'barragem': 'Barragem',
            'gruta': 'Gruta', 'mina': 'Mina', 'moinho': 'Moinho', 'jardim': 'Jardim ou parque', 'mata': 'Mata', 'levada': 'Levada', 'aqueduto': 'Aqueduto',
            'termas': 'Termas', 'farol': 'Farol', 'ilheu': 'Ilhéu', 'oficio': 'Ofício tradicional'}
CAMADA = {'miradouro': 'miradouro', 'museu': 'museu', 'jardim': 'jardim', 'praia': 'praia', 'praia_fluvial': 'praia_fluvial', 'cascata': 'cascata'}

novos = json.load(open(D + 'novos.json', encoding='utf-8'))
lug = []
for x in novos:
    lug.append({'id': x['id'], 'nome': x['nome'], 'concelho': x['conc'], 'lat': x['lat'], 'lon': x['lon'],
                'tipo_lugar': CAMADA.get(x['tl'], 'sitio_guia'), 'tipo_guia': x['tl'], 'tipo_nome': NOMES_TL.get(x['tl'], ''),
                'osm': x['osm'], 'osm_classe': x['osm_classe'], 'guias': [LIVROS.get(l, l) for l in x['livros']], 'citacoes': x['n'],
                'estado': 'a confirmar', 'sites': ['decaminho']})
json.dump({'versao': '2026-11-28', 'fonte': 'Sítios citados em guias de viagem portugueses (lista em «guias») que não estavam na base nem na camada 2, '
           'localizados no OpenStreetMap (Nominatim, ODbL) com verificação do nome, da classe e do concelho. Só nome, tipo e posição; '
           'nenhum texto dos guias. Gerado por decaminho ferramentas/guias_para_comum.py. Camada 2 do De Caminho («Recomendado nos guias»).',
           'lugares': lug}, open(COMUM + 'lugares_guias.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def regiao(la, lo):
    if lo < -20: return 'Açores'
    if la < 34: return 'Madeira'
    if la < 37.45: return 'Algarve'
    if la > 41.0: return 'Norte'
    if la > 39.6: return 'Centro'
    if lo > -8.75 and la < 39.3: return 'Alentejo'
    if lo > -8.0: return 'Alentejo'
    return 'Lisboa e Tejo'
NAT = {'miradouro', 'cascata', 'praia', 'praia_fluvial', 'lagoa', 'gruta', 'mata', 'jardim', 'levada', 'arvore_notavel', 'geossitio', 'barragem', 'ilheu', 'geomonumento', 'monumento_natural'}
DEF = {'castelo', 'torre', 'forte', 'fortaleza', 'muralha'}
REL = {'igreja', 'capela', 'convento', 'mosteiro', 'santuario', 'se'}
def familia(p):
    t = norm(p.get('tl') or ''); nm = norm(p['nome'])
    if t in NAT or re.match(r'(miradouro|praia|cascata|lagoa|gruta|levada|mata|jardim|parque|serra)', nm): return 'nat'
    if t in DEF or re.match(r'(castelo|forte|fortaleza|torre|muralha|fortifica|praca-forte|baluarte)', nm): return 'def'
    if t in REL or re.match(r'(igreja|capela|ermida|convento|mosteiro|santuario|se |basilica)', nm): return 'rel'
    if t == 'museu' or nm.startswith(('museu', 'casa-museu', 'nucleo museolog')): return 'mus'
    return 'out'
def lista_concs(cs):
    cs = cs[:3]
    return cs[0] if len(cs) == 1 else ', '.join(cs[:-1]) + ' e ' + cs[-1]
def titulo(r):
    f = collections.Counter(familia(p) for p in r['s']); nn = len(r['s']); cs = lista_concs(r['concs'])
    if r['modo'] == 'pe': return f'A pé por {r["concs"][0]}'
    if f['nat'] >= nn * .5:
        return (f'Levadas e natureza: {cs}' if sum(1 for p in r['s'] if norm(p['nome']).startswith('levada')) >= 2 else f'Natureza à volta de {cs}' if len(r['concs']) == 1 else f'Natureza entre {cs}')
    if f['def'] >= nn * .5: return f'Castelos e fortalezas: {cs}'
    if f['rel'] >= nn * .6: return f'Igrejas e conventos: {cs}'
    if f['mus'] >= nn * .5: return f'Museus: {cs}'
    return f'Um dia em {cs}' if len(r['concs']) == 1 else f'Um dia entre {cs}'
PQ = {t['lugar']: t['texto'] for t in json.load(open(COMUM + 'porque_parar.json', encoding='utf-8'))['textos']}
def par(p):
    o = {'n': p['nome'], 'la': round(p['lat'], 5), 'lo': round(p['lon'], 5), 'c': p.get('conc') or '', 'k': {'base': 'b', 'c2': 'c', 'novo': 'g'}[p['cam']], 'id': p['id']}
    if p.get('q'): o['q'] = p['q']
    if p.get('sipa'): o['s'] = str(p['sipa'])
    if p.get('cls'): o['cl'] = p['cls']
    if p.get('tl'): o['t'] = p['tl']
    return o

# roteiros feitos a partir de um guia inteiro (uma só rota no livro): paragens da base nos concelhos que o livro cita
BASE = json.load(open(COMUM + 'lugares_patrimonio.json', encoding='utf-8'))['lugares']
def melhor(conc, rx, loc=None):
    c = [x for x in BASE if x.get('concelho') == conc and x.get('lat') and re.match(rx, norm(x['nome'])) and (not loc or loc in norm(x['nome']))]
    pes = lambda x: (3 if 'Mundial' in (x.get('classificacao') or '') else 2 if 'Nacional' in (x.get('classificacao') or '') else 1 if 'Interesse' in (x.get('classificacao') or '') else 0) + (1 if x['id'] in PQ else 0)
    return max(c, key=pes) if c else None
ESPECIAIS = [
 ('fortalezas-raia', 'Fortalezas da Raia', 'carro',
  'As praças-fortes da fronteira, de Valença a Estremoz, com Almeida e Elvas pelo meio: as muralhas em estrela que guardaram a raia nas guerras dos séculos XVII e XVIII. Para fazer em vários dias, ou um troço de cada vez.',
  [('Valença', r'fortaleza|muralha|fortifica', None), ('Monção', r'muralha|fortifica|castelo', None), ('Chaves', r'forte|fortifica|muralha', None),
   ('Almeida', r'fortaleza|praca|muralha|fortifica', None), ('Penamacor', r'castelo|muralha', None), ('Castelo de Vide', r'castelo|muralha', None),
   ('Marvão', r'castelo|muralha|fortifica', None), ('Arronches', r'muralha|fortifica|castelo', None), ('Campo Maior', r'fortificacoes|castelo de campo maior', None),
   ('Campo Maior', r'castelo|muralha|fortifica', 'ouguela'), ('Elvas', r'forte|fortifica|muralha', None), ('Alandroal', r'castelo', 'juromenha'),
   ('Estremoz', r'castelo|muralha|fortifica', None)]),
 ('castelos-tejo', 'Castelos templários do Tejo', 'carro',
  'Os castelos que os Templários ergueram ou guardaram para defender a linha do Tejo, de Pombal a Penamacor, com paragem em Tomar, a sede da Ordem. Para fazer em vários dias, ou um troço de cada vez.',
  [('Pombal', r'castelo', None), ('Soure', r'castelo', None), ('Tomar', r'convento de cristo', None), ('Vila Nova da Barquinha', r'castelo de almourol', None),
   ('Ferreira do Zêzere', r'torre|castelo', None), ('Vila Velha de Ródão', r'castelo', None), ('Nisa', r'porta de montalvao', None),
   ('Castelo Branco', r'castelo|muralha', None), ('Idanha-a-Nova', r'castelo', 'monsanto'), ('Idanha-a-Nova', r'muralhas e torre', 'idanha-a-velha'),
   ('Idanha-a-Nova', r'castelo', 'penha garcia'), ('Penamacor', r'castelo', None)]),
]
rot = json.load(open(D + 'roteiros.json', encoding='utf-8'))
out, usados = [], set()
for lv, tit, modo, desc, lista in ESPECIAIS:
    st = []
    for conc, rx, loc in lista:
        x = melhor(conc, rx, loc)
        if x and x['id'] not in {p['id'] for p in st}:
            st.append({'id': x['id'], 'nome': x['nome'], 'lat': x['lat'], 'lon': x['lon'], 'conc': conc, 'cam': 'base', 'q': x.get('wikidata', ''), 'sipa': x.get('sipa', ''), 'cls': x.get('classificacao', ''), 'tl': x.get('tipo_lugar', '')})
    L = sum(km((st[i]['lat'], st[i]['lon']), (st[i + 1]['lat'], st[i + 1]['lon'])) for i in range(len(st) - 1))
    i = slug(tit); usados.add(i)
    out.append({'id': i, 'titulo': tit, 'desc': desc, 'modo': modo, 'km': round(L), 'regiao': 'Várias regiões', 'concelhos': list(dict.fromkeys(p['conc'] for p in st)),
                'guias': [LIVROS[lv]], 'longo': True, 'paragens': [par(p) for p in st]})
    rot = [r for r in rot if r['livros'] != [lv]]
for r in rot:
    if len(r['s']) < 4 or not r['concs']: continue
    tit = titulo(r); i = slug(tit); k = 2
    while i in usados: i, k = f'{slug(tit)}-{k}', k + 1
    usados.add(i)
    st = r['s']; a, b = st[0]['nome'], st[-1]['nome']
    destaques = [p['nome'] for p in sorted(st, key=lambda p: -(3 if 'Nacional' in (p.get('cls') or '') or 'Mundial' in (p.get('cls') or '') else 1 if p['id'] in PQ else 0))[:3]]
    if r['modo'] == 'pe':
        desc = f'{len(st)} paragens a pé, cerca de {r["km"]:.1f} km'.replace('.', ',') + f', de {a} a {b}.'
    else:
        desc = f'{len(st)} paragens, cerca de {round(r["km"] * 1.3)} km de carro de {a} a {b}. Não percas: {", ".join(destaques)}.'
    out.append({'id': i, 'titulo': tit, 'desc': desc, 'modo': r['modo'], 'km': round(r['km'] * (1.3 if r['modo'] == 'carro' else 1.25), 1),
                'regiao': regiao(st[0]['lat'], st[0]['lon']), 'concelhos': r['concs'], 'guias': [LIVROS.get(l, l) for l in r['livros']],
                'paragens': [par(p) for p in st]})
json.dump({'versao': '2026-11-28', 'fonte': 'Roteiros do De Caminho a partir das paragens que os guias de viagem portugueses citam em cada itinerário '
           '(ver «guias» em cada roteiro). Percurso, ordem das paragens, títulos e textos nossos; nenhum texto dos guias. '
           'Gerado por decaminho ferramentas/guias_para_comum.py.', 'roteiros': out}, open(COMUM + 'roteiros_guias.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'lugares_guias.json: {len(lug)} sítios; roteiros_guias.json: {len(out)} roteiros ({sum(len(r["paragens"]) for r in out)} paragens)')
for r in out[:8]: print(' ', r['titulo'], '|', r['desc'][:110])
