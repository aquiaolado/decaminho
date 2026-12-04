# Extração do Großer Ploetz → pl.tsv

Fonte: `C:/Users/aquia/Desktop/Sites/livros-texto/ploetz-grosse/paginas/NNNN.txt` (OCR alemão, um ficheiro por página do PDF; a 1.ª linha costuma ter o nº impresso da página e o título da secção).
Destino: `C:/Users/aquia/Desktop/Sites/_wt-pl/laboratorio/cronologia/dados/hc/pl.tsv` (ramo `claude/pl-extracao`).

## Formato (igual a hc1.tsv), 7 colunas separadas por TAB, sem cabeçalho
1. ano (número; negativo para a.C., ex. -490; para intervalos, o ano inicial)
2. título curto em português (3–6 palavras)
3. texto em português europeu, escrito de raiz (não tradução literal), 1 frase, ≤ 220 caracteres, com o essencial: quem, o quê, onde
4. região: `E` (Europa, incluindo Portugal) ou `M` (resto do mundo)
5. página: o nº impresso da página (1.ª linha do ficheiro); se ilegível, nº do ficheiro menos 26
6. palavras-chave em português separadas por `; ` (2–5)
7. `?` se o ano foi deduzido do contexto (não está explícito na entrada); vazio caso contrário

Exemplo:
`1285	Paz de Kalmar	A Hansa obrigou a Noruega, na Paz de Kalmar, a confirmar os seus privilégios, passando a dominar o comércio norueguês.	E	548	Hansa; Noruega; comércio	`

## Regras
- Lê TODAS as páginas por inteiro (não filtres com grep): o objetivo é extrair todas as entradas.
- Uma linha por entrada datada (ano/intervalo na margem ou data explícita no texto). Não inventes factos; usa só o que a página diz.
- Ignora listas de governantes (tabelas «Herrscher»), bibliografia, índice, quadros sem eventos e a pré-história geológica sem datas em anos.
- Sem TABs nem quebras de linha dentro dos campos. UTF-8.
- Acrescenta (append) ao fim de pl.tsv; não reescrevas linhas já existentes.
- No fim: `git -C C:/Users/aquia/Desktop/Sites/_wt-pl add laboratorio/cronologia/dados/hc/pl.tsv`, commit «Cronologia: Ploetz págs. X–Y (pl.tsv, +N linhas)» com a linha final `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, e `git push -u origin claude/pl-extracao` (repete até 4 vezes se falhar a rede).
- Resposta final ao coordenador: só uma linha «págs X–Y: +N linhas, commit ok/falhou».

## Estado
- Partes de 50 ficheiros, uma de cada vez (subagente Sonnet). Feito: ficheiros 0027–1476 (15591 linhas). Próxima: 1477–1526. Fim do texto: 1647 (a partir de 1648 é índice).
