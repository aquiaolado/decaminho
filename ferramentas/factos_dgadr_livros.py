#!/usr/bin/env python3
"""Factos dos livros «Produtos Tradicionais Portugueses» (DGADR, vol. I–III), para o De Caminho (16 nov 2026).

Os PDF da mediateca da DGADR são só imagens digitalizadas, sem camada de texto. Passos (tudo no portátil):
  1) páginas -> PNG ampliado 2x (pypdf + Pillow) em Desktop/decaminho-produtos/dgadr/paginas/
  2) OCR gratuito do Windows (pt-PT) com ocr_windows.ps1 -> dgadr/ocr/*.json (linhas com posição)
  3) este script: tira só FACTOS de cada produto e confere com o índice de cada volume.
O texto completo e os PDF ficam só no portátil (dgadr/ está no .gitignore). Só o TSV vai para o Git.

Factos por produto: volume, número no índice, página do PDF, página do livro, nome, categoria (grupo do índice),
região (margem da ficha; senão, «Índice por Região» do vol. III), selo DOP/IGP/ETG se o nome o indicar.
Área: frase «concelho(s)/freguesia(s) de ...» das páginas da ficha, quando existe (texto OCR, pode ter erros). O livro não tem campo de época: coluna vazia.
Uso: py factos_dgadr_livros.py
"""
import difflib, glob, json, pathlib, re, sys, unicodedata
from collections import Counter

AQUI = pathlib.Path(__file__).resolve().parent
DGADR = AQUI.parent / 'dgadr'
SAIDA = AQUI / 'saida' / 'dgadr_tradicionais.tsv'
RELATORIO = DGADR / 'conferencia.txt'   # fica no portátil

REGIOES = ['Norte', 'Centro', 'Lisboa e Vale do Tejo', 'Alentejo', 'Algarve', 'Açores', 'Madeira',
           'Entre Douro e Minho', 'Trás-os-Montes', 'Beira Litoral', 'Beira Interior', 'Ribatejo e Oeste',
           'Região Autónoma dos Açores', 'Região Autónoma da Madeira', 'Lisboa']


def sem_acentos(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def norm(s):
    s = sem_acentos(s).lower()
    s = re.sub(r'[^a-z0-9 ]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def sim(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    melhor = difflib.SequenceMatcher(None, a, b).ratio()
    for parte in re.split(r' ou | designa', b):
        if len(parte) > 5:
            melhor = max(melhor, difflib.SequenceMatcher(None, a, parte.strip()).ratio())
    if len(a) > 8 and (a in b or b in a):
        melhor = max(melhor, 0.9)
    return melhor


def paginas():
    out = {}
    for f in sorted(glob.glob(str(DGADR / 'ocr' / '*.json'))):
        d = json.load(open(f, encoding='utf-8-sig'))
        v, p = re.match(r'v(\d)_(\d+)', d['pagina']).groups()
        d['linhas'] = sorted(d['linhas'] or [], key=lambda l: (l['y'], l['x']))
        out[(int(v), int(p))] = d
    return out


def limpa_titulo(t):
    t = re.sub(r'\s+', ' ', t).strip(' .,;:-•')
    return t


def corrige_italico(t):
    """Erros típicos do OCR nos títulos em itálico: & e ¿ por s, «oo» final por «os», algarismos dentro de palavras."""
    t = t.replace('&', 's').replace('¿', 's').replace('•', '-')
    t = re.sub(r'(?<=[a-zà-ú])6(?=[a-zà-ú]|)', 's', t)
    t = re.sub(r'(?<=[A-Za-zà-ú])0(?=[a-zà-ú])', 'o', t)
    t = re.sub(r'(?<=[a-zà-ú])1(?=[a-zà-ú])', 'l', t)
    t = re.sub(r'(?<=[a-zà-ú]{2})oo', 'os', t)
    t = re.sub(r'doo', 'dos', t)
    return t


def ruido(t):
    return len(re.findall(r"[^A-Za-zÀ-ú \-'/]", t)) + len(re.findall(r'[a-zà-ú][A-Z]', t))


SELO_RX = [('DOP', r'(?:\b|[\)\(/|1I])[DI1\)\(]\W?[O0C]\W?[P\'’]\b|\bD[O0]P\b|\bDOC\b'),
           ('IGP', r'\b[I1l]\W?G\W?P\b|\b[I1l]GP\b'), ('ETG', r'\bETG\b')]


def selo_de(*textos):
    for t in textos:
        if not t:
            continue
        for nome, rx in SELO_RX:
            if re.search(rx, t):
                return nome
    return ''


def tira_selo(t):
    for _, rx in SELO_RX:
        t = re.sub(rx, '', t)
    return limpa_titulo(t.replace(' / ', ' ').rstrip('/ '))


def regiao_de(txt):
    melhor, r = 0, ''
    for reg in REGIOES:
        s = sim(txt, reg)
        if s > melhor:
            melhor, r = s, reg
    return (r if melhor >= 0.7 else ''), melhor


# ---------- fichas: título grande + região na margem ----------
def fichas(pags):
    cab_rx = r'(OUTRAS|PARTICU|DESCRI|VARIANT)'
    res = []
    for (v, p), d in sorted(pags.items()):
        L = d['linhas']
        tits = [l for l in L if 480 <= l['x'] <= 720 and 1250 <= l['y'] <= 2150 and l['h'] >= 40
                and len(l['t']) <= 65 and re.search(r'[A-Za-zÀ-ú]{3}', l['t']) and not l['t'].isupper()
                and not re.match(cab_rx, sem_acentos(l['t']).upper())]
        if not tits:
            continue
        t0 = tits[0]
        margem = [l for l in L if l['x'] + l['w'] < 520 and t0['y'] - 80 <= l['y'] <= t0['y'] + 220]
        cabec = [l for l in L if l['x'] >= 480 and l['y'] > t0['y'] and re.match(cab_rx, sem_acentos(l['t']).upper())]
        seg = pags.get((v, p + 1), {'linhas': []})['linhas']
        cab_seg = [l for l in seg[:6] if re.match(cab_rx, sem_acentos(l['t']).upper())]
        regs = []
        for l in margem:
            r, s = regiao_de(l['t'])
            if r and r not in regs:
                regs.append(r)
        if not regs and not cabec and not cab_seg:
            continue
        if not regs and t0['h'] < 44:
            continue
        partes = [t0['t']]
        y = t0['y']
        for l in tits[1:]:
            if 0 < l['y'] - y < 110 and l['h'] >= 0.85 * t0['h']:
                partes.append(l['t']); y = l['y']
        rod = [l for l in L if l['y'] > 2500]
        npag = next((int(re.sub(r'\D', '', l['t'])) for l in rod if re.fullmatch(r'\s*\d{1,3}\s*', l['t'])), None)
        res.append({'vol': v, 'pdf': p, 'titulo': corrige_italico(limpa_titulo(' '.join(partes))), 'regioes': regs,
                    'margem_bruta': ' | '.join(l['t'] for l in margem), 'pag_rodape': npag})
    return res


# ---------- índice por grupo (início de cada volume) ----------
def eh_cabecalho(t):
    letras = re.sub(r'[^A-Za-zÀ-ú]', '', t)
    return len(letras) >= 3 and sum(c.isupper() for c in letras) >= 0.85 * len(letras) and not re.search(r'\d', t)


def num_pagina(t):
    s = t.translate(str.maketrans({'O': '0', 'o': '0', 'I': '1', 'l': '1', 'i': '1', 't': '1', 'S': '5', 'B': '8'}))
    ds = re.sub(r'\D', '', s)
    return int(ds) if 1 <= len(ds) <= 3 else None


def indice_grupos(pags, v):
    # páginas do índice: a primeira tem «Indice» e «Por grupo»; seguem-se até ao rodapé deixar de dizer «Índice»
    ks = sorted(k for k in pags if k[0] == v)
    ini = None
    for k in ks[:40]:
        txt = ' '.join(l['t'] for l in pags[k]['linhas'][:4])
        if re.search(r'ndice', txt) and re.search(r'grupo', txt, re.I):
            ini = k[1]; break
    if ini is None:
        return [], []
    sel = []
    for k in ks:
        if k[1] < ini:
            continue
        L = pags[k]['linhas']
        nnum = sum(1 for l in L if l['x'] > 850 and 100 < l['y'] < 2450 and num_pagina(l['t']) is not None and len(l['t']) <= 8)
        if k[1] == ini or nnum >= 6:
            sel.append(k[1])
        elif sel:
            break
    entradas, grupo, ultimo_cab = [], '', False
    for p in sel:
        L = [l for l in pags[(v, p)]['linhas'] if 100 < l['y'] < 2450]
        nums = [l for l in L if l['x'] > 850 and num_pagina(l['t']) is not None and len(l['t']) <= 8]
        nomes_x = [l['x'] for l in L if l['x'] < 850 and not eh_cabecalho(l['t'])
                   and not re.fullmatch(r'[\W\dOoIlt]{1,6}', l['t'])]
        xcol = Counter(x // 20 for x in nomes_x).most_common(1)[0][0] * 20 if nomes_x else 230
        for l in L:
            t = l['t'].strip()
            if l['x'] > 850 or re.search(r'^(Indice|Índice|Por grupo)', t) or re.fullmatch(r'[\W\dOoIlt]{1,6}', t):
                continue
            if eh_cabecalho(t) and (l['x'] < xcol - 40 or ultimo_cab):
                grupo = (grupo + ' ' + t.title()) if ultimo_cab else t.title()
                ultimo_cab = True; continue
            ultimo_cab = False
            if l['x'] < xcol - 40 and len(t) <= 5:
                continue  # número da entrada (mal lido)
            t2 = re.sub(r'^[\dOoIl]{1,4}\W*\s+', '', t) if l['x'] < xcol - 40 else t
            pg = [n for n in nums if abs(n['y'] - l['y']) < 28]
            cont = (l['x'] > xcol + 80 and not pg and entradas)
            if cont:
                entradas[-1]['nome'] += ' ' + t2; continue
            entradas.append({'vol': v, 'grupo': grupo, 'nome': limpa_titulo(t2.rstrip('. ')),
                             'pag_livro': num_pagina(pg[0]['t']) if pg else None, 'pag_indice': p})
    return entradas, sel


# ---------- índice por região (vol. III, fim) ----------
def indice_regiao(pags):
    mapa, regiao = {}, ''
    for k in sorted(k for k in pags if k[0] == 3):
        L = pags[k]['linhas']
        rod = ' '.join(l['t'] for l in L if l['y'] > 2450)
        if not re.search(r'por\s*Regi', rod, re.I) and not any(re.search(r'Por Regi', l['t']) for l in L[:3]):
            continue
        for l in L:
            t = l['t'].strip()
            if l['y'] > 2450 or l['x'] > 850 or re.fullmatch(r'[\W\dOoIlt]{1,6}', t):
                continue
            if eh_cabecalho(t):
                r, s = regiao_de(t.title())
                if r:
                    regiao = r
                continue
            if regiao and len(norm(t)) > 3:
                mapa.setdefault(norm(re.sub(r'^[\dOoIl]{1,4}\W*\s+', '', t)), regiao)
    return mapa


def alinhar(ind, fic):
    """Alinhamento por ordem (os dois seguem a ordem do livro) maximizando a semelhança dos nomes."""
    n, m = len(ind), len(fic)
    S = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            s = sim(ind[i]['nome'], tira_selo(fic[j]['titulo']))
            best = max(S[i + 1][j], S[i][j + 1])
            if s >= 0.5:
                best = max(best, s + S[i + 1][j + 1])
            S[i][j] = best
    pares, i, j = [], 0, 0
    while i < n and j < m:
        s = sim(ind[i]['nome'], tira_selo(fic[j]['titulo']))
        if s >= 0.5 and abs(S[i][j] - (s + S[i + 1][j + 1])) < 1e-9:
            pares.append((i, j, s)); i += 1; j += 1
        elif S[i + 1][j] >= S[i][j + 1]:
            i += 1
        else:
            j += 1
    return pares


def area_de(pags, v, pdf):
    """Área geográfica tal como o livro a dá (frase «concelho(s) de ...» ou «área geográfica ...») nas páginas da ficha."""
    if pdf == '':
        return ''
    txt = ' '.join(l['t'] for q in (pdf, pdf + 1, pdf + 2) for l in pags.get((v, q), {'linhas': []})['linhas']
                   if l['x'] < 1250)
    m = re.search(r'(concelhos? d[eo]s? [^.;)]{3,200}|freguesias? d[eo]s? [^.;)]{3,200})', txt, re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pags = paginas()
    fic_todas = fichas(pags)
    por_regiao = indice_regiao(pags)
    linhas, rel = [], []
    for v in (1, 2, 3):
        ind, pidx = indice_grupos(pags, v)
        fic = [f for f in fic_todas if f['vol'] == v and f['pdf'] > (max(pidx) if pidx else 0)
               and not (v == 3 and f['pdf'] >= 300)]
        pares = alinhar(ind, fic)
        offs = Counter(f['pag_rodape'] - f['pdf'] for f in fic if f['pag_rodape'])
        off = offs.most_common(1)[0][0] if offs else 0
        usadas_i = {i for i, _, _ in pares}
        usadas_j = {j for _, j, _ in pares}
        # 2.ª passagem: entradas do índice sem par -> ficha na página indicada pelo índice (± 1)
        extra = []
        for i, e in enumerate(ind):
            if i in usadas_i or not e['pag_livro']:
                continue
            alvo = e['pag_livro'] - off
            for j, f in enumerate(fic):
                if j not in usadas_j and abs(f['pdf'] - alvo) <= 1:
                    extra.append((i, j, sim(e['nome'], f['titulo']))); usadas_i.add(i); usadas_j.add(j); break
        pares = sorted(pares + extra)
        par_de = {i: (j, s) for i, j, s in pares}
        for i, e in enumerate(ind):
            f = fic[par_de[i][0]] if i in par_de else None
            nome = tira_selo(f['titulo']) if f else tira_selo(e['nome'])
            if f and ruido(tira_selo(e['nome'])) < ruido(nome):
                nome = tira_selo(e['nome'])
            regs = f['regioes'] if f else []
            fonte_reg = 'ficha' if regs else ''
            if not regs:
                r = por_regiao.get(norm(e['nome'])) or next(
                    (rg for k2, rg in por_regiao.items() if difflib.SequenceMatcher(None, k2, norm(e['nome'])).ratio() > 0.85), '')
                if r:
                    regs, fonte_reg = [r], 'indice_regiao'
            pdf = f['pdf'] if f else ((e['pag_livro'] - off) if e['pag_livro'] else '')
            linhas.append({'volume': v, 'numero': i + 1, 'pagina_pdf': pdf,
                           'pagina_livro': (pdf + off) if pdf != '' else '', 'nome': nome,
                           'nome_no_indice': e['nome'], 'categoria': e['grupo'], 'regiao': '; '.join(regs),
                           'regiao_fonte': fonte_reg, 'area_geografica': area_de(pags, v, pdf) if f else '', 'epoca': '',
                           'selo': selo_de(f['titulo'] if f else '', e['nome']),
                           'conferencia': ('indice+ficha' if i in par_de else 'so_indice')})
        sobras = [fic[j] for j in range(len(fic)) if j not in usadas_j]
        for f in sobras:
            linhas.append({'volume': v, 'numero': '', 'pagina_pdf': f['pdf'], 'pagina_livro': f['pdf'] + off,
                           'nome': tira_selo(f['titulo']), 'nome_no_indice': '', 'categoria': '',
                           'regiao': '; '.join(f['regioes']), 'regiao_fonte': 'ficha' if f['regioes'] else '',
                           'area_geografica': '', 'epoca': '', 'selo': selo_de(f['titulo']), 'conferencia': 'so_ficha'})
        rel.append(f'Vol. {v}: índice {len(ind)} entradas (págs. PDF {pidx[:1]}–{pidx[-1:]}), fichas {len(fic)}, '
                   f'pares {len(pares)} (por ordem {len(pares) - len(extra)}, por página {len(extra)}), '
                   f'desvio pág. livro−PDF {off}, só índice {len(ind) - len(pares)}, só ficha {len(sobras)}')
        for i, e in enumerate(ind):
            if i not in par_de:
                rel.append(f'   só índice: {e["grupo"]} | {e["nome"]} | pág. {e["pag_livro"]}')
        for f in sobras:
            rel.append(f'   só ficha: pdf {f["pdf"]} | {f["titulo"]}')
    cols = ['volume', 'numero', 'pagina_pdf', 'pagina_livro', 'nome', 'nome_no_indice', 'categoria', 'regiao',
            'regiao_fonte', 'area_geografica', 'epoca', 'selo', 'conferencia']
    linhas.sort(key=lambda r: (r['volume'], r['pagina_pdf'] if r['pagina_pdf'] != '' else 9999))
    with open(SAIDA, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(cols) + '\n')
        for r in linhas:
            f.write('\t'.join(str(r[c]).replace('\t', ' ') for c in cols) + '\n')
    RELATORIO.write_text('\n'.join(rel) + '\n', encoding='utf-8')
    for l in rel:
        if not l.startswith('   '):
            print(l)
    print('linhas no TSV:', len(linhas), '| sem região:', sum(1 for r in linhas if not r['regiao']),
          '| com selo:', sum(1 for r in linhas if r['selo']))


if __name__ == '__main__':
    main()
