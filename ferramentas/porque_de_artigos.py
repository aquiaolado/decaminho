#!/usr/bin/env python3
"""«Porquê parar» a partir dos artigos por local (17 nov 2026).

Para cada local que tem artigo nosso (comum/artigos.json, textos próprios a partir dos livros) e ainda não tem
«porquê parar» (comum/porque_parar.json), faz um resumo de duas ou três frases do próprio artigo: a primeira frase,
a segunda se couber, e uma frase do artigo sobre o que procurar no sítio («procura», «repara», «lá dentro»…), se houver.
Sem rede e sem custo; os factos são os do artigo, já confirmados. Os textos ficam com autor «De Caminho (resumo do artigo)».

    python3 ferramentas/porque_de_artigos.py ../asfeiras/comum/artigos.json ../asfeiras/comum/porque_parar.json [--escrever]

Sem --escrever mostra quantos faria e alguns exemplos. Depois: porque_site.py, versao_locais.py e paginas_site.py.
"""
import json, re, sys, datetime

art_p, pq_p = sys.argv[1], sys.argv[2]
escrever = '--escrever' in sys.argv
A = json.load(open(art_p, encoding='utf-8'))['artigos']
P = json.load(open(pq_p, encoding='utf-8'))
ja = {t['lugar'] for t in P['textos']}

FRASE = re.compile(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÀ«"])')
# só frases que falam diretamente a quem lá está («Repara…», «Procura…», «Entra e olha…»): as outras podem ser de outro sítio
OLHA = re.compile(r'^(?:Se [^,]{3,60}, )?(?:[^.]{0,40}?\b)?(Repara|repara|Procura|procura|Olha|olha|Entra|Sobe|Não percas|Vale a pena)\b')
# frases que dependem da anterior não servem sozinhas
SOLTA = re.compile(r'^(Mas|Daí|Por isso|Também|Ela|Ele|Elas|Eles|Isso|Isto|Assim|Depois|Entretanto|Nessa|Nesse|Desse|Dessa|Essa|Esse|Foi aí|Foi então|Ali|Aí|O mesmo|A mesma)\b')

ABREV = re.compile(r'\b(D|S|Sr|Sra|Sta|Sto|Dr|Pe|Fr|Prof|séc|sécs|N|n|c|Av|St)\.(?=\s)')
def frases(p):
    p = ABREV.sub(lambda m: m.group(1) + '§', p.replace('\n', ' '))  # «D. João» não é fim de frase
    return [f.strip().replace('§', '.') for f in FRASE.split(p) if f.strip()]

def resumo(texto):
    pars = [p for p in texto.split('\n\n') if p.strip()]
    if not pars: return ''
    f1 = frases(pars[0])
    if not f1: return ''
    out = [f1[0]]
    if len(f1) > 1 and (len(out[0]) + len(f1[1]) <= 280 or len(out[0]) < 110 and len(f1[1]) <= 260) and not SOLTA.match(f1[1]):
        out.append(f1[1])
    if not any(OLHA.search(f) for f in out):
        for p in pars:
            for f in frases(p):
                if f in out or SOLTA.match(f) or len(f) > 230: continue
                if OLHA.search(f) and sum(map(len, out)) + len(f) <= 480:
                    out.append(f); break
            else: continue
            break
    t = ' '.join(out)
    if len(t) > 520:  # muito comprido: fica só a primeira frase
        t = out[0]
    return t if 40 <= len(t) <= 520 else ''

novos, vistos = [], set()
hoje = datetime.date.today().isoformat()
for a in A:
    l = a.get('lugar', '')
    if not re.match(r'pat-Q\d+$', l) or l in ja or l in vistos: continue
    t = resumo(a.get('texto', ''))
    if not t: continue
    vistos.add(l)
    novos.append({'lugar': l, 'nome': a.get('nome', ''), 'texto': t, 'estado': 'escrito', 'autor': 'De Caminho (resumo do artigo)', 'data': hoje})

print(len(novos), 'novos «porquê parar» (de', len(A), 'artigos;', len(ja), 'já tinham)')
if not escrever:
    import random; random.seed(int(__import__("os").environ.get("SEMENTE","1")))
    for n in random.sample(novos, min(8, len(novos))): print('-', n['nome'], '::', n['texto'])
else:
    P['textos'].extend(novos)
    json.dump(P, open(pq_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(pq_p, 'a', encoding='utf-8').write('\n')
    print('escrito em', pq_p)
