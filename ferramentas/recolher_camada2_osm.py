"""De Caminho, camada 2 (OpenStreetMap por regras), 13 nov 2026.

Recolhe do Overpass (gratuito) os sítios que valem uma paragem e não são património classificado:
miradouros, cascatas, praias fluviais, árvores notáveis, museus, jardins e parques com nome conhecido,
e pastelarias com doces conventuais. Corre no portátil (a nuvem não chega ao Overpass).

Uso:  py recolher_camada2_osm.py      -> grava camada2_osm.json na mesma pasta
Dados © contribuidores do OpenStreetMap, licença ODbL.
"""
import json, os, sys, time, urllib.parse, urllib.request

SERVIDORES = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
AREA = 'area["ISO3166-1"="PT"][admin_level=2]->.pt;'
REGRAS = {
    "miradouro": 'nwr(area.pt)["tourism"="viewpoint"]["name"];',
    "cascata": 'nwr(area.pt)["waterway"="waterfall"]["name"];',
    "praia_fluvial": 'nwr(area.pt)["name"~"^Praia Fluvial",i];',
    "arvore_notavel": 'nwr(area.pt)["natural"="tree"]["denotation"~"natural_monument|landmark"];'
                      'nwr(area.pt)["natural"="tree"]["name"];',
    "museu": 'nwr(area.pt)["tourism"="museum"]["name"];',
    "jardim": 'nwr(area.pt)["leisure"~"^(garden|park)$"]["name"]["wikidata"];'
              'nwr(area.pt)["leisure"="garden"]["garden:type"~"botanical|historic"]["name"];',
    "doce_conventual": 'nwr(area.pt)["shop"~"^(pastry|bakery|confectionery)$"]["name"~"conventua|convento|mosteiro",i];'
                       'nwr(area.pt)["amenity"="cafe"]["name"~"conventua",i];',
}
CAMPOS = ["name", "wikidata", "wikipedia", "opening_hours", "website", "ele", "height", "species:pt", "species",
          "description", "fee", "access", "historic", "tourism", "leisure", "natural", "shop", "amenity", "denotation"]


def pedir(q):
    dados = urllib.parse.urlencode({"data": "[out:json][timeout:300];" + AREA + "(" + q + ");out center tags;"}).encode()
    for s in SERVIDORES:
        for tentativa in range(3):
            try:
                req = urllib.request.Request(s, data=dados, headers={"User-Agent": "decaminho-recolha/1.0"})
                with urllib.request.urlopen(req, timeout=360) as r:
                    return json.load(r)["elements"]
            except Exception as e:
                print("  falhou", s, tentativa + 1, e, file=sys.stderr)
                time.sleep(20 * (tentativa + 1))
    raise SystemExit("Overpass não respondeu.")


def main():
    out, vistos = [], set()
    for tipo, q in REGRAS.items():
        els = pedir(q)
        n = 0
        for e in els:
            k = (e["type"], e["id"])
            if k in vistos: continue
            lat = e.get("lat", e.get("center", {}).get("lat"))
            lon = e.get("lon", e.get("center", {}).get("lon"))
            if lat is None: continue
            t = e.get("tags", {})
            if t.get("access") in ("private", "no"): continue
            vistos.add(k); n += 1
            out.append({"osm": e["type"][0] + str(e["id"]), "tipo": tipo, "lat": round(lat, 5), "lon": round(lon, 5),
                        **{c: t[c] for c in CAMPOS if c in t}})
        print(tipo, n)
        time.sleep(5)
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "camada2_osm.json")
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump({"data": time.strftime("%Y-%m-%d"), "licenca": "ODbL, © contribuidores do OpenStreetMap",
                   "lugares": out}, f, ensure_ascii=False)
    print("Total", len(out), "->", caminho)


if __name__ == "__main__":
    main()
