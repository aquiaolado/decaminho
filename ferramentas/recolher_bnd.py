"""Procura na Biblioteca Nacional Digital (bndigital.bnportugal.gov.pt) as obras candidatas sem correspondência segura
no archive.org (16 nov 2026). Corre no portátil; só biblioteca padrão (+ pdftotext, se existir, para tirar o texto).

Escreve em dados/bibliografia/recolha/:
  obras_bnd.json        por obra: id, pesquisa, resultados candidatos, melhor correspondência (título, endereço, PURL,
                        PDF descarregável, licença indicada na página), e o que foi guardado
  textos/<id>--bnd<n>.txt.gz  texto (OCR embutido no PDF) das obras com "livre": true; se o PDF não tiver texto e
                        tiver menos de 80 MB, guarda-se o PDF em gzip (.pdf.gz)
Uso: python ferramentas/recolher_bnd.py
"""
import gzip, html, json, re, shutil, subprocess, tempfile, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / 'dados' / 'bibliografia'
OUT = RAIZ / 'recolha'
BND = 'https://bndigital.bnportugal.gov.pt'
UA = {'User-Agent': 'Mozilla/5.0 (decaminho-bibliografia/1.0; projeto pessoal, sem fins comerciais)'}
# correspondências seguras já obtidas no archive.org (ver obras_archive.json)
NO_ARCHIVE = {'BIB-402', 'BIB-013', 'BIB-325'}
LIMITE_PDF = 80 * 1024 * 1024
VAZIAS = set('de da do das dos e em para a o as os no na nos nas sua seu ao com por um uma'.split())


def get(url, binario=False):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                b = r.read()
                return b if binario else b.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            return None
        except Exception:
            time.sleep(5 * (k + 1))
    return None


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = s.replace('ph', 'f').replace('th', 't').replace('y', 'i')  # ortografia antiga
    s = re.sub(r'([a-z])\1', r'\1', s)  # Vasconcellos = Vasconcelos
    return re.sub(r'[^a-z0-9 ]', ' ', s)


def palavras(s):
    return [w for w in norm(s).split() if w not in VAZIAS and len(w) > 2]


def pesquisa(q):
    t = get(f'{BND}/records?' + urllib.parse.urlencode({'search': q, 'sort': '_score', 'perpage': 20}))
    if not t:
        return []
    return [{'endereco': BND + u, 'registo': html.unescape(re.sub(r'\s+', ' ', h)).strip()}
            for u, h in re.findall(r'<a href="(/records/item/[^"?]*)[^"]*"><h3>(.*?)</h3>', t)]


def pontua(o, reg):
    tit = palavras(o['titulo'])
    titulo_reg = reg.split(' / ')[0]
    pr = set(palavras(titulo_reg))
    p = sum(1 for w in tit if w in pr) / max(1, len(tit))
    ap = norm(o.get('autor', '')).split()[-1:] if o.get('autor') else []
    autor = bool(ap) and ap[0] in norm(reg)
    return round(p, 2), autor


def ficha(url):
    t = get(url) or ''
    m = re.search(r'href="(/viewer/(\d+)/download\?file=[^"]+type=pdf[^"]*)"', t)
    purl = re.search(r'https?://purl\.pt/\d+', t)
    lic = None
    if m:
        v = get(f'{BND}/viewer/{m.group(2)}/?offset=') or ''
        lm = re.search(r'href="(https?://creativecommons\.org/[^"]+)"', v)
        lic = lm.group(1) if lm else None
    return {'pdf': BND + html.unescape(m.group(1)) if m else None, 'purl': purl.group(0) if purl else None, 'licenca_pagina': lic}


def guarda(o, n, pdf_url):
    pasta = OUT / 'textos'
    pasta.mkdir(parents=True, exist_ok=True)
    b = get(pdf_url, binario=True)
    if not b or not b.startswith(b'%PDF'):
        return {'erro': 'PDF não descarregou'}
    res = {'pdf_mb': round(len(b) / 1e6, 1)}
    texto = ''
    if shutil.which('pdftotext'):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'a.pdf'; f.write_bytes(b)
            subprocess.run(['pdftotext', '-enc', 'UTF-8', str(f), str(f.with_suffix('.txt'))], capture_output=True)
            if f.with_suffix('.txt').exists():
                texto = f.with_suffix('.txt').read_text('utf-8', 'replace')
    letras = len(re.findall(r'[A-Za-zÀ-ÿ]', texto))
    if letras > 2000:
        nome = f"{o['id']}--bnd{n}.txt.gz"
        with gzip.open(pasta / nome, 'wt', encoding='utf-8') as fh:
            fh.write(texto)
        res.update(guardado=nome, tipo='texto (OCR do PDF)', letras=letras)
    elif len(b) < LIMITE_PDF:
        nome = f"{o['id']}--bnd{n}.pdf.gz"
        with gzip.open(pasta / nome, 'wb') as fh:
            fh.write(b)
        res.update(guardado=nome, tipo='PDF sem texto (gzip)')
    else:
        res.update(guardado=None, tipo='PDF sem texto, maior que 80 MB: não guardado')
    return res


def main():
    obras = json.loads((RAIZ / 'obras_candidatas.json').read_text('utf-8'))
    saida = []
    for o in obras:
        if o['id'] in NO_ARCHIVE:
            continue
        ap = o.get('autor', '').split()[-1] if o.get('autor') else ''
        q = ' '.join(palavras(o['titulo'])[:4] + ([ap] if ap else []))
        vistos, cands = set(), []
        for qq in (q, ' '.join(palavras(o['titulo'])[:4])):
            for r in pesquisa(qq):
                if r['endereco'] in vistos:
                    continue
                vistos.add(r['endereco'])
                p, autor = pontua(o, r['registo'])
                if p >= 0.5:
                    cands.append({**r, 'titulo_coincide': p, 'autor_coincide': autor})
            time.sleep(1)
        cands.sort(key=lambda c: (c['autor_coincide'], c['titulo_coincide']), reverse=True)
        seguros = [c for c in cands if c['autor_coincide'] and c['titulo_coincide'] >= 0.75]
        reg = {'id': o['id'], 'titulo_procurado': o['titulo'], 'autor': o.get('autor'), 'livre': o.get('livre'),
               'pesquisa': q, 'encontrado': bool(seguros), 'correspondencias': [], 'outros_candidatos': cands[:5] if not seguros else []}
        for n, c in enumerate(seguros[:6], 1):
            c.update(ficha(c['endereco']))
            c['tem_texto_descarregavel'] = bool(c['pdf'])
            if o.get('livre') is True and c['pdf']:
                c.update(guarda(o, n, c['pdf']))
            reg['correspondencias'].append(c)
            time.sleep(1)
        print(o['id'], 'encontrado' if seguros else '-', len(seguros), o['titulo'][:50], flush=True)
        saida.append(reg)
        (OUT / 'obras_bnd.json').write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
