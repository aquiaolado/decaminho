# Cronologia da História de Portugal (laboratório)

Página escondida para trabalho: não está ligada no site, leva `noindex, nofollow` e não entra no sitemap. Não tirar o `noindex` no lançamento.

- `eventos.tsv`, `add*.tsv`: os momentos (época, data, ano para ordenar, título, texto escrito de raiz, desenho, fontes).
- Fontes: D = *História de Portugal em Datas* (coord. A. Simões Rodrigues), W = Wikipedia *Timeline of Portuguese history*, P = Pequenas Historietas (sem autor, só para cruzar), G = obras gerais.
- `build2.py` junta tudo em `ev.json` (precisa do texto do livro em /tmp/hd.txt para as páginas); `tpl2.html` + `datablock.js` dão a página.
- Os textos são próprios: nunca copiar entradas das cronologias de origem.
