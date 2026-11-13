"""De Caminho, camada 2 (OpenStreetMap por regras), 13 nov 2026.

Recolhe do Overpass (gratuito) os sítios que valem uma paragem e não são património classificado:
miradouros, cascatas, praias fluviais, árvores notáveis, museus, jardins e parques com nome conhecido,
e pastelarias com doces conventuais. Corre no portátil (a nuvem não chega ao Overpass).

Uso:  py recolher_camada2_osm.py      -> grava parciais/<tipo>.json e camada2_osm.json na mesma pasta
      (se algum tipo falhar, correr de novo mais tarde: retoma onde ficou)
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


PASTA = os.path.dirname(os.path.abspath(__file__))
PARCIAIS = os.path.join(PASTA, "parciais")


def pedir(q):
    """Um pedido ao Overpass, com paciência: 4 tentativas por servidor, à espera cada vez mais tempo. None se falhar."""
    dados = urllib.parse.urlencode({"data": "[out:json][timeout:600];" + AREA + "(" + q + ");out center tags;"}).encode()
    for tentativa in range(4):
        for s in SERVIDORES:
            try:
                req = urllib.request.Request(s, data=dados, headers={"User-Agent": "decaminho-recolha/1.0"})
                with urllib.request.urlopen(req, timeout=700) as r:
                    return json.load(r)["elements"]
            except Exception as e:
                print("  falhou", s, tentativa + 1, e, file=sys.stderr)
        time.sleep(60 * (tentativa + 1))
    return None


def main():
    """Grava cada tipo em parciais/<tipo>.json à medida que o recolhe; ao correr de novo, salta os que já lá estão.
    No fim junta tudo em camada2_osm.json (com a lista dos tipos que faltarem, se algum falhar)."""
    os.makedirs(PARCIAIS, exist_ok=True)
    for tipo, q in REGRAS.items():
        f = os.path.join(PARCIAIS, tipo + ".json")
        if os.path.exists(f):
            print(tipo, "já recolhido"); continue
        els = pedir(q)
        if els is None:
            print(tipo, "FALHOU (fica para a próxima vez)"); continue
        with open(f, "w", encoding="utf-8") as h: json.dump(els, h)
        print(tipo, len(els), "elementos")
        time.sleep(10)
    out, vistos, faltam = [], set(), []
    for tipo in REGRAS:
        f = os.path.join(PARCIAIS, tipo + ".json")
        if not os.path.exists(f):
            faltam.append(tipo); continue
        n = 0
        for e in json.load(open(f, encoding="utf-8")):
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
        print(" ", tipo, n)
    caminho = os.path.join(PASTA, "camada2_osm.json")
    with open(caminho, "w", encoding="utf-8") as h:
        json.dump({"data": time.strftime("%Y-%m-%d"), "licenca": "ODbL, © contribuidores do OpenStreetMap",
                   "faltam": faltam, "lugares": out}, h, ensure_ascii=False)
    print("Total", len(out), "->", caminho, ("| FALTAM: " + ", ".join(faltam)) if faltam else "| completo")


if __name__ == "__main__":
    main()
