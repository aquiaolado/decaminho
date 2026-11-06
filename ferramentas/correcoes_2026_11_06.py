#!/usr/bin/env python3
"""Correções pequenas aos locais embutidos no index.html (const RAW) — 6 nov 2026.

1. O concelho «Lagoa» do continente passa a «Lagoa (Algarve)», como no asfeiras.pt
   (já existiam «Lagoa (Açores)», «Calheta (Madeira)» e «Calheta (Açores)»).
2. Funde «Zona histórica do Porto» na linha «Centro Histórico do Porto, Ponte Luiz I e Mosteiro
   da Serra do Pilar» (a 70 m, o mesmo território); o nome antigo fica em r[12] para a pesquisa.

Uso: python3 ferramentas/correcoes_2026_11_06.py index.html dados/correcoes-2026-11-06
"""
import csv, json, os, sys

NOME, LAT, LON, TIPO, CONC, CLASSIF, IMG, WP, QID, CODE, ESTADO, FREG, ALT, SIPA = range(14)
FUSOES = [('Q3848157', 'Q37175858')]  # (fica, é fundida)


def main(html_path, out_dir):
    linhas = open(html_path, encoding='utf-8').read().split('\n')
    i_raw = next(i for i, l in enumerate(linhas) if l.startswith('const RAW = '))
    d = json.loads(linhas[i_raw][len('const RAW = '):].rstrip().rstrip(';'))['d']
    alt, fus = [], []

    for n, r in enumerate(d, 1):
        if r[CONC] == 'Lagoa':
            r[CONC] = 'Lagoa (Algarve)'
            alt.append([n, r[NOME], 'concelho', 'Lagoa', 'Lagoa (Algarve)'])

    sai = set()
    for q_fica, q_sai in FUSOES:
        a = next(i for i, r in enumerate(d) if r[QID] == q_fica)
        b = next(i for i, r in enumerate(d) if r[QID] == q_sai)
        ra, rb = d[a], d[b]
        while len(ra) <= ALT:
            ra.append('')
        nomes = [x for x in ra[ALT].split('|') if x]
        for x in [rb[NOME]] + [x for x in (rb[ALT] if len(rb) > ALT else '').split('|') if x]:
            if x not in nomes and x != ra[NOME]:
                nomes.append(x)
        ra[ALT] = '|'.join(nomes)
        sai.add(b)
        fus.append([a + 1, ra[NOME], b + 1, rb[NOME], rb[CODE], rb[SIPA] if len(rb) > SIPA else '', q_sai])

    final = [r for i, r in enumerate(d) if i not in sai]
    linhas[i_raw] = 'const RAW = ' + json.dumps({'d': final}, ensure_ascii=False, separators=(',', ':')) + ';'
    open(html_path, 'w', encoding='utf-8').write('\n'.join(linhas))

    os.makedirs(out_dir, exist_ok=True)
    def grava(nome, cab, rows):
        with open(os.path.join(out_dir, nome), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f, delimiter=';'); w.writerow(cab); w.writerows(rows)
    grava('alteracoes.csv', ['linha_original', 'nome', 'campo', 'antes', 'depois'], alt)
    grava('fusoes.csv', ['linha_que_fica', 'nome_que_fica', 'linha_fundida', 'nome_fundido',
                         'codigo_dgpc_fundido', 'sipa_fundido', 'wikidata_fundido'], fus)
    print(f'{len(alt)} concelhos renomeados, {len(fus)} fusões, {len(final)} locais')


if __name__ == '__main__':
    main(*sys.argv[1:3])
