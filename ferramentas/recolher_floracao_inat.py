#!/usr/bin/env python3
"""Recolhe, no portátil, o que está em flor em cada mês em Portugal, a partir do iNaturalist (28 nov 2026).

Programa «natureza dos livros». A nuvem não chega ao api.inaturalist.org; corre no portátil:
    python ferramentas/recolher_floracao_inat.py dados/botanica/floracao_inat.json
Usa só contagens agregadas (quantas observações com a anotação «A florir» há por espécie, mês e região): são factos,
não textos. Das fotos guarda só as que têm licença CC0, CC BY ou CC BY-SA, com o autor, para a atribuição no site.
Um pedido de cada vez, com pausa de 1,2 s (regra do iNaturalist: no máximo ~1 pedido por segundo).
"""
import json, sys, time, urllib.request, urllib.parse

API = 'https://api.inaturalist.org/v1/observations/species_counts'
# caixas por região (sul, oeste, norte, este); o continente vai em três faixas de latitude
REGIOES = {
    'norte': (41.0, -9.6, 42.2, -6.1),
    'centro': (39.5, -9.6, 41.0, -6.1),
    'sul': (36.9, -9.6, 39.5, -6.1),
    'acores': (36.8, -31.4, 39.8, -24.9),
    'madeira': (32.3, -17.4, 33.2, -16.2),
}
LIC = {'cc0', 'cc-by', 'cc-by-sa'}


def pedir(params):
    url = API + '?' + urllib.parse.urlencode(params)
    for tentativa in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'decaminho-recolha/1.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            print('  erro', e, '- nova tentativa'); time.sleep(5 * (tentativa + 1))
    return {'results': []}


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else 'floracao_inat.json'
    especies, meses = {}, {}
    for reg, (s, w, n, e) in REGIOES.items():
        for mes in range(1, 13):
            d = pedir({'swlat': s, 'swlng': w, 'nelat': n, 'nelng': e, 'month': mes, 'term_id': 12, 'term_value_id': 13,
                       'iconic_taxa': 'Plantae', 'captive': 'false', 'quality_grade': 'research', 'rank': 'species',
                       'per_page': 100, 'locale': 'pt'})
            lista = []
            for x in d.get('results', []):
                t = x['taxon']; tid = t['id']
                lista.append([tid, x['count']])
                if tid not in especies:
                    f = t.get('default_photo') or {}
                    foto = None
                    if (f.get('license_code') or '') in LIC:
                        foto = {'url': f.get('medium_url') or f.get('square_url'), 'atribuicao': f.get('attribution'), 'licenca': f.get('license_code')}
                    especies[tid] = {'cientifico': t['name'], 'comum_inat': t.get('preferred_common_name') or '',
                                     'nativa': t.get('native'), 'introduzida': t.get('introduced'), 'endemica': t.get('endemic'),
                                     'obs_total': t.get('observations_count'), 'foto': foto}
            meses.setdefault(reg, {})[mes] = lista
            print(reg, mes, len(lista)); time.sleep(1.2)
    out = {'_nota': 'Espécies observadas a florir (anotação «Flowering») no iNaturalist, por região e mês; contagens de observações de grau de investigação, sem plantas cultivadas. Recolhido por ferramentas/recolher_floracao_inat.py.',
           'recolhido': time.strftime('%Y-%m-%d'), 'regioes': {k: list(v) for k, v in REGIOES.items()}, 'meses': meses, 'especies': especies}
    json.dump(out, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
    print('feito:', len(especies), 'espécies ->', saida)


if __name__ == '__main__':
    main()
