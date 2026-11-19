#!/usr/bin/env python3
"""Correções dos desenhos dos monumentos enviadas por quem está no local (19 nov 2026).

No site, o cartão «O desenho deste monumento» tem o botão «Está diferente?»: a pessoa põe o desenho igual ao que vê e
envia um email para estamos@decaminho.pt com uma linha para o computador:  DESENHO Q123456 igr.t1.ftri.apl.jan.cal
Quem recebe fotografias da fachada (página Fotografar, «A minha visita») escreve a mesma linha a olhar para a foto.

Este script lê os emails (ficheiros .eml ou .txt, ou texto colado) e junta as linhas a dados/desenhos-correcoes.csv
(a última de cada monumento vale), depois aplica tudo ao desenhos.js. O desenhos_monumentos.py também aplica este CSV,
por isso as correções não se perdem quando os desenhos são gerados de novo.

Correr:  python3 ferramentas/desenhos_correcoes.py emails/*.eml     (ou sem argumentos: lê o texto colado no terminal)
         python3 ferramentas/desenhos_correcoes.py --aplicar        (só volta a aplicar o CSV ao desenhos.js)
Depois:  python3 ferramentas/versao_locais.py
"""
import csv, datetime, email, json, pathlib, re, sys
from email import policy

raiz = pathlib.Path(__file__).resolve().parent.parent
CSV = raiz / 'dados' / 'desenhos-correcoes.csv'
# os códigos que o monumento.js sabe desenhar (Desenho.VALIDOS)
VALIDOS = {'igr', 'cap', 't1', 't2', 'sin', 'ftri', 'fcur', 'apl', 'aogi', 'ocu', 'ros', 'cal', 'gra',
           'arq', 'gal', 'n3', 'pin', 'pil', 'nic', 'jan', 'azu', 'te', 'rom', 'got', 'man', 'ren', 'bar', 'foto'}
LINHA = re.compile(r'DESENHO\s+(Q\d+)\s+([a-z0-9.]+)')


def texto(p):
    b = p.read_bytes()
    if p.suffix.lower() == '.eml':
        m = email.message_from_bytes(b, policy=policy.default)
        corpo = m.get_body(preferencelist=('plain', 'html'))
        return (m.get('date') or ''), (corpo.get_content() if corpo else '')
    return '', b.decode('utf-8', 'replace')


def ler_csv():
    if not CSV.exists():
        return {}
    with CSV.open(encoding='utf-8', newline='') as f:
        return {r['qid']: r for r in csv.DictReader(f)}


def limpo(cod):
    c = [k for k in cod.split('.') if k in VALIDOS]
    if not ({'igr', 'cap'} & set(c)):
        return None
    return '.'.join(dict.fromkeys(c))


def aplicar(desenhos, corr):
    for q, r in corr.items():
        desenhos[q] = r['codigo'] + '.foto'  # «foto»: o site diz que foi corrigido por quem lá esteve
    return desenhos


def escrever_js(corr):
    js = raiz / 'desenhos.js'
    s = js.read_text(encoding='utf-8')
    cab, corpo = s.split('const DESENHOS = ', 1)
    d = aplicar(json.loads(corpo.rstrip().rstrip(';')), corr)
    js.write_text(cab + 'const DESENHOS = ' + json.dumps(dict(sorted(d.items())), ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    return len(d)


def main():
    corr = ler_csv()
    if '--aplicar' not in sys.argv:
        fontes = [(p.name, *texto(p)) for p in map(pathlib.Path, sys.argv[1:])] or [('colado', '', sys.stdin.read())]
        novas = 0
        for nome, data, t in fontes:
            for q, cod in LINHA.findall(t):
                c = limpo(cod)
                if not c:
                    print('  ignorada (códigos inválidos):', q, cod)
                    continue
                corr[q] = {'qid': q, 'codigo': c, 'fonte': nome, 'data': data or datetime.date.today().isoformat()}
                novas += 1
        CSV.parent.mkdir(exist_ok=True)
        with CSV.open('w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['qid', 'codigo', 'fonte', 'data'])
            w.writeheader()
            w.writerows(sorted(corr.values(), key=lambda r: r['qid']))
        print(f'{novas} correções lidas; {len(corr)} no total em {CSV.relative_to(raiz)}')
    n = escrever_js(corr)
    print(f'desenhos.js: {n} monumentos com desenho ({len(corr)} corrigidos por quem lá esteve)')


if __name__ == '__main__':
    main()
