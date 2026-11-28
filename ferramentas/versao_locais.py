#!/usr/bin/env python3
"""Atualiza a versão do locais.js no index.html e no sw.js (6 nov 2026).

O locais.js fica guardado no telemóvel (cache do browser e do sw.js) e só é descarregado de novo quando
a versão muda. Correr sempre que o locais.js mudar:  python3 ferramentas/versao_locais.py
"""
import hashlib, pathlib, re

raiz = pathlib.Path(__file__).resolve().parent.parent
for js in ('oficiais', 'locais', 'lendas', 'notas', 'extras', 'porque', 'genericas', 'ruas', 'historias', 'series', 'artigos', 'contos', 'pedagogicos', 'epocas', 'colecoes', 'palavras', 'produtos', 'saber', 'chao', 'jogo', 'esqcor', 'formas', 'icones', 'desenhos', 'monumento', 'ler', 'visita', 'voz', 'mais', 'antes', 'acesso', 'companhia', 'saidas', 'sair', 'concelhos', 'freguesias', 'hora', 'carregadores', 'carregar', 'estilos', 'postal', 'paragens', 'anos', 'meu', 'agora', 'radio', 'sabado', 'factos', 'vidafe', 'comoera', 'comoera-leve', 'comoera-ui', 'contexto', 'paisagem', 'roteiro', 'segue', 'ouvir', 'parati', 'datas', 'tradicoes'):  # tradicoes.js desde 28 nov 2026 (Tradições do ano)  # datas.js desde 26 nov 2026 (Neste dia)  # parati.js desde 24 nov 2026 («Para ti»)  # contexto.js desde 23 nov 2026 (A terra por onde passas)  # meu.js desde 18 nov 2026 (O meu caminho)
     # estilos, postal, paragens e anos desde 17 nov 2026 (lote 3 das ideias)
     # saidas.js e sair.js desde 17 nov 2026 («Sair na próxima»)
    #  # companhia.js desde 17 nov 2026 (companhia de viagem)
     # mais.js, antes.js e acesso.js desde 17 nov 2026 (ideias de outros sites)  # visita.js e voz.js versionados desde 17 nov 2026 (cache do navegador servia a versão velha)  # ler.js desde 17 nov 2026 («Ler um monumento»)  # chao.js desde 16 nov 2026 («O chão que pisas»)  # saber.js desde 16 nov 2026 («Para saber mais»)  # produtos.js desde 16 nov 2026 (doçaria e produtos da terra)  # palavras.js desde 16 nov 2026 (Palavras do caminho)  # colecoes.js desde 16 nov 2026 (passaporte/)  # epocas.js desde 16 nov 2026 («Aqui ainda é…»)  # artigos.js desde 15 nov 2026  # series.js desde 15 nov 2026 (séries e kit da vila)  # historias.js desde 15 nov 2026  # ruas.js desde 15 nov 2026  # genericas.js desde 15 nov 2026 (notas genéricas)  # porque.js desde 14 nov 2026  # extras.js (camada 2 do OSM) desde 13 nov 2026  # lendas.js desde 12 nov 2026, notas.js desde 13 nov (ferramentas/*_site.py)
    if not (raiz / (js + '.js')).exists():
        continue
    v = hashlib.sha1((raiz / (js + '.js')).read_bytes()).hexdigest()[:10]
    for nome in ('index.html', 'sw.js', 'passaporte/index.html', 'palavras/index.html', 'ler/index.html', 'fotografar/index.html', 'dia/index.html', 'descobrir/index.html', 'descobrir/descobrir.js', 'carregar.js', 'raizes/index.html', 'estilos/index.html', 'ano/index.html', 'meu/index.html', 'missoes/index.html', 'guia/index.html', 'cuidar/index.html', 'calendario/index.html', 'visitas/index.html', 'percurso/index.html', 'comoera/index.html', 'ler.js', 'neste-dia/index.html', 'consegues/index.html', 'tradicoes/index.html'):  # consegues/ desde 26 nov 2026; tradicoes/ desde 28 nov 2026
        f = raiz / nome
        if not f.exists():
            continue
        s = f.read_text(encoding='utf-8')
        s2 = re.sub(js + r'\.js\?v=[0-9a-z]+', js + '.js?v=' + v, s)
        if s2 != s:
            f.write_text(s2, encoding='utf-8')
    print(js + '.js versão', v)

# 27 nov 2026: um só h1 por página (o nome da página, não o logótipo). Ver ferramentas/titulos_site.py.
import runpy
runpy.run_path(str(raiz / 'ferramentas' / 'titulos_site.py'), run_name='__main__')
