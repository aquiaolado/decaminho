#!/usr/bin/env python3
"""«Neste dia»: junta os momentos da cronologia com dia certo (26 nov 2026, pedido do Paulo).

Lê laboratorio/cronologia/dados/cronologia.tsv (textos escritos de raiz) e grava datas_cronologia.js, que a página
neste-dia/ carrega a seguir ao datas.js. Ficam de fora os momentos que já estão no datas.js com o mesmo dia e ano
e uma palavra em comum. Estado: 0 revisto, 1 confirmado automaticamente, 2 a confirmar (só numa fonte).
Correr depois de mexer na cronologia:  python3 ferramentas/datas_cronologia.py
"""
import csv, io, json, pathlib, re, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def palavras(s):
    return {w for w in re.findall(r'[a-z]{5,}', norm(s))}


def main():
    s = (raiz / 'datas.js').read_text(encoding='utf-8')
    D = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
    ja = {}
    for x in D['f']:
        if x[1]: ja.setdefault((x[0], x[1]), []).append(palavras(x[2]))
    for x in D.get('e', []):
        if x[3] != 'c' and isinstance(x[2], str): ja.setdefault((x[1], x[0]), []).append(palavras(x[2]))
    rows = csv.DictReader(io.open(raiz / 'laboratorio/cronologia/dados/cronologia.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)
    H, rep = [], 0
    for r in rows:
        m = re.match(r'^(\d{1,2}) de (\w+) de (\d{3,4})$', r['data'].strip())
        if not m or m.group(2).lower() not in MESES: continue
        dia = '%02d-%02d' % (MESES.index(m.group(2).lower()) + 1, int(m.group(1)))
        ano = int(m.group(3))
        txt = r['texto'].strip()
        tit = r['titulo'].strip()
        t = tit + ('' if tit[-1:] in '.?!' else '.') + ' ' + txt
        p = palavras(r['titulo'] + ' ' + txt)
        if any(p & q for q in ja.get((ano, dia), [])): rep += 1; continue
        est = {'auto': 1, 'a confirmar': 2}.get(r.get('estado') or '', 0)
        H.append([ano, dia, t] + ([est] if est else []))
    H.sort(key=lambda x: (x[1], x[0]))
    js = {'fonte': 'Cronologia da História de Portugal do De Caminho (textos escritos de raiz)', 'h': H}
    (raiz / 'datas_cronologia.js').write_text('// Momentos da cronologia com dia certo, para o «Neste dia». Gerado por ferramentas/datas_cronologia.py: não editar à mão.\n'
                                             'const DATAS_H = ' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print(len(H), 'momentos com dia;', rep, 'já estavam no datas.js;', len({x[1] for x in H}), 'dias diferentes')


if __name__ == '__main__':
    main()
