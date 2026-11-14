#!/usr/bin/env python3
"""Gera notas.js («Sabias que…» na ficha) a partir de comum/notas_terras.json do asfeiras (13 nov 2026).

As notas vêm do Pinho Leal, Portugal Antigo e Moderno (1873-1890, domínio público), lido por OCR: só entram os
forais com leitura segura («D. X lhe deu foral…», «Tem foral, dado por D. X»), o número de fogos e o orago limpo.
Uso: python3 ferramentas/notas_site.py ../asfeiras/comum/notas_terras.json && python3 ferramentas/versao_locais.py
"""
import json, re, sys, unicodedata, pathlib

raiz = pathlib.Path(__file__).resolve().parent.parent


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^uniao (das|de) freguesias (de|do|da|dos|das) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def mod(s):  # grafia antiga -> comparável (Thomar = Tomar)
    s = norm(s)
    for a, b in [('ph', 'f'), ('th', 't'), ('y', 'i'), ('z', 's')]: s = s.replace(a, b)
    return re.sub(r'(.)\1', r'\1', s)


REI = re.compile(r"(D\.\s*[A-Z][a-zçãé]+(?:\s+(?:[IVX]+|\d\.?\s?[ºo°]))?)[^.]{0,20}?\s+lhe deu foral|Tem foral,?\s+dado por\s+(D\.\s*[A-Z][a-zçãé]+(?:\s+[IVX]+)?)")
REINADOS = [('Henrique', '', 1095, 1112), ('Teresa', '', 1112, 1128), ('Afonso', 'I', 1128, 1185), ('Sancho', 'I', 1185, 1211),
            ('Afonso', 'II', 1211, 1223), ('Sancho', 'II', 1223, 1248), ('Afonso', 'III', 1248, 1279), ('Dinis', '', 1279, 1325),
            ('Afonso', 'IV', 1325, 1357), ('Pedro', 'I', 1357, 1367), ('Fernando', '', 1367, 1383), ('João', 'I', 1385, 1433),
            ('Duarte', '', 1433, 1438), ('Afonso', 'V', 1438, 1481), ('João', 'II', 1481, 1495), ('Manuel', 'I', 1495, 1521),
            ('Manuel', '', 1495, 1521), ('João', 'III', 1521, 1557), ('Sebastião', '', 1557, 1578)]
GRAFIA = [('Affonso', 'Afonso'), ('Diniz', 'Dinis'), ('Manoel', 'Manuel'), ('Thereza', 'Teresa'), ('Sebastiao', 'Sebastião')]


PROV = {'traz': {'Bragança', 'Vila Real'}, 'minho': {'Braga', 'Viana do Castelo', 'Porto'},
        'beira': {'Aveiro', 'Viseu', 'Guarda', 'Coimbra', 'Castelo Branco', 'Leiria'},
        'estremadura': {'Lisboa', 'Setúbal', 'Leiria', 'Santarém'}, 'extremadura': {'Lisboa', 'Setúbal', 'Leiria', 'Santarém'},
        'alemtejo': {'Évora', 'Beja', 'Portalegre', 'Setúbal', 'Faro'}, 'alentejo': {'Évora', 'Beja', 'Portalegre', 'Setúbal', 'Faro'},
        'algarve': {'Faro'}, 'entre douro': {'Porto', 'Braga', 'Viana do Castelo', 'Aveiro'}}
DIST = {}
caop = pathlib.Path(sys.argv[1]).resolve().parents[1] / 'freguesias_caop2025.csv'
if caop.exists():
    import csv
    for r in csv.DictReader(open(caop, encoding='utf-8-sig'), delimiter=';'): DIST[r['concelho']] = r['distrito_ilha']


def rei_seguro(f, concelho=''):
    if not f: return None
    t = f['texto_fonte']
    # o OCR às vezes junta a entrada seguinte: se o livro dos forais é de outra província, não se usa
    lv = re.search(r'foraes novos d[eao]s?\s+([A-Za-zçã -]+?)[,.]', t, re.I)
    if lv and DIST.get(concelho):
        prov = next((v for k, v in PROV.items() if lv.group(1).lower().replace('-', ' ').startswith(k)), None)
        if prov and DIST[concelho] not in prov: return None
    m = REI.search(t)
    if not m: return None
    rei = re.sub(r'\s+', ' ', m.group(1) or m.group(2)).strip()
    rei = re.sub(r'(\d)\.?\s?[ºo°]$', r'\1.º', rei)
    for a, b in GRAFIA: rei = rei.replace(a, b)
    ano = re.search(r'\b(1[0-8]\d\d)\b', t[m.end() - 15:m.end() + 120])
    if not ano: return None
    ano = int(ano.group(1))
    # o OCR troca algarismos: o ano tem de cair no reinado (senão não se mostra)
    nome = rei.split()[1]; num = rei.split()[2] if len(rei.split()) > 2 else ''
    num = {'1.º': 'I', '2.º': 'II', '3.º': 'III', '4.º': 'IV', '5.º': 'V'}.get(num, num)
    reis = [r for r in REINADOS if r[0] == nome and (not num or r[1] == num)]
    if not any(a <= ano <= b for _, _, a, b in reis): return None
    dentro = [r for r in reis if r[2] <= ano <= r[3] and r[1]]
    if not num and len(dentro) == 1 and nome != 'Manuel': num = dentro[0][1]
    if num and nome != 'Manuel': rei = f'D. {nome} {num}'
    return rei, ano


def orago_limpo(o):
    o = (o or '').strip(' ,;:')
    o = re.sub(r'^(é|o|a)\s+', '', o, flags=re.I)
    if not re.fullmatch(r"(S\.|N\.|[A-ZÁÉÍÓÚ])[\w .'’ªº-]{2,45}", o) or re.search(r'\d|  ', o): return ''
    if re.search(r'Nossa de|Senhora de Senhora|\s(da|de|do|das|dos|e)$', o): return ''
    if o in ('Salvador', 'Divino Salvador', 'Espirito Santo'): o = 'o ' + o
    for a, b in [("d'Assumpção", 'da Assunção'), ('Assumpção', 'Assunção'), ('Annunciação', 'Anunciação'), ("d'", 'de '),
                 ('Eulalia', 'Eulália'), ('Christo', 'Cristo'), ('Baptista', 'Batista'), ('Conceicão', 'Conceição'),
                 ('Victoria', 'Vitória'), ('Lourenco', 'Lourenço'), ('Thiago', 'Tiago'), ('Thomé', 'Tomé'), ('Thomaz', 'Tomás'),
                 ('Sylvestre', 'Silvestre'), ('Magdalena', 'Madalena'), ('Espirito', 'Espírito'), ('Antonio', 'António'),
                 ('Eufemia', 'Eufémia'), ('Julião', 'Julião'), ('Thyrso', 'Tirso'), ('Mamede', 'Mamede'), ('Martyr', 'Mártir'), ('martyr', 'mártir')]:
        o = o.replace(a, b)
    return o.replace('Sancta', 'Santa').replace('Sancto', 'Santo').replace('Thiago', 'Tiago').replace('Thomé', 'Tomé')


src = json.load(open(sys.argv[1], encoding='utf-8'))['notas']
# compacto: cada nota é [terra, rei, ano, fogos, orago, volume, página]; o texto faz-se no index.html (notaHTML)
N, K = [], {}
for x in src:
    terra = re.sub(r'\s*\(.*?\)', '', x['freguesia_antiga']).strip()
    if mod(terra) == mod(x['concelho']): terra = x['concelho']
    r = rei_seguro(x.get('foral'), x['concelho']) or ('', 0)
    fg = x['fogos_1870'] if x.get('fogos_1870') and 5 <= x['fogos_1870'] <= 30000 else 0
    o = orago_limpo(x.get('orago'))
    if not (r[0] or fg or o): continue
    vol = int(re.search(r'vol\. (\d+)', x['fonte']['obra']).group(1))
    N.append([terra, r[0], r[1], fg, o, vol, x['fonte'].get('pagina') or 0])
    for fr in {x.get('freguesia') or '', terra}:
        if fr: K.setdefault(norm(fr) + '|' + norm(x['concelho']), []).append(len(N) - 1)
VOL = {1: '538', 2: '470', 3: '413', 4: '595', 5: '652', 6: '231', 7: '827', 8: '777', 9: '710', 10: '298', 11: '355', 12: '884'}
out = ('// Notas «Sabias que…» do De Caminho. Gerado por ferramentas/notas_site.py a partir de comum/notas_terras.json (base comum): '
       'não editar à mão.\nconst NOTAS = ' + json.dumps({'n': N, 'k': K, 'v': VOL}, ensure_ascii=False, separators=(',', ':')) + ';\n')
(raiz / 'notas.js').write_text(out, encoding='utf-8')
print(sum(1 for z in N if z[1]), 'forais;', len(N), 'notas;', len(K), 'chaves;', round(len(out.encode()) / 1024), 'KB')
