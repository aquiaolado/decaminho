#!/usr/bin/env python3
"""Junta à base comum os horários lidos nos sites oficiais (14 nov 2026).

Entrada: dados/horarios/horarios-oficiais-<data>.json, gravado no portátil do Paulo (a nuvem não abre estes sites):
lista de {qid, nome, opening_hours, url, texto, nota}. Fontes: sites dos monumentos, câmaras, VisitPortugal, Visit
Alentejo, Museus e Monumentos de Portugal… (nunca Google Maps, TripAdvisor nem blogues).

Em comum/lugares_patrimonio.json (asfeiras) cada local com o mesmo QID fica com:
  horario = opening_hours; horario_fonte = «U:<endereço da página>» (o site mostra o domínio e o dia da leitura);
  aviso = nota (última entrada, horário de verão, «horário do jardim»…), se o local ainda não tiver aviso.
Não substitui horários de fonte oficial já existentes (M:, S:). Horas de início de visitas guiadas e castelos que
são pousadas ficam só com o aviso (SO_AVISO).

Uso: python3 ferramentas/horarios_sites_oficiais.py dados/horarios/horarios-oficiais-2026-11-14.json ../asfeiras/comum/lugares_patrimonio.json
Depois: ferramentas/locais_site.py, versao_locais.py e paginas_site.py.
"""
import json, sys

SO_AVISO = {'Q3510219', 'Q4993716'}  # visitas guiadas a horas certas; castelo-pousada (não é «24 horas»)


def main(entrada, base):
    hs = json.load(open(entrada, encoding='utf-8'))
    b = json.load(open(base, encoding='utf-8'))
    por = {}
    for l in b['lugares']:
        if l.get('wikidata'):
            por.setdefault(l['wikidata'], []).append(l)
    n = 0
    for h in hs:
        for l in por.get(h['qid'], []):
            if (l.get('horario_fonte') or '')[:2] in ('M:', 'S:'):
                continue
            nota = (h.get('nota') or '').strip()
            if h['qid'] in SO_AVISO:
                nota = (nota + ' ' if nota else '') + 'Horário: ' + h.get('texto', '').strip()
            else:
                l['horario'] = h['opening_hours'][:200]
            l['horario_fonte'] = 'U:' + h['url']
            if nota and not l.get('aviso'):
                l['aviso'] = nota[:300]
            n += 1
    with open(base, 'w', encoding='utf-8') as f:
        f.write('{"versao":%d,"fonte":%s,"lugares":[\n' % (b['versao'], json.dumps(b['fonte'], ensure_ascii=False)))
        f.write(",\n".join(json.dumps(l, ensure_ascii=False, separators=(",", ":")) for l in b['lugares']))
        f.write("\n]}\n")
    print(n, 'locais com horário de site oficial')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
