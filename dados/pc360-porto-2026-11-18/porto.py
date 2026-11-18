import json,re,sys,time,urllib.request,html as H
UA={"User-Agent":"Mozilla/5.0"}
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
tipos={t['id']:t['name'] for t in get("https://shopinporto.porto.pt/wp-json/wp/v2/tipologia?per_page=100")}
zonas={t['id']:t['name'] for t in get("https://shopinporto.porto.pt/wp-json/wp/v2/zona_da_cidade?per_page=100")}
L=[];p=1
while True:
    try: d=get(f"https://shopinporto.porto.pt/wp-json/wp/v2/loja?tipo=39&per_page=100&page={p}")
    except Exception: break
    if not d: break
    L+=d;p+=1;time.sleep(1)
def ano(t):
    t=t or ""
    for pat in [r"(?:desde|fundad[oa]s?|inaugurad[oa]s?|abriu|abertura|nasceu|criad[oa]|em funcionamento desde)[^.]{0,40}?\b(1[6-9]\d\d|20[0-2]\d)\b", r"\b(1[6-9]\d\d)\b"]:
        m=re.search(pat,t,re.I)
        if m: return int(m.group(1))
    return None
out=[]
for x in L:
    desc=H.unescape(re.sub(r"<[^>]+>","",x.get('pequena_descrio') or "")).strip()
    a=ano(desc)
    f=lambda k: (x.get(k) or None)
    lat,lon=f('latitude'),f('longitude')
    out.append({"nome":H.unescape(x['title']['rendered']),"morada":f('rua'),"codigo_postal":f('cdigo_de_postal'),"localidade":"Porto",
      "zona":", ".join(zonas.get(i,"") for i in x.get('zona_da_cidade',[])) or None,
      "tipologia":", ".join(tipos.get(i,"") for i in x.get('tipologia',[])) or None,
      "ano_abertura":a,"ano_abertura_origem":"extraído do texto da descrição (confirmar)" if a else None,
      "lat":float(lat) if lat else None,"lon":float(lon) if lon else None,
      "descricao":desc or None,"horario":f('horario-geral'),"website":f('website'),
      "url_fonte":f"https://shopinporto.porto.pt/loja/{x['slug']}/","id_shopinporto":x['id']})
json.dump({"fonte":"Câmara Municipal do Porto – Shop in Porto, lojas com o selo Porto de Tradição (https://shopinporto.porto.pt/lojas/porto-de-tradicao/; API wp-json loja?tipo=39)",
 "recolhido_em":time.strftime("%Y-%m-%d"),"total":len(out),"registos":out},open(sys.argv[1],"w",encoding="utf8"),ensure_ascii=False,indent=1)
print(len(out),sum(1 for o in out if o['lat']),sum(1 for o in out if o['ano_abertura']))
