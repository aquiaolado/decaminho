# De Caminho

Sugere o que visitar no caminho, a partir do património cultural.

O Hostinger publica o ramo `main` diretamente na `public_html`: tudo o que está aqui fica online.
Enquanto for pré-visualização, o site não aparece nos motores de busca (`robots.txt` e `noindex`).

## Locais

Os locais estão em `locais.js` (uma linha `const RAW = …`), à parte do `index.html`, para ficarem guardados no telemóvel.
Desde 13 nov 2026 a **fonte única** dos locais é a base comum, no repositório asfeiras (`comum/lugares_patrimonio.json`): as correções fazem-se lá e o `locais.js` gera-se com `python3 ferramentas/locais_site.py ../asfeiras/comum/lugares_patrimonio.json` (com `--verificar` diz se o site e a base têm os mesmos locais). Os scripts antigos de `ferramentas/` que mexem no `locais.js` só se usam se, logo a seguir, se correr no asfeiras `ferramentas/patrimonio_decaminho.py` para levar a mudança à base comum. Nunca à mão.
Depois de mudar o `locais.js`, correr `python3 ferramentas/versao_locais.py`: atualiza a versão no `index.html` e no `sw.js`,
para os telemóveis descarregarem a lista nova.

## Desvio pela estrada

`desvio.js` calcula distâncias e desvios reais pela estrada com os servidores públicos e gratuitos do OSRM
(carro: router.project-osrm.org; a pé e de bicicleta: routing.openstreetmap.de, da FOSSGIS).
Não depende do resto do site, para poder ser usado também no asfeiras e na Lagenda.
Respeita as regras de uso desses servidores: no máximo um pedido por segundo, uma só tabela por pedido,
respostas guardadas em memória e atribuição no rodapé. Sem rede, o site volta à linha reta.

## Páginas para o Google (13 nov 2026)

`terras/` (uma página por concelho), `locais/` (uma por monumento nacional, de interesse público ou património mundial) e `sitemap.xml` são gerados por `python3 ferramentas/paginas_site.py`, a partir do `locais.js` e do `lendas.js`: correr de novo sempre que estes mudarem. Cada página de local abre o mapa no sítio com `#ver=lat,lon`.
Até ao lançamento suave as páginas levam `noindex`. No lançamento (dezembro de 2026, só quando o Paulo pedir): `python3 ferramentas/lancamento.py --publicar`, que gera as páginas sem `noindex`, tira-o do `index.html` e das páginas fixas, troca o `robots.txt` pelo público (com o sitemap) e o aviso de pré-visualização da página Sobre. Sem opções, `lancamento.py` só verifica o que está pronto. Depois do lançamento, `paginas_site.py` corre-se sempre com `--publico`.

## Alojamento (.htaccess)

Página de erro `404.html`, pastas sem listagem, compressão, cache longa para os ficheiros com versão no endereço (`locais.js`, `lendas.js`, `notas.js`, `extras.js`), tipos de letra e imagens da marca, e cabeçalhos de segurança (`Referrer-Policy`, `nosniff`, `Permissions-Policy`). A imagem de partilha `marca/partilha.png` gera-se a partir de `ferramentas/partilha.html` (captura de 1200×630).

## Fotografias de dia e de noite (13 nov 2026)

A ficha mostra um botão ☀ Dia / ☾ Noite quando o local tem as duas fotografias (coluna 19 do `locais.js`, campo `imagem_noite` da base comum), e escolhe sozinha a de noite depois do pôr do sol. Autor e licença da fotografia à vista vêm do Commons. As fotografias de noite recolhem-se com `python3 ferramentas/fotos_noite.py ../asfeiras/comum/lugares_patrimonio.json` (Wikidata P3451 e Commons, gratuito); depois, `locais_site.py`, `versao_locais.py` e `paginas_site.py`. Regras e campo para contributos: `docs/decaminho/fotos-dia-noite.md` no asfeiras.

## Notas genéricas: «para que servia» (15 nov 2026)

Explicações que aparecem sozinhas em todos os locais de um tipo, estilo, santo, terra ou região: para que servia (pelourinho, chafariz, anta, padrão…), estilo e época, santos e devoções, o nome da terra, paisagem e ofícios, momentos da história, à mesa e um glossário de bolso. Na ficha, «Para que servia» fica à vista, o resto em «Para perceber melhor» e «Palavras desta ficha»; o «▶ Ouvir» lê o «para que servia», o santo e o estilo, e as páginas `/locais/` levam o tipo, o estilo, o santo e a história.
A fonte é `comum/notas_genericas.json` do asfeiras (estilos de cada local no campo `estilo` de `comum/lugares_patrimonio.json`, Wikidata P149). O `genericas.js` gera-se com `python3 ferramentas/genericas_site.py ../asfeiras` (com `--contar` mostra quantos locais recebe cada família); depois `versao_locais.py` e `paginas_site.py`. A deteção existe duas vezes, igual, em `genericas_site.py` (`detetar`) e no `index.html` (`genDe`): quem muda uma muda a outra. Regras: `docs/decaminho/notas-genericas.md` no asfeiras.

## Ruas com história (15 nov 2026)

`ruas.js` traz as ruas com história do piloto (Baixa e Alfama em Lisboa, Ribeira no Porto): o texto e o traçado do OpenStreetMap de cada rua. Gera-se a partir da base comum com `python3 ferramentas/ruas_site.py ../asfeiras/comum/ruas_historia.json`, depois `versao_locais.py`. A rua em que se está calcula-se no aparelho (`ruasTick` no `index.html`): a pé, ao entrar numa rua com história aparece o cartão e ouve-se; de carro, só as ruas principais e só por voz. No mapa, de perto, as ruas aparecem a tracejado com «▶ Ouvir». Regras e formato: `docs/decaminho/ruas-com-historia.md` no asfeiras. A recolha do Overpass de 15/11/2026 está em `dados/ruas-2026-11-15/`.

## Histórias à volta (15 nov 2026)

`historias.js` traz 434 histórias com ponto e raio: o que já não existe, quem viveu aqui, aqui aconteceu (com «faz hoje N anos»), sons e palavras, paisagem pela janela do carro, filmes e livros. Gera-se com `python3 ferramentas/historias_site.py ../asfeiras/comum/historias_lugar.json`, depois `versao_locais.py`. Calcula-se no aparelho (`histTick` no `index.html`), antes da rua: a pé, cartão e voz; de carro, só as marcadas para o carro, por voz. No mapa, ícones por programa. Regras: `docs/decaminho/historias-a-volta.md` no asfeiras.

## Voz (17 nov 2026)

`voz.js` lê em voz alta com a voz do próprio aparelho (Web Speech API, gratuita). Antes de ler, prepara o texto como se diz em Portugal: números romanos (séc. XVI → século dezasseis, D. João V → Dom João Quinto, D. Maria II → Dona Maria Segunda, volume IX → volume nove, II Guerra Mundial → Segunda Guerra Mundial), abreviaturas (S., Sta., N.ª Sr.ª, Pe., n.º, c., a.C., EN 125), ordinais, datas, intervalos de anos e unidades. Escolhe a melhor voz pt-PT do aparelho (neurais do Edge, melhoradas da Apple, Google no Android; nunca brasileira se houver portuguesa) e lê frase a frase, com pausas curtas. Nas opções da viagem há «Que voz» para escolher outra (fica guardada no aparelho). Não depende do resto do site: pode servir no asfeiras e na Lagenda. Testar a leitura de um texto: `node -e "console.log(require('./voz.js').normalizar('séc. XVI, D. João V'))"`.

«▶ Ouvir» em todo o lado (17 nov 2026): cada sítio da lista «Mais por perto» tem um ▶; os sítios da camada 2 no mapa (miradouros, museus, praias, geossítios, áreas protegidas…) têm todos popup com «Ouvir» (nome, uma frase por tipo em `XDIZ`, o que sabemos e o chão que se pisa); e os locais sem texto nosso, da Wikipédia ou genérico passam a dizer o tipo, a terra, a proteção e o «Repara» do chão (`semTexto`).

Voz gravada (17 nov 2026, teste): `audio/<QID>.mp3` e `audio/indice.json`, gerados com `ferramentas/audio_voz.py` (Piper, voz livre «tugão» de Portugal, sem custo; modelo no GitHub do sherpa-onnx). Quando um local tem ficheiro, o «▶ Ouvir» da ficha toca-o; se falhar, lê com a voz do aparelho. Para já, 20 locais.
