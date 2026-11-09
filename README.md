# De Caminho

Sugere o que visitar no caminho, a partir do património cultural.

O Hostinger publica o ramo `main` diretamente na `public_html`: tudo o que está aqui fica online.
Enquanto for pré-visualização, o site não aparece nos motores de busca (`robots.txt` e `noindex`).

## Locais

Os locais estão em `locais.js` (uma linha `const RAW = …`), à parte do `index.html`, para ficarem guardados no telemóvel.
Mudam-se sempre pelos scripts de `ferramentas/` (que recebem `locais.js` como primeiro argumento), nunca à mão.
Depois de mudar o `locais.js`, correr `python3 ferramentas/versao_locais.py`: atualiza a versão no `index.html` e no `sw.js`,
para os telemóveis descarregarem a lista nova.

## Desvio pela estrada

`desvio.js` calcula distâncias e desvios reais pela estrada com os servidores públicos e gratuitos do OSRM
(carro: router.project-osrm.org; a pé e de bicicleta: routing.openstreetmap.de, da FOSSGIS).
Não depende do resto do site, para poder ser usado também no asfeiras e na Lagenda.
Respeita as regras de uso desses servidores: no máximo um pedido por segundo, uma só tabela por pedido,
respostas guardadas em memória e atribuição no rodapé. Sem rede, o site volta à linha reta.
