#!/usr/bin/env python3
"""Gera o palavras.js do site a partir da base comum (16 nov 2026): «Palavras do caminho».

- As palavras: família «glossario» de comum/notas_genericas.json (campos opcionais grupo, nivel, esquema). A lista de
  palavras partiu do glossário do vol. IX da coleção «Portugal Património»; as explicações são todas escritas de raiz.
- Os esquemas «Ler uma igreja», «Ler um castelo»…: comum/esquemas.json (as partes) + os desenhos, que estão aqui (DESENHOS),
  com a posição de cada número no desenho, pela mesma ordem dos elementos.
- As cartas dos santos: família «santo» com o campo «carta» (atributos, ícones, padroeiro, festa, fotografias reais). Os ícones
  dos atributos são desenhados aqui (ICONES). As fotografias (carta.fotos, carta.commons) vêm do ferramentas/santos_fotos.py. A lista dos locais de cada santo usa a mesma deteção do genericas_site.py.
- «Quantos santos há?»: invocações contadas nos nomes das igrejas, capelas e ermidas dos nossos locais.

Correr: python3 ferramentas/palavras_site.py ../asfeiras   e depois python3 ferramentas/versao_locais.py
Usam-no o index.html (palavras sublinhadas nas fichas, «A minha visita», esquemas, cartas) e a página palavras/.
"""
import json, pathlib, re, sys
from collections import Counter

raiz = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz / 'ferramentas'))
import genericas_site as GS  # noqa: E402
import esquemas_desenhos as ED  # noqa: E402
import esquemas_cor as EC  # noqa: E402  (traço tirado do desenho a cores, lote 8 em diante)

CAB = ('// Palavras do caminho, esquemas «Ler um monumento» e cartas dos santos do De Caminho. Gerado por '
       'ferramentas/palavras_site.py a partir de comum/notas_genericas.json e comum/esquemas.json (base comum): não editar à mão. '
       'Textos e desenhos próprios, licença CC BY 4.0.\nconst PALAVRAS = ')

GRUPOS = {'igreja': 'Igreja por dentro', 'fachada': 'Fachadas, portas e janelas', 'castelo': 'Castelos e fortalezas',
          'claustro': 'Mosteiros e claustros', 'pelourinho': 'Pelourinhos', 'arqueologia': 'Pré-história e arqueologia',
          'romano': 'Romanos', 'historia': 'História e instituições', 'estilo': 'Estilos', 'popular': 'Casas, água e campo',
          'materiais': 'Pedras e materiais', 'iconografia': 'Quem é quem nos altares', 'natureza': 'Natureza',
          'classificacao': 'Classificação do património', 'engenhos': 'Pontes, faróis e engenhos', 'heraldica': 'Brasões'}

# Ícones dos atributos dos santos (40×40, só traço). Desenhos simples, feitos para o De Caminho.
ICONES = {
 'chaves': '<circle cx="12" cy="12" r="6"/><path d="M16 16l16 16M26 26l4-4M30 30l3-3"/><circle cx="28" cy="12" r="5"/><path d="M24.5 15.5L10 30M14 26l-3-3M11 29l-3-3"/>',
 'galo': '<path d="M12 30c0-9 5-14 13-14l3-5 3 2-2 4c3 3 3 8 0 12z"/><path d="M28 11l2-4 2 3 2-2v4"/><path d="M14 30l-6 4M18 31v5M24 31v5"/><path d="M12 22c-4-2-6-6-5-10 3 2 5 5 6 8"/>',
 'menino': '<circle cx="20" cy="10" r="5"/><path d="M12 36c0-10 3-18 8-18s8 8 8 18z"/><path d="M14 22l-5-4M26 22l5-4"/><circle cx="20" cy="10" r="8" stroke-dasharray="2 2"/>',
 'livro': '<path d="M6 10c5-2 10-2 14 1 4-3 9-3 14-1v20c-5-2-10-2-14 1-4-3-9-3-14-1z"/><path d="M20 11v20"/>',
 'lirio': '<path d="M20 36V14"/><path d="M20 14c-2-6-6-8-9-7 1 4 4 7 9 7zM20 14c2-6 6-8 9-7-1 4-4 7-9 7zM20 14c-2-4-1-8 0-10 1 2 2 6 0 10z"/><path d="M20 26c-4-1-7 0-9 3M20 22c4-1 7 0 9 3"/>',
 'crescente': '<path d="M8 22a13 13 0 0 0 24 0 15 15 0 0 1-24 0z"/><path d="M8 22c6 7 18 7 24 0"/>',
 'estrelas': '<path d="M20 4l2 5h5l-4 3 2 5-5-3-5 3 2-5-4-3h5z"/><path d="M8 20l1 3h3l-2 2 1 3-3-2-3 2 1-3-2-2h3zM32 20l1 3h3l-2 2 1 3-3-2-3 2 1-3-2-2h3z"/>',
 'coroa': '<path d="M7 30l-2-16 8 7 7-11 7 11 8-7-2 16z"/><path d="M7 34h26"/>',
 'cordeiro': '<path d="M9 24c-3-1-3-6 1-7 0-4 5-5 7-3 2-3 7-2 8 1 4-1 7 3 5 6 2 3-1 6-4 5H11"/><path d="M12 25v8M18 25v8M24 25v8M29 24v8"/><path d="M30 18l4-2v5"/>',
 'cruz': '<path d="M20 4v32M11 13h18"/>',
 'flechas': '<path d="M6 34L30 10M30 10l-1 6M30 10l-6 1M10 22l20 6M30 28l-5 3M30 28l-4-4M14 6l8 26M22 32l-4-3M22 32l2-5"/>',
 'arvore': '<path d="M20 36V18M20 24l-6-6M20 21l6-6"/><path d="M20 4c8 0 13 5 12 11-1 5-6 6-12 5-6 1-11 0-12-5-1-6 4-11 12-11z"/>',
 'chagas': '<path d="M12 34V20c0-3 2-4 4-4h0V8c0-2 3-2 3 0v8-10c0-2 3-2 3 0v10-8c0-2 3-2 3 0v12 4c2-3 5-3 5 0l-4 8c-2 4-4 6-8 6"/><circle cx="20" cy="24" r="2" fill="currentColor"/>',
 'cordao': '<path d="M20 4v32"/><circle cx="20" cy="14" r="2.5"/><circle cx="20" cy="22" r="2.5"/><circle cx="20" cy="30" r="2.5"/><path d="M8 6c4 2 8 2 12 0"/>',
 'balanca': '<path d="M20 6v28M12 34h16M8 12h24"/><path d="M8 12l-4 10h8zM32 12l-4 10h8z"/><path d="M4 22a4 3 0 0 0 8 0M28 22a4 3 0 0 0 8 0"/>',
 'espada': '<path d="M20 2l3 5v19h-6V7z"/><path d="M12 26h16M20 26v8"/><circle cx="20" cy="36" r="2"/>',
 'asas': '<path d="M20 22C14 10 6 8 3 9c2 5 4 11 9 13-3 1-5 3-6 5 5 0 10-1 14-5zM20 22c6-12 14-14 17-13-2 5-4 11-9 13 3 1 5 3 6 5-5 0-10-1-14-5z"/>',
 'cavalo': '<path d="M8 22c1-6 6-8 12-8l6-6 2 3c4 1 6 4 6 7l-3 1-3-2v7l-2 10M10 22l-2 12M14 25l1 9M26 26l-1 8"/><path d="M8 22c3 3 9 3 15 2"/>',
 'capa': '<path d="M8 8c4 2 8 3 12 3s8-1 12-3l-2 28H10z"/><path d="M20 11v25" stroke-dasharray="3 2"/>',
 'nuvens': '<path d="M8 28a5 5 0 0 1 1-10 7 7 0 0 1 13-3 6 6 0 0 1 10 3 5 5 0 0 1 0 10z"/><path d="M14 34h14"/>',
 'coracao': '<path d="M20 34L7 21a7 7 0 0 1 13-9 7 7 0 0 1 13 9z"/><path d="M28 6L14 26"/>',
 'concha': '<path d="M20 34L6 14a16 14 0 0 1 28 0z"/><path d="M20 34L12 9M20 34L16 6M20 34V5M20 34L24 6M20 34l8-25"/><path d="M15 34h10"/>',
 'bordao': '<path d="M14 36L26 4"/><path d="M24 9c3 0 5 2 5 4"/>',
 'cabaca': '<circle cx="20" cy="26" r="8"/><circle cx="20" cy="13" r="5"/><path d="M20 8V4M17 4h6"/>',
 'baculo': '<path d="M20 36V14c0-6 3-10 8-10 4 0 6 3 6 6s-2 5-5 5c-2 0-3-1-3-3"/>',
 'corvo': '<path d="M6 24c4-6 10-9 16-9l4-3 6 1-4 3c3 3 3 8 0 11l-8 3H12z"/><path d="M16 29l-2 7M20 29v7M8 24l-4 4h8"/><circle cx="27" cy="15" r="1" fill="currentColor"/>',
 'faca': '<path d="M6 30L28 8c3-1 5 1 4 4L14 30z"/><path d="M14 30l-6 6M10 26l-4 4"/>',
 'grelha': '<rect x="6" y="10" width="28" height="18" rx="2"/><path d="M6 16h28M6 22h28M13 10v18M20 10v18M27 10v18M8 28l-2 6M32 28l2 6"/>',
 'palma': '<path d="M14 36c2-10 6-20 14-30"/><path d="M17 26c-4-1-7 0-9 2M19 20c-4-2-7-2-9 0M22 14c-3-2-6-3-8-2M17 26c3-3 7-4 10-3M19 20c3-3 7-4 9-3M22 14c2-3 5-4 7-4"/>',
 'barco': '<path d="M4 26h32l-5 8H9z"/><path d="M20 26V4l11 18H20M18 8L9 22h9"/>',
 'globo': '<circle cx="20" cy="24" r="11"/><path d="M9 24h22M20 13c-5 6-5 16 0 22M20 13c5 6 5 16 0 22M20 13V4M16 7h8"/>',
 'roda': '<circle cx="20" cy="20" r="11"/><circle cx="20" cy="20" r="3"/><path d="M20 9V4M20 36v-5M9 20H4M36 20h-5M12 12L8 8M28 28l4 4M28 12l4-4M12 28l-4 4M20 17V9M20 23v8M17 20H9M23 20h8"/>',
 'rosario': '<circle cx="20" cy="15" r="10" stroke-dasharray="1.5 3"/><path d="M20 25v6M17 31h6M20 31v6"/>',
 'mitra': '<path d="M10 34V16L20 4l10 12v18z"/><path d="M20 4v30M10 24h20"/>',
 'velas': '<path d="M12 36L26 8M28 36L14 8"/><path d="M26 8c0-2 1-3 1-4 1 1 2 2 1 4zM14 8c0-2-1-3-1-4-1 1-2 2-1 4z"/>',
 'muleta': '<path d="M14 6h12M17 6l3 10 3-10M20 16v20M17 24h6M18 36h4"/>',
 'dragao': '<path d="M4 30c6 2 10-2 12-6 2-4 6-6 10-4 3 1 5-1 6-3l4 2-3 3c-2 6-8 8-12 6-3 4-8 8-17 6z"/><path d="M18 22l-2-8 6 5 2-7 3 8"/><path d="M33 17l2-3"/>',
 'neve': '<path d="M20 4v32M6 12l28 16M6 28l28-16"/><path d="M17 7l3 3 3-3M17 33l3-3 3 3M6 17l4-1-1-4M34 23l-4 1 1 4M6 23l4 1-1 4M34 17l-4-1 1-4"/>',
 'aspa': '<path d="M8 6l24 28M32 6L8 34" stroke-width="4"/>',
 'escapulario': '<rect x="8" y="20" width="9" height="12" rx="1"/><rect x="23" y="20" width="9" height="12" rx="1"/><path d="M12 20C12 8 28 8 28 20"/><path d="M11 25h3M26 25h3"/>',
 'cao': '<path d="M8 20h18l4-6 3 1 2 4-3 2v9M8 20c-2 0-4-2-4-4M10 20v12M14 22v10M24 22v10"/><path d="M30 14l-1-4 3 2"/>',
 'tocha': '<path d="M17 18h6l-2 18h-2z"/><path d="M20 4c4 4 5 8 3 12h-6c-2-4 0-8 3-12z"/>',
 'olhos': '<ellipse cx="20" cy="28" rx="16" ry="5"/><path d="M8 20c2-3 6-3 8 0-2 3-6 3-8 0zM24 20c2-3 6-3 8 0-2 3-6 3-8 0z"/><circle cx="12" cy="20" r="1.2" fill="currentColor"/><circle cx="28" cy="20" r="1.2" fill="currentColor"/>',
 'serrote': '<path d="M6 26l22-14 4 6-22 14z"/><path d="M8 28l2 3 2-3 2 3 2-3 2 3 2-3 2 3 2-3 2 3"/><path d="M28 12l6-4 2 4-4 6"/>',
 'vela': '<rect x="15" y="16" width="10" height="18" rx="1"/><path d="M20 16v-3"/><path d="M20 12c-2-2-2-5 0-8 2 3 2 6 0 8z"/><path d="M10 34h20"/>',
 'pomba': '<path d="M6 22c6 0 10-2 14-6 2-4 6-6 10-5l4 2-4 1c0 6-4 11-12 12l-4 6-2-6c-3-1-5-2-6-4z"/><path d="M18 18c-3-5-7-8-12-8 1 5 5 8 10 9"/>',
 'leao': '<circle cx="12" cy="16" r="7" stroke-dasharray="2 1.5"/><circle cx="12" cy="16" r="4"/><path d="M18 20h12c3 0 4 3 4 6v8M10 23v11M16 24v10M28 26v8M34 24c2-2 3-5 1-7"/>',
 'custodia': '<circle cx="20" cy="14" r="5"/><path d="M20 3v4M20 21v4M9 14h4M27 14h4M12 6l3 3M28 6l-3 3M12 22l3-3M28 22l-3-3"/><path d="M20 25v6M14 36l6-5 6 5z"/>',
 'pedras': '<path d="M6 30l4-7 7 1 2 7-6 3zM20 30l3-8 8-1 4 7-5 5z"/><path d="M13 18l3-6 7 0 2 6-6 3z"/>',
 'torre': '<path d="M12 36V10h16v26"/><path d="M12 10V5h4v3h3V5h2v3h3V5h4v5"/><path d="M16 18v4M20 18v4M24 18v4M18 30h4v6h-4z"/>',
 'raio': '<path d="M24 3L10 22h9l-4 15 15-20h-9z"/>',
 'pao': '<path d="M6 24c0-7 6-11 14-11s14 4 14 11c0 3-2 4-4 4H10c-2 0-4-1-4-4z"/><path d="M14 16l-2 6M20 14v7M26 16l2 6"/>',
 'agua': '<path d="M4 14c4-3 8-3 12 0s8 3 12 0 6-2 8-1M4 22c4-3 8-3 12 0s8 3 12 0 6-2 8-1M4 30c4-3 8-3 12 0s8 3 12 0 6-2 8-1"/>',
 'lanca': '<path d="M6 36L32 6"/><path d="M32 6l-8 2 6 6zM12 24l4 4"/>',
 'porco': '<path d="M7 20c0-6 6-9 13-9s13 3 13 9-6 9-13 9S7 26 7 20z"/><path d="M33 18h3v5h-3M11 27v7M17 29v5M24 29v5M29 27v7M10 13l-2-4 5 2"/><circle cx="28" cy="17" r="1" fill="currentColor"/>',
 'sino': '<path d="M10 30c2-2 2-6 2-12a8 8 0 0 1 16 0c0 6 0 10 2 12z"/><path d="M8 30h24M20 6V3"/><circle cx="20" cy="33" r="2.5"/>',
 'tau': '<path d="M8 8h24M20 8v28" stroke-width="4"/>',
 'espinhos': '<circle cx="20" cy="20" r="10"/><circle cx="20" cy="20" r="6"/><path d="M20 8l-2-4M30 16l4-2M28 28l3 3M12 28l-3 3M10 16l-4-2M24 9l2-4M15 31l-1 4M26 31l1 4"/>',
 'menina': '<circle cx="20" cy="11" r="5"/><path d="M13 36l4-18h6l4 18z"/><path d="M15 11c0 4-2 7-4 8M25 11c0 4 2 7 4 8"/>',
 # cartas novas (17 nov 2026)
 'esquadro': '<path d="M8 6v26h26"/><path d="M14 6v20h20"/><path d="M8 6h6M34 26v6"/><path d="M8 12h3M8 18h3M8 24h3M20 32v-3M26 32v-3"/>',
 'bolsas': '<path d="M7 22c-4 4-3 12 4 12s8-8 4-12z"/><path d="M8 22h6M9 19l2 3 2-3"/><path d="M16 12c-4 4-3 12 4 12s8-8 4-12z"/><path d="M17 12h6M18 9l2 3 2-3"/><path d="M25 22c-4 4-3 12 4 12s8-8 4-12z"/><path d="M26 22h6M27 19l2 3 2-3"/>',
 'ponte': '<path d="M3 18h34"/><path d="M3 22h34"/><path d="M6 34a14 12 0 0 1 28 0"/><path d="M6 22v12M34 22v12"/><path d="M3 34h3M34 34h3"/><path d="M8 18v-4M14 18v-4M20 18v-4M26 18v-4M32 18v-4"/>',
 'rosas': '<circle cx="13" cy="15" r="6"/><path d="M13 12a3 3 0 1 1-3 3"/><circle cx="27" cy="13" r="5"/><path d="M27 11a2 2 0 1 1-2 2"/><circle cx="20" cy="24" r="6"/><path d="M20 21a3 3 0 1 1-3 3"/><path d="M6 28c6 8 22 8 28 0"/>',
 'gravida': '<circle cx="18" cy="8" r="4"/><path d="M14 36l1-14c0-6 1-9 3-9s4 2 5 5"/><path d="M22 18c7 2 8 11 1 14"/><path d="M23 32l-1 4"/><path d="M18 21c2 1 3 3 4 4"/>',
 'ancora': '<circle cx="20" cy="7" r="3"/><path d="M20 10v25M13 15h14"/><path d="M7 24c1 7 6 11 13 11s12-4 13-11"/><path d="M7 24l-3 3M7 24l4 1M33 24l3 3M33 24l-4 1"/>',
}

# Desenhos dos esquemas (SVG próprio) e posição dos números, pela ordem dos elementos de comum/esquemas.json.
L = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'
DESENHOS = {
 'igreja': ('0 0 300 345',
  f'<g {L}><rect x="20" y="300" width="260" height="38" rx="4" stroke-dasharray="5 4" opacity=".6"/>'
  '<path d="M100 300V150H50v-40h60V40c0-14 18-24 40-24s40 10 40 24v70h60v40h-50v150h-36M136 300h-36"/>'
  '<path d="M110 110h80" stroke-width="4"/><path d="M118 38h64" stroke-width="3"/><rect x="135" y="48" width="30" height="12"/><rect x="145" y="44" width="10" height="5"/>'
  '<path d="M100 166c-8 0-8 16 0 16"/><rect x="52" y="114" width="10" height="14"/><rect x="238" y="114" width="10" height="14"/>'
  '<path d="M200 225h18v40h-18"/><circle cx="116" cy="284" r="7"/><circle cx="178" cy="292" r="3"/>'
  '<path d="M100 262h100" stroke-dasharray="4 3"/><rect x="190" y="52" width="50" height="45"/><path d="M190 75h-0"/></g>'
  '<text x="150" y="333" font-size="10" text-anchor="middle" fill="currentColor" opacity=".7">entrada</text>',
  [(60, 319), (150, 205), (150, 84), (125, 110), (80, 130), (113, 230), (187, 230), (90, 174), (150, 66), (150, 30),
   (171, 54), (57, 145), (229, 245), (116, 284), (190, 292), (150, 272), (215, 75), (150, 18)]),
 'fachada': ('0 0 300 320',
  f'<g {L}><path d="M60 300V110h180v190z"/><path d="M60 110l90-50 90 50" /><path d="M56 110h188" stroke-width="4"/>'
  '<path d="M240 300V40h44v260"/><path d="M252 90V64a10 10 0 0 1 20 0v26z"/><path d="M262 56v-6"/><path d="M240 40l22-24 22 24"/>'
  '<path d="M126 300v-48a24 24 0 0 1 48 0v48"/><path d="M118 300v-48a32 32 0 0 1 64 0v48"/><path d="M126 254h48"/>'
  '<path d="M140 212v-14a10 10 0 0 1 20 0v14z"/><circle cx="150" cy="90" r="7"/><circle cx="150" cy="150" r="18"/>'
  '<path d="M150 132v36M132 150h36M137 137l26 26M163 137l-26 26"/><path d="M56 110l4-18 4 18M236 110l4-18 4 18"/>'
  '<path d="M284 120h12"/><path d="M60 110v190M68 110v190" opacity=".5"/><path d="M100 110v190M200 110v190" opacity=".6"/>'
  '<path d="M80 200v-34a8 8 0 0 1 16 0v34z"/></g>',
  [(150, 270), (150, 240), (150, 192), (150, 76), (150, 150), (122, 82), (60, 86), (292, 132), (262, 112), (64, 250),
   (100, 250), (85, 124), (88, 184)]),
 'retabulo': ('0 0 300 320',
  f'<g {L}><rect x="80" y="276" width="140" height="28"/><rect x="70" y="250" width="160" height="26"/><rect x="136" y="228" width="28" height="22"/>'
  '<path d="M110 228V110a40 40 0 0 1 80 0v118"/><path d="M128 228h44v-20h-36v-20h28v-20h-20v-18h12v-14"/>'
  '<path d="M90 245c6-8-6-12 0-20s-6-12 0-20 -6-12 0-20 -6-12 0-20 -6-12 0-20 -6-12 0-20 -6-12 0-20"/>'
  '<path d="M210 245c6-8-6-12 0-20s-6-12 0-20 -6-12 0-20 -6-12 0-20 -6-12 0-20 -6-12 0-20 -6-12 0-20"/>'
  '<path d="M60 70c-8-8 4-16 10-8s-6 14-12 6M240 70c8-8-4-16-10-8s6 14 12 6"/>'
  '<path d="M38 200v-44a14 14 0 0 1 28 0v44zM234 200v-44a14 14 0 0 1 28 0v44z"/><circle cx="52" cy="165" r="4"/><circle cx="248" cy="165" r="4"/>'
  '<path d="M70 85h160M70 85c0-40 30-60 80-60s80 20 80 60"/><circle cx="150" cy="55" r="12"/></g>',
  [(150, 290), (150, 239), (150, 175), (150, 100), (90, 140), (60, 66), (52, 182), (110, 263), (150, 38)]),
 'castelo': ('0 0 320 265',
  f'<g {L}><path d="M40 210V110h12v-8h10v8h12v-8h10v8h12v-8h10v8h14M190 110h14v-8h10v8h12v-8h10v8h12v-8h10v8h12v100"/>'
  '<path d="M130 210V40h10v-10h10v10h10v-10h10v10h10v-10h10v10v170"/><rect x="138" y="58" width="44" height="12"/><path d="M146 70v4M156 70v4M166 70v4M176 70v4"/>'
  '<path d="M40 210V100a16 16 0 0 1 0 0M24 210V112h32v98M264 210V112h32v98"/><path d="M48 118h82M190 118h74" stroke-dasharray="4 3"/>'
  '<path d="M95 150v20"/><path d="M14 236v-26h292v26M14 214h8v-6h8v6h8"/><path d="M124 210l6-14h60l6 14"/>'
  '<path d="M6 250c10-6 20 6 30 0s20 6 30 0 20 6 30 0 20 6 30 0 20 6 30 0 20 6 30 0 20 6 30 0 20 6 30 0 20 6 30 0 20 6 24 0"/>'
  '<rect x="226" y="178" width="26" height="14" stroke-dasharray="3 2"/><path d="M60 210v-14h10v14"/><path d="M146 210v-22a14 14 0 0 1 28 0v22"/></g>',
  [(160, 140), (220, 116), (209, 94), (90, 118), (40, 230), (160, 64), (95, 160), (40, 150), (200, 202), (30, 252),
   (239, 185), (230, 150), (65, 190)]),
 'anta': ('0 0 320 220',
  f'<g {L}><path d="M8 205C40 90 110 55 160 55s120 35 152 150" stroke-dasharray="6 5" opacity=".7"/><path d="M4 205h312"/>'
  '<path d="M84 98l130-6 6 12-140 8z"/><path d="M96 112l-6 92M118 110l-2 94M148 110v94M180 108l3 96M206 106l6 98"/>'
  '<path d="M212 172h80M212 204v-30M232 204v-28M252 204v-26M272 204v-24M292 204v-22"/></g>',
  [(107, 160), (150, 96), (150, 165), (255, 160), (60, 150)]),
 'pelourinho': ('0 0 200 320',
  f'<g {L}><path d="M30 304h140v-14H40v-14h120v14M50 276v-14h100v14"/><rect x="82" y="248" width="36" height="14"/>'
  '<path d="M92 248V120h16v128"/><path d="M82 120h36l-4-12H86z"/><path d="M86 108V66M95 108V66M105 108V66M114 108V66M84 66h32"/>'
  '<circle cx="100" cy="46" r="13"/><path d="M87 46h26M100 33v26M89 38c7 5 15 5 22 0M89 54c7-5 15-5 22 0"/><path d="M100 66v-7"/>'
  '<path d="M92 160h16v14c0 6-4 9-8 10-4-1-8-4-8-10z"/><circle cx="84" cy="136" r="5"/><circle cx="116" cy="136" r="5"/></g>',
  [(100, 290), (100, 210), (100, 114), (125, 86), (100, 88), (100, 26), (100, 168), (70, 136)]),
 'claustro': ('0 0 300 265',
  f'<g {L}><rect x="30" y="30" width="230" height="200"/><rect x="80" y="70" width="130" height="120" rx="2"/>'
  '<path d="M80 190c0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0 0-9 13-9 13 0"/>'
  '<path d="M106 190v-4M132 190v-4M158 190v-4M184 190v-4"/><circle cx="145" cy="130" r="10"/><path d="M145 120v-8M145 140v8M135 130h-8M155 130h8"/>'
  '<path d="M60 200h0" /><circle cx="58" cy="208" r="8"/><path d="M260 90h34v60h-34"/><path d="M90 230v28h120v-28"/></g>',
  [(145, 100), (55, 130), (130, 182), (106, 200), (158, 200), (58, 208), (277, 120), (150, 246)]),
}


# palavras que vêm atrás de «Santa/Santo/São» mas não são santos (ou são gralhas do nome)
RUIDO = {'Casa', 'Cruz', 'Madre', 'São', 'Varão', 'Sepulcro', 'Valha', 'Estêvdo', 'Lenho', 'Ofício', 'Purificação', 'Igreja'}


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    asf = pathlib.Path(sys.argv[1])
    src = json.load(open(asf / 'comum' / 'notas_genericas.json', encoding='utf-8'))
    esq = json.load(open(asf / 'comum' / 'esquemas.json', encoding='utf-8'))['esquemas']
    notas = [n for n in src['notas'] if n.get('estado') == 'escrito']
    P = [[n['id'], n['titulo'], n['texto'], n.get('grupo', 'historia'), n.get('nivel', 2), n.get('esquema', []),
          '|'.join(n['regras'].get('termos', []))] for n in notas if n['familia'] == 'glossario']
    ids = {p[0] for p in P}
    E = []
    for e in esq:
        vb, svg, pos = DESENHOS.get(e['id']) or ED.D.get(e['id']) or EC.traco(e['id'])
        assert len(pos) == len(e['elementos']), e['id']
        assert all(x in ids for x in e['elementos'])
        E.append([e['id'], e['titulo'], e['carimbo'], e['frase'], e['aplica'], e['elementos'], vb, svg, pos, e.get('fotos', [])])
    # santos: cartas e locais de cada um (mesma deteção do genericas_site.py)
    G = GS.carregar(asf)
    G['n'] = [x for x in G['n'] if x[1] == 'santo']  # só os santos: mais rápido
    s = (raiz / 'locais.js').read_text(encoding='utf-8')
    d = json.loads(s[s.index('{'):s.rindex('}') + 1])['d']
    p = (raiz / 'porque.js').read_text(encoding='utf-8')
    PQ = json.loads(p[p.index('{'):p.rindex('}') + 1])['q']
    onde = {}
    rel = re.compile(r'\b(igreja|capela|ermida|santuario|convento|mosteiro|nicho|alminhas?|cruzeiro|oratorio|se|basilica|matriz|imperio)\b')
    inv = Counter(); terra = {}
    for r in d:
        r = list(r) + [''] * 20
        m = dict(nome=r[0], tipo=r[3], conc=r[4], classif=r[5], qid=r[8], freg=r[11], alt=r[12])
        g = GS.detetar(G, m, PQ.get(m['qid'], ''))
        for nota, _ in g.get('santo', []):
            onde.setdefault(nota[0], []).append(f'{r[1]},{r[2]}')
        nm = GS.norm(r[0])
        if rel.search(nm + ' ' + GS.norm(r[3])):
            mm = re.search(r"\b(sao|santa|santo|s\.|sta\.?|nossa senhora|senhora|senhor|n\. ?s(?:ra|enhora)?\.?) (d[aeo]s? )?([a-z]+)", nm)
            if mm:
                pre = re.sub(r'^(n\. ?s\S*|nossa senhora)', 'senhora', mm.group(1))
                pre = {'s.': 'sao', 'sta.': 'santa', 'sta': 'santa'}.get(pre, pre)
                # nome legível a partir do nome original do local (com acentos)
                orig = re.search(r"\b(São|Santa|Santo|S\.|Sta\.?|Nossa Senhora|Senhora|Senhor|N\.\s?S\S*)\s(d[aeo]s?\s)?([A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ÿ]+)", r[0])
                if not orig:
                    continue
                pr = orig.group(1)
                pr = {'S.': 'São', 'Sta.': 'Santa', 'Sta': 'Santa'}.get(pr, pr)
                if pr.startswith('N.') or pr == 'Nossa Senhora':
                    pr = 'Senhora'
                if pr in ('São', 'Santa', 'Santo') and orig.group(2):
                    continue  # «Santo da Misericórdia», «São do…»: não é nome de santo
                if orig.group(3) in RUIDO:
                    continue
                nome = f"{pr} {orig.group(2) or ''}{orig.group(3)}"
                inv[nome] += 1
                terra.setdefault(nome, r[4])
    S = []
    for n in notas:
        if n['familia'] == 'santo' and n.get('carta'):
            c = n['carta']
            for ic in c['icones']:
                assert ic in ICONES, ic
            # 10: fotografias reais da imagem do santo em igrejas portuguesas (Wikimedia Commons; ferramentas/santos_fotos.py):
            #     [[ficheiro, onde, tipo], …], ou [caminho em fotos/santos/, onde, tipo, autor, licença] se a enviou um visitante; 11: categoria do Commons onde publicar mais fotografias ('' se não houver)
            S.append([n['id'], c['nome'], c['atributos'], c['icones'], c['padroeiro'], c['festa'], c['viveu'], n['texto'], n.get('sabias', ''),
                      onde.get(n['id'], []), [[f['f'], f.get('onde', ''), f.get('tipo', '')] + ([f['autor'], f.get('licenca', 'CC BY 4.0')] if f.get('autor') else [])
                       for f in c.get('fotos', [])],
                      c.get('commons', '')])
    Q = {'n': len(inv), 'tot': sum(inv.values()), 'top': inv.most_common(40),
         'um': sorted([[k, terra[k]] for k, v in inv.items() if v == 1])}
    esqj = json.load(open(asf / 'comum' / 'esquemas.json', encoding='utf-8'))
    LN = [[l['id'], l['nome'], l['aplica'], [[f['ano'], f['texto']] for f in l['factos']]] for l in esqj.get('linhas', [])]
    PD = [[x['sigla'], x['latim'], x['texto']] for x in esqj.get('pedra', [])]
    out = {'g': GRUPOS, 'p': P, 'e': E, 's': S, 'i': ICONES, 'q': Q, 'l': LN, 'pd': PD}
    corpo = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    (raiz / 'palavras.js').write_text(CAB + corpo + ';\n', encoding='utf-8')
    print(f'palavras.js: {len(P)} palavras, {len(E)} esquemas, {len(S)} cartas de santos '
          f'({sum(len(x[9]) for x in S)} locais), {len(inv)} invocações ({len(Q["um"])} só numa terra), {len(corpo) // 1024} KB.')


if __name__ == '__main__':
    main()
