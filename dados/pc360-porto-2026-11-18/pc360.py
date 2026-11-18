import re, json, time, sys, urllib.request, gzip, html as H
B="https://360.patrimoniocultural.gov.pt/"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
def get(u):
    r=urllib.request.Request(u,headers={"User-Agent":UA,"Accept":"text/html,*/*;q=0.8","Accept-Language":"pt-PT,pt;q=0.9","Accept-Encoding":"gzip"})
    for i in range(3):
        try:
            with urllib.request.urlopen(r,timeout=60) as f:
                d=f.read()
                if f.headers.get("Content-Encoding")=="gzip": d=gzip.decompress(d)
                return d.decode("utf8","replace")
        except Exception as e:
            print("erro",u,e,file=sys.stderr); time.sleep(5)
    return ""
F="filtros=%5Btipologia=visitas-virtuais%5D"
links=[];p=1
while True:
    u=B+"pt/explorar/itens"+("" if p==1 else f"/{p}")+"?"+F
    h=get(u); novos=[l for l in re.findall(r'href="(pt/explorar/itens/[^/"?]+/[^"?]+)"',h) if l not in links]
    print("pagina",p,len(novos),file=sys.stderr)
    if not novos: break
    links+=novos; p+=1; time.sleep(1.5)
def txt(s): return H.unescape(re.sub(r"<[^>]+>","",s)).strip()
out=[]
for l in links:
    h=get(B+l); time.sleep(1.5)
    info={}
    for t,v in re.findall(r'<div class="collection-detail-info-item">\s*<p class="title">(.*?)</p>(.*?)</div>',h,re.S):
        info[txt(t)]=re.sub(r"\s+"," ",txt(v))
    m=re.search(r'<h1[^>]*>(.*?)</h1>',h,re.S); titulo=txt(m.group(1)) if m else ""
    srcs=re.findall(r'data-src="([^"]+)"[^>]*data-type="iframe"',h)
    local=info.get("Local","")
    partes=[x.strip() for x in local.split(",")]
    imovel=l.split("/")[3]
    out.append({"nome":re.sub(r"\s*-\s*Visita Virtual\s*$","",titulo,flags=re.I),"titulo":titulo,
      "imovel_slug":imovel,"local":local,
      "distrito":partes[1] if len(partes)>1 else None,"concelho":partes[2] if len(partes)>2 else None,
      "freguesia":", ".join(partes[3:]) or None if len(partes)>3 else None,
      "url_visita":srcs[0] if srcs else None,"urls_visita_extra":srcs[1:],
      "url_ficha":B+l,"info":info})
    print(len(out),titulo,srcs[:1],file=sys.stderr)
json.dump({"fonte":"https://360.patrimoniocultural.gov.pt (tipologia=visitas-virtuais)","recolhido_em":time.strftime("%Y-%m-%d"),"total":len(out),"registos":out},open(sys.argv[1],"w",encoding="utf8"),ensure_ascii=False,indent=1)
