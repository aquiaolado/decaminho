#!/usr/bin/env python3
"""«Neste dia» nos monumentos (26 nov 2026, pedido do Paulo: página própria «Neste dia»).

Junta, numa lista de acontecimentos com DIA CERTO ligados a monumentos e sítios do De Caminho:
  h  frases datadas das nossas histórias curtas dos monumentos (contos.js) e das histórias à volta (historias.js);
  w  inaugurações, fundações e acontecimentos dos próprios monumentos na Wikidata (P571, P1619, P793, P276);
  n  pessoas que nasceram no próprio monumento (P19) / o  que morreram lá (P20), Wikidata;
  c  classificações (P1435 com data de início), Wikidata.
Só entra o que tem dia e mês. Não repete o que já está nos factos do livro (datas_historia.json) no mesmo dia e ano.
Grava a base comum asfeiras comum/datas_monumentos.json (lida pelo datas_site.py para o datas.js).

Correr:  python3 ferramentas/datas_wikidata.py ../asfeiras/comum/lugares_patrimonio.json /mnt/project-files/neste-dia/wd_bruto.json
         python3 ferramentas/datas_monumentos.py ../asfeiras /mnt/project-files/neste-dia/wd_bruto.json
         python3 ferramentas/datas_site.py ../asfeiras && python3 ferramentas/versao_locais.py
"""
import json, pathlib, re, sys, collections

raiz = pathlib.Path(__file__).resolve().parent.parent
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
RX = re.compile(r'\b(\d{1,2})(?:\.º|º)? de (' + '|'.join(MESES) + r') de (\d{3,4})\b')
ABREV = re.compile(r'(\b[A-ZÁÉÍÓÚ]\.|\b(?:D|Dr|Dra|Sr|Sra|Sto|Sta|S|Fr|Pe|St|N|Av|séc|sr|n\.º)\.)$')
FEM = set('''Igreja Capela Casa Estação Quinta Ponte Vila Ermida Torre Fonte Sé Praça Escola Fábrica Antiga Fortaleza Villa Necrópole
Barragem Arriba Gruta Maternidade Porta Citânia Pousada Aldeia Cerca Muralha Anta Basílica Biblioteca Câmara Mata Mina Ruína Ruínas
Universidade Faculdade Academia Sinagoga Mesquita Calçada Rua Avenida Cadeia Alfândega Casa-Museu Galeria Livraria Pastelaria Ribeira
Albufeira Lagoa Serra Cruz Estalagem Hospedaria Sociedade Associação Misericórdia Santa Nossa Real Gare Central Azenha Atalaia Sala Doca
Lota Estufa Herdade Ponte-Canal Represa Igrejas Capelas Casas Fontes Pedra Lápide Coluna Estátua Imagem Cripta Tapada Cidadela Bateria
Mansão Residência Vivenda Moradia Garagem Oficina Cervejaria Tabacaria Farmácia Leitaria Drogaria Escadaria Varanda Janela'''.split())
PLURAL = re.compile(r'^(Edifícios|Fortificações|Casas|Capelas|Igrejas|Ruínas|Muralhas|Termas|Pinturas|Gravuras|Antas|Moinhos|Arcos|Paços)\b')
TIPOS_AQUI = {'batalha', 'cerco', 'tratado', 'Pronunciamento', 'Casamento real', 'acidente aéreo', 'descarrilamento', 'homicídio',
              'cimeira', 'inauguração', 'sismo', 'incêndio', 'cerimónia', 'coroação', 'aclamação', 'revolta', 'naufrágio', 'atentado'}
EVENTOS_GENERICOS = {'abertura': 'Abre ao público', 'reabertura': 'Reabre', 'inauguração': 'Inauguração', 'entrada em serviço': 'Entra ao serviço',
                     'início da construção': 'Começa a construção', 'incêndio': 'Incêndio', 'incêndio de edifício': 'Incêndio',
                     'sismo': 'Sismo', 'mudança de proprietário': 'Muda de dono'}


def load_js(p, nome):
    s = p.read_text(encoding='utf-8'); i = s.index('const ' + nome + ' = ') + len('const ' + nome + ' = ')
    return json.JSONDecoder().raw_decode(s[i:])[0]


def de(nome):
    """«do Castelo», «da Igreja», «dos Paços»."""
    w = nome.split()[0] if nome else ''
    if PLURAL.match(nome): return ('das ' if w in ('Fortificações', 'Casas', 'Capelas', 'Igrejas', 'Ruínas', 'Muralhas', 'Termas', 'Pinturas', 'Gravuras', 'Antas') else 'dos ') + nome
    return ('da ' if w in FEM else 'do ') + nome


def frases(t):
    partes = re.split(r'(?<=[.!?])\s+|\n+', t)
    out = []
    for p in partes:
        if out and ABREV.search(out[-1]) and p: out[-1] += ' ' + p
        elif p.strip(): out.append(p.strip())
    return out


def textos(v):
    if isinstance(v, str): yield v
    elif isinstance(v, list):
        for x in v: yield from textos(x)


def curto(s):
    s = str(s or '')
    if len(s) <= 70: return s
    c = re.search(r',| incluindo| compreendendo| constituído', s)
    return s[:c.start()] if c and 15 < c.start() < 70 else re.sub(r'\s+\S*$', '', s[:67]) + '…'


def main():
    asf = pathlib.Path(sys.argv[1]); wd = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding='utf-8'))
    lug = {}
    for l in json.loads((asf / 'comum' / 'lugares_patrimonio.json').read_text(encoding='utf-8'))['lugares']:
        if re.fullmatch(r'Q\d+', l.get('wikidata') or ''): lug.setdefault(l['wikidata'], l)
    livro = {(f.get('dia'), f['ano']) for f in json.loads((asf / 'comum' / 'datas_historia.json').read_text(encoding='utf-8'))['factos'] if f.get('dia')}
    ev = []  # dicts: dia, ano, t, k, q (ou lat/lon)
    vistos = set()

    def junta(dia, ano, t, k, q=None, lat=None, lon=None, extra=None):
        chave = (q or (lat, lon), dia, ano, k if k in 'cno' else 'x')
        if chave in vistos: return
        vistos.add(chave)
        e = {'dia': dia, 'ano': ano, 't': t, 'k': k}
        if q: e['q'] = q
        else: e['lat'], e['lon'] = lat, lon
        if extra: e.update(extra)
        ev.append(e)

    # 1. as nossas histórias curtas (textos próprios): a frase onde está a data
    contos = load_js(raiz / 'contos.js', 'CONTOS')
    for q, v in contos.items():
        if q not in lug: continue
        for t in textos(v):
            for s in frases(t):
                if not (35 < len(s) < 300) or re.match(r'(Vem comigo|Depois visita|Visita|Segue)', s): continue
                s2 = re.sub(r'^(Olha|Repara|Vê|Vem comigo)[^:]{0,60}:\s*', '', s); s2 = s2[0].upper() + s2[1:]
                for m in RX.finditer(s):  # todas as datas da frase (ex.: «os alicerces a 28 de janeiro de 1735 e a igreja abriu a 30 de junho de 1738»)
                    dia = f'{MESES.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}'; ano = int(m.group(3))
                    if (dia, ano) in livro or ano > 2026: continue
                    junta(dia, ano, s2, 'h', q)
    # 2. histórias à volta (já trazem dia e ano)
    H = load_js(raiz / 'historias.js', 'HISTORIAS')
    for h in H['h']:
        if len(h) > 8 and h[7] and h[8] and (h[7], h[8]) not in livro:
            t = ' '.join(frases(h[1])[:2])
            junta(h[7], int(h[8]), t, 'h', None, h[2], h[3], {'tit': h[0]})
    # 3. Wikidata
    nasc = collections.Counter(x['s'] for x in wd if x['p'] in ('P19', 'P20'))
    for x in wd:
        q = x['s']
        if q not in lug: continue
        mm = re.match(r'(-?\d{4})-(\d\d)-(\d\d)', x['d'])
        if not mm: continue
        ano, dia = int(mm.group(1)), mm.group(2) + '-' + mm.group(3)
        if ano > 2026 or ano < 1000: continue
        nome = curto(lug[q]['nome']); lbl = x.get('evL') or x.get('evLb') or ''
        p = x['p']
        if p == 'P571': junta(dia, ano, f'Fundação {de(nome)}.', 'w', q)
        elif p == 'P1619': junta(dia, ano, f'Inauguração {de(nome)}.', 'w', q)
        elif p == 'P793':
            if lbl in EVENTOS_GENERICOS: junta(dia, ano, f'{EVENTOS_GENERICOS[lbl]}: {nome}.', 'w', q)
            elif lbl and lbl not in ('colocado à venda', 'listado para aluguer', 'venda'): junta(dia, ano, f'{lbl[0].upper() + lbl[1:]}, {de(nome)}.' if lbl[0].islower() else f'{lbl}: {nome}.', 'w', q)
        elif p == 'P276':
            if x.get('tipoL') not in TIPOS_AQUI or not lbl: continue
            junta(dia, ano, f'{lbl[0].upper() + lbl[1:]}' + (f' ({x["evD"]})' if x.get('evD') else '') + '.', 'w', q)
        elif p in ('P19', 'P20'):
            if nasc[q] > 4 or not lbl or lug[q].get('tipo_lugar') in ('vila', 'aldeia', 'cidade', 'centro_historico'): continue
            d = x.get('evD', '')
            junta(dia, ano, ('Nasce aqui ' if p == 'P19' else 'Morre aqui ') + lbl + (f', {d}' if d else '') + '.', 'n' if p == 'P19' else 'o', q)
        elif p == 'P1435':
            if not lbl or lbl in ('colocado à venda', 'listado para aluguer', 'sem protecção legal', 'Em vias de classificação', 'Incluído em sítio classificado') or 'Lista Vermelha' in lbl: continue
            junta(dia, ano, lbl, 'c', q)
    ev.sort(key=lambda e: (e['dia'], e['ano']))
    out = {'versao': 1, 'gerado': '2026-11-26', 'fontes': {
        'h': 'Histórias curtas e histórias à volta do De Caminho (textos próprios, CC BY 4.0)',
        'w': 'Wikidata (CC0): fundação, inauguração, acontecimentos', 'n': 'Wikidata (CC0): pessoas nascidas no monumento',
        'o': 'Wikidata (CC0): pessoas que morreram no monumento', 'c': 'Wikidata (CC0): data da classificação'},
        'eventos': ev}
    (asf / 'comum' / 'datas_monumentos.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    c = collections.Counter(e['k'] for e in ev)
    print(len(ev), 'acontecimentos', dict(c), len({e['dia'] for e in ev if e['k'] != 'c'}), 'dias (sem classificações)')


if __name__ == '__main__':
    main()
