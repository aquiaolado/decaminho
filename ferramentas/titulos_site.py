#!/usr/bin/env python3
"""Um só título principal (h1) em cada página (27 nov 2026, arrumação antes do teste).

Até aqui o h1 de todas as páginas era o logótipo «De Caminho» e o nome da página era um h2. Para quem usa
leitor de ecrã e para o Google, o h1 deve ser o nome da página. Este script, que pode correr as vezes que for
preciso (não muda o que já está certo):
  - troca <h1>De Caminho</h1> do cabeçalho por <strong class="nm">De Caminho</strong>;
  - o primeiro <h2> dentro de <main> passa a <h1 class="pt"> (o aspeto fica igual: as regras de h2 valem para h1.pt);
  - nos <style> da própria página, cada regra com «h2» ganha a mesma regra para «h1.pt», e «.brand h1» ganha «.brand .nm».
Corre sozinho no fim de ferramentas/versao_locais.py, que já se corre depois de gerar páginas.
Uso: python3 ferramentas/titulos_site.py
"""
import pathlib, re

raiz = pathlib.Path(__file__).resolve().parent.parent
SALTAR = ('lib', 'laboratorio', 'kit', 'ferramentas', 'node_modules', '.git')


def seletores(css):
    def rep(m):
        sels = m.group(1)
        partes = [p for p in sels.split(',')]
        extra = []
        for p in partes:
            if re.search(r'(^|[\s>+~(])h2(?![\w-])', p) and 'h1.pt' not in sels:
                extra.append(re.sub(r'(^|[\s>+~(])h2(?![\w-])', r'\1h1.pt', p).strip())
            if '.brand h1' in p and '.brand .nm' not in sels:
                extra.append(p.replace('.brand h1', '.brand .nm').strip())
        return (sels + (',' + ','.join(extra) if extra else '')) + '{'
    return re.sub(r'([^{}@]+)\{', rep, css)


def pagina(s):
    s2 = s.replace('<h1>De Caminho</h1>', '<strong class="nm">De Caminho</strong>')
    m = re.search(r'<main[^>]*>', s2)
    if m and '<h1 class="pt"' not in s2 and '<h1' not in s2[m.end():]:
        i = s2.find('<h2', m.end())
        fim = s2.find('</main>', m.end())
        if i != -1 and (fim == -1 or i < fim) and s2[i + 3] in ' >':
            j = s2.find('</h2>', i)
            if j != -1:
                abre = s2[i:s2.index('>', i) + 1]
                novo = '<h1' + abre[3:]
                novo = novo.replace('<h1 class="', '<h1 class="pt ', 1) if 'class="' in novo else novo.replace('<h1', '<h1 class="pt"', 1)
                s2 = s2[:i] + novo + s2[i + len(abre):j] + '</h1>' + s2[j + 5:]
    s2 = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + seletores(m.group(2)) + m.group(3), s2, flags=re.S)
    return s2


def main():
    n = 0
    for f in raiz.rglob('*.html'):
        rel = f.relative_to(raiz)
        if rel.parts[0] in SALTAR or rel.name == 'index.html' and len(rel.parts) == 1:
            continue
        s = f.read_text(encoding='utf-8')
        s2 = pagina(s)
        if s2 != s:
            f.write_text(s2, encoding='utf-8'); n += 1
    css = raiz / 'paginas.css'
    c = css.read_text(encoding='utf-8'); c2 = seletores(c)
    if '.brand .nm{display:block' not in c2:
        c2 += '\n.brand .nm{display:block}\n'
    if c2 != c:
        css.write_text(c2, encoding='utf-8')
    print('títulos: páginas mudadas', n)


if __name__ == '__main__':
    main()
