#!/usr/bin/env python3
"""Anos de construção dos locais (17 nov 2026), para «Portugal em N paragens» (por ordem do tempo), «O teu ano»
(o sítio mais antigo onde paraste) e a companhia de viagem.

    python3 ferramentas/anos_site.py

Lê os Q-ids do locais.js e pergunta à Wikidata (CC0) a data de fundação/construção (P571). Guarda o ano mais antigo.
Quando a Wikidata só sabe o século (precisão 7), guarda o ano a meio do século e marca-o com «s» (ex.: [1150, 's']).
anos.js:  const ANOS = {v, a: {qid: ano | [ano, 's'] | [ano, 'e']}}   (anos negativos = antes de Cristo; 'e' = estimado)
Sem rede (só refazer as estimativas):  python3 ferramentas/anos_site.py --so-estimar
Depois: python3 ferramentas/versao_locais.py
"""
import json, pathlib, re, sys, time, urllib.parse, urllib.request

raiz = pathlib.Path(__file__).resolve().parent.parent
UA = {'User-Agent': 'decaminho-anos/1.0 (https://decaminho.pt)', 'Accept': 'application/sparql-results+json'}


def ler_js(nome):
    s = (raiz / nome).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def sparql(q):
    dados = urllib.parse.urlencode({'query': q}).encode()
    for t in range(4):
        try:
            req = urllib.request.Request('https://query.wikidata.org/sparql', data=dados, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=90))['results']['bindings']
        except Exception as e:
            print('  erro', e, file=sys.stderr); time.sleep(5 * (t + 1))
    return []


ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50}


def romano(t):
    v = 0
    for i, c in enumerate(t):
        n = ROM[c]
        v += -n if i + 1 < len(t) and ROM[t[i + 1]] > n else n
    return v


# estilo -> ano típico (meio do período em Portugal)
ESTILO_ANO = [(r'pre-?romanic|visigot|mocarabe', 800), (r'neo-?|revivalis|historicis|eclet|romantis|mourisc|neoislamic', 1890),
              (r'romanic', 1200), (r'gotic', 1350), (r'manuelin', 1515), (r'renascen', 1550), (r'maneiris|estilo chao', 1600),
              (r'rococ', 1760), (r'pombalin', 1770), (r'barroc', 1710), (r'neoclassic|palladian|beaux-arts', 1810),
              (r'art nouveau|arte nova', 1910), (r'art deco', 1935), (r'portugues suave', 1945), (r'modernis|brutalis', 1960),
              (r'roma antiga|\broman[ao]s?\b', 100)]
# nome ou tipo -> ano típico (só quando não há mais nada)
NOME_ANO = [(r'\b(anta|antas|dolmen|menir|cromelequ|mamoa|monumento megalitic|arte rupestre|gravuras rupestres)', -3000),
            (r'\b(castro|citania|cividade|povoado fortificado)', -400), (r'\b(villa romana|ruinas romanas|miliario|marco miliario|ponte romana|via romana|termas romanas|romana?)\b', 100),
            (r'\bpelourinho', 1520), (r'\bsolar\b|\bcasa brasonada', 1720), (r'\bchafariz', 1750)]


def norm(t):
    import unicodedata
    return unicodedata.normalize('NFD', t or '').encode('ascii', 'ignore').decode().lower()


def estimar(anos):
    """Para os locais sem P571: o século ou o ano no texto (artigos.js, porque.js), depois o estilo (genericas.js),
    depois o nome. Marca com 'e' (estimado); os séculos ficam com 's'."""
    locais = ler_js('locais.js')['d']
    art = ler_js('artigos.js'); pq = ler_js('porque.js').get('q', {}); est = ler_js('genericas.js').get('e', {})
    n = {'s': 0, 'e': 0}
    for r in locais:
        q = r[8]
        if not str(q).startswith('Q'): continue
        wd = anos.get(q)
        txt = ' '.join([pq.get(q, '')] + [a for a in art.get(q, []) if isinstance(a, str)][:1])
        cands = []
        if wd is not None: cands.append(wd)
        for m in re.finditer(r'\b(?:em|de|desde|por volta de|cerca de|no ano de|entre)\s+(1[0-9]{3}|[89][0-9]{2})\b', txt):
            cands.append([int(m.group(1)), 'e'])
        for m in re.finditer(r'século\s+([IVXL]+)(\s+a\.\s?C\.)?', txt):
            sec = romano(m.group(1))
            if 1 <= sec <= 21: cands.append([-(sec - 1) * 100 - 50 if m.group(2) else (sec - 1) * 100 + 50, 's'])
        nm = norm(r[0] + ' ' + r[3])
        for rx, a in NOME_ANO:
            if re.search(rx, nm): cands.append([a, 'e']); break
        if re.search(r'paisagem|floresta|levadas|dorsal|ilhas|mata nacional|reserva|parque natural', nm):
            cands = []  # paisagens e sítios naturais: a data da Wikidata é a da classificação
        if not cands:
            e = norm(est.get(q, '') + ' | ' + pq.get(q, ''))
            for rx, a in ESTILO_ANO:
                if re.search(rx, e): cands.append([a, 'e']); break
        if not cands:
            anos.pop(q, None); continue
        v = min(cands, key=lambda x: x[0] if isinstance(x, list) else x)
        if v is not wd:
            anos[q] = v; n[v[1]] += 1
    print('estimados:', n, file=sys.stderr)


def main():
    if '--so-estimar' in sys.argv:  # reaproveita os anos da Wikidata já no anos.js
        anos = {k: v for k, v in ler_js('anos.js')['a'].items() if not (isinstance(v, list) and v[1] == 'e')}
        estimar(anos)
        (raiz / 'anos.js').write_text('// Anos de construção (Wikidata P571, CC0; «e» = estimado pelo texto, estilo ou nome). Gerado por ferramentas/anos_site.py: não editar à mão.\n'
                                      'const ANOS = ' + json.dumps({'v': time.strftime('%Y-%m-%d'), 'a': dict(sorted(anos.items()))}, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
        print(len(anos), 'anos em anos.js'); return
    qids = sorted({r[8] for r in ler_js('locais.js')['d'] if str(r[8]).startswith('Q')})
    anos = {}
    for i in range(0, len(qids), 300):
        lote = ' '.join('wd:' + q for q in qids[i:i + 300])
        q = ('SELECT ?i ?d ?p WHERE { VALUES ?i {' + lote + '} ?i p:P571/psv:P571 ?v . ?v wikibase:timeValue ?d ; '
             'wikibase:timePrecision ?p . }')
        for b in sparql(q):
            qid = b['i']['value'].rsplit('/', 1)[1]
            m = re.match(r'(-?)(\d+)-', b['d']['value'])
            if not m: continue
            ano, prec = int(m.group(2)) * (-1 if m.group(1) else 1), int(b['p']['value'])
            if prec < 6 or ano > 2026: continue  # milénios ou pior: não serve
            if prec <= 7:  # século: a Wikidata guarda o fim do século (ex.: 1200 para o séc. XII) ou o início
                sec = (abs(ano) - 1) // 100 + 1 if abs(ano) % 100 == 0 else abs(ano) // 100 + 1
                v = [((sec - 1) * 100 + 50) * (-1 if ano < 0 else 1), 's']
            else:
                v = ano
            antigo = anos.get(qid)
            if antigo is None or (v[0] if isinstance(v, list) else v) < (antigo[0] if isinstance(antigo, list) else antigo):
                anos[qid] = v
        print(f'{min(i + 300, len(qids))}/{len(qids)}: {len(anos)} com ano', file=sys.stderr)
        time.sleep(1)
    estimar(anos)
    out = {'v': time.strftime('%Y-%m-%d'), 'a': dict(sorted(anos.items()))}
    (raiz / 'anos.js').write_text('// Anos de construção (Wikidata P571, CC0; «e» = estimado pelo texto, estilo ou nome). Gerado por ferramentas/anos_site.py: não editar à mão.\n'
                                  'const ANOS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print(len(anos), 'anos em anos.js')


if __name__ == '__main__':
    main()
