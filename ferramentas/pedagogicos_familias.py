"""Famílias para os locais sem nota «tipo» (textos «Para perceber», 20 nov 2026).

Os locais sem tipo reconhecido (edifícios urbanos, sítios arqueológicos numerados, centros históricos, lojas, árvores…)
recebem uma família pelo nome e pelo tipo dos dados. Cada família é um banco de temas em comum/pedagogicos.json
(campo «tipos»: «sem-edificio», «sem-arqueo»…; as paisagens usam os bancos de geologia «geo-…»).
Os textos destas famílias ensinam a ler o tipo de lugar e terminam num desafio que serve em qualquer exemplar.
"""
import re

# (família, regex sobre o tipo dos dados, regex sobre o nome) — texto normalizado (sem acentos, minúsculas)
FAM = [
    ('geo-gruta', r'gruta', r'^(gruta|algar|lapa)\b'),
    ('geo-vulcao', r'caldeira|vulca', r'^(caldeira|cratera|vulcao)\b'),
    ('geo-costa', r'praia|faja|arriba|ilheu', r'^(praia|faja|arriba|cabo|ponta|ilheu|baia|enseada)\b'),
    ('geo-agua', r'lagoa|\blago\b', r'^(lagoa|lago)\b'),
    ('geo-rio', r'cascata|queda de agua', r'^(cascata|queda de agua|cachoeira)\b'),
    ('geo-serra', r'serra|montanha', r'^(serra|cantaro|pico|cabeco)\b'),
    ('geo-granito', r'penedo|afloramento', r'^(penedo|penhasco|fraga)\b'),
    ('tipo-escola', r'escola|liceu|creche|colegio', r'^(liceu|escola|colegio|creche)\b'),
    ('sem-arvore', r'arvore', r'^(azinheira|sobreiro|carvalho|castanheiro|oliveira|platano|cedro|eucalipto|pinheiro|teixo|dragoeiro|figueira|tilia|araucaria|nucleo dos dragoeiros|arvore)\b'),
    ('sem-metro', r'metropolitano', r'^estacao (do |de )?metro'),
    ('sem-arqueo', r'arqueolog', r'^(vestigios|ruinas|estacao arqueologica|povoado|necropole|achados|sitio arqueologico|habitat|abrigo|tumulo)\b|^[a-z][a-z \'-]{1,30} \d+[a-z]?$'),
    ('sem-militar', r'militar|quartel', r'^(quartel|campo (militar|de instrucao)|regimento|bateria|paiol|carreira de tiro|posicao de metralhadoras)\b'),
    ('sem-museu', r'museu|biblioteca|galeria', r'^(museu|casa[- ]museu|biblioteca|arquivo)\b'),
    ('sem-loja', r'loja|cafe|restaurante|pastelaria|livraria|farmacia|taberna|tasca|mercearia|ourivesaria', r'^(cafe|pastelaria|farmacia|livraria|restaurant|taberna|leitaria|confeitaria|drogaria|retrosaria|barbearia|chapelaria|ourivesaria|loja)\b'),
    ('sem-hotel', r'hotel|pousada|hostel|albergaria|estalagem', r'^(grande )?(hotel|pousada|estalagem|albergaria|pensao)\b'),
    ('sem-bairro', r'bairro', r'^(bairro|vila operaria|colonia agricola|pateo|patio)\b'),
    ('sem-estatua', r'monumento comemorativo|estatua|escultura|^monumento$', r'^(estatua|monumento a|monumento ao|monumento alusivo|monumento comemorativo|obelisco|busto)\b'),
    ('sem-urbano', r'centro historico|conjunto urbano|nucleo|aldeia', r'^(nucleo|centro historico|conjunto urbano|zona historica|zona antiga|aldeia|vila de|cidade de)\b'),
]
EDIF_NOME = re.compile(r'^(edificio|edificios|casa|predio|imovel|chalet|chale|palacete|vivenda|moradia|conjunto|sala|fachada|portal|portada|janela|varanda|armazem)\b')
EDIF_TIPO = re.compile(r'^(edificio|conjunto de edificios|chale|edificio residencial|edificio publico|armazem|portal|imovel)$')
FAMRE = [(f, re.compile(t), re.compile(n)) for f, t, n in FAM]


def familia(tipo_n, nome_n):
    """Família de um local sem tipo, ou None (fica sem texto)."""
    for f, t, n in FAMRE:
        if n.search(nome_n): return f
    for f, t, n in FAMRE:
        if tipo_n and t.search(tipo_n): return f
    if EDIF_NOME.search(nome_n) and (not tipo_n or tipo_n == 'patrimonio cultural' or EDIF_TIPO.search(tipo_n)): return 'sem-edificio'
    if tipo_n and EDIF_TIPO.search(tipo_n): return 'sem-edificio'
    return None
