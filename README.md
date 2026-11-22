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

## Montras de cada concelho e freguesia (22 nov 2026)

Cada concelho (`terras/<concelho>/`) e cada freguesia atual, CAOP 2025 (`terras/<concelho>/<freguesia>/`, 3 259 páginas) tem a sua montra: o património no mapa, natureza e paisagem, percursos, sabores da terra e onde provar, uma barra «montra completa» (sítios localizados 40 %, com foto 20 %, com texto 25 %, com horário 15 %), «Ajude a pôr X no mapa» com os sítios que conhecemos só pelo nome (botão para escrever e folha CSV para o Excel) e os vizinhos com quantos sítios cada um já mostra. Tom sempre positivo, sem tabelas de últimos. Servem também de link no e-mail a cada junta.
No topo, a montra ilustrada (opção D do Paulo, 22 nov 2026, `montra.js`): a terra desenhada a partir dos limites (concelho com as freguesias coloridas pelo número de sítios; freguesia com as vizinhas à volta), os sítios mais importantes em postais com fotografia ligados por linhas ao seu ponto (no máximo 3 no mesmo sítio), os outros sítios como pontos que mostram a fotografia ao passar por cima ou ao tocar, e logo a seguir «Para começar»: o passeio a pé pronto do concelho e um percurso pedestre. Os dados vão na própria página (`<script id="mtd">`).
Dois passos: `python3 ferramentas/montras_site.py ../asfeiras [unidades-por-junta.csv]` (põe cada local na freguesia pelo ponto, com `freguesias.js`, e grava `dados/montras/montras.json`); depois `python3 ferramentas/paginas_site.py`. Os nomes por localizar com cara de erro de leitura não aparecem, só contam no número (`nome_ok`). Regras: `docs/decaminho/montras.md` no asfeiras.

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

## Sair na próxima (17 nov 2026)

Numa autoestrada ou via rápida, o que vale a pena em cada saída: «Saída 10, Pombal: Castelo de Pombal a uns 11 min da saída; cerca de 42 min ao todo». `sair.js` mostra-o na ida A→B (caixa «Sair na próxima», até 8 saídas pela ordem do caminho), na estrada com o GPS ou na viagem de ensaio (a próxima saída e a próxima que vale a pena; a voz avisa uns 4 km antes; só conta uma estrada depois de duas leituras seguidas nela, para quem passa por cima numa ponte não contar) e no mapa a partir do zoom 10 (cada saída com o que há). As páginas `estradas/` («A1, saída a saída», autoestradas, IC, IP e VR) geram-se no `paginas_site.py`.
Dados: `saidas.js`, gerado com `python3 ferramentas/saidas_site.py dados/saidas/saidas_osm.json.gz` a partir da recolha do OSM no portátil (`ferramentas/recolher_saidas.py`, ramo `dados/saidas`); depois `versao_locais.py` e `paginas_site.py`. O traçado vai em quadrículas de ~280 m (não o desenho), para o ficheiro ficar leve. Os tempos são estimativas: caminho 35 % mais longo do que a linha reta, a 45 km/h, mais um minuto para sair.

## Jogos do dia e Mapa por descobrir (17 nov 2026)

`dia/` traz três jogos diários, iguais para todos (escolhidos pela data), sem castigo e com pistas: «Onde é isto?» (a fotografia de um monumento e cinco palpites no mapa, cada um com uma pista nova), «De concelho em concelho» (de um concelho a outro só por vizinhos, com «Uma ajuda» quando se encrava; no fim, o que havia para ver em cada concelho) e «O monumento do dia, a pé» (a 1, 3 ou 5 km de onde se está, com o convite «Vá até…», o que passa perto do caminho, uma missão de foto pelo tipo do sítio e os dias seguidos). Em casa: `dia/#em=Tomar`.
`descobrir/` é o mapa por descobrir: cada concelho e freguesia ganha cor quando se passa por lá com o GPS (`dc_rasto`, quadrículas de ~1 km gravadas pelo `index.html`) e mais cor quando se para (carimbos do passaporte) ou se marca «Já lá estive». Tudo fica só no aparelho.
Limites: `concelhos.js` e `freguesias.js`, gerados com `python3 ferramentas/limites_site.py dados/limites/limites_osm.json.gz` a partir da recolha do OSM no portátil (`ferramentas/recolher_limites.py`, ramo `dados/limites`); os vizinhos são os concelhos que partilham um troço de fronteira.
Voz gravada (17 nov 2026, teste): `audio/<QID>.mp3` e `audio/indice.json`, gerados com `ferramentas/audio_voz.py` (Piper, voz livre «tugão» de Portugal, sem custo; modelo no GitHub do sherpa-onnx). Quando um local tem ficheiro, o «▶ Ouvir» da ficha toca-o; se falhar, lê com a voz do aparelho. Desde 17 nov 2026 a voz gravada é a Raquel (voz neural da Microsoft, gravada no portátil com edge-tts, gratuito; script e textos no ramo `dados/voz-microsoft`) e o ficheiro diz o nome e o «porquê parar»; o resto da história segue com a voz do aparelho. Para pôr no site: `python3 ferramentas/audio_importar.py pasta_com_mp3 [--limpar]` (converte para 24 kbps e refaz o índice).

## Enquanto carrega (17 nov 2026)

Quem toca em «⚡ Tenho carro elétrico» na ida (fica no aparelho, `dc_ev`) vê a caixa «Enquanto carrega»: um posto rápido por troço de ~60 km, com o que há para ver a menos de 800 m a pé; no mapa, os postos ⚡ a partir do zoom 11, com o passeio no popup. `carregar.js` só descarrega os dados (`carregadores.js`) quando é preciso. Dados: `python3 ferramentas/carregadores_site.py dados/carregadores/carregadores_osm.json.gz` (recolha do OSM no portátil com `ferramentas/recolher_carregadores.py`, ramo `dados/carregadores`; só os postos de 50 kW ou mais, ou com CCS/CHAdeMO); depois `versao_locais.py`.

## Raízes, estilos, postal, o teu ano e paragens (17 nov 2026)

- `raizes/` (Viagem às raízes): escolhe-se a freguesia da família (também pelo nome antigo, de antes de 2013) e a página mostra a igreja paroquial, o arquivo que guarda os registos paroquiais (por distrito; endereços da Wikidata), como era a terra no fim do séc. XIX (Pinho Leal, `notas.js`) e o que ver perto. Português, francês e inglês; `?f=<DICOFRE>` para mandar à família; as terras guardadas ficam em `dc_raizes`.
- `estilos.js` e `estilos/` («Que estilo é isto?»): 3 a 5 perguntas com desenhos até ao estilo (14 estilos), pista ao fim de 12 s, e a opção certa brilha quando o estilo é conhecido (Wikidata e textos). Selos em `dc_estilos`. Na ficha do mapa, botão nos edifícios.
- `postal.js` (Postal do caminho): botão «✉️ Enviar postal» na ficha; a imagem (foto, nome, «porquê parar», carimbo, QR) faz-se no aparelho e partilha-se com `navigator.share`.
- `ano/` (O teu ano): resumo a partir do passaporte (`dc_known`, `dc_hist`, `dc_rasto`, selos, estilos, carimbos, jogos), com imagem para partilhar. Sem dados, mostra um exemplo.
- `paragens/` (Portugal em 100 paragens, distritos em 30, concelhos em 10/25/50), geradas por `paginas_site.py` com os anos de `anos.js` (`python3 ferramentas/anos_site.py`: Wikidata P571 e estimativas pelo texto, estilo e nome). `paragens.js` diz na ficha «Paragem N de…»; os selos das listas completas ficam em `dc_paragens`. Para afinar à mão: `PARAGENS_FIXAS` no `paginas_site.py`.

## Para ser incontornável (19 nov 2026)

Cinco ideias do relatório «ideias para um site incontornável» (`/mnt/project-files/relatorios/ideias-site-incontornavel.md`), aprovadas pelo Paulo. Tudo corre no aparelho; a posição não sai de lá.

- **Agora perto de ti** (`agora.js`, caixa `#eagora` na entrada, atalho `#agora`): o que só vale hoje ou agora, ordenado pelo que acaba primeiro: o pôr do sol num sítio de vista a que ainda se chega, o que está aberto mas fecha daqui a pouco (horários), os monumentos iluminados de noite (foto de noite), o santo do dia com as igrejas dele perto (`ENTRADA.santos`), as feiras a decorrer ou deste fim de semana (datas lidas do texto das feiras em `produtos.js`), a época (`MAIS.epocaAgora`) e os dias do património. Sem posição mostra o país; com «Perto de mim» ou uma terra guarda a posição arredondada em `dc_agora_p`.
- **Abrir a partir de outras aplicações** (`manifest.webmanifest`): `share_target` (no Android, com o site instalado, «Partilhar» no Google Maps → De Caminho; o `agora.js` lê `?pt=&px=&pu=`, procura coordenadas, um monumento com esse nome perto do código postal, ou a localidade, e abre `#ponto=`) e `shortcuts` (Agora, Na estrada, A pé, Jogos do dia). Na ida, **🧭 Levar para o GPS** abre o Google Maps com as paragens escolhidas (até 9, pela ordem do caminho) ou o Waze com a primeira.
- **Partilhas com fotografia**: `paginas_site.py` põe a fotografia do sítio (Commons, 1200 px) em `og:image` e `summary_large_image` nas páginas de locais, terras, caminhos, paragens e séries; sem fotografia fica `marca/partilha.png`.
- **Desafiar um amigo** (`descobrir/`): a ligação leva os concelhos conhecidos dentro dela (`#d=` um bit por concelho, base64url, e `&n=` o nome); quem a abre vê os dois mapas pintados (os dois, só o amigo, só eu) e responde com o seu.
- **Rádio do caminho** (`radio.js`): as histórias gravadas (voz Raquel, `audio/` e `audio/contos/`) tocam como música, com a Media Session API: nome e fotografia no ecrã do carro (Bluetooth) e no ecrã bloqueado; botões do volante e dos auscultadores para seguinte/anterior/pausa. Com GPS escolhe o que vem à frente; numa ida, pela ordem do caminho («📻 Ouvir a ida»); em casa, à volta de uma terra («ouvir a rádio do caminho» na entrada) ou do mapa (botão na Companhia). Enquanto toca, a Companhia fica calada.
- **O meu sábado** (`sabado.js`, `#sabado`, «o meu sábado» na entrada e no menu Ir): meio dia, dia ou fim de semana; sozinho, a dois, crianças, avós ou cão; de onde parte. Monta manhã (monumento aberto às 10h30 desse dia), segundo sítio, almoço (sítio onde provar de `PRODUTOS.o`), tarde (natureza de `XT` conforme quem vai), pôr do sol num miradouro e a feira que houver. Cada peça troca-se; o fim de semana tem o domingo noutra terra. Leva-se para o Google Maps, ouve-se na Rádio e partilha-se por `#sabado=lat,lon,tempo,quem,semente,terra,trocas` (terra arredondada a 0,01°).
