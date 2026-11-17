#!/usr/bin/env python3
"""Onde provar e comprar os produtos da terra: do OpenStreetMap para a base comum (16 nov 2026).

Lê a recolha feita no portátil (ferramentas/recolher_produtos.py, ramo dados/produtos: produtos_osm.json.gz) e escreve
comum/lugares_produtos.json no asfeiras, só com o que vale uma paragem, por regras:
  - doces: pastelarias, confeitarias e padarias cujo nome fala de um doce da terra ou de tradição (ovos moles,
    queijadas, travesseiros, pão de ló, conventual, fábrica, casa de…), e as chocolatarias artesanais;
  - queijarias, garrafeiras, adegas e caves com prova, lagares de azeite, apicultores, lojas de produtos regionais,
    produtores com venda direta, conservas, destilarias e cervejarias artesanais, artesãos e oficinas, mercados municipais.
Cada sítio leva o concelho (o do local de património mais perto) e os produtos da terra (comum/produtos_terra.json)
da mesma categoria nesse concelho. Dados © contribuidores do OpenStreetMap, ODbL. Correr:
    python3 ferramentas/produtos_osm_para_comum.py <produtos_osm.json.gz> ../asfeiras
"""
import gzip, json, math, pathlib, re, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent


def norm(s):
    s = unicodedata.normalize('NFD', str(s or '').lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


DOCE_RX = (r'conventua|tradiciona|regional|antiga|fabrica|casa d|ovos moles|pasteis d|pastel d|queijad|travesseir|'
           r'pao de lo|pao-de-lo|broa|folar|fogaca|bolo do caco|bolo de mel|doces d|docaria|biscoit|cavaca|regueifa|'
           r'forno de lenha|amendoa|tentugal|belem|palha de|fatias de|lerias|papos de anjo|sardinhas doces|'
           r'pao de rala|dom rodrigo|morgado|bolo rei|pastelaria .* desde|desde 1\d{3}')
ARTES = {'handicraft', 'pottery', 'basket_maker', 'weaver', 'cooper', 'embroiderer', 'tiler', 'woodcarver'}
# categoria do sítio -> categorias de produto que lhe correspondem
LIGA = {'doces': ['doce', 'pao'], 'queijaria': ['queijo'], 'adega': ['vinho'], 'garrafeira': ['vinho'], 'lagar': ['azeite'],
        'mel': ['mel'], 'loja_regional': ['enchido', 'queijo', 'doce', 'mel', 'azeite', 'vinho', 'fruta'],
        'conservas': ['peixe'], 'bebidas': ['vinho'], 'artesao': ['artesanato'],
        'mercado': ['fruta', 'peixe', 'queijo', 'enchido', 'pao']}


def classificar(t):
    n = norm(t.get('name'))
    sh, cr = t.get('shop', ''), t.get('craft', '')
    if re.search(r'rupestre|lagaret|lagariç|medieva|romano|museu', n): return None
    if 'conserv' in n and (sh or cr or t.get('man_made')): return 'conservas'
    if sh in ('pastry', 'confectionery', 'bakery', 'chocolate') or cr in ('confectionery', 'bakery'):
        return 'doces' if n and re.search(DOCE_RX, n) else None
    if sh in ('cheese', 'dairy') or cr == 'cheese' or t.get('product') in ('cheese', 'dairy'): return 'queijaria'
    if cr == 'winery' or t.get('tourism') == 'wine_cellar' or re.match(r'adega|quinta .*vinho', n): return 'adega'
    if sh == 'wine' or (sh in ('alcohol', 'beverages') and re.search(r'garrafeira|vinho|regional', n)): return 'garrafeira'
    if cr == 'oil_mill' or t.get('product') == 'olive_oil' or re.match(r'lagar( |$)', n) and (sh or cr or t.get('man_made')): return 'lagar'
    if cr == 'beekeeper' or sh == 'honey' or re.search(r'\bmel\b|apicult', n) and sh in ('farm', 'deli'): return 'mel'
    if cr in ('distillery', 'brewery'): return 'bebidas'
    if sh in ('deli', 'farm', 'gift', 'general', 'convenience', 'supermarket') and (sh in ('deli', 'farm') or re.search(r'regiona|tradiciona|da terra|gourmet|fumeiro|queij|azeite|mel ', n)):
        return 'loja_regional' if n else None
    if sh == 'butcher': return 'loja_regional'
    if cr in ARTES or sh in ('craft', 'pottery') or cr == 'jeweller' and 'filigran' in n: return 'artesao' if n else None
    if t.get('amenity') == 'marketplace':
        return 'mercado' if re.match(r'mercado', n) and not re.search(r'centro comercial|feira|recinto|ambulante|velharias|bio', n) else None
    return None


def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    el = json.loads(gzip.decompress(pathlib.Path(sys.argv[1]).read_bytes()))['elementos']
    asf = pathlib.Path(sys.argv[2])
    prods = json.load(open(asf / 'comum' / 'produtos_terra.json', encoding='utf-8'))['produtos']
    por_conc = {}
    for p in prods:
        for c in p['concelhos']: por_conc.setdefault(c, []).append(p)
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    M = json.loads(s[s.index('{'):s.rindex('}') + 1])['d']
    grelha = {}
    for r in M: grelha.setdefault((round(r[1], 1), round(r[2], 1)), []).append(r)
    canon = {norm(c): c for c in por_conc}
    def concelho(lat, lon):
        best, bd = '', 1e9
        for dl in (-.1, 0, .1):
            for dg in (-.1, 0, .1):
                for r in grelha.get((round(lat + dl, 1), round(lon + dg, 1)), []):
                    d = math.hypot((r[1] - lat) * 111, (r[2] - lon) * 87)
                    if d < bd: bd, best = d, r[4]
        return canon.get(norm(best), best) if bd < 15 else ''
    out, vistos = [], set()
    for e in el:
        t = e['tags']; cat = classificar(t)
        if not cat: continue
        conc = concelho(e['lat'], e['lon'])
        nome = t.get('name', '') or {'lagar': 'Lagar de azeite', 'adega': 'Adega', 'mel': 'Apicultor', 'queijaria': 'Queijaria'}.get(cat, '')
        if cat == 'mercado' and norm(nome) in ('mercado municipal', 'mercado') and conc: nome = f'Mercado Municipal de {conc}'
        k = (norm(nome), round(e['lat'], 3), round(e['lon'], 3))
        if k in vistos: continue
        vistos.add(k)
        # produtos da terra ligados: mesma terra e categoria; nos doces, de preferência o doce que o nome refere
        cand = [p for p in por_conc.get(conc, []) if p['categoria'] in LIGA[cat]]
        if cat == 'doces':
            n = norm(nome)
            ditos = [p for p in cand if any(len(w) > 4 and w in n for w in re.findall(r'\w+', norm(p['nome'])))]
            cand = ditos or cand
        # os próprios da terra (até 8 concelhos) antes dos de uma região inteira (17 nov 2026)
        cand.sort(key=lambda p: len(p['concelhos']) > 8)
        x = {'id': e['id'], 'tipo': 'produtos', 'tipo_lugar': cat, 'nome': nome, 'lat': round(e['lat'], 6), 'lon': round(e['lon'], 6),
             'concelho': conc, 'produtos': [p['id'] for p in cand][:6]}
        for a, b in (('opening_hours', 'horario'), ('website', 'site'), ('contact:website', 'site'), ('wikidata', 'wikidata')):
            if t.get(a) and b not in x: x[b] = t[a]
        x.update({'estado': 'a confirmar', 'fonte': 'OpenStreetMap', 'licenca': 'ODbL', 'sites': ['decaminho']})
        out.append(x)
    out.sort(key=lambda x: x['id'])
    from collections import Counter
    dados = {'versao': 1, 'descricao': 'Onde provar e comprar os produtos da terra (De Caminho, 16 nov 2026): OpenStreetMap por regras, ligado a comum/produtos_terra.json. Formato em docs/decaminho/produtos-da-terra.md',
             'licenca': 'Dados © contribuidores do OpenStreetMap, ODbL', 'lugares': out}
    with open(asf / 'comum' / 'lugares_produtos.json', 'w', encoding='utf-8') as f:
        f.write('{' + ', '.join(f'"{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in dados.items() if k != 'lugares') + ', "lugares": [\n')
        f.write(',\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n]}\n')
    print(len(out), 'sítios', dict(Counter(x['tipo_lugar'] for x in out)), '·', sum(1 for x in out if x['produtos']), 'ligados a produtos')


if __name__ == '__main__':
    main()
