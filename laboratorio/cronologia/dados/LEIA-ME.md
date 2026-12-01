# Cronologia da História de Portugal (laboratório)

Página escondida para trabalho: não está ligada no site, leva `noindex, nofollow` e não entra no sitemap. Não tirar o `noindex` no lançamento.

- `eventos.tsv`, `add*.tsv`: os momentos (época, data, ano para ordenar, título, texto escrito de raiz, desenho, fontes).
- Fontes: D = *História de Portugal em Datas* (coord. A. Simões Rodrigues), W = Wikipedia *Timeline of Portuguese history*, P = Pequenas Historietas (sem autor, só para cruzar), G = obras gerais.
- (Histórico) `build2.py` juntava tudo em `ev.json` (precisa do texto do livro em /tmp/hd.txt para as páginas); `tpl2.html` + `datablock.js` dão a página.
- Os textos são próprios: nunca copiar entradas das cronologias de origem.

## Desde 26/11/2026: `cronologia.tsv` é a fonte única

- `cronologia.tsv` tem todos os momentos (os de `eventos.tsv` e `add*.tsv`, que ficam só como histórico). Colunas: `id`, `epoca`, `data`, `ano`, `titulo`, `texto`, `desenho`, `essencial`, `cronologias` (D, W, P, G), `pag_em_datas`, `livros`, `nota`.
- Para publicar: editar `cronologia.tsv` e correr `python build3.py` nesta pasta. Reescreve só a linha `const ev=…;` de `../index.html`.
- `livros`: páginas das histórias de Portugal onde o momento e a data foram confirmados, separadas por `;`. Chaves: `M1`…`M8` = Mattoso (dir.), *História de Portugal*, vol. I–VIII; `20A` = *Portugal – 20 Anos de Democracia*; `RR` = Rui Ramos (coord.); `OM1`/`OM2` = Oliveira Marques, vol. I/II; `HG` = *História Global de Portugal* (edição digital sem páginas: cita-se a entrada, pela data que a encabeça); `TG` = Tengarrinha (org.); `DE` = *Dicionário Enciclopédico da História de Portugal*, vol. II (o único que temos; tem uma cronologia nas pp. ~390–420); `FA1`…`FA6` = Fortunato de Almeida, t. I–VI; `CH1`…`CH12` = Pinheiro Chagas, vol. 1–12.
- Páginas: são as impressas, tiradas do OCR. Um `~` quer dizer que a página foi deduzida da numeração das páginas vizinhas (pode falhar por uma); a página pública mostra-a sem o `~`. No Rui Ramos a página é a da edição digital (inclui a «Cronologia seleccionada», pp. 1166 e ss.).
- `nota`: datas revistas, divergências entre livros, momentos não encontrados.
- Regra para momentos novos: só entram se aparecerem, com a mesma data, em pelo menos dois livros. Textos sempre escritos de raiz.
- A procura nos livros faz-se no PC do Paulo (`Desktop/Sites/livros-texto/ferramentas/cronologia_procura.py` e `cronologia_cruzar.py`); os livros não vão para o Git.
- *Em Datas*: o livro completo está no PC do Paulo (Downloads, PDF com texto; passado a 26/11/2026 para `livros-texto/historia-em-datas/`, com as páginas impressas). A coluna `pag_em_datas` foi refeita com ele: 468 momentos têm página e marca D. Ferramentas: `em_datas.py` (separa o livro por anos), `em_datas_cruzar.py` (procura cada momento no seu ano e em ±3 anos) e `em_datas_candidatos.py` (entradas que ainda não estão na cronologia e aparecem noutros livros).

### Épocas revistas com os livros

| Época | Estado |
|---|---|
| 0 · Antes de Portugal | revista a 26/11/2026: 64 momentos (5 novos), datas revistas em 3 |
| 1 · A Monarquia Feudal | revista a 26/11/2026: 100 momentos (10 novos), datas revistas em 2 (Alcobaça 1252, Arguim 1445), textos corrigidos em 2 |
| 2 · O Alvorecer da Modernidade | revista a 26/11/2026: 66 momentos (22 novos); nenhuma data mudou, 3 notas |
| 3 · O Antigo Regime | revista a 26/11/2026: 62 momentos (20 novos); nenhuma data mudou, 2 notas. O vol. IV do Mattoso é temático e quase não data acontecimentos |
| 4 · O Liberalismo | revista a 26/11/2026: 57 momentos (17 novos); nenhuma data mudou, 3 notas |
| 5 · A Segunda Fundação | revista a 26/11/2026: 41 momentos (7 novos); nenhuma data mudou, 5 notas |
| 6 · O Estado Novo | revista a 26/11/2026: 63 momentos (7 novos); nenhuma data mudou, 5 notas |
| 7 · Portugal em Transe (até 1994) | revista a 26/11/2026: 37 momentos (8 novos); nenhuma data mudou, 4 notas |
| 8 · Portugal na Europa (1995–) | revista a 26/11/2026: 19 momentos; 10 confirmados em Rui Ramos ou na História Global, 9 são posteriores aos livros (assinalados em nota) |

### Segunda passagem, com o *Em Datas* completo (26/11/2026)

- 468 momentos ganharam a página do *Em Datas* (marca D); 13 notas novas onde o *Em Datas* dá outro ano.
- 48 momentos novos (épocas 0–7: 5, 8, 11, 11, 7, 4, 1, 1), escolhidos entre as entradas do *Em Datas* que ainda não estavam na cronologia e que aparecem, com o mesmo ano, em pelo menos dois outros livros. Total: 557 momentos.
- Depois de 1890 o *Em Datas* passa a ter um parágrafo longo por ano, e depois de 1926 uma lista dia a dia: a escolha automática de candidatos funciona mal nesses anos. Ficam por explorar com mais calma.

### Terceira passagem: todos os momentos do *Em Datas* (pedido do Paulo, 26/11/2026)

- Entram como base todas as entradas do *Em Datas* que ainda não estavam na cronologia, com texto escrito de raiz (id `hdN` = n.º da entrada na extração local `livros-texto/historia-em-datas/entradas.tsv`). Postas de lado só as repetidas.
- Nova coluna `estado`: vazio = revisto à mão; `auto` = outros livros encontrados automaticamente (nome e ano na mesma passagem), a rever; `a confirmar` = por agora só no *Em Datas*. A página mostra o estado e tem o botão «Só confirmados».
- Os textos escritos estão em `livros-texto/historia-em-datas/escritos/eN.txt` (PC do Paulo) e entram com `ferramentas/em_datas_importar.py`.
- Concluída a 26/11/2026 para todas as épocas: +5570 momentos (por época: 65, 541, 786, 1544, 328, 559, 466, 1281). Total: 6127 momentos, dos quais 557 revistos, 2510 `auto` e 3060 `a confirmar`. Ficaram de fora ensaios, citações, bibliografia e repetidos.
- Próximo trabalho, aos poucos: rever os `auto` (confirmar página e livro) e procurar uma segunda fonte para os `a confirmar` com `ferramentas/cronologia_cruzar.py`.
- Segunda passagem automática (26/11/2026): para os `a confirmar`, procura com ano ±2 e pelo menos duas palavras raras da entrada na mesma janela de um livro. 201 passaram a `auto`; quando o ano dos livros é outro, fica uma nota a pedir que se confirme a data.

### Imagens (27/11/2026)
- `artigos.tsv`: id do momento → artigo da Wikipédia em português (os 557 momentos revistos). Terceira coluna opcional: `-` quando a imagem do artigo não serve (brasões, logótipos, fotografias de outra época), ou o nome de um ficheiro da Commons escolhido à mão.
- `imagens.py` vai buscar a imagem principal de cada artigo, só aceita domínio público e licenças livres (CC0, CC BY, CC BY-SA, uso livre), grava uma miniatura em `../img/<id>.jpg` (560 px) e o crédito em `imagens.tsv` (autor, licença, página da Commons). Depois `build3.py`.
- A página mostra a imagem no lugar do desenho, com autor, licença e ligação para a Commons. 125 imagens na primeira passagem (essenciais); 340 depois de alargar aos revistos (27/11/2026).
- Procura para todos os momentos (28/11/2026): `imagens_auto.py` procura na Wikipédia com os nomes próprios do momento e guarda o artigo e a imagem em `imagens_auto.tsv`; o `build3.py` só aceita quando o artigo tem mesmo a ver com o momento (função `aceita`, mais `AFORA`/`FFORA` e `imagens_fora.txt` para recusar à mão); `imagens_baixar.py` descarrega as aceites para `../img/`. Resultado: 1 652 momentos com imagem própria.
- Imagem de contexto: os momentos sem imagem própria mostram o retrato de quem reinava ou presidia nesse ano (`reinados.tsv`, `reinados.py`, legenda «Na época: …»). 3 699 momentos. Faltam retratos livres de D. José, Costa Gomes, Mário Soares e Jorge Sampaio (só têm imagens não livres na Wikipédia), e antes de 1112 não há contexto.

### Vista inicial (29/11/2026)
- A página abre centrada em 1143 (fundação do reino, Tratado de Zamora), com zoom aberto de cerca de um século (1095–1190) e o Tratado de Zamora no cartão. 1143 tem uma linha dourada fixa («1143 · Fundação do reino») e o botão «↺ 1143» (ou a tecla Home) volta a esta vista. Código no fim de `../index.html` (função `home`).

### Painel grande, viagem e fichas (29/11/2026)
- Novo desenho (pedido do Paulo, a partir de um vídeo de exemplo): em cima um painel com os momentos em grande (imagem grande, data, título, resumo) que desliza de lado; por baixo uma fila de colunas com os momentos à volta; em baixo a linha do tempo, mais baixa (250 px), e o minimapa.
- Viagem: cada momento fica o tempo de o ler (7 s ou mais, conforme o texto), com barra de progresso dourada; pára enquanto o rato está sobre o painel ou as colunas; botão «Ritmo» (calmo / lento / rápido). Arrastar o painel para o lado muda de momento.
- Clicar num momento (painel ou coluna) pára a viagem e abre a ficha em grande (`<dialog>`): imagem grande (a Commons serve o original a 1600 px por `Special:FilePath`; se falhar, fica a miniatura), resumo, texto desenvolvido, fontes; ← → e Esc funcionam dentro da ficha.
- `fichas.tsv`: texto desenvolvido de cada momento (id, parágrafos separados por « ¶ »), escrito de raiz. Feito para os 176 essenciais; as fontes com volume e página são as da coluna `livros`, que a ficha mostra. Os outros momentos mostram o resumo e uma nota de que a ficha está por escrever.
- `imagens_mao.tsv`: imagens escolhidas à mão na Commons (só domínio público e licenças livres), servidas pela Commons. 33 essenciais que não tinham imagem própria, incluindo as gravuras do Côa (Penascosa). Candidatos obtidos com `commons_procura.py` no PC do Paulo (a rede deste ambiente não chega à Wikimedia). Ficam sem imagem própria: 1869 (fim da escravatura), 1.º de Maio de 1974, independências de 1975 e 25 de Novembro.

### Séries temáticas (30/11/2026)
- Pedido do Paulo: séries mais finas do que as cinco cores, percorridas como percurso guiado. Proposta aprovada a 30/11/2026.
- `series.tsv`: uma linha por série. Colunas: `id` (usado no endereço, `#serie-<id>`), `grupo` (época larga, para o menu), `titulo`, `periodo`, `intro` e `fecho` (escritos de raiz), `seguintes` (ids de duas séries sugeridas no fim), `momentos` (ids de `cronologia.tsv`, separados por espaço; a ordem não importa, a página ordena por data).
- O `build3.py` acrescenta a linha `const SERIES=…;` a seguir a `const ev=…;`, com os momentos como posições na lista ordenada, e pára se um id não existir.
- Na página: botão «Séries ▾» (menu agrupado), barra da série por baixo do cabeçalho (momento n de N, pontos clicáveis, Introdução, Sair), linha do tempo só com os momentos da série (os outros ficam como pontos esbatidos), viagem só pela série, cartão de fecho com duas séries a seguir. Cada ficha mostra as séries a que o momento pertence. Esc ou mexer nos filtros sai da série.
- 28 séries, 12 a 25 momentos cada. «Emigração», que estava na proposta, foi trocada por «A oposição à ditadura»: a cronologia ainda tem poucos momentos sobre emigração.

### Textos longos nas fichas (30/11/2026)
- Pedido do Paulo: além da súmula, cada momento tem em `fichas.tsv` um texto longo e explicativo (contexto, acontecimento, consequências), escrito de raiz. Essenciais e revistos: 350–500 palavras; secundários: 180–320, sem encher.
- Cada texto foi escrito com os livros à frente e depois conferido com eles numa segunda passagem (datas, nomes, números); onde os livros divergem, o texto diz que há divergência e mantém a data da cronologia. As páginas confirmadas juntaram-se à coluna `livros`, agrupadas por livro.
- Procura usada: texto dos livros copiado do PC do Paulo; páginas impressas tiradas das marcas do OCR (`~` quando deduzidas dos vizinhos). História Global sem páginas, não entra.
- Feito por época: 0, 1, 2 (30/11/2026); época 3 em parte (644 textos, 1/12/2026).
- Feito por época: 0, 1, 2 (30/11/2026); época 3 em parte (644 textos, 1/12/2026).

### Europa e mundo (30/11/2026)
- `europa.tsv`: o que se passava lá fora ao mesmo tempo (sincronia). Colunas: `id` (`euÉPOCA.NN`; momentos novos levam um número novo, sem renumerar), `data`, `ano`, `titulo`, `texto` (escritos de raiz), `regiao` (E = Europa, M = resto do mundo), `liga` (ids de momentos portugueses diretamente ligados), `nota_liga` (frase «Liga-se»), `comparar` (nota «Para comparar», mostrada na ficha do momento ligado), `chaves` (palavras para a procura nos livros, separadas por `;`), `livros`, `estado`.
- 343 momentos (60 até 1095, 61 até 1479, 46 até 1619, 46 até 1806, 31 até 1889, 24 até 1925, 39 até 1973, 21 até 1994, 15 depois). Todos ficam «a confirmar» até se encontrarem as páginas nos livros.
- Livros para confirmar (no PC do Paulo; originais em `Desktop\Sites\livros\historia-universal`): Kinder e Hilgemann, *The Penguin Atlas of World History*, vol. 1 e 2 (chaves `DTV1`, `DTV2`, OCR em `livros-texto\penguin-atlas-historia-mundial-1/-2`); *Der Grosse Ploetz* (`PL`, `livros-texto\ploetz-grosse`); *The Global History of Portugal* (`HGE`). Se o Paulo digitalizar a *História Comparada: Portugal, Europa e o Mundo* (Temas e Debates, 2 vols.), passa a fonte principal (`HC1`, `HC2`).
- Na página: faixa tracejada por baixo da linha do tempo (botão «Europa e mundo» liga e desliga), bloco «Entretanto, lá fora» na ficha (até 4 momentos próximos; janela de 120 anos antes de 1096, 15 até 1480, 10 até 1807, 6 até 1926, 4 depois), e ficha própria ao clicar num momento de fora.
