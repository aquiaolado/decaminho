#!/usr/bin/env python3
"""Lote I dos esquemas «Ler um monumento» (19 nov 2026, «avança com tudo mesmo», Paulo): os esquemas novos escolhidos pela
contagem de termos em todas as fontes (/mnt/project-files/propostas/esquemas-termos-fontes.md, fim do ficheiro):
partes da frontaria, de que é feita a parede, quem mandava na terra, cenas que se repetem nos altares, a paisagem da aldeia,
o que quer dizer a placa, uma cidade romana e a ermida. Os desenhos a cores estão no ferramentas/esquemas_cor.py (lote 8).

Junta-se aos lotes A–H (…_17.py a …_17d.py) e corre o mesmo main(). Correr a partir de um comum/ limpo:
python3 ferramentas/esquemas_novos_2026_11_19.py ../asfeiras
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import esquemas_novos_2026_11_17d  # noqa: E402,F401  (junta os lotes A–H)
import esquemas_novos_2026_11_17 as A  # noqa: E402

HOJE = '2026-11-19'

W = [
 ('janela-geminada', 'Janela geminada', 'Duas janelas juntas, lado a lado, separadas só por uma colunazinha ao meio. É muito comum no gótico e nas casas nobres dos séculos XV e XVI.',
  [r'janelas? gemina', r'\bgeminad[ao]s?\b'], 'fachada', 2),
 ('rei', 'Rei', 'No topo de tudo, na Idade Média, estava o rei: dava os forais às terras, nomeava os alcaides dos castelos e deixava terras a senhores, mosteiros e ordens.',
  [], 'historia', 1),
 ('concelho', 'Concelho', 'A terra que se governava a si própria, com juízes e vereadores escolhidos pelos vizinhos, segundo as regras do seu foral. O pelourinho era o sinal de que a terra era concelho.',
  [r'\bconcelhos? medieva', r'sede de concelho'], 'historia', 1),
 ('senhorio', 'Senhorio', 'Terra entregue pelo rei a um nobre, o senhor, que cobrava as rendas e fazia justiça em seu nome. Muitas casas-torre e solares nasceram assim.',
  [r'\bsenhorios?\b', r'\bdonatarios?\b'], 'historia', 2),
 ('adoracao-magos', 'Adoração dos Magos', 'Os três reis do Oriente, guiados pela estrela, oferecem ouro, incenso e mirra ao Menino ao colo de Maria. Um dos reis é muitas vezes pintado negro.',
  [r'adoracao dos (reis )?magos', r'\breis magos\b'], 'iconografia', 2),
 ('baldio', 'Baldio', 'O monte que é de todos os vizinhos da aldeia: ali se levava o gado a pastar, se cortava mato para a cama dos animais e lenha para o lume.',
  [r'\bbaldios?\b'], 'popular', 2),
 ('em-vias', 'Em vias de classificação', 'O processo para classificar o imóvel já foi aberto, mas ainda não terminou. Enquanto isso, já está protegido como se estivesse classificado.',
  [r'em vias de classificacao'], 'classificacao', 2),
 ('zona-geral', 'Zona geral de proteção', 'Os 50 metros à volta de qualquer imóvel classificado. Quem quiser construir ou mudar alguma coisa ali tem de pedir parecer ao património.',
  [r'zona geral de protecao'], 'classificacao', 2),
 ('templo-romano', 'Templo romano', 'Casa dos deuses, num pódio alto, com colunas à frente e a escadaria virada para o fórum. O de Évora é o mais conhecido de Portugal.',
  [r'templos? romanos?'], 'romano', 1),
 ('cardo-decumano', 'Cardo e decumano', 'As duas ruas principais de uma cidade romana: o cardo, de norte para sul, e o decumano, de nascente para poente. Onde se cruzavam ficava o fórum.',
  [r'\bcardo\b', r'\bdecumanos?\b'], 'romano', 2),
 ('cruzeiro', 'Cruzeiro', 'Cruz de pedra alta, sobre degraus, nos adros, nas encruzilhadas e à entrada das terras. Marca um lugar sagrado ou lembra uma promessa.',
  [r'\bcruzeiros?\b'], 'igreja', 1),
]

E = [
 ('frontaria', 'Ler uma frontaria', 'Já sei ler uma frontaria',
  'A frontaria é a cara do edifício. Lê-se de baixo para cima: a galilé que abriga a porta, a porta com o seu lintel, as janelas, a empena e os remates do alto.',
  r'\b(igreja|matriz|misericordia|se|basilica|frontaria)\b',
  ['frontaria', 'empena', 'voluta', 'modilhao', 'balaustrada', 'galile', 'ogiva', 'lintel', 'janela-geminada']),
 ('parede', 'De que é feita a parede', 'Já sei de que é feita a parede',
  'Cada terra construía com a pedra ou a terra que tinha à mão: granito no Norte, xisto nas serras, taipa e adobe no Sul, calcário no centro e basalto nas ilhas.',
  r'\b(taipa|xisto|adobe|basalto|granito|aldeias? (historicas?|de xisto))\b|\bcasas? (rural|rurais|tipica|popular)',
  ['alvenaria', 'cantaria', 'taipa', 'adobe', 'xisto', 'granito', 'calcario', 'anca', 'basalto']),
 ('poderes', 'Quem mandava na terra', 'Já sei quem mandava na terra',
  'Na Idade Média, cada terra tinha um dono: o rei, um concelho com foral, um senhor, um mosteiro com o seu couto ou uma ordem militar. Os monumentos ainda o mostram.',
  r'\b(pelourinho|picota|comenda|couto|alcacova|pacos do concelho|domus municipalis|casa da camara)\b',
  ['rei', 'foral', 'concelho', 'pelourinho', 'senhorio', 'couto', 'ordens', 'comenda', 'alcaide']),
 ('cenas', 'Cenas que se repetem nos altares', 'Já reconheço as cenas dos altares',
  'Nos retábulos e nas pinturas das igrejas repetem-se sempre as mesmas cenas da vida de Jesus e de Maria. Conhecendo os sinais de cada uma, lê-se qualquer altar.',
  r'\b(retabulos?|tabuas?|pinturas?|paineis|igreja|matriz|se|convento|mosteiro)\b',
  ['anunciacao', 'visitacao', 'natividade', 'adoracao-magos', 'calvario', 'pieta', 'ultima-ceia', 'evangelistas']),
 ('aldeia', 'Ler a paisagem da aldeia', 'Já sei ler a paisagem da aldeia',
  'À volta de uma aldeia da serra, nada é por acaso: o souto dá a castanha, o lameiro dá o pasto, os socalcos seguram a terra, a eira seca o grão e o monte é de todos.',
  r'\baldeias?\b|\bespigueiros?\b|\beiras?\b|\bbrandas?\b|\bsoutos?\b',
  ['souto', 'lameiro', 'socalcos', 'eira', 'espigueiro', 'forno-comunitario', 'baldio', 'branda']),
 ('placa', 'O que quer dizer a placa', 'Já sei o que quer dizer a placa',
  'Muitos monumentos estão classificados pelo Estado ou pela câmara. A classificação diz quanto valem para o país ou para o concelho e protege também a zona à volta.',
  r'\b(monumento nacional|interesse publico|interesse municipal|em vias de classificacao)\b',
  ['mn', 'iip', 'iim', 'em-vias', 'inventariado', 'zep', 'zona-geral']),
 ('cidade-romana', 'Ler uma cidade romana', 'Já sei ler uma cidade romana',
  'As cidades romanas eram desenhadas a régua: duas ruas principais em cruz, o fórum no meio com o templo, as termas, a água trazida de longe e, junto ao mar, as fábricas de salga.',
  r'\b(cidades? romanas?|ruinas romanas|conimbriga|ammaia|troia|mirobriga|balsa|ossonoba|cetarias?|templo romano|forum romano)\b',
  ['forum', 'templo-romano', 'cardo-decumano', 'calcada', 'termas', 'cetaria', 'criptoportico', 'aqueduto']),
 ('ermida', 'Ler uma ermida', 'Já sei ler uma ermida',
  'A ermida fica longe da povoação, num monte ou num descampado, e passa o ano fechada. Acorda no dia da romaria, com o alpendre cheio, o sino a tocar e o arraial no adro.',
  r'\bermidas?\b',
  ['ermida', 'alpendre', 'sineira', 'adro', 'cruzeiro', 'ex-voto', 'casa-romeiros', 'romaria']),
]

A.W += W
A.E += E


def main():
    A.main()
    # as palavras novas levam a data de hoje (o main() dos lotes antigos põe a data do dia 17 a todas)
    fn = pathlib.Path(sys.argv[1]) / 'comum' / 'notas_genericas.json'
    novas = {'glossario-' + w[0] for w in W}
    linhas = fn.read_text(encoding='utf-8').split('\n')
    for i, l in enumerate(linhas):
        if l.startswith('{"id":"glossario-'):
            n = json.loads(l.rstrip(','))
            if n['id'] in novas:
                n['data'] = HOJE
                linhas[i] = json.dumps(n, ensure_ascii=False, separators=(',', ':')) + (',' if l.endswith(',') else '')
    fn.write_text('\n'.join(linhas), encoding='utf-8')


if __name__ == '__main__':
    main()
