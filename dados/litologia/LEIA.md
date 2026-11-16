# Carta litológica — «O chão que pisas»

**Ficheiro:** `litologia.geojson.gz` — GeoJSON em WGS84 (EPSG:4326), 2245 polígonos, 18,8 MB sem compressão (não foi preciso simplificar; coordenadas arredondadas a 5 casas decimais, ~1 m). Só Portugal continental.

## Fonte

- **Atlas do Ambiente — Carta Litológica** (I.13), Agência Portuguesa do Ambiente, I.P. (APA), escala 1:1 000 000.
- Serviço descarregado: https://sniambgeoogc.apambiente.pt/getogc/rest/services/Atlas/Atlas_Ambiente/MapServer/14 (camada «13. Litológica»; pedido `query` com `outSR=4326`, `f=geojson`).
- Ficha no dados.gov.pt: https://dados.gov.pt/datasets/atlas-do-ambiente-carta-litologica (aí indica «License Not Specified»; o .zip em shapefile que lá aparece devolve 404).
- Metadados no geoportal do SNIAmb (CSW, id E6A5A317-AD66-4C7F-9311-1D4C8179FF37): https://sniambgeoportal.apambiente.pt/geoportal/csw?service=CSW&version=2.0.2&request=GetRecordById&elementSetName=full&outputSchema=http://www.isotc211.org/2005/gmd&id=E6A5A317-AD66-4C7F-9311-1D4C8179FF37
- Datas dos metadados: carta de 1982; ficha de 2014-09-01, revista a 2015-03-23.
- Descarregado a 16 nov 2026 com `ferramentas/recolher_litologia.py`.

## Licença (tal como aparece na fonte)

Metadados do SNIAmb, restrições de uso: «Sem restrições para além da indicação da fonte.» (classificação: copyright). Direitos do serviço: «Agência Portuguesa do Ambiente, I.P.»

Indicação de fonte a usar: *Atlas do Ambiente — Carta Litológica, Agência Portuguesa do Ambiente, I.P.*

## Campos

- `designa` — **descrição da litologia** (campo principal, 45 valores)
- `comp_lit` — complexo litológico (grande grupo, 4 valores)
- `codlito` — código numérico da classe
- `per_geol` — período geológico (19 valores)
- `objectid` — identificador na fonte

Açores e Madeira: não há carta litológica vetorial gratuita. A APA só tem o continente no Atlas do Ambiente; no LNEG (sig.lneg.pt, serviços CGAcores e CGMadeira) as cartas geológicas das ilhas são só imagens digitalizadas, sem polígonos nem atributos. Por isso não há ficheiros para as ilhas.

## Valores distintos

### designa (descrição) — n.º de polígonos

- Areias, calhaus rolados, arenitos pouco consolidados, argilas — 304
- Areias e cascalheiras — 168
- Quartzitos — 152
- Granitos e rochas afins — 142
- Aluviões — 137
- Arenitos, calcários mais ou menos margosos, areias, cascalheiras, argilas — 136
- Cascalheiras de planalto, arcoses da Beira Baixa, arenitos, calcários — 127
- Xistos, grauvaques — 126
- Xistos, grauvaques (Complexo xisto-grauváquico) — 109
- Metavulcanitos — 88
- Arenitos, conglomerados, calcários, calcários dolomíticos, calcários margosos, margas — 79
- Calcários, calcários dolomíticos, calcários margosos, margas — 64
- Grês vermelhos (de Silves), conglomerados, margas, calcários geralmente dolomíticos — 54
- Rochas carbonatadas — 49
- Xistos argilosos, grauvaques, arenitos — 49
- Doleritos — 45
- Dunas e areias eólicas — 43
- Xistos, anfibolitos, micaxistos, grauvaques quartzitos, rochas carbonatadas, gnaises — 43
- Conglomerados, arenitos, calcários, calcários dolomíticos, calcários margosos, margas — 41
- Gabros — 39
- Quartzodioritos — 38
- Conglomerados, arenitos, calcários brancos, margas avermelhadas — 24
- (vazio) — 23
- Depósitos de vertente, areias superficiais e de terraço — 21
- Arenitos e arenitos arcosicos — 20
- Conglomerados — 16
- Conglomerados, xistos carbonosos, xistos argilosos — 15
- Basaltos — 11
- Dioritos piroxenitos ou horneblenditos — 10
- Sienitos — 8
- Dioritos ou gabros — 8
- Mantos e tufos basálticos ou brechas vulcânicas — 8
- Xistos, grauvaques, quartzitos, corneanas — 7
- Pórfiros quartzíferos — 7
- Pórfiros graníticos — 5
- Xistos, quartzitos, anfibolitos — 5
- Microgranitos — 4
- Depósitos glaciários — 4
- Andesitos — 4
- Aplito-pegmatitos — 3
- Teschenitos — 3
- Dioritos — 2
- Tarquitos — 2
- Tufos calcários — 1
- Sienitos nefelínicos — 1

### comp_lit (complexo litológico)

- FORM. SEDIMENTARES — 1223
- FORM. SEDIMENTARES E METAMÓRFICAS — 659
- ROCHAS ERUPTIVAS PLUTÔNICAS — 247
- ROCHAS ERUPTIVAS VULCÂNICAS — 93
- (vazio) — 23

### per_geol (período geológico)

- (vazio) — 363
- PLIO-PLISTOCÉNICO — 304
- HOLOCÉNICO — 201
- PLISTOCÉNICO — 173
- DO DEVÓNICO AO ORDOVÍCICO — 152
- DO DEVÓNICO MARINHO AO PRÉ-CÂMBRICO — 137
- MIO-PLISTOCÉNICO — 136
- PALEOGÉNICO-MIOCÉNICO — 127
- SILÚRICO E ORDOVÍCICO — 126
- DO CÂMBRICO AO PRÉ-CÂMBRICO — 109
- JURÁSSICO — 105
- PALEOGÉNICO — 103
- JURÁSSICO-TRIÁSICO — 54
- CARBÓNICO MARINHO E DEVÓNICO — 49
- PRÉ-CÂMBRICO — 43
- CÂMBRICO — 23
- CRETÁCICO — 20
- PERMO-CARBÓNICO CONTINENTAL — 15
- DEVÓNICO E SILÚRICO — 5

A tabela completa código ↔ complexo ↔ descrição está em `litologia_valores.json` (chave `codlito_comp_lit_designa`).
