#!/usr/bin/env python3
"""«Quem viveu aqui» e «Aqui aconteceu» nas páginas das terras (28 nov 2026, programa 6 do plano dos livros novos).

Base comum: asfeiras comum/quem_viveu.json (escrita por docs/decaminho/quem-viveu/escrever_quem_viveu.py): figuras que os livros
de história citam, com terra de nascimento e de morte da Wikidata, e acontecimentos dos livros e da Wikidata.

Correr:  python3 ferramentas/quem_viveu_site.py ../asfeiras
  1. escreve dados/montras/quem_viveu.json (por concelho; o montras_site.py lê-o);
  2. põe ou atualiza os cartões nas páginas terras/<concelho>/ (entre <!--quemviveu--> e <!--/quemviveu-->).
No mapa e na viagem as mesmas pessoas e acontecimentos entram pelas «Histórias à volta» (historias_site.py).
Depois: python3 ferramentas/historias_site.py ../asfeiras/comum/historias_lugar.json e python3 ferramentas/versao_locais.py
"""
import html, json, pathlib, re, sys, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
COPIA = raiz / 'dados' / 'montras' / 'quem_viveu.json'
MOSTRA = 12  # pessoas à vista; as outras ficam em «Ver mais»
LIMITE = 150  # nas cidades grandes (Lisboa, Porto) não se põem todas na página


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'


def bloco_terra(conc, d, pre='../../'):
    """Cartões «Quem nasceu em …», «Quem morreu em …» e «Aqui aconteceu» para a página do concelho."""
    x = d.get('c', {}).get(conc)
    if not x: return ''
    e = lambda s: html.escape(str(s), quote=False)
    li = lambda p: f'<li><b>{e(p[0])}</b> ({e(p[1])}){" · " + e(p[3]) if p[3] else ""}. {e(p[2])}</li>'
    o = ['<!--quemviveu-->']
    for chave, titulo in (('n', f'Quem nasceu em {conc}'), ('m', f'Quem morreu em {conc}')):
        L = x.get(chave) or []
        if not L: continue
        vis = ''.join(li(p) for p in L[:MOSTRA])
        resto = ''.join(li(p) for p in L[MOSTRA:LIMITE])
        fora = f'<p class="note">E mais {len(L) - LIMITE}, menos conhecidas.</p>' if len(L) > LIMITE else ''
        mais = (f'<details><summary class="note">Ver mais {min(len(L), LIMITE) - MOSTRA}</summary><ul class="ml">{resto}</ul>{fora}</details>' if resto else '')
        o.append(f'<div class="card mt"><b>{e(titulo)}</b><p class="note" style="margin:4px 0 6px">Figuras de que falam os livros de história, '
                 f'das mais conhecidas para as menos.</p><ul class="ml">{vis}</ul>{mais}</div>')
    A = x.get('a') or []
    if A:
        itens = ''.join(f'<li><b>{e(a[0])}</b> ({e(a[1])}). {e(a[2])}</li>' for a in A)
        o.append(f'<div class="card mt"><b>Aqui aconteceu</b><ul class="ml">{itens}</ul></div>')
    o.append(f'<p class="note" style="margin:6px 0 0">Textos do De Caminho a partir dos livros de história e da Wikidata (terras e datas). '
             f'Na viagem, estas histórias contam-se quando passas perto.</p><!--/quemviveu-->')
    return '\n'.join(o) if len(o) > 2 else ''


def compactar(q, historias):
    """Por concelho: [nome, anos, quem, lugar] de quem nasceu e de quem morreu (noutro concelho), e os acontecimentos."""
    c = {}
    for p in q['pessoas']:  # já vêm das mais conhecidas para as menos
        n = p['nasc']
        lugar = n['lugar'] if norm(n['lugar']) != norm(n['concelho']) else ''
        c.setdefault(n['concelho'], {}).setdefault('n', []).append([p['nome'], p['anos'], p['quem'], lugar])
        m = p.get('morte')
        if m and m['concelho'] != n['concelho']:
            lm = m['lugar'] if norm(m['lugar']) != norm(m['concelho']) else ''
            c.setdefault(m['concelho'], {}).setdefault('m', []).append([p['nome'], p['anos'], p['quem'], lm])
    acs = [[a['titulo'], a['ano'], a['texto'], a['concelho']] for a in q['acontecimentos']]
    for a in sorted(acs, key=lambda a: a[1]):
        c.setdefault(a[3], {}).setdefault('a', []).append([a[0], a[1], a[2]])
    return {'v': q.get('data'), 'c': c}


def main():
    asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras')
    q = json.loads((asf / 'comum' / 'quem_viveu.json').read_text(encoding='utf-8'))
    d = compactar(q, None)
    COPIA.parent.mkdir(parents=True, exist_ok=True)
    COPIA.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    n = 0
    for conc in sorted(d['c']):
        p = raiz / 'terras' / ({'Lagoa': 'lagoa-algarve'}.get(conc) or slug(conc)) / 'index.html'
        if not p.exists(): continue
        s = p.read_text(encoding='utf-8')
        b = bloco_terra(conc, d)
        if '<!--quemviveu-->' in s:
            s2 = re.sub(r'<!--quemviveu-->.*?<!--/quemviveu-->', lambda m: b, s, flags=re.S)
        else:
            for marca in ('<!--/datas-->', '<!--/tradicoes-->', '<!--/casa-->'):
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
    print(len(q['pessoas']), 'pessoas,', len(q['acontecimentos']), 'acontecimentos,', len(d['c']), 'concelhos;', n, 'páginas de terras atualizadas')


if __name__ == '__main__':
    main()
