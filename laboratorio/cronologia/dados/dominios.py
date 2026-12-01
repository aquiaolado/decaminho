# -*- coding: utf-8 -*-
"""Domínios temáticos (1/12/2026), iguais para Portugal, Europa e mundo:
0 Política e Estado · 1 Guerra e diplomacia · 2 Economia · 3 Sociedade e população ·
4 Religião e Igreja · 5 Cultura, arte e ciência.
Classificação automática: palavras-chave no título (pesam mais) e no texto; se nada decide, vale o desenho
do momento. Para corrigir um caso à mão: dominios_mao.tsv (id<TAB>número do domínio).
"""
import re, unicodedata, os, io

NOMES = ['Política e Estado', 'Guerra e diplomacia', 'Economia', 'Sociedade e população',
         'Religião e Igreja', 'Cultura, arte e ciência']

def _n(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()

KW = {
 1: r'diplomac|relacoes (com|diplomat)|reata|\bonu\b|reconhece|batalha|guerra|cerco|cercad|tratado|\bpaz\b|alianca|conquist|\btoma[mr]?\b|tomada|tropas|exercito|invas|invade|combate|derrota|\bvenc[eia]|tregua|embaixad|cruzad|militar|ofensiva|armistic|ataca|ataque|saque|reconquist|fronteira|frota|esquadra|desembarc|rendi|capitula|ocupa|nato|otan|aliados|hostes|mouros atacam|muculmanos atacam|arrasa|destro',
 2: r'comerci|moeda|feira|imposto|sisa|financ|banco|bancari|industri|fabric|companhia|preco|exporta|importa|acucar|especiaria|pimenta|alfandeg|caminho de ferro|ferrovi|estrada|\bporto\b|mercado|divida|cambio|escudo|euro\b|real de|pau-brasil|minas|minerio|ouro|prata|diamante|vinho|cortica|agricult|cereal|trigo|pesca|salinas|cultivo|plantac|rota\b|feitoria|contrato|monopolio|taxa|orcamento|bancarrota|inflacao|crescimento|electrific|eletrific|barragem|siderurg|pib|privatiz|nacionaliz|fmi|cee\b|efta|mercado comum|plano de fomento|caminho maritimo|carreira da india|navegac',
 3: r'peste|epidemi|fome\b|fomes|terramoto|sismo|cheia|inundac|emigra|imigra|populac|censo|recenseamento|povoa|escrav|greve|operari|motim|levantamento popular|miseria|pobre|mendig|misericordia|hospital|gripe|colera|tifo|lepra|seca\b|incendio|naufragio|tremor|maremoto|tsunami|refugiad|retornad|mulher|mulheres|casamento civil|divorcio|aborto|sindicat|trabalhador|camponeses|judeus|cristaos-novos|ciganos|mouraria|bairro|habitac|saude',
 4: r'igreja|\bpapa\b|papal|pontific|bispo|bispado|arcebisp|diocese|\bse de\b|mosteiro|convento|abadia|\bordem d[eo]s?\b|templari|templo\b|hospitalari|cister|cisterci|beneditin|franciscan|dominican|jesuit|companhia de jesus|inquisic|concilio|\bbula\b|santo\b|santa\b|frade|freira|cardeal|clero|clerig|culto|catedral|padroado|mission|cristianiz|conversao|converte|evangeliz|mesquita|sinagoga|heresia|herege|reliquia|peregrin|milagre|fatima|apari|concordata|nuncio|capela|paroquia|santuario|beato|beatific|canoniz|protestant|reforma luterana|cisma|igrejas',
 5: r'livro|publica|universidade|estudo geral|escola|ensino|liceu|poeta|poesia|poema|pintor|pintura|retabulo|escultur|\bobra\b|teatro|jornal|imprensa|tipografi|impress|ciencia|cientific|academia|biblioteca|musica|compositor|opera\b|cinema|filme|televis|radio\b|rtp|arquitect|manuelino|gotico|romanico|barroco|azulejo|exposicao|lusiadas|cronista|cronica|historiador|romance|escritor|filosofo|matematic|astronom|cartograf|mapa|nobel|museu|arte\b|artista|cancioneiro|trovador|cantiga|lingua|ortograf|dicionario|gramatica|enciclop|descobre|invent|telescop|vacina|medicina|medico|internet|futebol|olimpic|desporto|fado',
 0: r'assassin|regicid|socialista|comunista|clandestin|oposic|capitania|colonia\b|\brei\b|rainha|\breis\b|regente|regencia|aclam|coroa|trono|sucess|herdeiro|infante|cortes\b|\blei\b|leis\b|decreto|ordenac|foral|forais|governo|ministro|eleic|eleit|constituic|constitucional|revoluc|golpe|republica|parlamento|camara|municip|concelho|presidente|ditadura|regime|partido|monarquia|abdica|deposto|morre\b|nasce\b|independencia|autonomia|estatuto|codigo|administra|chancelaria|tribunal|justica|policia|pide|censura|descoloniz|uniao europeia|adesao|referendo|assembleia|senado',
}
RX = {d: re.compile(p) for d, p in KW.items()}
ICON = {'church': 4, 'temple': 4, 'bell': 4,
        'book': 5, 'paper': 5, 'tv': 5, 'palace': 5, 'arch': 5, 'rock': 5, 'menhir': 5, 'plane': 5,
        'swords': 1, 'helmet': 1, 'castle': 1, 'shield': 1,
        'coin': 2, 'factory': 2, 'grapes': 2, 'gold': 2, 'train': 2, 'bridge': 2, 'ship': 2, 'map': 2,
        'flame': 3, 'quake': 3,
        'crown': 0, 'scroll': 0, 'ballot': 0, 'flag': 0, 'stars': 0, 'carnation': 0}

MAO = {}
if os.path.exists('dominios_mao.tsv'):
    for l in io.open('dominios_mao.tsv', encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 2 and p[1].isdigit(): MAO[p[0]] = int(p[1])

def dominio(titulo, texto, icon=None, ident=None):
    if ident in MAO: return MAO[ident]
    t, x = _n(titulo), _n(texto)
    sc = {}
    for d, rx in RX.items():
        s = 3 * len(rx.findall(t)) + len(rx.findall(x))
        if s: sc[d] = s
    base = ICON.get(icon)
    if base is not None: sc[base] = sc.get(base, 0) + 2.5   # o desenho escolhido à mão conta bastante
    if not sc: return 0
    # empate: o desenho decide; depois a ordem Guerra, Religião, Cultura, Economia, Sociedade, Política
    pri = [1, 4, 5, 2, 3, 0]
    return max(sc, key=lambda d: (sc[d], d == base, -pri.index(d)))
