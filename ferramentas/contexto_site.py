#!/usr/bin/env python3
"""«A terra por onde passas» (23 nov 2026, pedido do Paulo): o contexto de cada concelho e freguesia.

Lê asfeiras comum/terra_contexto.json (INE Censos 2021, poder de compra 2021, Copernicus DEM, ESA WorldCover 2021,
WorldClim 2.1; recolhido no portátil por asfeiras ferramentas/decaminho_terra_contexto.py) e grava:
  - dados/montras/terra_contexto.json   (para o bloco nas montras: montras_site.py / paginas_site.py)
  - contexto.js                         (uma frase falada por concelho, dita pela Companhia de viagem ao entrar)

Uso: python3 ferramentas/contexto_site.py ../asfeiras
"""
import json, pathlib, sys

raiz = pathlib.Path(__file__).resolve().parent.parent

NOMES_SOLO = {'floresta': 'floresta', 'matos': 'mato', 'pastagem': 'pastagens e campos abertos', 'agricola': 'campos de cultivo',
              'artificial': 'cidade e casas', 'agua_zonas_humidas': 'água e zonas húmidas', 'solo_nu_rocha': 'rocha e areia'}


def milhares(n):
    n = int(round(n))
    if n >= 10000: return f'{round(n, -3):,}'.replace(',', ' ')
    if n >= 1000: return f'{round(n, -2):,}'.replace(',', ' ')
    return str(n)


def fracao(p):
    """Percentagem dita de forma natural."""
    if p >= 70: return 'quase tudo'
    if p >= 55: return 'mais de metade'
    if p >= 45: return 'metade'
    if p >= 38: return 'quatro em cada dez'
    if p >= 30: return 'um terço'
    if p >= 22: return 'um quarto'
    return f'{round(p)} %'


NO = {'Porto', 'Corvo', 'Barreiro', 'Seixal', 'Cartaxo', 'Crato', 'Bombarral', 'Cadaval', 'Redondo', 'Sardoal', 'Alandroal', 'Fundão',
      'Gavião', 'Montijo', 'Entroncamento', 'Funchal', 'Sabugal', 'Porto Santo', 'Porto Moniz', 'Nordeste', 'Alvito', 'Marco de Canaveses'}
NA = {'Amadora', 'Batalha', 'Chamusca', 'Covilhã', 'Figueira da Foz', 'Guarda', 'Golegã', 'Lousã', 'Maia', 'Nazaré', 'Mealhada', 'Moita',
      'Murtosa', 'Trofa', 'Horta', 'Lagoa', 'Madalena', 'Praia da Vitória', 'Ribeira Grande', 'Ribeira Brava', 'Póvoa de Varzim',
      'Póvoa de Lanhoso', 'Calheta', 'Ponta do Sol', 'Vidigueira', 'Sertã', 'Marinha Grande', 'Lourinhã', 'Mêda', 'Figueira de Castelo Rodrigo'}


def em(nome):
    return ('no ' if nome in NO else 'na ' if nome in NA else 'em ') + nome


def chao(p):
    f = fracao(p)
    return 'Quase todo o chão' if f == 'quase tudo' else f.capitalize() + ' do chão'


def frase(nome, c):
    if not c or not c.get('pop_2021'): return ''
    o = [f'Estás a entrar {em(nome)}.']
    pop, area = c['pop_2021'], c.get('area_km2')
    if area:
        dens = pop / area
        o.append(f'Vivem cá cerca de {milhares(pop)} pessoas em {milhares(area)} quilómetros quadrados' +
                 (', terra cheia de gente.' if dens > 1000 else ', muito espaço para pouca gente.' if dens < 25 else '.'))
    us = c.get('uso_solo_pct') or {}
    if us:
        k, v = max(us.items(), key=lambda kv: kv[1])
        if k == 'artificial' and v >= 40: o.append('É sobretudo cidade.')
        elif v >= 30: o.append(f'{chao(v)} é {NOMES_SOLO.get(k, k)}' +
                               (f', e a terra sobe até aos {milhares(c["alt_max_m"])} metros.' if c.get('alt_max_m', 0) >= 900 else '.'))
    var, velhos, prim = c.get('pop_var_2011_2021_pct'), c.get('pop_65_mais_pct'), (c.get('emprego_setor_pct') or {}).get('primario')
    if prim and prim >= 20:
        o.append(f'Aqui, {fracao(prim) if prim >= 22 else str(round(prim)) + " %"} de quem trabalha vive da terra, da floresta ou do mar.')
    elif var is not None and var >= 5:
        o.append(f'É das terras que crescem: tem mais {round(var)} % de gente do que em 2011.')
    elif velhos and velhos >= 35:
        o.append(f'{"Quase metade" if velhos >= 42 else "Quatro em cada dez" if velhos >= 38 else "Mais de um terço"} das pessoas tem mais de 65 anos.')
    elif c.get('temp_media_anual_c') is not None and c.get('chuva_anual_mm'):
        t, ch = c['temp_media_anual_c'], c['chuva_anual_mm']
        o.append(f'Em média, o ano anda pelos {round(t)} graus' + (', com muita chuva.' if ch >= 1400 else ', com pouca chuva.' if ch <= 550 else '.'))
    return ' '.join(o)


def main():
    asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras').resolve()
    d = json.loads((asf / 'comum' / 'terra_contexto.json').read_text(encoding='utf-8'))
    (raiz / 'dados' / 'montras').mkdir(parents=True, exist_ok=True)
    (raiz / 'dados' / 'montras' / 'terra_contexto.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    F = {k: frase(k, v) for k, v in sorted(d['concelhos'].items())}
    F = {k: v for k, v in F.items() if v}
    (raiz / 'contexto.js').write_text(
        '// «A terra por onde passas»: uma frase por concelho, dita pela Companhia de viagem ao entrar nele. Gerado por ferramentas/contexto_site.py '
        'a partir de asfeiras comum/terra_contexto.json (INE Censos 2021; Copernicus DEM; ESA WorldCover 2021 CC BY 4.0; WorldClim 2.1): não editar à mão.\n'
        'const CONTEXTO = ' + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    print(len(F), 'frases;', 'ex.:', F.get('Mação'), '|', F.get('Odemira'), '|', F.get('Lisboa'))


if __name__ == '__main__':
    main()
