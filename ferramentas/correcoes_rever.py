#!/usr/bin/env python3
"""Revisão semanal das correções, sítios em falta e dicas (24 nov 2026; dicas aprovadas pelo Paulo a 24/11).

1. Folha para rever (uma vez por semana):
     python3 ferramentas/correcoes_rever.py --chave FICHEIRO_OU_CHAVE [--mes AAAA-MM] [--saida rever.csv]
   Lê decaminho.pt/correcoes/ver.php?k=…&formato=json e grava uma folha CSV (para o Excel, separada por ;) com uma coluna
   «aprovado» vazia. A chave está em /mnt/project-files/relatorios/chave-correcoes.txt (nunca no Git).
2. Publicar as dicas aprovadas (as linhas com tipo=dica e «sim» na coluna aprovado; o texto pode ser corrigido na folha):
     python3 ferramentas/correcoes_rever.py --publicar rever.csv ../asfeiras
   Junta-as a comum/interpretacoes.json (sitios.<código>.dicas[], estado «publicado»). Depois: ferramentas/roteiros_site.py
   (leva-as para r/d/interp.json) e aparecem em s/<código> («Quem lá foi conta»).
Correções e sítios em falta não se publicam por aqui: corrigem-se na base comum (lugares_patrimonio.json) como sempre.
Regras para aprovar uma dica: útil para quem vem a seguir; nada comercial; sem nomes nem telefones de terceiros; linguagem cuidada.
"""
import argparse, csv, json, sys, datetime, urllib.request, urllib.parse
from pathlib import Path

CAMPOS = ['quando', 'tipo', 'c', 'nome', 'la', 'lo', 'texto', 'contacto', 'credito']


def chave(v):
    p = Path(v)
    return p.read_text(encoding='utf-8').strip() if p.exists() else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chave'); ap.add_argument('--mes', default=datetime.date.today().strftime('%Y-%m'))
    ap.add_argument('--saida'); ap.add_argument('--site', default='https://decaminho.pt/')
    ap.add_argument('--publicar', nargs=2, metavar=('FOLHA', 'ASFEIRAS'))
    a = ap.parse_args()
    if a.publicar:
        folha, asf = a.publicar
        fi = Path(asf) / 'comum' / 'interpretacoes.json'; I = json.loads(fi.read_text(encoding='utf-8')); n = 0
        with open(folha, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter=';'):
                if r.get('tipo') != 'dica' or r.get('aprovado', '').strip().lower() not in ('sim', 's', 'x') or not r.get('c'): continue
                s = I.setdefault('sitios', {}).setdefault(r['c'], {'camadas': [], 'pecas': []})
                D = s.setdefault('dicas', [])
                if any(d.get('recebido') == r['quando'] for d in D): continue
                D.append({'texto': r['texto'].strip()[:280], 'assina': r.get('credito', '').strip()[:80], 'data': r['quando'][:10], 'recebido': r['quando'],
                          'estado': 'publicado', 'revisto': datetime.date.today().isoformat()})
                n += 1
        fi.write_text(json.dumps(I, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'{n} dicas publicadas em {fi}. A seguir: python3 ferramentas/roteiros_site.py no site.'); return
    if not a.chave: sys.exit('Falta --chave (ficheiro ou texto).')
    u = a.site + 'correcoes/ver.php?' + urllib.parse.urlencode({'k': chave(a.chave), 'mes': a.mes, 'formato': 'json'})
    req = urllib.request.Request(u, headers={'User-Agent': 'DeCaminho-revisao/1.0'})
    L = json.load(urllib.request.urlopen(req, timeout=60))['mensagens']
    out = a.saida or f'correcoes-{a.mes}.csv'
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS + ['aprovado'], delimiter=';'); w.writeheader()
        for x in L: w.writerow({k: x.get(k, '') for k in CAMPOS} | {'aprovado': ''})
    por = {}
    for x in L: por[x.get('tipo')] = por.get(x.get('tipo'), 0) + 1
    print(f'{len(L)} mensagens em {a.mes} ({", ".join(f"{k}: {v}" for k, v in sorted(por.items())) or "nenhuma"}) → {out}')


if __name__ == '__main__':
    main()
