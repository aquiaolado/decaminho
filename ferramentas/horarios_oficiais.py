#!/usr/bin/env python3
"""Horários oficiais dos monumentos mais visitados (10 nov 2026), por cima dos do OpenStreetMap.

Fontes (lidas a 10 nov 2026):
- Museus e Monumentos de Portugal (MMP): API pública do site, gravada no portátil do Paulo em
  dados/horarios-oficiais-2026-11-10/horarios-oficiais-mmp.json (o site não deixa a sessão na nuvem entrar).
- Parques de Sintra: https://www.parquesdesintra.pt/pt/planear-a-visita/horarios-e-precos/ (sem dia de fecho
  semanal nem época; só a hora de abrir e fechar).
Os textos foram passados à mão para o formato opening_hours do OSM (a tabela abaixo), porque cada sítio escreve
o horário à sua maneira. Onde o formato não chega (igreja e claustro com horas diferentes, última entrada,
obras), a nota vai no aviso.

Colunas novas em locais.js: r[15] fonte («M:<endereço na MMP>» ou «S:» para os Parques de Sintra);
r[16] aviso. Um aviso que começa por «AAAA-MM-DD|» quer dizer «fechado até esse dia»; depois do dia o site
deixa de o mostrar. Horário «off» = fechado ao público sem data para reabrir.

Uso: python3 ferramentas/horarios_oficiais.py locais.js dados/horarios-oficiais-2026-11-10
Depois: python3 ferramentas/versao_locais.py
"""
import csv, json, os, sys

NOME, CONC, HOR, FONTE, AVISO = 0, 4, 14, 15, 16
F = 'Jan 01,May 01,Dec 25 off; easter off'  # os fechos que quase todos têm
OBRAS = 'Fechado ao público para obras de requalificação.'

# (início do nome no locais.js, concelho, horário, fonte, aviso)
TABELA = [
    # Museus e Monumentos de Portugal
    ('Casa de Malhoa, actualmente Casa-Museu', 'Lisboa', 'Tu-Su 10:00-18:00; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:casa-museu-dr-anastacio-goncalves', 'Visitas sempre acompanhadas; última entrada às 17h00.'),
    ('Casa Museu Fernando de Castro', 'Porto', '', 'M:casa-museu-fernando-de-castro', 'Só com visita guiada, por marcação no site.'),
    ('Castelo de Guimarães', 'Guimarães', 'Mo-Su 10:00-18:00; ' + F, 'M:castelo-de-guimaraes', 'Última entrada às 17h30.'),
    ('Convento de Cristo', 'Tomar', 'Oct-May: 09:00-17:30; Jun-Sep: 09:00-18:30; Jan 01,Mar 01,May 01,Dec 24,Dec 25 off; easter off', 'M:convento-de-cristo', 'Última entrada meia hora antes de fechar. Algumas zonas condicionadas por obras.'),
    ('Torre e muralhas de Sagres', 'Vila do Bispo', '09:30-17:30; Jan 01,Jan 22,May 01,Dec 25 off; easter off', 'M:fortaleza-de-sagres', 'Última entrada às 17h00.'),
    ('Igreja de Santo Amaro', 'Beja', 'off', 'M:nucleo-visigotico-do-museu-regional-de-beja', 'Fechada ao público desde 24 de março de 2026.'),
    ('Igreja de São Miguel do Castelo', 'Guimarães', 'Mo-Su 10:00-18:00; ' + F, 'M:igreja-de-sao-miguel-do-castelo', ''),
    # a época muda a 16 de outubro; o formato só conta meses inteiros
    ('Mosteiro da Batalha', 'Batalha', 'Oct-Mar: 09:00-18:00; Apr-Sep: 09:00-18:30; ' + F, 'M:mosteiro-da-batalha', 'Até 15 de outubro fecha às 18h30. Última entrada meia hora antes de fechar.'),
    ('Mosteiro de Alcobaça', 'Alcobaça', 'Nov-Mar: 09:00-17:30; Apr-Oct: 09:00-18:30; Jan 01,May 01,Aug 20,Dec 25 off; easter off', 'M:mosteiro-de-alcobaca', 'Última entrada meia hora antes de fechar.'),
    ('Mosteiro dos Jerónimos', 'Lisboa', 'Tu-Su 09:30-17:30; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:mosteiro-dos-jeronimos-e-capela-de-sao-jeronimo', 'Horário do claustro. A igreja abre de terça a sábado das 10h30 às 17h00 e ao domingo das 14h00 às 17h00.'),
    ('Edifício do Museu de José Malhoa', 'Caldas da Rainha', 'Apr-Sep: Tu-Su 10:00-12:30,14:00-18:00; Oct-Mar: Tu-Su 10:00-12:30,14:00-17:30; Jan 01,May 01,May 15,Dec 25 off; easter off', 'M:museu-jose-malhoa', ''),
    ('Edifício do antigo seminário de Viseu', 'Viseu', 'Tu-Su 10:00-13:00,14:00-18:00; Jan 01,May 01,Sep 21,Dec 25 off; easter off', 'M:museu-nacional-grao-vasco', ''),
    ('Fortaleza de São Francisco / Museu Nacional', 'Peniche', 'Tu-Su 10:00-18:00; ' + F, 'M:museu-nacional-resistencia-e-liberdade', 'Última entrada às 17h15.'),
    ('Fortaleza de Peniche', 'Peniche', 'Tu-Su 10:00-18:00; ' + F, 'M:museu-nacional-resistencia-e-liberdade', 'Última entrada às 17h15.'),
    ('Praça-forte de Peniche', 'Peniche', 'Tu-Su 10:00-18:00; ' + F, 'M:museu-nacional-resistencia-e-liberdade', 'Última entrada às 17h15.'),
    ('Palácio dos Carrancas', 'Porto', 'Tu-Su 10:00-18:00; Jan 01,May 01,Jun 24,Dec 25 off; easter off', 'M:museu-nacional-soares-dos-reis', ''),
    ('Palácio Nacional de Mafra', 'Mafra', 'We-Mo 09:30-17:30; ' + F, 'M:palacio-nacional-de-mafra', 'Última entrada às 16h30. A basílica está fechada para obras.'),
    ('Real Edifício de Mafra', 'Mafra', 'We-Mo 09:30-17:30; ' + F, 'M:palacio-nacional-de-mafra', 'Última entrada às 16h30. A basílica está fechada para obras.'),
    ('Edifício do Museu Nacional de Arte Antiga', 'Lisboa', 'Tu-Su 10:00-18:00; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:museu-nacional-de-arte-antiga', '2026-11-21|Fechado para obras; reabre a 21 de novembro de 2026, com entrada gratuita até 1 de dezembro.'),
    ('Ruínas de Conímbriga', 'Condeixa-a-Nova', 'Mo-Su 10:00-18:00; Jan 01,May 01,Jul 24,Dec 24,Dec 25 off; easter off', 'M:museu-nacional-de-conimbriga', 'A bilheteira fecha às 17h15.'),
    ('Paço episcopal de Coimbra', 'Coimbra', 'Tu-Su 10:00-18:00; Jan 01,May 01,Jul 04,Dec 25 off; easter off', 'M:museu-nacional-de-machado-de-castro', 'Museu Nacional de Machado de Castro: aberto só em parte. Última entrada às 17h30.'),
    ('Paço Episcopal de Coimbra', 'Coimbra', 'Tu-Su 10:00-18:00; Jan 01,May 01,Jul 04,Dec 25 off; easter off', 'M:museu-nacional-de-machado-de-castro', 'Museu Nacional de Machado de Castro: aberto só em parte. Última entrada às 17h30.'),
    ('Igreja da Madre de Deus', 'Lisboa', 'off', 'M:museu-nacional-do-azulejo', 'Museu Nacional do Azulejo: ' + OBRAS[0].lower() + OBRAS[1:]),
    ('Museu Nacional do Teatro e da Dança', 'Lisboa', 'off', 'M:museu-nacional-do-teatro-e-da-danca', OBRAS),
    ('Museu Nacional do Traje', 'Lisboa', 'Tu-Su 10:00-13:00,14:00-18:00; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:museu-nacional-do-traje', 'O museu está fechado por agora; o Parque Botânico abre neste horário.'),
    ('Igreja de Nossa Senhora da Conceição', 'Beja', 'off', 'M:museu-rainha-d-leonor', 'Museu Rainha D. Leonor: ' + OBRAS[0].lower() + OBRAS[1:]),
    ('Museu da Cerâmica, antigo Palacete', 'Caldas da Rainha', 'off', 'M:museu-da-ceramica', 'Fechado por agora para obras de renovação.'),
    ('Museu da Terra de Miranda', 'Miranda do Douro', 'Tu-Su 09:30-12:30,14:00-17:30; Jan 01,May 01,Jul 10,Dec 25 off; easter off', 'M:museu-da-terra-de-miranda', ''),
    ('Edifício do Museu de Arte Popular', 'Lisboa', 'We-Fr 10:00-18:00; Sa,Su 10:00-13:00,14:00-18:00; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:museu-de-arte-popular', ''),
    ('Paço Episcopal de Lamego', 'Lamego', 'off', 'M:museu-de-lamego', 'Museu de Lamego: fechado ao público para obras desde 24 de maio de 2025.'),
    ('Edifício e jardim do antigo Paço Episcopal', 'Bragança', 'Tu-Su 09:30-12:30,14:00-18:00; Jan 01,May 01,Aug 22,Dec 25 off; easter off', 'M:museu-do-abade-de-bacal', ''),
    ('Casa dos Biscaínhos', 'Braga', 'Tu-Su 10:00-12:30,14:00-17:30; ' + F, 'M:museu-dos-biscainhos', 'Última entrada às 12h15 e às 17h15.'),
    ('Palácio Nacional da Ajuda', 'Lisboa', 'Th-Tu 10:00-18:00; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:palacio-nacional-da-ajuda', ''),
    ('Igreja de Santa Engrácia', 'Lisboa', 'Apr-Sep: Tu-Su 10:00-18:00; Oct-Mar: Tu-Su 10:00-17:00; Jan 01,May 01,Jun 13,Dec 24,Dec 25 off; easter off', 'M:panteao-nacional', 'Panteão Nacional.'),
    ('Paço dos Duques de Bragança', 'Guimarães', 'Mo-Su 10:00-18:00; Jan 01,May 01,Jun 24,Dec 25 off; easter off', 'M:paco-dos-duques', ''),
    ('Torre de São Vicente de Belém', 'Lisboa', 'Tu-Su 09:30-17:30; Jan 01,May 01,Jun 13,Dec 25 off; easter off', 'M:torre-de-belem', ''),
    # Parques de Sintra (sem dia de fecho semanal publicado)
    ('Palácio Nacional de Queluz', 'Sintra', '09:00-18:00', 'S:', 'Última entrada às 17h30. Jardins: 9h00 às 18h30.'),
    ('Jardim do Palácio de Queluz', 'Sintra', '09:00-18:30', 'S:', 'Última entrada às 17h30.'),
    ('Palácio Nacional de Sintra', 'Sintra', '09:30-18:30', 'S:', 'Última entrada às 17h30.'),
    ('Palácio Nacional da Pena', 'Sintra', '09:30-18:30', 'S:', 'Última entrada às 17h30. Parque: 9h00 às 19h00.'),
    ('Parque da Pena', 'Sintra', '09:00-19:00', 'S:', 'Última entrada às 18h00.'),
    ('Castelo dos Mouros', 'Sintra', '09:30-18:00', 'S:', 'Última entrada às 17h30.'),
    ('Convento dos Capuchos', 'Sintra', '09:00-17:30', 'S:', 'Última entrada às 17h00.'),
    ('Cerca do Convento dos Capuchos', 'Sintra', '09:00-17:30', 'S:', 'Última entrada às 17h00.'),
    ('Palácio de Monserrate', 'Sintra', '09:00-19:00', 'S:', 'Horário do parque (última entrada às 18h00). O palácio abre das 9h30 às 18h00.'),
    ('Chalé da Condessa de Edla', 'Sintra', '09:00-17:30', 'S:', 'Última entrada às 17h00.'),
    ('Villa Sassetti', 'Sintra', '10:00-18:00', 'S:', ''),
]
# sítios da MMP sem local próprio no locais.js (dentro de outro monumento ou em edifício moderno sem registo)
SEM_LOCAL = ['Biblioteca da Ajuda', 'Museu do Tesouro Real', 'Museu Nacional da Música', 'Museu Nacional dos Coches',
             'Picadeiro Real', 'Museu Nacional de Arqueologia', 'Museu Nacional de Arte Contemporânea - Museu do Chiado',
             'Museu Nacional de Etnologia', 'Museu Nacional Frei Manuel do Cenáculo', 'Museu de Arqueologia D. Diogo de Sousa',
             'Museu de Alberto Sampaio - Museu de Artes Decorativas']


def main(src, pasta):
    txt = open(src, encoding='utf-8').read()
    i, j = txt.index('{'), txt.rindex('}') + 1
    dados = json.loads(txt[i:j])
    reg = []
    for nome, conc, hor, fonte, aviso in TABELA:
        rs = [r for r in dados['d'] if r[NOME].startswith(nome) and r[CONC] == conc]
        if len(rs) != 1:
            sys.exit(f'{nome} ({conc}): {len(rs)} locais')
        r = rs[0]
        antes = r[HOR] if len(r) > HOR else ''
        while len(r) <= AVISO:
            r.append('')
        r[HOR], r[FONTE], r[AVISO] = hor, fonte, aviso
        while r[-1] == '':
            r.pop()
        reg.append([r[NOME], conc, r[8] if len(r) > 8 else '', antes, hor, fonte, aviso])
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, 'horarios-oficiais-juntados.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['nome', 'concelho', 'qid', 'horário OSM (antes)', 'horário oficial', 'fonte', 'aviso'])
        w.writerows(reg)
        for n in SEM_LOCAL:
            w.writerow([n, '', '', '', '', 'M', 'sem local próprio no locais.js'])
    open(src, 'w', encoding='utf-8').write(txt[:i] + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + txt[j:])
    print(f'{len(reg)} locais com horário oficial; {len(SEM_LOCAL)} sítios da MMP sem local próprio')


if __name__ == '__main__':
    main(*sys.argv[1:3])
