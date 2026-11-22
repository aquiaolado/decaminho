#!/usr/bin/env python3
"""Gera o vidafe.js do site: textos «Como se vivia» e «Fé e devoção» (22 nov 2026, pedido do Paulo).

Cada texto foi escrito de raiz a partir de factos da História da Vida Privada em Portugal (vols. 1–4), da História
Religiosa de Portugal (vols. 1–3) e do Dicionário de História Religiosa de Portugal (vols. 1–4). Não são um por local:
cada um serve um tipo de local (o mesmo tipo do «Para perceber»), e alguns só os locais cujo nome, concelho ou época
casam com ele (a ordem religiosa pelo nome do convento, as ordens militares pelo concelho, a época pelo ano da Wikidata).
Ao contrário do «Para perceber», entram também nos locais que já têm história: falam de outra coisa.

Atribuição: para cada local e cada cartão (v = Como se vivia, f = Fé e devoção), entre os textos elegíveis, primeiro os
ligados ao nome ou ao concelho, depois o menos usado pelos vizinhos do mesmo tipo até 25 km.

Correr: python3 ferramentas/vidafe_site.py ../asfeiras/comum/vidafe.json [--contar]
e depois python3 ferramentas/versao_locais.py
"""
import hashlib, json, sys
from collections import Counter, defaultdict
from genericas_site import detetar, norm
from pedagogicos_familias import familia
from pedagogicos_site import ler_js, sitio, km, raiz, RAIO
import re

EPOCAS = ('antes-1100', 'medieval', 'moderna', 'sec-xix', 'sec-xx-1', 'democracia')


def epoca(a):
    if a is None: return '?'
    a = a[0] if isinstance(a, list) else a
    for lim, e in ((1100, 'antes-1100'), (1500, 'medieval'), (1800, 'moderna'), (1910, 'sec-xix'), (1974, 'sec-xx-1')):
        if a < lim: return e
    return 'democracia'


def elegivel(c, m):
    """0 = ligado ao nome, 1 = geral ou ligado ao concelho, None = não serve. «nomef» filtra pelo nome sem dar prioridade."""
    if 'tipo' in c and not re.search(c['tipo'], m['t']): return None
    if 'nomef' in c and not re.search(c['nomef'], m['nn']): return None
    if 'epoca' in c and not re.fullmatch(c['epoca'], m['ep']): return None
    if 'nome' in c or 'conc' in c:
        if 'nome' in c and re.search(c['nome'], m['nn']): return 0
        if 'conc' in c and re.fullmatch(c['conc'], m['nc']): return 1
        return None
    return 1


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: raise SystemExit(__doc__)
    T = json.load(open(args[0], encoding='utf-8'))['textos']
    G = ler_js('genericas.js')
    G['n'] = [n for n in G['n'] if n[1] == 'tipo']
    PQ = ler_js('porque.js').get('q', {})
    A = ler_js('anos.js', 'ANOS')['a']
    d = ler_js('locais.js')['d']
    regra_nome = {n[0]: [re.compile(x) for x in n[6].get('nome', [])] for n in G['n']}
    por_tipo = defaultdict(list)
    for i, a in enumerate(T):
        for t in a['tipos']: por_tipo[t].append(i)
    qids = Counter(r[8] for r in d if len(r) > 8 and r[8])
    locais = []
    for r in d:
        r = list(r) + [''] * 22
        m = dict(nome=r[0], lat=r[1], lon=r[2], tipo=r[3], conc=r[4], classif=r[5], qid=r[8], freg=r[11], alt=r[12])
        g = detetar(G, m, PQ.get(m['qid'], ''))
        t = (g.get('tipo') or [(None, '')])[0][0]
        t = t and t[0]
        nn = norm(m['nome'])
        fam = None
        if not t: t = fam = familia(norm(m['tipo']), nn)
        if not t or t not in por_tipo: continue
        m.update(t=t, nn=nn, nc=norm(m['conc']), ep=epoca(A.get(m['qid'])))
        m['sitio'] = sitio('', m['freg'], m['conc'], '')  # sempre a terra («em Rates», «na Guarda»): os textos dizem «este lugar», «esta freguesia»
        m['chave'] = m['qid'] if m['qid'] and qids[m['qid']] == 1 else m['nome'] + '|' + m['conc']
        locais.append(m)
    locais.sort(key=lambda m: (-m['lat'], m['lon']))
    atrib, usos = {}, Counter()
    for card in ('v', 'f'):
        feitos = defaultdict(list)
        for m in locais:
            eleg = [(e, i) for i in por_tipo[m['t']] if T[i]['card'] == card for e in [elegivel(T[i]['cond'], m)] if e is not None]
            if not eleg: continue
            melhor = min(e for e, i in eleg)
            eleg = [i for e, i in eleg if e == melhor]
            viz = Counter(i for (o, i) in feitos[m['t']] if abs(o['lat'] - m['lat']) < 0.25 and km(o, m) <= RAIO)
            h = lambda i: hashlib.md5((m['chave'] + T[i]['id']).encode()).hexdigest()
            i = min(eleg, key=lambda i: (viz[i], usos[i], h(i)))
            feitos[m['t']].append((m, i)); usos[i] += 1
            a = atrib.setdefault(m['chave'], [-1, -1, m['sitio']])
            a[0 if card == 'v' else 1] = i
    if '--contar' in sys.argv:
        print(len(atrib), 'locais;', sum(1 for a in atrib.values() if a[0] >= 0), 'com «Como se vivia»;',
              sum(1 for a in atrib.values() if a[1] >= 0), 'com «Fé e devoção»')
        for i, a in enumerate(T): print(f"  {a['card']} {a['id']}: {usos[i]}")
        return
    b = [[a['id'], a['card'], a['titulo'], a['texto'], a['fontes']] for a in T]
    js = ('// Textos «Como se vivia» e «Fé e devoção» (22 nov 2026). Gerado por ferramentas/vidafe_site.py a partir de '
          'comum/vidafe.json (asfeiras): não editar à mão. Textos próprios, licença CC BY 4.0, escritos a partir de factos da '
          'História da Vida Privada em Portugal, da História Religiosa de Portugal e do Dicionário de História Religiosa de Portugal.\n'
          '// b: [id, cartão (v/f), título, texto, fontes]; a: chave do local (qid ou nome|concelho) -> [texto v, texto f, «de Rates»] (-1 = nenhum)\n'
          'const VIDAFE = ' + json.dumps({'b': b, 'a': atrib}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (raiz / 'vidafe.js').write_text(js, encoding='utf-8')
    print(len(T), 'textos,', len(atrib), 'locais,', len(js) // 1024, 'KB')


if __name__ == '__main__':
    main()
