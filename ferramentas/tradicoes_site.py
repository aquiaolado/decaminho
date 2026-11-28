#!/usr/bin/env python3
"""Tradições do ano (28 nov 2026, programa 3 do plano dos livros novos, aprovado pelo Paulo): calendário das tradições
cíclicas (Entrudo, Maias, S. João, Pão-por-Deus, Natal…) com as terras onde o livro «Festividades Cíclicas em Portugal»
(Ernesto Veiga de Oliveira) as registou e as festas que ainda se fazem nesses concelhos.

O livro é privado e nunca entra no Git: na base comum (asfeiras comum/tradicoes_ciclicas.json, gerado por
docs/decaminho/tradicoes/gerar_tradicoes.py) só há factos escritos por nós; as festas atuais são ids da lista comum de
festas e romarias (comum/eventos_asfeiras.json), sem duplicar.

Correr:  python3 ferramentas/tradicoes_site.py ../asfeiras
  1. copia comum/tradicoes_ciclicas.json para dados/montras/tradicoes.json (o montras_site.py lê-o);
  2. grava tradicoes.js (página tradicoes/ e Calendário do caminho);
  3. põe ou atualiza o cartão «Tradições de …» nas páginas terras/<concelho>/ (entre <!--tradicoes--> e <!--/tradicoes-->).
Depois: python3 ferramentas/versao_locais.py
"""
import html, json, pathlib, re, shutil, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
COPIA = raiz / 'dados' / 'montras' / 'tradicoes.json'


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'


def bloco_terra(conc, d, pre='../../', maximo=6):
    """Cartão «Tradições de …» para a página do concelho (usado aqui e no montras_site.py)."""
    T = {t['id']: t for t in d['tradicoes']}
    fs = [f for f in d['factos'] if any(t['concelho'] == conc for t in f['terras'])]
    ev = d.get('eventos', {})
    ainda = sorted({i for t in d.get('ainda', {}).values() for i in t.get(conc, [])}, key=lambda i: ev[i]['nome'])
    if not fs: return ''
    e = lambda s: html.escape(str(s), quote=False)
    vistos, li = set(), []
    for f in fs:  # uma tradição de cada vez primeiro, para mostrar a variedade
        if f['tradicao'] in vistos: continue
        vistos.add(f['tradicao']); t = T[f['tradicao']]
        li.append(f'<li><b>{t["icone"]} {e(t["nome"])}</b> <small>({e(t["quando_txt"][:1].lower() + t["quando_txt"][1:])})</small> · {e(f["texto"])}</li>')
    li = li[:maximo]
    fa = ''
    if ainda:
        fa = ('<p class="note" style="margin:8px 0 0"><b>Ainda se faz por cá:</b> ' + ', '.join(
            f'{e(ev[i]["nome"])}' + (f' ({e(ev[i]["quando"])})' if ev[i].get('quando') else '') for i in ainda[:5]) + '.</p>')
    return (f'<!--tradicoes--><div class="card mt"><b>Tradições de {e(conc)}</b><p class="note" style="margin:6px 0 8px">Costumes do ano '
            f'registados aqui em meados do século XX. <a href="{pre}tradicoes/#terra={e(slug(conc))}">Ver todos ({len(fs)})</a> · '
            f'<a href="{pre}tradicoes/">Calendário das tradições</a>.</p><ul class="ml">{"".join(li)}</ul>{fa}</div><!--/tradicoes-->')


def main():
    asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras')
    origem = asf / 'comum' / 'tradicoes_ciclicas.json'
    COPIA.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, COPIA)
    d = json.loads(origem.read_text(encoding='utf-8'))
    terras = {p.name for p in (raiz / 'terras').iterdir() if p.is_dir()}
    ti = {t['id']: i for i, t in enumerate(d['tradicoes'])}
    ev = d.get('eventos', {})
    concs = sorted({t['concelho'] for f in d['factos'] for t in f['terras']} | {e['concelho'] for e in ev.values()})
    ci = {c: i for i, c in enumerate(concs)}
    eids = sorted(ev); ei = {x: i for i, x in enumerate(eids)}
    js = {'v': d.get('versao', 1),
          'fonte': 'Festividades Cíclicas em Portugal (E. Veiga de Oliveira): factos resumidos pelo De Caminho',
          'c': [[c, slug(c) if slug(c) in terras else ''] for c in concs],
          't': [[t['id'], t['nome'], t['icone'], t['quando'], t['quando_txt'], t['texto']] for t in d['tradicoes']],
          'f': [[ti[f['tradicao']], f['cap'], f['paginas'], f['texto'],
                 [[x['terra'], ci[x['concelho']], x['lat'], x['lon']] for x in f['terras']]] for f in d['factos']],
          'a': {str(ti[t]): {str(ci[c]): [ei[i] for i in v] for c, v in cs.items()} for t, cs in d.get('ainda', {}).items() if t in ti},
          'e': [[ev[i]['nome'], ev[i].get('quando', ''), (ev[i].get('datas') or [''])[0], ev[i].get('lat'), ev[i].get('lon'),
                 ci[ev[i]['concelho']], ev[i].get('terras', [])] for i in eids]}
    (raiz / 'tradicoes.js').write_text('// Tradições do ano (factos escritos pelo De Caminho a partir de «Festividades Cíclicas em Portugal», '
                                       'E. Veiga de Oliveira). Gerado por ferramentas/tradicoes_site.py: não editar à mão.\n'
                                       'const TRAD = ' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    n = 0
    for c in concs:
        p = raiz / 'terras' / slug(c) / 'index.html'
        if not p.exists(): continue
        s = p.read_text(encoding='utf-8')
        b = bloco_terra(c, d)
        if not b: continue
        if '<!--tradicoes-->' in s:
            s2 = re.sub(r'<!--tradicoes-->.*?<!--/tradicoes-->', lambda m: b, s, flags=re.S)
        elif '<!--/datas-->' in s:
            s2 = s.replace('<!--/datas-->', '<!--/datas-->\n' + b, 1)
        else:
            for marca in ('<div class="card" id="semlugar">', '<h3>Para começar</h3>', '<h3>'):
                if marca in s:
                    s2 = s.replace(marca, b + '\n' + marca, 1); break
            else:
                continue
        if s2 != s:
            p.write_text(s2, encoding='utf-8'); n += 1
    print(len(d['factos']), 'factos,', len(d['tradicoes']), 'tradições,', len(eids), 'festas atuais;', n,
          'páginas de terras atualizadas; tradicoes.js', len((raiz / 'tradicoes.js').read_bytes()) // 1024, 'KB')


if __name__ == '__main__':
    main()
