#!/usr/bin/env python3
"""«A casa desta terra» (28 nov 2026, programa 4 do plano dos livros novos): a arquitetura popular de cada região,
a partir do Inquérito à Arquitectura Popular em Portugal (textos escritos de raiz; base comum asfeiras comum/casa_regional.json).

Correr:  python3 ferramentas/casa_site.py ../asfeiras
  1. copia comum/casa_regional.json para dados/montras/casa.json (o montras_site.py lê-o);
  2. põe ou atualiza o cartão «A casa desta terra» nas páginas terras/<concelho>/ (entre <!--casa--> e <!--/casa-->).
Nas fichas dos locais o mesmo texto aparece pela família «casa» de comum/notas_genericas.json (genericas_site.py).
Depois: python3 ferramentas/versao_locais.py
"""
import html, json, pathlib, re, shutil, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
COPIA = raiz / 'dados' / 'montras' / 'casa.json'


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'


def bloco_terra(conc, d, pre='../../'):
    """Cartão «A casa desta terra» para a página do concelho (usado aqui e no montras_site.py)."""
    if conc.endswith(('Açores)', 'Madeira)', ' (Açores', 'acores', 'madeira')): return ''
    conc = re.sub(r' \((Algarve|Faro)\)$', '', conc)
    cs = sorted([c for c in d['casas'] if conc in c['concelhos']], key=lambda c: -len(c['concelhos']))  # a região principal primeiro
    if not cs: return ''
    e = lambda s: html.escape(str(s), quote=False)
    partes = []
    for i, c in enumerate(cs):
        ex = ''.join(f'<li>{e(x)}</li>' for x in c.get('exemplos', []))
        partes.append((f'<p style="margin:8px 0 4px"><b>{e(c["nome"])}</b></p>') +
                      f'<p style="margin:0 0 6px">{e(c["texto"])}</p>' +
                      f'<p class="note" style="margin:0 0 6px">Materiais: {e(", ".join(c["materiais"]))}.</p>' +
                      (f'<p class="note" style="margin:0">O que o Inquérito estudou nesta região:</p><ul class="ml">{ex}</ul>' if ex else ''))
    return (f'<!--casa--><div class="card mt"><b>A casa desta terra</b>{"".join(partes)}'
            f'<p class="note" style="margin:8px 0 0">Resumo do De Caminho a partir do Inquérito à Arquitectura Popular em Portugal '
            f'(arquitetos, anos 1950). <a href="{pre}palavras/">Palavras do caminho</a>.</p></div><!--/casa-->')


def main():
    asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras')
    origem = asf / 'comum' / 'casa_regional.json'
    COPIA.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, COPIA)
    d = json.loads(origem.read_text(encoding='utf-8'))
    concs = sorted({c for x in d['casas'] for c in x['concelhos']})
    n = 0
    for c in concs:
        p = raiz / 'terras' / ({'Lagoa': 'lagoa-algarve'}.get(c) or slug(c)) / 'index.html'
        if not p.exists(): continue
        s = p.read_text(encoding='utf-8')
        b = bloco_terra(c, d)
        if '<!--casa-->' in s:
            s2 = re.sub(r'<!--casa-->.*?<!--/casa-->', lambda m: b, s, flags=re.S)
        else:
            for marca in ('<!--/tradicoes-->', '<!--/datas-->'):
                if marca in s:
                    s2 = s.replace(marca, marca + '\n' + b, 1); break
            else:
                for marca in ('<div class="card" id="semlugar">', '<h3>Para começar</h3>', '<h3>'):
                    if marca in s:
                        s2 = s.replace(marca, b + '\n' + marca, 1); break
                else:
                    continue
        if s2 != s:
            p.write_text(s2, encoding='utf-8'); n += 1
    print(len(d['casas']), 'regiões,', len(concs), 'concelhos;', n, 'páginas de terras atualizadas')


if __name__ == '__main__':
    main()
