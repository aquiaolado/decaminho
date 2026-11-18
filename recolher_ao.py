"""Recolhe a lista pública de lugares do Atlas Obscura em Portugal.
Só nome, terra, endereço e coordenadas (sem descrições nem fotos).
Uso: py recolher_ao.py
"""
import json
import re
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.atlasobscura.com"
LISTA = BASE + "/things-to-do/portugal/places?page={}"
SAIDA = Path(__file__).with_name("ao_portugal.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
MAX_PAGINAS = 20
PAUSA = 3


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def coords(cartao):
    for el in [cartao] + cartao.find_all(True):
        a = el.attrs
        for la, lo in (("data-lat", "data-lng"), ("data-lat", "data-lon"),
                       ("data-latitude", "data-longitude"),
                       ("data-coordinates-lat", "data-coordinates-lng")):
            if la in a and lo in a:
                return num(a[la]), num(a[lo])
        if "data-coordinates" in a:
            m = re.findall(r"-?\d+\.\d+", a["data-coordinates"])
            if len(m) >= 2:
                return num(m[0]), num(m[1])
    return None, None


def cartoes(html):
    sopa = BeautifulSoup(html, "html.parser")
    vistos, saida = set(), []
    # Só os cartões de lugar da lista (os «nav-card» são sugestões de outros países)
    for a in sopa.select('a[href^="/places/"][data-type="Place"]'):
        if a.get("data-country") and a["data-country"] != "Portugal":
            continue
        url = BASE + a["href"].split("?")[0]
        if url in vistos:
            continue
        nome_el = a.select_one(".Card__heading, h3")
        terra_el = a.select_one(".Card__hat")
        nome = nome_el.get_text(" ", strip=True) if nome_el else ""
        terra = terra_el.get_text(" ", strip=True) if terra_el else ""
        if not nome:
            continue
        vistos.add(url)
        lat, lon = coords(a)
        saida.append({"nome": nome, "terra": terra, "url": url,
                      "lat": lat, "lon": lon})
    return saida


def main():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8"})
    todos, urls, bloqueios = [], set(), 0
    for p in range(1, MAX_PAGINAS + 1):
        r = s.get(LISTA.format(p), timeout=30)
        if r.status_code == 403 or "cf-chl" in r.text or "Just a moment" in r.text[:2000]:
            bloqueios += 1
            print(f"página {p}: bloqueado ({r.status_code})")
            if bloqueios >= 2:
                print("Site bloqueou; parei.")
                sys.exit(2)
            time.sleep(PAUSA * 3)
            r = s.get(LISTA.format(p), timeout=30)
            if r.status_code != 200:
                print("Site bloqueou; parei.")
                sys.exit(2)
        if r.status_code != 200:
            print(f"página {p}: estado {r.status_code}; parei.")
            break
        novos = [c for c in cartoes(r.text) if c["url"] not in urls]
        print(f"página {p}: {len(novos)} lugares")
        if not novos:
            break
        for c in novos:
            urls.add(c["url"])
            todos.append(c)
        time.sleep(PAUSA)
    SAIDA.write_text(json.dumps(todos, ensure_ascii=False, indent=1), encoding="utf-8")
    com_coord = sum(1 for c in todos if c["lat"] is not None)
    print(f"Total: {len(todos)} lugares ({com_coord} com coordenadas) -> {SAIDA.name}")


if __name__ == "__main__":
    main()
