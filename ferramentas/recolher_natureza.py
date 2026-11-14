"""De Caminho, camada 2: natureza e percursos (13 nov 2026). Corre no portátil (a nuvem não chega a estes servidores).

Recolhe, de fontes gratuitas, para a pasta natureza/ ao lado deste ficheiro (retoma onde ficou se correr de novo):
  OpenStreetMap (Overpass, ODbL): percursos pedestres (relações route=hiking/foot), áreas protegidas (polígonos),
     estradas com scenic=yes e relações route=road com nome, praias com nome e zonas balneares (leisure=bathing_place).
  Turismo de Portugal, dados abertos (CC BY 4.0): catálogo dos serviços TDP e todas as camadas OpenData com praias,
     bandeira azul, percursos, rotas, áreas protegidas ou estradas/rotas panorâmicas.
Uso:  py recolher_natureza.py
"""
import json, os, sys, time, urllib.parse, urllib.request

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "natureza")
UA = {"User-Agent": "decaminho-recolha/1.0"}
SERVIDORES = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
              "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
AREA = 'area["ISO3166-1"="PT"][admin_level=2]->.pt;'
OSM = {
    # relações de percursos pedestres: etiquetas + traçado das vias (para calcular início, comprimento e se é circular)
    "osm_percursos": 'rel(area.pt)["route"~"^(hiking|foot)$"]->.r; .r out body; way(r.r); out geom qt;',
    # áreas protegidas (rede nacional, regionais, locais): polígonos
    "osm_areas": '( rel(area.pt)["boundary"="protected_area"]["name"]; way(area.pt)["boundary"="protected_area"]["name"];'
                 '  rel(area.pt)["leisure"="nature_reserve"]["name"]; way(area.pt)["leisure"="nature_reserve"]["name"]; ); out tags geom qt;',
    "osm_estradas": 'way(area.pt)["highway"]["scenic"="yes"]; out tags geom qt; rel(area.pt)["route"="road"]["name"]; out tags;',
    "osm_praias": '( nwr(area.pt)["natural"="beach"]["name"]; nwr(area.pt)["leisure"="bathing_place"]; ); out center tags qt;',
}
TDP = "https://geo.turismodeportugal.pt/server/rest/services/TDP"
PALAVRAS = ("praia", "ba", "bandeira", "percurs", "pedestre", "walking", "rota", "rotas", "panor", "cenic", "protegid",
            "natureza", "natural", "balnear", "ciclo", "trilho", "geoparque", "miradouro")


def get(url, dados=None, timeout=900):
    req = urllib.request.Request(url, data=dados, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def overpass(q):
    dados = urllib.parse.urlencode({"data": "[out:json][timeout:900][maxsize:2000000000];" + AREA + q}).encode()
    for tentativa in range(4):
        for s in SERVIDORES:
            try:
                return get(s, dados, 1000)["elements"]
            except Exception as e:
                print("  falhou", s, tentativa + 1, e, file=sys.stderr)
        time.sleep(60 * (tentativa + 1))
    return None


def gravar(nome, obj):
    with open(os.path.join(PASTA, nome + ".json"), "w", encoding="utf-8") as h:
        json.dump(obj, h, ensure_ascii=False)


def camada_tdp(url):
    """Todas as entidades de uma camada ArcGIS, em WGS84, aos bocados."""
    info = get(url + "?f=json", timeout=120)
    out, off = [], 0
    while True:
        q = urllib.parse.urlencode({"where": "1=1", "outFields": "*", "outSR": 4326, "f": "json",
                                    "resultOffset": off, "resultRecordCount": 1000, "returnGeometry": "true"})
        d = get(url + "/query?" + q, timeout=300)
        fs = d.get("features", [])
        out += fs
        if not fs or not d.get("exceededTransferLimit"): break
        off += len(fs)
    return {"url": url, "info": {k: info.get(k) for k in ("name", "description", "copyrightText", "geometryType", "fields")}, "features": out}


def main():
    os.makedirs(PASTA, exist_ok=True)
    for nome, q in OSM.items():
        if os.path.exists(os.path.join(PASTA, nome + ".json")):
            print(nome, "já recolhido"); continue
        els = overpass(q)
        if els is None: print(nome, "FALHOU (correr de novo mais tarde)"); continue
        gravar(nome, {"data": time.strftime("%Y-%m-%d"), "licenca": "ODbL, © contribuidores do OpenStreetMap", "elements": els})
        print(nome, len(els), "elementos"); time.sleep(15)
    # Turismo de Portugal: catálogo e camadas que interessam
    try:
        cat = get(TDP + "?f=json", timeout=120)
        gravar("tdp_catalogo", cat)
        for s in cat.get("services", []):
            nome = s["name"].split("/")[-1]
            if not any(p in nome.lower() for p in PALAVRAS): continue
            base = "https://geo.turismodeportugal.pt/server/rest/services/" + s["name"] + "/" + s["type"]
            try:
                srv = get(base + "?f=json", timeout=120)
                for ly in srv.get("layers", []):
                    f = "tdp_" + nome + "_" + str(ly["id"])
                    if os.path.exists(os.path.join(PASTA, f + ".json")): continue
                    try:
                        c = camada_tdp(base + "/" + str(ly["id"]))
                        c["servico"] = {k: srv.get(k) for k in ("serviceDescription", "description", "copyrightText")}
                        gravar(f, c); print(f, len(c["features"]))
                    except Exception as e: print("  camada falhou", f, e, file=sys.stderr)
            except Exception as e: print("  serviço falhou", nome, e, file=sys.stderr)
    except Exception as e:
        print("Turismo de Portugal FALHOU:", e, file=sys.stderr)
    print("Fim. Ficheiros em", PASTA)


if __name__ == "__main__":
    main()
