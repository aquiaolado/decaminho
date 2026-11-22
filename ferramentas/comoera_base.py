#!/usr/bin/env python3
"""«Como era» (22 nov 2026): junta o conteúdo dos 14 esquemas na base comum (asfeiras comum/comoera.json).

Entrada: uma pasta com <modulo>.json (escritos a partir de factos da História da Vida Privada em Portugal e da
História de Portugal dir. José Mattoso; textos próprios, CC BY 4.0). Os campos «ref» (página do livro onde se apoia
cada facto) ficam de fora da base comum: só servem para revisão interna.
Correr:  python3 ferramentas/comoera_base.py /mnt/project-files/esquemas-tempo/conteudo ../asfeiras/comum/comoera.json
"""
import json, pathlib, sys

ORDEM = ['viagem', 'dia', 'casa', 'mosteiro', 'mapa', 'sociedade', 'funcionava', 'vida', 'ano', 'mesa', 'seculo', 'objetos', 'antesdepois', 'linha']
LINHA = {
    'id': 'linha', 'titulo': 'A linha do tempo que se percorre', 'subtitulo': 'Desce do tempo das antas até hoje e vê os locais aparecerem no seu século.',
    'intro': 'Uma linha do tempo à escala: cada época ocupa o espaço dos anos que durou. Os locais do património aparecem no século em que foram feitos, e os séculos com pouca coisa ficam quase vazios, para se sentir o tempo que passou. Toca num nome para o abrir no mapa.',
    'aplica': '', 'na_viagem': [],
    'eras': [
        {'de': -5000, 'ate': -1200, 'nome': 'Os primeiros construtores', 'texto': 'Os primeiros agricultores e pastores levantam antas, menires e cromeleques com pedras enormes. São os monumentos mais antigos que ainda se visitam, mais velhos do que as pirâmides do Egito.'},
        {'de': -1200, 'ate': -200, 'nome': 'Castros e Idade do Ferro', 'texto': 'As povoações sobem aos montes e rodeiam-se de muralhas: são os castros, com casas redondas de pedra. Trabalha-se o bronze e depois o ferro, e chegam mercadores do Mediterrâneo.'},
        {'de': -200, 'ate': 411, 'nome': 'Os romanos', 'texto': 'Roma conquista a Península e deixa estradas, pontes, cidades como Conímbriga, villae no campo, termas, templos e a língua de onde vem o português.'},
        {'de': 411, 'ate': 1096, 'nome': 'Suevos, visigodos e muçulmanos', 'texto': 'Depois de Roma vêm reinos germânicos e, a partir de 711, o domínio muçulmano no sul. A norte, os cristãos vão avançando. Ficam igrejas pequenas, castelos e muitas palavras árabes.'},
        {'de': 1096, 'ate': 1385, 'nome': 'Nasce o reino', 'texto': 'O condado portucalense torna-se reino. Conquista-se o sul até ao Algarve, fundam-se mosteiros e concelhos com foral, e levantam-se castelos e igrejas românicas e góticas.'},
        {'de': 1385, 'ate': 1580, 'nome': 'De Avis aos Descobrimentos', 'texto': 'Depois de Aljubarrota, Portugal vira-se para o mar. As viagens trazem riqueza e o manuelino enche portais e janelas. Fazem-se misericórdias, hospitais e muitos pelourinhos novos.'},
        {'de': 1580, 'ate': 1755, 'nome': 'Reis de Espanha, Restauração e barroco', 'texto': 'Sessenta anos com reis espanhóis, depois a Restauração de 1640 e as fortalezas da fronteira. Com o ouro do Brasil chegam a talha dourada, os azulejos e os grandes palácios.'},
        {'de': 1755, 'ate': 1851, 'nome': 'Do terramoto ao liberalismo', 'texto': 'O terramoto destrói Lisboa e a Baixa renasce em ruas direitas. Vêm as invasões francesas, a guerra civil e o fim das ordens religiosas: muitos conventos mudam de dono.'},
        {'de': 1851, 'ate': 1926, 'nome': 'Comboios, fábricas e República', 'texto': 'Chegam o comboio, as estradas, o telégrafo e as fábricas. As cidades crescem, constroem-se mercados, estações, escolas e teatros. Em 1910 cai a monarquia.'},
        {'de': 1926, 'ate': 1974, 'nome': 'Estado Novo', 'texto': 'Um regime autoritário governa quase meio século. Fazem-se escolas primárias, barragens, bairros e muitos restauros de castelos. Muita gente parte para as cidades e para o estrangeiro.'},
        {'de': 1974, 'ate': 2027, 'nome': 'Democracia', 'texto': 'Depois do 25 de Abril chegam as eleições livres, a luz e a água a quase todas as casas, a escola para todos e a entrada na Europa. Muitas aldeias perdem gente.'},
    ],
    'marcos': [],
    'jogo': [
        {'p': 'Quais são mais antigas?', 'certa': 'As antas', 'erradas': ['As pontes romanas', 'Os castelos'], 'porque': 'Muitas antas têm mais de cinco mil anos.'},
        {'p': 'Em que época se fizeram muitos portais manuelinos?', 'certa': 'Na época dos Descobrimentos', 'erradas': ['No tempo dos romanos', 'No Estado Novo'], 'porque': 'O manuelino deve o nome a D. Manuel I, rei entre 1495 e 1521.'},
        {'p': 'O que chegou a Portugal em 1856?', 'certa': 'O comboio', 'erradas': ['A televisão', 'A imprensa'], 'porque': 'O primeiro troço ligou Lisboa ao Carregado.'},
    ],
}

def tira_ref(x):
    if isinstance(x, dict):
        return {k: tira_ref(v) for k, v in x.items() if k != 'ref'}
    if isinstance(x, list):
        return [tira_ref(v) for v in x]
    return x

pasta, saida = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
mods = []
for i in ORDEM:
    if i == 'linha':
        l = dict(LINHA)
        mapa = next((m for m in mods if m['id'] == 'mapa'), None)
        if mapa:
            l['marcos'] = [{'ano': m['ano'], 'texto': m['lugar'] + ': ' + m['texto']} for m in mapa.get('marcos', [])]
        mods.append(l)
        continue
    f = pasta / (i + '.json')
    if f.exists():
        mods.append(tira_ref(json.loads(f.read_text(encoding='utf-8'))))
out = {'versao': '1', 'data': '2026-11-22',
       'descricao': '«Como era» do De Caminho: 14 esquemas sobre como se vivia (viagem antiga, um dia na vida, casa em corte, mosteiro, mapa no tempo, sociedade, instituições, ciclo da vida, ano, mesa, aldeia no séc. XX, objetos, antes e depois, linha do tempo). Textos próprios escritos a partir de factos da História da Vida Privada em Portugal e da História de Portugal (dir. José Mattoso); nada copiado.',
       'licenca': 'CC BY 4.0', 'modulos': mods}
saida.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(saida, len(mods), 'módulos')
