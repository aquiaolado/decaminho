#!/usr/bin/env python3
"""Lançamento suave do De Caminho (preparado a 14 nov 2026; lista em docs/decaminho/lancamento-suave.md no repositório da base comum).

    python3 ferramentas/lancamento.py              só verifica: diz o que está pronto e o que ainda esconde o site
    python3 ferramentas/lancamento.py --publicar   abre o site ao Google (SÓ quando o Paulo pedir)

O --publicar faz tudo de uma vez:
  1. gera de novo as páginas de terras e locais sem noindex (paginas_site.py --publico) e o sitemap.xml;
  2. tira o noindex do index.html e das páginas fixas (sobre, contacto, contribuir, privacidade); a 404 fica com noindex;
  3. troca o robots.txt (Disallow: /) pelo público, com o endereço do sitemap;
  4. troca o aviso «versão de pré-visualização» da página Sobre.
Depois: git add -A, commit, PR, juntar; no Search Console (gratuito) enviar https://decaminho.pt/sitemap.xml.
Para voltar atrás: reverter o commit (o robots.txt fechado volta a esconder o site).
"""
import pathlib, re, subprocess, sys

raiz = pathlib.Path(__file__).resolve().parent.parent
NOINDEX = '<meta name="robots" content="noindex">\n'
FIXAS = ['index.html', 'sobre/index.html', 'contacto/index.html', 'contribuir/index.html', 'privacidade/index.html', 'biblioteca/index.html']
ROBOTS_FECHADO = 'User-agent: *\nDisallow: /\n'
ROBOTS_PUBLICO = '''User-agent: *
Allow: /
Disallow: /contar.php
Disallow: /contagem/

Sitemap: https://decaminho.pt/sitemap.xml
'''
AVISO_ANTES = re.compile(r'<p><b>Ainda em construção\.</b> Esta é uma versão de pré-visualização:')
AVISO_DEPOIS = '<p><b>Acabado de abrir.</b> O De Caminho continua a crescer:'


def ler(p):
    return (raiz / p).read_text(encoding='utf-8')


def verificar():
    falta = []
    robots = ler('robots.txt')
    print('robots.txt:', 'PÚBLICO' if 'Allow: /' in robots else 'fechado (Disallow: /)')
    for p in FIXAS:
        print(f'  {p}:', 'noindex' if NOINDEX in ler(p) else 'público')
    geradas = list(raiz.glob('terras/*/index.html')) + list(raiz.glob('locais/*/index.html'))
    com = sum(1 for f in geradas if NOINDEX in f.read_text(encoding='utf-8'))
    print(f'Páginas geradas: {len(geradas)}, com noindex: {com}')
    urls = re.findall(r'<loc>(.*?)</loc>', ler('sitemap.xml'))
    sem = [u for u in urls if not (raiz / u.replace('https://decaminho.pt/', '') / 'index.html').exists() and u != 'https://decaminho.pt/']
    print(f'sitemap.xml: {len(urls)} endereços, {len(sem)} sem página')
    if sem: falta.append('endereços do sitemap sem página')
    print('Aviso de pré-visualização na página Sobre:', 'sim' if AVISO_ANTES.search(ler('sobre/index.html')) else 'não')
    for f in ['404.html', 'marca/partilha.png', '.htaccess']:
        if not (raiz / f).exists(): falta.append(f)
    if 'ErrorDocument 404 /404.html' not in ler('.htaccess'): falta.append('ErrorDocument no .htaccess')
    idx, sw = ler('index.html'), ler('sw.js')
    for js in ('locais', 'lendas', 'notas', 'extras'):
        a = re.findall(js + r'\.js\?v=([0-9a-z]+)', idx); b = re.findall(js + r'\.js\?v=([0-9a-z]+)', sw)
        if not a or set(a) != set(b): falta.append(f'versão do {js}.js diferente no index.html e no sw.js (correr versao_locais.py)')
    print('Falta:', '; '.join(falta) if falta else 'nada, pronto para --publicar quando o Paulo pedir')
    return not falta


def publicar():
    if not verificar():
        sys.exit('Corrigir primeiro o que falta.')
    subprocess.run([sys.executable, str(raiz / 'ferramentas/paginas_site.py'), '--publico'], check=True, cwd=raiz)
    for p in FIXAS:
        f = raiz / p
        f.write_text(f.read_text(encoding='utf-8').replace(NOINDEX, ''), encoding='utf-8')
    (raiz / 'robots.txt').write_text(ROBOTS_PUBLICO, encoding='utf-8')
    f = raiz / 'sobre/index.html'
    f.write_text(AVISO_ANTES.sub(AVISO_DEPOIS, f.read_text(encoding='utf-8')), encoding='utf-8')
    print('\nFeito. Estado agora:')
    verificar()


if __name__ == '__main__':
    publicar() if '--publicar' in sys.argv else verificar()
