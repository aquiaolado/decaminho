"""Gera entrada-dados.js: os cartões da entrada (paragem do dia, séries, passeios, lendas, palavras, santos, produtos, temas), com fotos do Commons (18 nov 2026).
Correr quando os dados mudarem; depois mudar o ?v= de entrada-dados.js no index.html.
Só lê os ficheiros do site (locais.js, porque.js, lendas.js, palavras.js, produtos.js, series.js)."""
import json, os, random
R = os.path.join(os.path.dirname(__file__), '..')
def load(f, var):
    s = open(os.path.join(R, f), encoding='utf-8').read(); i = s.index('const ' + var)
    return json.JSONDecoder().raw_decode(s[s.index('{', i):])[0]
D = load('locais.js', 'RAW')['d']; PQ = load('porque.js', 'PORQUE')['q']
AU = set(x[:-4] for x in os.listdir(os.path.join(R, 'audio')) if x.endswith('.mp3'))
def acha(nome, exato=False):
    for x in D:
        if x[6] and ((x[0] == nome) if exato else (nome.lower() in x[0].lower())): return x
    raise SystemExit('não achei ' + nome)
def loc(nome, curto=None, exato=False):
    x = acha(nome, exato)
    return {'n': curto or x[0], 'c': x[4], 'img': x[6], 'q': x[8], 'p': PQ.get(x[8], ''), 'a': x[8] in AU,
            'pr': x[5], 'lat': x[1], 'lon': x[2]}
HOJE = [('Convento de Cristo', 'Convento de Cristo', 1), ('Torre de São Vicente de Belém', 'Torre de Belém', 1),
        ('Mosteiro de Alcobaça, compreendendo', 'Mosteiro de Alcobaça', 0), ('Castelo de Guimarães', None, 1), ('Templo Romano de Évora', None, 1),
        ('Palácio Nacional da Pena', None, 1), ('Ruínas de Conímbriga', None, 1), ('Castelo de Marvão', None, 1),
        ('Castelo de Almourol', None, 1), ('Cromeleque dos Almendres', None, 1), ('Palácio Nacional de Mafra', None, 1),
        ('Sé de Évora', None, 1), ('Castelo de Óbidos', 'Castelo e vila de Óbidos', 0), ('Mosteiro dos Jerónimos', None, 1)]
hoje = [loc(n, c, e) for n, c, e in HOJE]
SER = [('Castelos da raia', 131, 'Castelo de Marvão'), ('Pelourinhos', 461, 'Pelourinho de'), ('Pontes romanas e medievais', None, 'Ponte romana'),
       ('Caminho Português de Santiago', 119, 'Sé de Tui' if False else 'Igreja do Bom Jesus da Cruz'), ('Moinhos e azenhas', None, 'Moinho'),
       ('Espigueiros', None, 'Espigueiro'), ('Misericórdias', 362, 'Misericórdia'), ('Pegadas de dinossáurios', None, 'Pegadas')]
S = load('series.js', 'SERIES')
cont = {x[2]: len(x[6]) if isinstance(x[6], list) else 0 for x in S['s']}
series = []
for t, n, q in SER:
    try: x = acha(q)
    except SystemExit: x = None
    k = [v for kk, v in cont.items() if kk.startswith(t[:18])]
    series.append({'id': [k2[0] for k2 in S['s'] if k2[2].startswith(t[:18])][0] if [k2 for k2 in S['s'] if k2[2].startswith(t[:18])] else '', 't': t, 'n': n or (k[0] if k else ''), 'img': x[6] if x else '', 'ex': x[0] if x else ''})
CID = ['Évora', 'Guimarães', 'Tomar', 'Coimbra', 'Óbidos', 'Tavira', 'Porto', 'Lisboa', 'Braga', 'Viseu']
IMGC = {'Évora': 'Templo Romano de Évora', 'Guimarães': 'Castelo de Guimarães', 'Tomar': 'Convento de Cristo', 'Coimbra': 'Faculdade de Letras da Universidade de Coimbra',
        'Óbidos': 'Castelo de Óbidos', 'Tavira': 'Castelo de Tavira', 'Porto': 'Clérigos', 'Lisboa': 'Sé de Lisboa', 'Braga': 'Sé de Braga', 'Viseu': 'Sé de Viseu'}
cidades = []
for c in CID:
    try: x = acha(IMGC[c])
    except SystemExit: x = None
    cidades.append({'n': c, 'img': x[6] if x else '', 'ex': x[0] if x else ''})
LE = load('lendas.js', 'LENDAS')['l']; random.seed(18)
lendas = [{'t': l['t'], 'r': l['r'][:260], 'f': l['f'][:80]} for l in random.sample([l for l in LE if len(l['r']) > 140], 6)]
P = load('palavras.js', 'PALAVRAS')
palavras = [{'t': p[1], 'r': p[2]} for p in random.sample([p for p in P['p'] if 60 < len(p[2]) < 200], 6)]
santos = [{'n': s[1], 'v': s[2], 'pr': s[4], 'd': s[5]} for s in P['s'][:12]]
esquemas = [{'id': e[0], 't': e[1], 'r': e[3][:150]} for e in P['e'] if e[0] in ('igreja', 'castelo', 'claustro', 'fachada', 'anta', 'azulejo', 'manuelina', 'pelourinho', 'ponte', 'retabulo')]
PR = load('produtos.js', 'PRODUTOS')
produtos = [{'n': p[0], 'c': PR['c'].get(p[1], ''), 's': p[2], 'r': p[3][:150]} for p in PR['p'] if p[2] in ('DOP', 'IGP')][:40]
random.shuffle(produtos); produtos = produtos[:8]
N = {'locais': len(D), 'porque': len(PQ), 'voz': len(AU), 'lendas': len(LE), 'produtos': len(PR['p']), 'sitios': len(PR['o']),
     'palavras': len(P['p']), 'esquemas': len(P['e']), 'santos': len(P['s']), 'series': len(S['s']), 'vilas': len(S['v'])}
out = {'hoje': hoje, 'series': series, 'cidades': cidades, 'lendas': lendas, 'palavras': palavras, 'santos': santos,
       'esquemas': esquemas, 'produtos': produtos, 'n': N}
TEMAS = [('Ruas com história', 'ruas/', 'Quem viveu aqui, o que aconteceu, o que já não existe', 'Castelo de Guimarães'),
  ('A terra por baixo', 'terra/', '856 geossítios, grutas, fósseis e vulcões', 'Pegadas'),
  ('Natureza e percursos', 'natureza/', 'Áreas protegidas, cascatas, árvores notáveis', 'Conjunto de todos os espigueiros de Soajo'),
  ('Percursos pedestres', 'percurso/', 'Mais de mil trilhos, com GPS e voz', 'Castelo de Almourol'),
  ('Missões de vila', 'missoes/', 'Uma história a pé, um enigma em cada paragem', 'Castelo de Marvão'),
  ('Portugal em 100 paragens', 'paragens/', 'A história do país por ordem do tempo', 'Ruínas de Conímbriga'),
  ('Caminho da Liberdade', 'caminho-da-liberdade/', 'Os lugares do 25 de Abril', 'Chafariz do Carmo'),
  ('O que ver entre A e B', 'caminhos/', 'Idas prontas entre as principais cidades', 'Mosteiro de Alcobaça, compreendendo'),
  ('Estradas, saída a saída', 'estradas/', 'A1, A2, A25: o que há em cada saída', 'Ponte Romana de Longroiva'),
  ('Calendário do caminho', 'calendario/', 'Os dias do património e as épocas, mês a mês', 'Cromeleque dos Almendres'),
  ('Viagem às raízes', 'raizes/', 'A terra da família, também em francês e inglês', 'Igreja do Bom Jesus da Cruz'),
  ('Guia em papel', 'guia/', 'As paragens de uma vila, para imprimir', 'Sé de Évora')]
temas = []
for t, u, d_, q in TEMAS:
    try: x = acha(q)
    except SystemExit: x = None
    temas.append({'t': t, 'u': u, 'd': d_, 'img': x[6] if x else ''})
out['temas'] = temas
open(os.path.join(R, 'entrada-dados.js'), 'w', encoding='utf-8').write(
    '// Cartões da entrada do De Caminho. Gerado por ferramentas/entrada_dados.py a partir dos ficheiros do site: não editar à mão.\nconst ENTRADA = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print(N, [s['ex'] for s in series], [c['ex'] for c in cidades])
