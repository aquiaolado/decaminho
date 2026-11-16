"""Recolha OSM (Overpass) de património para o De Caminho -> osm-patrimonio-pt.jsonl.gz
Retoma: cada bloco fica em parciais/<nome>.json; se já existir, não volta a pedir."""
import json, os, sys, time, gzip, urllib.request, urllib.parse
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
PARC = os.path.join(AQUI, "parciais"); os.makedirs(PARC, exist_ok=True)
SERV = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
PT = 'area["ISO3166-1"="PT"][admin_level=2]->.pt;'

def bloco_a(b):
    f = ['["historic"]', '["tourism"]', '["amenity"="place_of_worship"]', '["building"~"^(church|chapel)$"]',
         '["man_made"]', '["natural"~"^(peak|cave_entrance|spring|beach)$"]', '["leisure"="park"]',
         '["waterway"="waterfall"]', '["railway"="station"]']
    return "".join(f'nwr["name"]{x}(area.pt)({b});' for x in f)

def bloco_b(b):
    f = ['["man_made"~"^(windmill|watermill|water_well|cross|lighthouse)$"]',
         '["historic"~"^(wayside_cross|wayside_shrine|mill|pillory|boundary_stone|oven)$"]',
         '["amenity"~"^(fountain|drinking_water|watering_place)$"]', '["craft"="oven"]',
         '["building"="chapel"]', '["amenity"="place_of_worship"][!"name"]']
    return "".join(f'nwr{x}(area.pt)({b});' for x in f)

ACORES, MADEIRA = "36.8,-31.4,39.8,-24.9", "32.3,-17.4,33.2,-16.2"
BLOCOS = [
    ("A_sul_1", "A", bloco_a("36.9,-9.1,38.4,-6.85")),
    ("A_sul_2", "A", bloco_a("38.4,-9.1,39.8,-6.85")),
    ("A_acores", "A", bloco_a(ACORES)),
    ("A_madeira", "A", bloco_a(MADEIRA)),
    ("B_cont_1", "B", bloco_b("36.9,-9.6,38.4,-6.1")),
    ("B_cont_2", "B", bloco_b("38.4,-9.6,39.6,-6.1")),
    ("B_cont_3", "B", bloco_b("39.6,-9.6,40.8,-6.1")),
    ("B_cont_4", "B", bloco_b("40.8,-9.6,42.2,-6.1")),
    ("B_acores", "B", bloco_b(ACORES)),
    ("B_madeira", "B", bloco_b(MADEIRA)),
]

def pedir(q):
    dados = urllib.parse.urlencode({"data": q}).encode()
    for tent in range(16):
        url = SERV[tent % 2]
        try:
            req = urllib.request.Request(url, data=dados, headers={"User-Agent": "decaminho-recolha/1.0"})
            with urllib.request.urlopen(req, timeout=360) as r:
                j = json.load(r)
            if j.get("remark") and "error" in j["remark"].lower():
                raise RuntimeError(j["remark"][:200])
            return j
        except Exception as e:
            print(f"  falhou {url} ({e}); espera 180 s", flush=True); time.sleep(180)
    raise SystemExit("desisti")

UTEIS = ["historic", "man_made", "amenity", "building", "tourism", "natural", "religion", "craft",
         "leisure", "waterway", "railway", "wikidata", "heritage"]

primeiro = True
for nome, grupo, corpo in BLOCOS:
    fp = os.path.join(PARC, nome + ".json")
    if os.path.exists(fp):
        continue
    if not primeiro: time.sleep(30)
    primeiro = False
    print("pedido", nome, flush=True)
    j = pedir(f"[out:json][timeout:300];{PT}({corpo});out center tags;")
    json.dump(j["elements"], open(fp, "w", encoding="utf-8"))
    print(f"  {len(j['elements'])} elementos", flush=True)

vistos, linhas = {}, []
cont_bloco, cont_tag = Counter(), Counter()
for nome, grupo, _ in BLOCOS:
    for e in json.load(open(os.path.join(PARC, nome + ".json"), encoding="utf-8")):
        oid = e["type"][0] + str(e["id"])
        lat = e.get("lat", e.get("center", {}).get("lat")); lon = e.get("lon", e.get("center", {}).get("lon"))
        if lat is None: continue
        cont_bloco[nome] += 1
        if oid in vistos: continue
        t = e.get("tags", {})
        o = {"id": oid, "lat": round(lat, 6), "lon": round(lon, 6)}
        if t.get("name"): o["name"] = t["name"]
        for k in UTEIS:
            if k in t: o[k] = t[k]
        vistos[oid] = 1; linhas.append(o)
        for k in ("historic", "man_made", "amenity", "building", "tourism", "natural", "craft"):
            if k in t: cont_tag[f"{k}={t[k]}"] += 1

saida = os.path.join(AQUI, "osm-patrimonio-pt.jsonl.gz")
with gzip.open(saida, "wt", encoding="utf-8") as g:
    for o in linhas: g.write(json.dumps(o, ensure_ascii=False) + "\n")
with open(os.path.join(AQUI, "contagens.txt"), "w", encoding="utf-8") as f:
    f.write(f"OSM via Overpass (ODbL), {time.strftime('%Y-%m-%d')}\nObjetos únicos: {len(linhas)}\n\nPor bloco (antes de tirar repetidos):\n")
    for n, _, _ in BLOCOS: f.write(f"  {n}: {cont_bloco[n]}\n")
    f.write("\nPor tag (objetos únicos, valores com 20+):\n")
    for k, v in cont_tag.most_common():
        if v >= 20: f.write(f"  {k}: {v}\n")
print("feito", len(linhas), os.path.getsize(saida))
