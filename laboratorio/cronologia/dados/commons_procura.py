#!/usr/bin/env python3
"""Procura imagens livres na Wikimedia Commons para momentos da cronologia (decaminho).
Correr: python commons_procura.py  -> escreve commons_candidatos.tsv na mesma pasta."""
import json, re, time, html, urllib.parse, urllib.request, pathlib
UA = {'User-Agent': 'decaminho-cronologia/1.0 (https://decaminho.pt)'}
Q = {
'0.01': ['Foz Coa rock art', 'Penascosa engraving', 'Canada do Inferno rock art', 'Vale do Côa gravura'],
'suevos': ['Suebi kingdom map', 'Reino suevo mapa', 'Suevic kingdom Gallaecia'],
'1290': ['Scientiae thesaurus mirabilis', 'Estudo Geral Lisboa 1290', 'Universidade de Coimbra Paço das Escolas'],
'1427': ['Azores Diogo de Silves', 'Azores old map', 'Santa Maria Azores Vila do Porto'],
'1434': ['Cape Bojador', 'Gil Eanes', 'Cabo Bojador'],
'1537': ['Paço das Escolas Coimbra', 'University of Coimbra Via Latina'],
'1543': ['Nanban screen', 'Nanban byobu Portuguese'],
'1578': ['Battle of Alcácer Quibir', 'Batalha de Alcácer-Quibir', 'Sebastian of Portugal Alcacer'],
'1761': ['Marquis of Pombal van Loo', 'Marquês de Pombal retrato'],
'1772': ['Estatutos da Universidade de Coimbra 1772', 'Reforma pombalina universidade'],
'1779': ['Academia das Ciências de Lisboa', 'Lisbon Academy of Sciences'],
'1809': ['Ponte das Barcas Porto', 'Desastre da Ponte das Barcas'],
'1815': ['United Kingdom of Portugal, Brazil and the Algarves flag', 'Reino Unido de Portugal Brasil e Algarves'],
'1846': ['Maria da Fonte', 'Revolução da Maria da Fonte'],
'1851': ['Regeneração 1851 Saldanha', 'Duque de Saldanha'],
'1864': ['Diário de Notícias 1864', 'Diário de Notícias primeiro número'],
'1867': ['Barjona de Freitas', 'abolição pena de morte Portugal'],
'1869': ['Sá da Bandeira', 'Marquês de Sá da Bandeira'],
'1890': ['British Ultimatum 1890', 'Mapa cor-de-rosa', 'Ultimato inglês 1890'],
'1891': ['31 de Janeiro 1891 Porto', 'Revolta do Porto 1891'],
'1892': ['Oliveira Martins', 'bancarrota 1892 Portugal'],
'1910': ['Proclamação da República Portuguesa 1910', '5 de Outubro de 1910 Lisboa'],
'1919': ['Monarquia do Norte', 'Paiva Couceiro'],
'1933': ['Constituição Portuguesa de 1933', 'Salazar 1930s'],
'1934': ['18 de Janeiro de 1934 Marinha Grande', 'Marinha Grande greve 1934'],
'1949': ['North Atlantic Treaty signing 1949', 'NATO founding 1949 Washington'],
'1969': ['Marcelo Caetano', 'Marcello Caetano'],
'1974': ['1 de Maio 1974 Lisboa', 'Primeiro de Maio 1974'],
'1975i': ['Independência de Angola 1975', 'Independência de Moçambique 1975', 'Cabo Verde independência 1975'],
'1975n': ['25 de Novembro de 1975', 'Ramalho Eanes 1975'],
'1976': ['Constituição da República Portuguesa 1976', 'Assembleia Constituinte 1975 Portugal'],
'1980': ['Francisco Sá Carneiro', 'Camarate'],
'1982': ['Palácio de São Bento Assembleia da República', 'Assembleia da República sala das sessões'],
'1986': ['Portugal accession European Communities 1985 Jerónimos', 'Tratado de adesão CEE Portugal 1985', 'Mário Soares 1985'],
'1992': ['Centro Cultural de Belém', 'Portuguese presidency Council European Communities 1992'],
'2011': ['Troika Portugal 2011', 'Protesto troika Lisboa', 'Geração à Rasca'],
'2017': ['Pedrógão Grande fire 2017', 'Incêndio Pedrógão Grande', 'Portugal wildfires October 2017'],
}
LIVRE = re.compile(r'^(public domain|pd|cc0|cc by(-sa)? \d|cc-by(-sa)?-\d|attribution|no restrictions|copyrighted free use)', re.I)
def api(**p):
    p.update(format='json', formatversion=2)
    req = urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p), headers=UA)
    for t in range(4):
        try: return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception: time.sleep(3 * (t + 1))
    return {}
def limpa(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape(s or ''))).strip()[:150]
out = open(pathlib.Path(__file__).with_name('commons_candidatos.tsv'), 'w', encoding='utf-8', newline='\n')
out.write('chave\tprocura\tficheiro\tlicenca\tautor\tlargura\taltura\tdescricao\tthumb\n')
for k, qs in Q.items():
    for q in qs:
        r = api(action='query', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=10, prop='imageinfo',
                iiprop='url|extmetadata|size|mime', iiurlwidth=640)
        for pg in (r.get('query') or {}).get('pages', []):
            ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
            if not ii or ii.get('mime', '').startswith(('video', 'audio', 'application')): continue
            lic = limpa(em.get('LicenseShortName', {}).get('value'))
            if not LIVRE.match(lic): continue
            aut = limpa(em.get('Artist', {}).get('value')) or 'autor desconhecido'
            desc = limpa(em.get('ImageDescription', {}).get('value'))
            out.write('\t'.join([k, q, pg['title'][5:].replace(' ', '_'), lic, aut.replace('\t', ' '), str(ii.get('width')), str(ii.get('height')), desc.replace('\t', ' '), ii.get('thumburl', '')]) + '\n')
        time.sleep(0.5)
    print(k)
out.close(); print('feito')
