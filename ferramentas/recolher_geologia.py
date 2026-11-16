"""De Caminho, camada geológica (16 nov 2026). Corre no portátil (a nuvem não chega a estes servidores).

Recolhe, de fontes gratuitas, para a pasta geologia/ ao lado deste ficheiro (retoma o que faltar se correr de novo):
  ICNF  Inventário Nacional do Património Geológico, geossítios (sigservices.icnf.pt, BDG/Geossitios; dados abertos)
  LNEG  Geossítios (sig.lneg.pt, Geositios) — o mesmo inventário publicado pelo LNEG
  CML   Geomonumentos de Lisboa (serviços ArcGIS públicos da Câmara Municipal de Lisboa)
  OSM   Overpass (ODbL): sítios paleontológicos, afloramentos e formações com nome, grutas com nome
  e as condições de utilização (PDF do ICNF, página do geoportal do LNEG, licença dos itens da CML).
Uso:  py recolher_geologia.py
"""
import json, os, sys, time, urllib.parse, urllib.request

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geologia")
UA = {"User-Agent": "decaminho-recolha/1.0"}
ARCGIS = {
    "icnf_geossitios": "https://sigservices.icnf.pt/server/rest/services/BDG/Geossitios/MapServer",
    "lneg_geossitios": "https://sig.lneg.pt/server/rest/services/Geositios/MapServer",
    "cml_geomonumentos": "https://services.arcgis.com/1dSrzEWVQn5kHHyK/arcgis/rest/services/Geomonumentos_Percursos/FeatureServer",
    "cml_geomonumentos2": "https://services.arcgis.com/1dSrzEWVQn5kHHyK/arcgis/rest/services/GEOMONUMENTOSPercursos/FeatureServer",
}
PAGINAS = {
    "icnf_condicoes.pdf": "https://geocatalogo.icnf.pt/dados/condicoes_utilizacao.pdf",
    "lneg_geoportal.html": "https://geoportal.lneg.pt/pt/bds/geossitios/",
    "lneg_geoportal_en.html": "https://geoportal.lneg.pt/en/databases/geosites/",
    "cml_itens.json": "https://www.arcgis.com/sharing/rest/search?f=json&num=50&q=owner%3Amarco.morais_CML%20geomonumentos",
}
SERVIDORES = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
OSM = ('area["ISO3166-1"="PT"][admin_level=2]->.pt;'
       '( nwr(area.pt)["geological"]; nwr(area.pt)["natural"="cave_entrance"]["name"];'
       '  nwr(area.pt)["natural"~"^(arch|rock|stone|cliff|volcano|sinkhole|gorge|valley)$"]["name"]["wikidata"]; );'
       'out center tags qt;')


def baixar(url, timeout=300, dados=None):
    req = urllib.request.Request(url, data=dados, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get(url, timeout=300):
    return json.loads(baixar(url, timeout))


def gravar(nome, obj):
    with open(os.path.join(PASTA, nome), "w", encoding="utf-8") as h:
        json.dump(obj, h, ensure_ascii=False)


def camada(url):
    """Todas as entidades de uma camada ArcGIS, em WGS84, aos bocados."""
    info = get(url + "?f=json", 120)
    passo = min(int(info.get("maxRecordCount") or 1000), 1000)
    out, off = [], 0
    while True:
        q = urllib.parse.urlencode({"where": "1=1", "outFields": "*", "outSR": 4326, "f": "json",
                                    "resultOffset": off, "resultRecordCount": passo, "returnGeometry": "true"})
        try:
            d = get(url + "/query?" + q)
        except Exception as e:  # serviços antigos sem paginação
            if off:
                raise
            print("   sem paginação:", e, file=sys.stderr)
            d = get(url + "/query?" + urllib.parse.urlencode({"where": "1=1", "outFields": "*", "outSR": 4326,
                                                               "f": "json", "returnGeometry": "true"}))
            out += d.get("features", [])
            break
        if "error" in d:
            raise RuntimeError(d["error"])
        f = d.get("features", [])
        out += f
        if not f or not d.get("exceededTransferLimit"):
            break
        off += len(f)
    return {"info": info, "features": out}


def servico(nome, url):
    destino = nome + ".json"
    if os.path.exists(os.path.join(PASTA, destino)):
        print("já existe", destino)
        return
    print("serviço", nome, url)
    s = get(url + "?f=json", 120)
    res = {"url": url, "servico": s, "camadas": {}}
    for c in s.get("layers", []) + s.get("tables", []):
        if c.get("subLayerIds"):
            continue
        try:
            res["camadas"][str(c["id"])] = camada(f"{url}/{c['id']}")
            print("  camada", c["id"], c.get("name"), len(res["camadas"][str(c["id"])]["features"]))
        except Exception as e:
            print("  falhou camada", c["id"], c.get("name"), e, file=sys.stderr)
            res["camadas"][str(c["id"])] = {"erro": str(e)}
    gravar(destino, res)


def main():
    os.makedirs(PASTA, exist_ok=True)
    for nome, url in ARCGIS.items():
        try:
            servico(nome, url)
        except Exception as e:
            print("FALHOU", nome, e, file=sys.stderr)
    for nome, url in PAGINAS.items():
        p = os.path.join(PASTA, nome)
        if os.path.exists(p):
            continue
        try:
            with open(p, "wb") as h:
                h.write(baixar(url, 120))
            print("página", nome)
        except Exception as e:
            print("FALHOU", nome, e, file=sys.stderr)
            if os.path.exists(p):
                os.remove(p)
    p = os.path.join(PASTA, "osm_geologia.json")
    if not os.path.exists(p):
        dados = urllib.parse.urlencode({"data": "[out:json][timeout:600];" + OSM}).encode()
        for tentativa in range(3):
            for s in SERVIDORES:
                try:
                    gravar("osm_geologia.json", json.loads(baixar(s, 700, dados))["elements"])
                    print("osm ok")
                    return
                except Exception as e:
                    print("  overpass falhou", s, e, file=sys.stderr)
            time.sleep(60 * (tentativa + 1))


if __name__ == "__main__":
    main()
