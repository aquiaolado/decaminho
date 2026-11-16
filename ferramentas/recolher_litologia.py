"""Carta Litológica do Atlas do Ambiente (APA, 1:1 000 000) para «O chão que pisas» (16 nov 2026).

Descarrega os polígonos do serviço ArcGIS público da APA (SNIAmb), camada «13. Litológica» do Atlas do Ambiente,
já em WGS84 (outSR=4326), e grava:
  dados/bibliografia/recolha/litologia.geojson.gz
  dados/bibliografia/recolha/litologia_valores.json   (valores distintos e contagens)
Uso: python ferramentas/recolher_litologia.py   (só biblioteca padrão)
"""
import gzip, json, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path

CAMADA = 'https://sniambgeoogc.apambiente.pt/getogc/rest/services/Atlas/Atlas_Ambiente/MapServer/14'
OUT = Path(__file__).resolve().parent.parent / 'dados' / 'bibliografia' / 'recolha'
UA = {'User-Agent': 'decaminho-litologia/1.0 (projeto pessoal, sem fins comerciais)'}


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            print('  falhou, nova tentativa:', e); time.sleep(5 * (k + 1))
    raise SystemExit('serviço da APA não respondeu')


def arred(c):
    if isinstance(c[0], (int, float)):
        return [round(c[0], 5), round(c[1], 5)]
    return [arred(x) for x in c]


def main():
    ids = sorted(get(CAMADA + '/query?where=1%3D1&returnIdsOnly=true&f=json')['objectIds'])
    print(len(ids), 'polígonos')
    feats = []
    for i in range(0, len(ids), 200):
        q = urllib.parse.urlencode({'objectIds': ','.join(map(str, ids[i:i + 200])), 'outFields': 'objectid,codlito,comp_lit,per_geol,designa',
                                    'outSR': 4326, 'returnGeometry': 'true', 'f': 'geojson'})
        d = get(CAMADA + '/query?' + q)
        for f in d['features']:
            f['geometry']['coordinates'] = arred(f['geometry']['coordinates'])
            feats.append(f)
        print(' ', len(feats))
    gj = {'type': 'FeatureCollection', 'name': 'litologia_atlas_ambiente_apa',
          'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:OGC:1.3:CRS84'}}, 'features': feats}
    OUT.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(gj, ensure_ascii=False, separators=(',', ':'))
    with gzip.open(OUT / 'litologia.geojson.gz', 'wt', encoding='utf-8') as fh:
        fh.write(txt)
    val = {}
    for campo in ('codlito', 'comp_lit', 'per_geol', 'designa'):
        val[campo] = Counter(str(f['properties'].get(campo)) for f in feats).most_common()
    combos = Counter((f['properties'].get('codlito'), f['properties'].get('comp_lit'), f['properties'].get('designa')) for f in feats)
    val['codlito_comp_lit_designa'] = [[*k, n] for k, n in sorted(combos.items(), key=lambda x: (x[0][0] or 0))]
    (OUT / 'litologia_valores.json').write_text(json.dumps(val, ensure_ascii=False, indent=1), encoding='utf-8')
    print('GeoJSON:', round(len(txt) / 1e6, 1), 'MB sem compressão;', len(feats), 'polígonos')


if __name__ == '__main__':
    main()
