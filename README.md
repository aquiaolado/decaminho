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
