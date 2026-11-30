# -*- coding: utf-8 -*-
"""Confere nos livros as datas de europa.tsv, sem precisar de ninguém a acompanhar.

Corre no PC do Paulo:   python europa_cruzar.py
Lê   europa.tsv (descarrega-o do GitHub se não existir ao lado)
     os textos dos livros em LIVROS (uma pasta por livro)
Grava europa_livros.tsv: id, livros, n, data_livro, obs
     e europa_cruzar.log com o andamento.

Regra: para cada momento, procura uma página onde apareçam uma das chaves e o ano
(±1; antes de Cristo aceita «a.C.», «a. C.», «BC», «v. Chr.»). O ano pode estar na mesma
página ou na seguinte/anterior. No máximo 3 referências, de livros diferentes.
"""
import os, re, io, sys, csv, glob, unicodedata, urllib.request, time

AQUI = os.path.dirname(os.path.abspath(__file__))
LIVROS = r'C:\Users\aquia\Desktop\livros-texto'
URL = 'https://raw.githubusercontent.com/aquiaolado/decaminho/main/laboratorio/cronologia/dados/europa.tsv'
# pasta do livro -> chave usada nas referências (as pastas que não estão aqui ficam de fora)
CHAVES = {
    'penguin-atlas-historia-mundial-1': 'DTV1', 'penguin-atlas-historia-mundial-2': 'DTV2',
    'ploetz-grosse': 'PL', 'historia-comparada-1': 'HC1', 'historia-comparada-2': 'HC2',
    'mattoso-1-antes-de-portugal': 'M1', 'mattoso-2-monarquia-feudal': 'M2', 'mattoso-3-alvorecer-modernidade': 'M3',
    'mattoso-4-antigo-regime': 'M4', 'mattoso-5-liberalismo': 'M5', 'mattoso-6-segunda-fundacao': 'M6',
    'mattoso-7-estado-novo': 'M7', 'mattoso-8-portugal-em-transe': 'M8',
    'oliveira-marques-historia-de-portugal-1': 'OM1', 'oliveira-marques-historia-de-portugal-2': 'OM2',
    'ramos-historia-de-portugal': 'RR', 'tengarrinha-historia-portugal-unesp': 'TG',
    'dicionario-enciclopedico-historia-portugal': 'DE', 'portugal-20-anos-democracia': '20A',
}
# variantes em inglês (Penguin Atlas) e alemão (Ploetz) das chaves portuguesas
TRAD = {
 'Adriano':'Hadrian','Alarico':'Alaric','Alexandre':'Alexander','Alexandre II':'Alexander II','Ancara':'Ankara','Aníbal':'Hannibal|Hannibal',
 'Aquino':'Aquinas|Aquin','Aragão':'Aragon','Argélia':'Algeria|Algerien','Ato Único':'Single European Act|Einheitliche Europäische Akte',
 'Augsburgo':'Augsburg','Augusto':'Augustus','Augústulo':'Augustulus','Avinhão':'Avignon','Azincourt':'Agincourt','Bagdade':'Baghdad|Bagdad',
 'Balcânicas':'Balkan','Bartolomeu':'Bartholomew|Bartholomäus','Bastilha':'Bastille','Bento':'Benedict|Benedikt','Berlim':'Berlin',
 'Bizâncio':'Byzantium|Byzanz','Brumário':'Brumaire','Bélgica':'Belgium|Belgien','CECA':'Coal and Steel|Montanunion','CEE':'EEC|EWG',
 'Cabo':'Cape|Kap','Caboto':'Cabot','Calvino':'Calvin','Cantuária':'Canterbury','Capeto':'Capet','Carlos I':'Charles I|Karl I',
 'Carlos Magno':'Charlemagne|Karl der Große|Karl d. Gr','Carlos V':'Charles V|Karl V','Carlos VIII':'Charles VIII|Karl VIII','Cartago':'Carthage|Karthago',
 'Catarina II':'Catherine II|Katharina II','Cem Anos':'Hundred Years|Hundertjährige','Chernobil':'Chernobyl|Tschernobyl','Chipre':'Cyprus|Zypern',
 'Cipião':'Scipio','Cisma':'Schism|Schisma','Cister':'Cistercian|Zisterzienser','Claraval':'Clairvaux','Clóvis':'Clovis|Chlodwig',
 'Colombo':'Columbus|Kolumbus','Comuna':'Commune|Kommune','Confúcio':'Confucius|Konfuzius','Congresso de Viena':'Congress of Vienna|Wiener Kongre',
 'Constantino':'Constantine|Konstantin','Constantinopla':'Constantinople|Konstantinopel','Constança':'Constance|Konstanz','Copérnico':'Copernicus|Kopernikus',
 'Coreia':'Korea','Corinto':'Corinth|Korinth','Crimeia':'Crimea|Krim','Cádis':'Cadiz|Cádiz','Cândido':'Candide','César':'Caesar|Cäsar',
 'Córdova':'Cordoba|Córdoba','Damasco':'Damascus|Damaskus','Depressão':'Depression|Weltwirtschaftskrise','Dois de Maio':'Dos de Mayo',
 'Domingo Sangrento':'Bloody Sunday|Blutsonntag','Elcano':'Elcano|Magellan','Enciclopédia':'Encyclopédie|Enzyklopädie','Escócia':'Scotland|Schottland',
 'Espanha':'Spain|Spanien','Espártaco':'Spartacus|Spartakus','Estados Gerais':'Estates-General|Generalstände','Estaline':'Stalin','Estalinegrado':'Stalingrad',
 'Exposição':'Exhibition|Weltausstellung','Fernando III':'Ferdinand III','Fernando de Aragão':'Ferdinand','Filipe II':'Philip II|Philipp II','Filipe IV':'Philip IV|Philipp IV',
 'Francisco de Assis':'Francis of Assisi|Franz von Assisi','França':'France|Frankreich','Frederico II':'Frederick II|Friedrich II','Frente Popular':'Popular Front|Volksfront',
 'Galileu':'Galileo|Galilei','Gengis':'Genghis|Dschingis|Tschingis','Grande Armée':'Grande Armée|Grand Army','Grande Guerra':'World War|Weltkrieg',
 'Gregório VII':'Gregory VII|Gregor VII','Grécia':'Greece|Griechenland','Guilherme':'William|Wilhelm','Hamurabi':'Hammurabi','Helsínquia':'Helsinki',
 'Henrique II':'Henry II|Heinrich II','Henrique VIII':'Henry VIII|Heinrich VIII','Hiroxima':'Hiroshima','Hungria':'Hungary|Ungarn','Hégira':'Hegira|Hidschra',
 'Império Alemão':'German Empire|Deutsches Reich|Reichsgründung','Inocêncio III':'Innocent III|Innozenz III','Inquisição':'Inquisition','Iraque':'Iraq|Irak',
 'Irlanda':'Ireland|Irland','Irão':'Iran','Isabel':'Isabella','Isabel I':'Elizabeth I|Elisabeth I','Itália':'Italy|Italien','Japão':'Japan',
 'Jerusalém':'Jerusalem','Jesus':'Jesus','Joana':'Joan of Arc|Jeanne','João Paulo II':'John Paul II|Johannes Paul II','Jugoslávia':'Yugoslavia|Jugoslawien',
 'Justiniano':'Justinian','Lei Áurea':'slavery|Sklaverei','Leif':'Leif','Lenine':'Lenin','Lepanto':'Lepanto','Londres':'London','Lua':'moon landing|Mondlandung',
 'Lutero':'Luther','Luís XIV':'Louis XIV|Ludwig XIV','Luís XVI':'Louis XVI|Ludwig XVI','Magalhães':'Magellan','Magna Carta':'Magna Charta|Magna Carta',
 'Maio de 68':'May 1968|Mai 1968','Mancha':'Channel Tunnel|Eurotunnel','Manziquerta':'Manzikert|Mantzikert','Maomé':'Muhammad|Mohammed',
 'Maquiavel':'Machiavelli','Maratona':'Marathon','Marselha':'Marseilles|Marseille','Martel':'Martel','Martinho V':'Martin V','Massália':'Massilia',
 'Miguel Ângelo':'Michelangelo','Milão':'Milan|Mailand','Mogol':'Mogul|Mughal','Morus':'More|Morus','Moscovo':'Moscow|Moskau','Munique':'Munich|München',
 'Muro':'Berlin Wall|Mauer','Médicis':'Medici','Nantes':'Nantes','Napoleão':'Napoleon','Nicópolis':'Nicopolis|Nikopolis','Normandia':'Normandy|Normandie',
 'Nova Iorque':'New York','Numância':'Numantia','ONU':'United Nations|UNO|Vereinte Nationen','Olímpicos':'Olympic|Olympische','Omíadas':'Umayyad|Omaijaden|Umaijaden',
 'Orleães':'Orléans','Otão':'Otto','Palácio de Cristal':'Crystal Palace','Parlamento':'Parliament|Parlament','Países Baixos':'Netherlands|Niederlande',
 'Peloponeso':'Peloponnesian|Peloponnes','Petersburgo':'Petersburg','Pirenéus':'Pyrenees|Pyrenäen','Plantageneta':'Plantagenet','Polónia':'Poland|Polen',
 'Pompeia':'Pompeii|Pompeji','Praga':'Prague|Prag','Primavera Árabe':'Arab Spring|Arabischer Frühling','Prússia':'Prussia|Preußen','Pártenon':'Parthenon',
 'Péricles':'Pericles|Perikles','Púnica':'Punic|Punische','Quarta Cruzada':'Fourth Crusade|Vierter Kreuzzug','Quixote':'Quixote','Quéops':'Cheops|Khufu',
 'Revolução Francesa':'French Revolution|Französische Revolution','Revolução Gloriosa':'Glorious Revolution','Ricardo':'Richard','Rogério':'Roger',
 'Rosas':'Wars of the Roses|Rosenkriege','Rubicão':'Rubicon|Rubikon','Rómulo':'Romulus','Sacro Império':'Holy Roman Empire|Heiliges Römisches Reich',
 'Saigão':'Saigon','Saladino':'Saladin','Salamina':'Salamis','Santa Sofia':'Hagia Sophia','Secessão':'Civil War|Sezessionskrieg','Segunda Guerra':'World War|Weltkrieg',
 'Selim':'Selim','Sete Anos':'Seven Years|Siebenjährige','Sevilha':'Seville|Sevilla','Sicília':'Sicily|Sizilien','Sistina':'Sistine|Sixtinische',
 'Sociedade das Nações':'League of Nations|Völkerbund','Solidariedade':'Solidarity|Solidarno','Solimão':'Suleiman|Süleiman|Soliman',
 'Sucessão de Espanha':'Spanish Succession|Spanische Erbfolge','São Domingos':'Santo Domingo|Saint-Domingue','São Pedro':"St. Peter|Peterskirche",
 'Sócrates':'Socrates|Sokrates','Tamerlão':'Tamerlane|Timur','Templo':'Templar|Templer','Templários':'Templars|Templer','Teodósio':'Theodosius',
 'Termópilas':'Thermopylae|Thermopylen','Terra Nova':'Newfoundland|Neufundland','Trajano':'Trajan','Tratado de Roma':'Treaty of Rome|Römische Verträge',
 'Trento':'Trent|Trient','Trinta Anos':'Thirty Years|Dreißigjährige','URSS':'USSR|UdSSR|Soviet Union|Sowjetunion','Ucrânia':'Ukraine','Urbano':'Urban',
 'Vaticano II':'Vatican Council|Vatikanische','Versalhes':'Versailles','Vespúcio':'Vespucci','Vestefália':'Westphalia|Westfälische','Vesúvio':'Vesuvius|Vesuv',
 'Viena':'Vienna|Wien','Vietname':'Vietnam','Vitória':'Victoria|Viktoria','Vésperas':'Vespers|Vesper','Vítor Manuel':'Victor Emmanuel|Viktor Emanuel',
 'abolição':'abolition|Abschaffung','abássida':'Abbasid|Abbasiden','albigense':'Albigensian|Albigenser','armistício':'armistice|Waffenstillstand',
 'arménios':'Armenian|Armenier','astecas':'Aztec|Azteken','batata':'potato famine|Kartoffel','bolcheviques':'Bolshevik|Bolschewi','bóeres':'Boer|Buren',
 'caminho de ferro':'railway|Eisenbahn','camponeses':'Peasants|Bauern','cantões':'cantons|Kantone|Eidgenossen','cruzada':'crusade|Kreuzzug','cruzados':'crusaders|Kreuzfahrer',
 'cuneiforme':'cuneiform|Keilschrift','cátaros':'Cathar|Katharer','daguerreótipo':'daguerreotype|Daguerreotypie','escravatura':'slavery|Sklaverei',
 'fenícios':'Phoenician|Phöniker|Phönizier','franciscanos':'Franciscan|Franziskaner','gregoriano':'Gregorian|Gregorianische','guilhotina':'guillotine',
 'gótico':'Gothic|Gotik','huguenotes':'Huguenots|Hugenotten','hunos':'Huns|Hunnen','jesuítas':'Jesuit|Jesuiten','mamelucos':'Mamluk|Mameluken',
 'manchus':'Manchu|Mandschu','mongóis':'Mongol|Mongolen','mouriscos':'Moriscos|Morisken','mísseis':'missile|Raketen','otomano':'Ottoman|Osman',
 'peste':'plague|Black Death|Pest','petróleo':'oil crisis|Ölkrise','pirâmide':'pyramid|Pyramide','pneumónica':'influenza|Grippe','refugiados':'refugees|Flüchtlinge',
 'seljúcidas':'Seljuk|Seldschuken','servos':'serfs|Leibeigen','suíços':'Swiss|Schweizer','telefone':'telephone|Telephon|Telefon','xogum':'shogun|Shogun',
 'Átila':'Attila','Índia':'India|Indien','Ópio':'Opium',
}
PRIMEIRO = ['HC1', 'HC2', 'DTV1', 'DTV2', 'PL']   # livros de história universal primeiro

LOG = io.open(os.path.join(AQUI, 'europa_cruzar.log'), 'a', encoding='utf-8')
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); print(s); LOG.write(s + '\n'); LOG.flush()

def norm(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()

def paginas(pasta):
    """Devolve [(página impressa, texto normalizado)] de uma pasta de livro.
    Aceita: um .txt por página (o número no nome), ou ficheiros com marcas de página
    («=== p. 12 ===», «[p. 12]», «--- 12 ---», «<<12>>») ou quebras \\f."""
    out = []
    fs = sorted(glob.glob(os.path.join(pasta, '**', '*.txt'), recursive=True))
    fs = [f for f in fs if not re.search(r'(?i)(indice|index|log|readme)', os.path.basename(f))]
    marca = re.compile(r'^\s*(?:={2,}|-{2,}|\[|<<)\s*(?:p(?:ag|\.)?\.?\s*)?(\d{1,4})\s*(?:={2,}|-{2,}|\]|>>)\s*$', re.M)
    for f in fs:
        t = io.open(f, encoding='utf-8', errors='ignore').read()
        ms = list(marca.finditer(t))
        if ms:
            for i, m in enumerate(ms):
                fim = ms[i + 1].start() if i + 1 < len(ms) else len(t)
                out.append((m.group(1), norm(t[m.end():fim])))
        elif '\f' in t:
            for i, b in enumerate(t.split('\f')):
                out.append((str(i + 1), norm(b)))
        else:
            n = re.findall(r'(\d{1,4})', os.path.basename(f))
            out.append((n[-1] if n else os.path.basename(f), norm(t)))
    return out

def anos(a):
    a = int(a); r = []
    for x in (a, a - 1, a + 1):
        if x < 0:
            y = str(-x); r.append(re.compile(r'\b%s\s*(a\.\s*c\.|bc|b\.c\.|v\.\s*chr)' % y))
        else:
            r.append(re.compile(r'(?<![\d.,])%d(?![\d])' % x))
    return r

def main():
    p = os.path.join(AQUI, 'europa.tsv')
    if not os.path.exists(p):
        log('a descarregar', URL); urllib.request.urlretrieve(URL, p)
    rows = list(csv.DictReader(io.open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    log(len(rows), 'momentos')
    livros = {}
    for pasta, ch in CHAVES.items():
        d = os.path.join(LIVROS, pasta)
        if os.path.isdir(d):
            pg = paginas(d)
            if pg: livros[ch] = pg; log('livro', ch, pasta, len(pg), 'páginas')
            else: log('SEM TEXTO', ch, pasta)
        else:
            log('não existe', ch, pasta)
    ordem = [c for c in PRIMEIRO if c in livros] + [c for c in livros if c not in PRIMEIRO]
    res = []; cont = {}
    for r in rows:
        base = [x.strip() for x in r['chaves'].split(';') if len(x.strip()) >= 3]
        ch = [norm(x) for b in base for x in [b] + TRAD.get(b, '').split('|') if len(x) >= 3]
        ra = anos(r['ano']); refs = []; obs = []
        for c in ordem:
            pg = livros[c]
            for i, (num, tx) in enumerate(pg):
                if not any(k in tx for k in ch): continue
                viz = tx + ' ' + (pg[i - 1][1] if i else '') + ' ' + (pg[i + 1][1] if i + 1 < len(pg) else '')
                if any(x.search(tx) for x in ra) or any(x.search(viz) for x in ra[:1]):
                    refs.append('%s %s' % (c, num)); break
            if len(refs) >= 3: break
        n = len(refs); cont[n] = cont.get(n, 0) + 1
        res.append([r['id'], '; '.join(refs), str(n), '', '; '.join(obs)])
    with io.open(os.path.join(AQUI, 'europa_livros.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('id\tlivros\tn\tdata_livro\tobs\n')
        for x in res: f.write('\t'.join(x) + '\n')
    log('FEITO', 'momentos por número de livros:', dict(sorted(cont.items())))

if __name__ == '__main__':
    try: main()
    except Exception as e: log('ERRO', repr(e)); raise
