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
