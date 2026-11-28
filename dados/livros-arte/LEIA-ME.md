# Livros de arte e índice de locais nos livros

Dados gerados por script a partir dos livros digitalizados do Paulo (texto privado, fica só no PC).
Aqui só há termos, números de página e contagens — nenhuma frase dos livros.

Scripts (no PC, `Desktop\livros-texto\ferramentas`): `livros_arte.py` (passos 1, 2, 4) e
`indice_locais.py` (passo 5; volta a correr quando chegarem livros novos), com `livros_paginas.py` e `locais_comum.py`.
Lista de locais: `comum/lugares_patrimonio.json` do asfeiras (ramo `fonte`, versão de 25/11/2026, 18 213 locais).

Livros de arte: `historia-arte-portuguesa-1/2/3` (HAP), `serrao-historia-arte-portugal`, `pedro-dias-manuelino`.

| Ficheiro | Conteúdo |
|---|---|
| glossario-termos.csv | entradas do glossário (só a HAP vol. 3 tem, pp. ~650–657), com ocorrências e n.º de páginas no texto dos 5 livros |
| vocabulario-texto.csv | termos (1–3 palavras) ≥5× mais frequentes nos livros de arte do que em livros de história geral (Mattoso 1–4, Oliveira Marques 1–2, Rui Ramos), ≥8 ocorrências, em ≥2 livros; uma página de exemplo por livro |
| estilos-por-local.csv | cada página dos 5 livros onde aparece um local, com a contagem das palavras de estilo nessa página e nas vizinhas (±1) |
| ocorrencias-por-local.csv | por local: n.º de páginas e lista livro:página |
| indice-locais-livros.csv | todos os livros: id_local, livro, página |
| resumo-por-livro.csv | por livro: n.º de páginas e de locais encontrados |
| termos-por-livro.csv | ocorrências dos termos do glossário e do vocabulário em cada livro |

## Páginas
- `123` página impressa; `≈123` estimada a partir das vizinhas; `123-124` foto com duas páginas;
  `pdf12` página do PDF (sem número impresso); `f37` n.º da foto (sem página); `s12` bloco de ~3000 caracteres (livros sem marcas de página).
- Na HAP (fotos) o número vem do OCR e é confirmado com as fotos vizinhas; pode haver erros pontuais.

## Regras dos locais
- Comparação sem acentos e sem maiúsculas; variantes: nome, nome antes de «,»/«(», nomes antigos, «Igreja Matriz de X» → «Igreja de X».
- Nomes genéricos (só tipo + santo, p. ex. «Capela de São Sebastião») ou com números («Anta 3») só contam se o concelho ou a freguesia aparecer na mesma página.
- Nomes de uma só palavra curta ou corrente («Serra», «Paço 4») e nomes iguais ao do concelho/freguesia são ignorados.
- Locais com o mesmo nome (p. ex. várias «Igreja de Santa Maria») podem receber a mesma página.

## estilos-janela-por-local.csv (passo 6)
Igual a estilos-por-local, mas só conta numa janela de ±300 caracteres à volta de cada ocorrência do nome (janelas sobrepostas juntam-se).
Colunas `sec_I`…`sec_XXI`: «século/séc. + numeral romano» (também «séculos XV e XVI») e anos 1000–1999 agrupados por século.
«romano» não conta dentro de «românico» nem com maiúscula a meio da frase (nome de pessoa). Script: `estilos_janela.py`.

## factos-arte.tsv (passo 7)
Factos escritos por leitura (palavras nossas, nunca frases dos livros) para os 1 291 locais de ocorrencias-por-local.csv,
a partir de até 5 trechos curtos (±400 caracteres) por local, comparados com a história do site (comum/historias_monumento.json).
Colunas: `id_local`, `tipo` (F facto, 8–60 palavras, máx. 2 por local; E estilos «estilo: parte»; X sem facto útil, com o motivo), `fonte` (obra e página), `texto`.
Verificado por script (`factos_lotes.py verificar`): nenhuma sequência de 7 palavras igual aos trechos, tamanho, anos presentes nos trechos.
Os trechos de leitura ficam só no PC (dados-indice/lotes).
