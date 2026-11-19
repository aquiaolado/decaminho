# Plantas dos locais a partir do OpenStreetMap

Contornos dos edifícios: © contribuidores OpenStreetMap (ODbL). Nada vem do SIPA.

## plantas_osm.json

Gerado a 19-11-2026 a partir de `portugal-latest.osm.pbf` (Geofabrik), sem pedidos a servidores.

Formato: `{qid: {"p": [[[x,y],...], ...], "n": graus, "m": metros}}`

- `p`: polígonos em metros, com x para este e y para norte, e origem no centro do conjunto. O primeiro é o edifício principal; os seguintes são os edifícios colados a ele (no máximo 15).
- `n`: orientação do eixo maior do edifício principal, em graus a partir do norte (0 a 180, no sentido dos ponteiros do relógio).
- `m`: largura total do desenho, em metros.

Como cada local foi ligado ao seu edifício no OSM:
- etiqueta `wikidata` igual ao QID do local (3458 locais);
- ponto do local dentro de um edifício (3307 locais);
- edifício religioso, histórico ou com nome parecido a menos de 15 m (660 locais).

Locais de tipos que não são edifícios (fonte, cruzeiro, pelourinho, anta, ponte, etc.) só foram ligados pela etiqueta `wikidata`.

## plantas_em_falta.csv

Igrejas, capelas, castelos, mosteiros, conventos, palácios e fortes que não têm contorno no OSM, ou que só têm um retângulo grosseiro (4 vértices num edifício com mais de 300 m²). Estão ordenados assim: Monumento Nacional, depois IIP, depois o resto.

A última coluna é uma ligação para uma imagem de 200 m × 200 m do ortofotomapa de satélite da DGT de 2023 (o de 2021 sai em branco em Lisboa), só continente.
