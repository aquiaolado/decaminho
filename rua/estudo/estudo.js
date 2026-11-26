// «As ruas de Portugal», o estudo: 1.ª volta (nomes, pessoas, forma, água, chão) e 2.ª volta (relevo, esquinas, vida, nomes antigos, fama, distâncias).
// Lê estudo1.json e estudo2.json (gerados por ferramentas/ruas_pais_site.py).

const AC={joao:'João',sebastiao:'Sebastião',antonio:'António',lourenco:'Lourenço',tome:'Tomé',andre:'André',bras:'Brás',goncalo:'Gonçalo',cristovao:'Cristóvão',
fatima:'Fátima',conceicao:'Conceição',rosario:'Rosário',saude:'Saúde',remedios:'Remédios',graca:'Graça',assuncao:'Assunção',nazare:'Nazaré',encarnacao:'Encarnação',
esperanca:'Esperança',marco:'março',jose:'José',barbara:'Bárbara',simao:'Simão',romao:'Romão',estevao:'Estêvão',mamede:'Mamede',caetano:'Caetano',luis:'Luís',
lazaro:'Lázaro',bartolomeu:'Bartolomeu',inacio:'Inácio',vitor:'Vítor',ines:'Inês',veronica:'Verónica',cecilia:'Cecília',ana:'Ana',eufemia:'Eufémia',
pedro:'Pedro',maria:'Maria',guia:'Guia',boa:'Boa (Viagem, Hora…)',bom:'Bom (Sucesso…)',luz:'Luz',lurdes:'Lurdes',ajuda:'Ajuda',piedade:'Piedade',dores:'Dores',amparo:'Amparo',neves:'Neves',livramento:'Livramento',necessidades:'Necessidades',milagres:'Milagres',carmo:'Carmo',
juliao:'Julião',gens:'Gens',vicente:'Vicente',martinho:'Martinho',miguel:'Miguel',francisco:'Francisco',domingos:'Domingos',tiago:'Tiago',bento:'Bento',luzia:'Luzia',isabel:'Isabel',amaro:'Amaro',catarina:'Catarina',roque:'Roque',cruz:'Cruz',rita:'Rita',marta:'Marta'};
const cap=s=>s.split(' ').map((w,i)=>AC[w]||(['de','da','do','das','dos','e'].includes(w)&&i?w:(w[0]||'').toUpperCase()+w.slice(1))).join(' ');
const MES=s=>s.replace(/ de (janeiro|fevereiro|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)/,(m,x)=>' de '+(x==='marco'?'Março':x[0].toUpperCase()+x.slice(1)));
const PISO={asphalt:'alcatrão',sett:'cubos de granito',unpaved:'sem pavimento',paved:'pavimentado',paving_stones:'blocos/lajes',cobblestone:'calçada',concrete:'betão',compacted:'terra compactada',ground:'terra',unhewn_cobblestone:'calçada irregular',dirt:'terra batida',gravel:'gravilha',earth:'terra',wood:'madeira',grass:'relva',sand:'areia','não indicado':'não indicado',fine_gravel:'saibro'};
const fmt=n=>typeof n==='number'?n.toLocaleString('pt-PT'):n;
const el=(t,a={},...k)=>{const e=document.createElement(t);for(const[x,v]of Object.entries(a)){if(x==='html')e.innerHTML=v;else e.setAttribute(x,v)}k.flat().forEach(c=>c!=null&&e.append(c));return e};
const tip=document.getElementById('tip');
function hov(e,txt){e.tabIndex=0;e.addEventListener('pointermove',ev=>{tip.textContent=txt;tip.style.opacity=1;const x=Math.min(ev.clientX+12,innerWidth-270);tip.style.left=x+'px';tip.style.top=(ev.clientY+14)+'px'});
 e.addEventListener('pointerleave',()=>tip.style.opacity=0);e.addEventListener('focus',()=>{const r=e.getBoundingClientRect();tip.textContent=txt;tip.style.opacity=1;tip.style.left=Math.min(r.left,innerWidth-270)+'px';tip.style.top=(r.bottom+4)+'px'});e.addEventListener('blur',()=>tip.style.opacity=0)}
function bars(entries,{suf='',label=x=>x,max=null,mute=null,note=''}={}){
  const m=max||Math.max(...entries.map(e=>e[1]));const b=el('div',{class:'bars'});
  entries.forEach(([k,v])=>{const row=el('div',{class:'bar'+(mute&&mute(k)?' mute':'')},el('span',{class:'l'},label(k)),el('span',{class:'t'},el('i',{style:`width:${Math.max(.5,100*v/m)}%`})),el('span',{class:'v'},fmt(v)+suf));hov(row,`${label(k)}: ${fmt(v)}${suf}`);b.append(row)});
  return b}
function table(head,rows,num=[]){const t=el('table');t.append(el('tr',{},head.map((h,i)=>el('th',{class:num.includes(i)?'n':''},h))));
  rows.forEach(r=>t.append(el('tr',{},r.map((c,i)=>el('td',{class:num.includes(i)?'n':''},typeof c==='number'?fmt(c):c)))));return el('div',{class:'tbl'},t)}
function rosa(vals,nome){const N=vals.length,R=58,c=64,m=Math.max(...vals);const ns='http://www.w3.org/2000/svg';const s=document.createElementNS(ns,'svg');s.setAttribute('viewBox','0 0 128 128');s.setAttribute('role','img');s.setAttribute('aria-label','Orientação das ruas de '+nome);
  const ci=document.createElementNS(ns,'circle');ci.setAttribute('cx',c);ci.setAttribute('cy',c);ci.setAttribute('r',R);ci.setAttribute('fill','none');ci.setAttribute('stroke','var(--line)');s.append(ci);
  vals.forEach((v,i)=>{const a0=(i/N)*2*Math.PI-Math.PI/N/1.15,a1=a0+2*Math.PI/N*.87,r=R*Math.sqrt(v/m);const p=document.createElementNS(ns,'path');
   const P=(a,rr)=>[c+rr*Math.sin(a),c-rr*Math.cos(a)];const[x0,y0]=P(a0,r),[x1,y1]=P(a1,r);p.setAttribute('d',`M${c},${c}L${x0},${y0}A${r},${r} 0 0 1 ${x1},${y1}Z`);p.setAttribute('fill','var(--acc)');s.append(p)});
  const t=document.createElementNS(ns,'text');t.setAttribute('x',c);t.setAttribute('y',9);t.setAttribute('text-anchor','middle');t.setAttribute('font-size','9');t.setAttribute('fill','var(--muted)');t.textContent='N';s.append(t);
  return el('div',{class:'rosa'},s,el('span',{},nome))}
function sec(id,kicker,title,...k){return el('section',{id},el('div',{class:'placa'},el('small',{},kicker),el('h2',{},title)),...k)}
const P=t=>el('p',{html:t});const H=t=>el('h3',{},t);const N=t=>el('p',{class:'nota',html:t});
const tops=(o,n=99)=>Object.entries(o).slice(0,n);

Promise.all([fetch('estudo1.json').then(r=>r.json()),fetch('estudo2.json').then(r=>r.json())]).then(([S,S2])=>{
const M=document.getElementById('main');M.innerHTML='';const T=S.total;
document.getElementById('kpis').append(...[[T.ruas,'ruas'],[T.km,'km de vias'],[T.nomes_distintos,'nomes diferentes'],[T.pessoas_distintas,'pessoas homenageadas (identificadas)']].map(([v,l])=>el('div',{class:'kpi'},el('b',{},fmt(v)),el('span',{},l))));
const G=S.genero, mulheres=Math.round(1000*G.total.feminino/(G.total.feminino+G.total.masculino))/10;

// 1. tipos
const tv=tops(S.tipos_via,16).filter(([k])=>k!=='Outro');
const reg=S.tipos_via_regiao;
M.append(sec('tipos','Rua, travessa, canada…','Como se chamam as vias',
 P(`Quase dois terços das vias são «Rua». Depois vêm as travessas (${fmt(S.tipos_via.Travessa)}), os largos e os caminhos. Cada região tem a sua palavra: nos Açores há ${fmt(S.tipos_via.Canada)} <i>canadas</i>, na Madeira ${fmt(S.tipos_via.Vereda)} <i>veredas</i> e as <i>levadas</i>, no Norte as <i>quelhas</i>.`),
 bars(tv),
 H('A palavra de cada região'),
 table(['Região','Rua','Travessa','Largo','Caminho','Canada','Vereda','Beco'],Object.entries(reg).map(([g,d])=>[g,...['Rua','Travessa','Largo','Caminho','Canada','Vereda','Beco'].map(k=>(d[k]||0)+' %')]),[1,2,3,4,5,6,7]),
 N(`Uma avenida mede em média ${fmt(S.comprimento_por_tipo_m.Avenida)} m, uma rua ${fmt(S.comprimento_por_tipo_m.Rua)} m, uma travessa ${fmt(S.comprimento_por_tipo_m.Travessa)} m, um beco ${fmt(S.comprimento_por_tipo_m.Beco)} m e um lanço de escadas ${fmt(S.comprimento_por_tipo_m.Escadas)} m (medianas).`)));

// 2. nomes
M.append(sec('nomes','O nome que mais se repete','Rua da Fonte, Rua da Escola',
 P('Os nomes mais comuns não homenageiam ninguém: dizem o que lá havia. Fonte, escola, igreja e «Principal» ganham ao 25 de Abril, que é o primeiro nome de data e a homenagem mais repetida.'),
 bars(tops(S.nomes_mais_comuns,25)),
 H('O mesmo nome várias vezes no mesmo concelho'),
 P('Nos concelhos com muitas aldeias, o mesmo nome repete-se de lugar para lugar. É o caso de Leiria e Pombal.'),
 table(['Concelho','Nome','Vezes'],S.mesmo_nome_no_mesmo_concelho.slice(0,10).map(x=>[x.concelho,x.nome,x.vezes]),[2]),
 N(`Há ${fmt(S.ruas_numeradas.total)} ruas só com número ou letra (Rua A, Rua 1), sobretudo em Lisboa (${fmt(S.ruas_numeradas.por_concelho.Lisboa)}) e Oliveira de Azeméis.`)));

// 3. o que os nomes contam
const cat=Object.entries(S.categorias).sort((a,b)=>b[1]-a[1]);
M.append(sec('temas','Do que falam os nomes','Santos, água, árvores e datas',
 P('Agrupámos os nomes por palavras-chave. Relevo e lugar (outeiro, vale, alto) e o que lá estava (escola, moinho, forno) dominam. Uma rua pode caber em mais de um tema.'),
 bars(cat),
 el('div',{class:'grid2'},
  el('div',{},H('As datas nas placas'),bars(tops(S.datas,12),{label:x=>MES(x)})),
  el('div',{},H('Os santos mais chamados'),bars(tops(S.santos,14),{label:x=>'S. '+cap(x)})),
 ),
 H('Nossa Senhora de…'),bars(tops(S.nossa_senhora_de,12).filter(([k])=>k!=='o'),{label:x=>cap(x)}),
 H('Árvores, flores e bichos'),
 P(`${fmt(S.categorias['Árvores e plantas'])} nomes falam de árvores e plantas, ${fmt(S.categorias.Flores)} de flores, ${fmt(S.categorias.Animais)} de animais e ${fmt(S.categorias.Cores)} de cores. Os ofícios antigos (ferreiros, oleiros, sapateiros) ainda estão em ${fmt(S.categorias['Ofícios'])} ruas.`)));

// 4. pessoas
const pes=S.pessoas_mais_homenageadas.slice(0,25).map(p=>[p.nome.replace('Sebastião José de Carvalho e Melo, marquês','Marquês').replace('Manuel I de Portugal','D. Manuel I'),p.ruas]);
M.append(sec('pessoas','Quem está nas placas','As pessoas homenageadas',
 P(`Identificámos ${fmt(T.pessoas_identificadas)} ruas com ${fmt(T.pessoas_distintas)} pessoas na Wikidata. Camões é o mais homenageado, seguido de Humberto Delgado e Vasco da Gama. Depois vêm Egas Moniz, os escritores do século XIX, os aviadores Gago Coutinho e Sacadura Cabral e as figuras de Abril (Zeca Afonso, Salgueiro Maia).`),
 bars(pes),
 el('div',{class:'grid2'},
  el('div',{},H('O que faziam'),bars(Object.entries(S.ocupacoes).filter(([k])=>k!=='Outros'))),
  el('div',{},H('Quando morreram'),bars(['até 1500','1500–1820','1820–1910 (monarquia constitucional)','1910–1926 (1.ª República)','1926–1974 (Ditadura e Estado Novo)','desde 1974 (democracia)'].map(k=>[k,S.era_morte[k]||0])),
   N('A data da morte é uma aproximação da época da homenagem: as ruas costumam ter nome de quem já morreu.'))),
 H('Mais espalhados'),
 P('O marquês de Pombal tem ruas de Bragança às Flores, a mais de 2 000 km. Vasco da Gama, o Infante D. Henrique e Manuel de Arriaga também vão de Trás-os-Montes aos Açores.'),
 H('Da terra'),
 P(`Só ${S.fieis_da_terra.pct_nascidos_no_concelho} % dos homenageados identificados nasceram no concelho da rua. Nos Açores são ${S.fieis_da_terra.regiao_pct['Açores']} %: as ilhas homenageiam mais os seus.`),
 H('Estrangeiros'),
 P(`São poucos: ${fmt(S.estrangeiros.ruas)} ruas identificadas. Entre eles ${S.estrangeiros.mais_comuns.slice(0,6).map(x=>x.nome).join(', ')}.`)));

// 5. mulheres
const dist=Object.entries(G.distrito_pct_mulheres).sort((a,b)=>b[1]-a[1]);
M.append(sec('mulheres','Uma em cada dez','Mulheres e homens',
 el('div',{class:'fact'},el('span',{class:'big'},mulheres+' %'),el('span',{},`das ruas com nome de pessoa (sem contar santos) homenageiam mulheres: ${fmt(G.total.feminino)} contra ${fmt(G.total.masculino)}.`)),
 P(`Por distrito vai de ${Math.min(...Object.values(G.distrito_pct_mulheres))} % a ${Math.max(...Object.values(G.distrito_pct_mulheres))} %, com Lisboa e Setúbal à frente. Por concelho as diferenças são muito maiores.`),
 bars(dist,{suf:' %'}),
 el('div',{class:'grid2'},
  el('div',{},H('Mais mulheres'),table(['Concelho','%'],S.concelhos_mais_mulheres.slice(0,8),[1])),
  el('div',{},H('Menos mulheres'),table(['Concelho','%'],S.concelhos_menos_mulheres.slice(0,8),[1]))),
 H('As mais homenageadas'),
 bars(G.mulheres_mais_homenageadas.slice(0,12).map(x=>[x.nome,x.ruas])),
 N(`Fora daqui ficam as ${fmt(G.nossa_senhora)} ruas de Nossa Senhora. Para comparar: estudos anteriores apontam cerca de 15 % em Portugal (base dos CTT, 2018), 9 % nas capitais europeias e 12,7 % em Espanha.`)));

// 6. política
const per=S.periodos;
M.append(sec('politica','Regimes na placa','Monarquia, República, Estado Novo e Abril',
 P(`Contando nomes e datas ligados a cada época: Abril e a democracia aparecem em ${fmt(per['Abril e democracia (desde 1974)'])} ruas, a Monarquia em ${fmt(per['Monarquia (reis, rainhas, infantes)'])}, a República em ${fmt(per['República (1910–1926)'])} e o Estado Novo em ${fmt(per['Estado Novo (1926–1974)'])}: sobretudo Duarte Pacheco, o ministro das obras públicas, e Craveiro Lopes. Salazar quase não aparece.`),
 bars(Object.entries(per).sort((a,b)=>b[1]-a[1])),
 H('Onde Abril está mais presente'),
 P('Os concelhos com mais ruas de Abril (25 de Abril, Liberdade, Salgueiro Maia, Catarina Eufémia, 1.º de Maio) estão quase todos no Alentejo e na margem sul.'),
 table(['Concelho','% das ruas'],S.concelhos_mais_abril,[1]),
 H('Cruzamentos curiosos'),
 table(['Encontro','Vezes','Exemplo'],Object.entries(S.cruzamentos_curiosos||{}).filter(([,v])=>v.vezes).map(([k,v])=>[k,v.vezes,v.exemplos[0]||'']),[1])));

// 7. Lisboa
const L=S.lisboa;
if(L){const dec=Object.entries(L.por_decada).filter(([k])=>+k>=1850);const mx=Math.max(...dec.map(d=>d[1]));
 const cols=el('div',{class:'cols'});dec.forEach(([k,v])=>{const d=el('div',{style:`height:${100*v/mx}%`});hov(d,`Década de ${k}: ${v} nomes`);cols.append(d)});
 const tp=L.temas_por_periodo_pct;
 M.append(sec('lisboa','Com data de edital','Lisboa ao longo do tempo',
  P(`Lisboa é a única terra com a data em que cada rua ganhou o nome: ${fmt(L.com_data)} dos ${fmt(L.toponimos)} topónimos. O Estado Novo deu ${fmt(L.por_periodo['1926–1974 (Ditadura e Estado Novo)'])} nomes, mais do que qualquer outro período, com os bairros novos de Alvalade, Olivais e Areeiro. Os anos com mais nomes novos foram ${Object.keys(L.anos_com_mais_ruas).slice(0,3).join(', ')}.`),
  H('Nomes atribuídos por década'),cols,el('div',{class:'colx'},el('span',{},dec[0][0]),el('span',{},dec[dec.length-1][0])),
  H('O que cada época escolheu'),
  table(['Período','Temas mais frequentes'],Object.entries(tp).filter(([k])=>!k.startsWith('até')).map(([k,v])=>[k,Object.keys(v).filter(x=>!['Outros','Georreferência'].includes(x)).slice(0,4).join(', ')])),
  P(`As mulheres ganham peso depois de 1974: ${Object.entries(L.mulheres_por_periodo_pct).map(([k,v])=>`${k.split(' ')[0]}: ${v} %`).join('; ')}. ${fmt(L.mudaram_de_nome)} ruas de Lisboa já tiveram outro nome.`)))}

// 8. geografia
const LI=S.litoral_interior||{},CA=S.cidade_aldeia||{},NS=S.norte_sul||{};
const geoRow=(k,d)=>[k,d.ruas?fmt(d.ruas):'',d.pct_pessoas+' %',d.pct_santos+' %',d.pct_mulheres+' %',(d.pct_abril??'')+' %'];
const ordNS=['Minho e Trás-os-Montes','Beira Alta e Douro Litoral','Beira Baixa e Litoral','Lisboa e Ribatejo','Alto Alentejo e Setúbal','Baixo Alentejo','Algarve'];
M.append(sec('geografia','Litoral, interior, cidade, aldeia','O país dividido',
 P('Na cidade, um terço das ruas tem nome de pessoa; na aldeia, só uma em seis, porque lá os nomes descrevem o sítio (outeiro, eira, fonte). No interior há mais santos, no litoral mais pessoas.'),
 table(['','Ruas','Pessoa','Santo','Mulheres*','Abril'],[...Object.entries(LI).map(([k,d])=>geoRow(k,d)),...['Cidade','Vila','Aldeia e campo'].filter(k=>CA[k]).map(k=>geoRow(k,CA[k]))],[1,2,3,4,5]),
 N('* entre as ruas com nome de pessoa, sem santos.'),
 H('De norte a sul (faixas de latitude)'),
 table(['Faixa','Pessoa','Santo','N.ª Senhora','Abril','República','Estado Novo','Travessas'],ordNS.filter(k=>NS[k]).map(k=>{const d=NS[k];return[k,d.pct_pessoas+' %',d.pct_santos+' %',d.pct_nossa_senhora+' %',d.pct_abril+' %',d.pct_republica+' %',d.pct_estado_novo+' %',d.pct_travessas+' %']}),[1,2,3,4,5,6,7]),
 P('O Norte tem mais travessas e mais santos; o Baixo Alentejo tem três vezes mais Abril do que a média do país; o Sul (Setúbal, Alentejo, Algarve) dá mais nomes de pessoas.'),
 H('As ilhas'),
 table(['','Rua','Caminho','Canada','Vereda','Santos','Pessoas'],Object.entries(S.ilhas).map(([k,d])=>[k,(d.tipos.Rua||0)+' %',(d.tipos.Caminho||0)+' %',(d.tipos.Canada||0)+' %',(d.tipos.Vereda||0)+' %',d.pct_santos+' %',d.pct_pessoas+' %']),[1,2,3,4,5,6])));

// 9. formas
const OT=S[Object.keys(S).find(k=>k.startsWith('ordem'))];const ex=S.eixo,tot=Object.values(ex).reduce((a,b)=>a+b,0);
const rosas=el('div',{class:'rosas'},rosa(S.rosa_pais,'Portugal'),...Object.entries(S.rosas_capitais).map(([k,v])=>rosa(v,k)));
M.append(sec('formas','Para onde apontam','Orientação e traçado',
 P(`Somando os quilómetros, as ruas portuguesas não preferem nenhuma direção: ${['Norte–Sul','Nordeste–Sudoeste','Leste–Oeste','Noroeste–Sudeste'].map(k=>`${k} ${Math.round(100*ex[k]/tot)} %`).join(', ')}. Cada cidade tem a sua «rosa»: quanto mais a rosa parece uma cruz, mais o traçado é em grelha.`),
 rosas,
 N('Cada pétala soma o comprimento das ruas nessa direção (de 10 em 10 graus). Uma rua norte-sul conta para as duas pontas.'),
 el('div',{class:'grid2'},
  el('div',{},H('Concelhos mais em grelha'),table(['Concelho','Ordem (0 a 1)'],OT.mais_em_grelha.slice(0,8),[1])),
  el('div',{},H('Capitais de distrito'),table(['Cidade','Ordem'],Object.entries(OT.capitais).sort((a,b)=>b[1]-a[1]).slice(0,8),[1]))),
 N('Ordem do traçado: 1 seria uma grelha perfeita, 0 ruas em todas as direções por igual (medida de G. Boeing).'),
 H('Recordes'),
 el('div',{class:'grid2'},
  el('div',{},el('b',{},'As mais compridas'),table(['Rua','Concelho','km'],S.mais_compridas.slice(0,7).map(x=>[x.nome,x.concelho,x.km]),[2])),
  el('div',{},el('b',{},'As mais curtas'),table(['Rua','Concelho','m'],S.mais_curtas.slice(0,7).map(x=>[x.nome,x.concelho,x.m]),[2])),
  el('div',{},el('b',{},'As mais retas (1 km ou mais)'),table(['Rua','Concelho','km'],S.mais_retas.slice(0,7).map(x=>[x.nome,x.concelho,x.km]),[2])),
  el('div',{},el('b',{},'As mais tortas'),table(['Rua','Concelho','km'],S.mais_tortas.slice(0,7).map(x=>[x.nome,x.concelho,x.km]),[2]))),
 H('O sol ao fundo da rua'),
 P(`No solstício de verão o sol nasce a ${S.solsticios.azimute_nascer_verao}° (nordeste) e põe-se do lado oposto. ${fmt(S.solsticios.ruas_verao)} ruas retas estão alinhadas com ele: nesse dia o sol nasce ao fundo da rua. Para o solstício de inverno são só ${S.solsticios.ruas_inverno}. A mais comprida é a ${S.solsticios.melhores_verao[0].nome} (${S.solsticios.melhores_verao[0].concelho}).`),
 H('A «Rua de Braga» aponta para Braga?'),
 P(`Testámos ${fmt(S.rua_aponta_para_a_terra.ruas)} ruas com o nome de outro concelho. Só ${S.rua_aponta_para_a_terra.pct_ate_15_graus} % apontam para lá (erro até 15°); ${S.rua_aponta_para_a_terra.pct_mais_de_60_graus} % vão quase ao contrário. O erro típico é de ${S.rua_aponta_para_a_terra.erro_mediano_graus}°. Certeiras: ${S.rua_aponta_para_a_terra.certeiras_longe.slice(0,3).map(x=>`${x.nome} (${x.concelho}, ${x.km} km, erro ${x.erro}°)`).join('; ')}.`),
 N('Algumas destas ruas podem ter o nome de um lugar homónimo e não do concelho.'),
 H('Becos'),
 P(`${S.becos.pct} % das ruas têm pelo menos uma ponta sem saída. E ${fmt(S.becos.becos_que_nao_sao_becos)} dos ${fmt(S.becos.becos_com_nome_de_beco)} «becos» afinal têm saída dos dois lados. A Madeira é a região com mais ruas sem saída (${S.becos.pct_regiao.Madeira} %).`),
 H('A Rua Direita'),
 P(`Há ${S.rua_direita.total} ruas Direitas em ${S.rua_direita.concelhos} concelhos, metade no Centro. São de facto mais retas do que a média (retidão ${S.rua_direita.retidao_mediana} contra ${S.rua_direita.retidao_mediana_todas}), embora o nome venha de «ir direito» ao centro e não da forma.`)));

// 10. nome e sítio
const ns=Object.entries(S.nome_e_sitio).map(([k,v])=>[k,Math.round(100*v.com_a_coisa_perto/v.ruas)]).sort((a,b)=>b[1]-a[1]);
const A=S.agua||{};
M.append(sec('sitio','O nome bate certo?','O nome e o sítio',
 P('Fomos ver se a Rua da Igreja tem mesmo uma igreja perto, se a Rua da Fonte tem fonte, e por aí fora, com o que está no mapa. Quando não tem, ou a coisa desapareceu, ou não está no mapa.'),
 bars(ns,{suf:' %'}),
 N('Percentagem de ruas com a coisa a poucos metros (200 m para igreja e fonte, 250 m escola, 300 m cemitério e mercado, 500 m moinho, estação e castelo, 300 m rio, 1 km mar).'),
 H('Ruas que acabam na água'),
 P(`${fmt(A.acabam_numa_ribeira)} ruas terminam numa ribeira, ${fmt(A.acabam_num_rio)} num rio e ${fmt(A.acabam_no_mar)} à beira-mar (ponta a menos de 25 m). Santa Maria da Feira, Aveiro e Oliveira de Azeméis são os concelhos com mais.`),
 H('Ruas com o nome da terra'),
 P(`${fmt(S.rua_com_nome_da_terra.lugar)} ruas têm o nome do lugar onde estão (a Rua de Pinheiro, em Pinheiro), quase sempre a rua que atravessa a aldeia.`)));

// 11. chão
const pz=tops(S.piso,12).filter(([k])=>k!=='não indicado');
M.append(sec('chao','De que é feito','O chão',
 P(`O piso está marcado em ${Math.round(100*(T.ruas-S.piso['não indicado'])/T.ruas)} % das ruas. Dessas, a maioria é alcatrão; a seguir vêm os cubos de granito, sobretudo no Norte. Braga, Vila Real, Lisboa e Porto são os concelhos com mais ruas em cubo ou calçada.`),
 bars(pz,{label:k=>PISO[k]||k}),
 H('Ruas em terra (onde o piso está marcado)'),
 bars(Object.entries(S.terra_batida_pct_distrito).sort((a,b)=>b[1]-a[1]).slice(0,10),{suf:' %'}),
 N(`Há ainda ${fmt(S.sentido_unico)} ruas de sentido único, ${fmt(S.pedonais)} só para peões e ${fmt(S.escadas)} escadarias com nome.`)));

// 12. palavras
const li=Object.entries(S.letras_iniciais).filter(([k])=>k.length===1);
M.append(sec('palavras','Letras e tamanhos','As palavras',
 P(`Um nome de rua tem em média ${S.comprimento_medio_nome} letras. A letra inicial mais comum (tirando o tipo de via e os títulos) é o C, de Capela, Cruzeiro, Camões e Calvário; a menos comum o Y.`),
 bars(li.slice(0,14),{label:k=>k.toUpperCase()}),
 H('Diminutivos'),
 P(`${fmt(S.diminutivos.ruas)} ruas usam diminutivos: Cantinho, Alminhas, Fontainhas, Fontinha, Ribeirinho, Escadinhas, Outeirinho. O Centro, o Norte e a Madeira usam mais.`),
 el('div',{class:'chips'},...tops(S.diminutivos.mais_comuns,18).map(([k,v])=>el('span',{class:'chip'},`${cap(k)} · ${v}`))),
 H('Os nomes mais compridos'),
 table(['Nome','Concelho','Letras'],S.nomes_mais_longos.slice(0,6).map(x=>[x.nome,x.concelho,x.letras]),[2]),
 H('Títulos'),
 bars(tops(S.titulos,16).filter(([k])=>!['sao','santo','santa','d','senhor'].includes(k)),{label:k=>({doutor:'Doutor',dom:'Dom',padre:'Padre',professor:'Professor',engenheiro:'Engenheiro',dona:'Dona',general:'General',capitao:'Capitão',conde:'Conde',infante:'Infante',marques:'Marquês',professora:'Professora',comendador:'Comendador',frei:'Frei',rainha:'Rainha',mestre:'Mestre',tenente:'Tenente',coronel:'Coronel',comandante:'Comandante'})[k]||cap(k)}),
 N('O «Doutor» aparece em mais de 5 000 ruas, quase tantas como «São».')));

volta2(M,S2);
indice(M);
}).catch(()=>{document.getElementById('main').innerHTML='<p class="nota">Não foi possível carregar os dados do estudo.</p>'});

// ---------- 2.ª volta (26 nov 2026) ----------
const d1=v=>(Math.round(v*10)/10).toLocaleString('pt-PT');
const secN=(id,k,t,...c)=>{const s=sec(id,k,t,...c);s.querySelector('h2').append(el('span',{class:'novo'},'novo'));return s};
const ruaL=(L,cols,f)=>table(['Rua','Concelho',...cols],L.map(x=>[x.nome,x.concelho,...f(x)]),cols.map((_,i)=>i+2));
function volta2(M,S){
 const R=S.relevo,F=S.forma,V=S.vida,N_=S.nomes,FA=S.fama,D=S.distancia;
 // relevo
 const cl=Object.entries(R.classes),tot=cl.reduce((a,b)=>a+b[1],0);
 M.append(secN('relevo','Copernicus, 30 m','Subir e descer',
  P(`Medimos a altitude no princípio, no meio e no fim de cada troço das ${fmt(R.com_dados)} ruas com dados. Uma rua típica sobe ou desce <b>${d1(R.declive_med)} metros em cada 100</b>. Um quarto das ruas (${Math.round(100*(R.classes['íngreme (10–15%)']+R.classes['muito íngreme (15%+)']+R.classes['a subir (5–10%)'])/tot)} %) sobe mais de 5 %, o que já se sente a pé.`),
  bars(cl,{label:k=>k[0].toUpperCase()+k.slice(1)}),
  H('O nome diz se sobe?'),
  P('Sim: as Escadinhas, as Calçadas e as Ladeiras são mesmo as mais inclinadas. Outeiro, Alto e Monte sobem mais do que a rua normal; Várzea e Avenida são das mais planas. A Rua Direita é quase plana: o nome vem de «ir direito» ao centro.'),
  bars(R.por_palavra.map(x=>[x[0],x[2]]),{suf:' %'}),
  N('Declive típico (mediana) das ruas com essa palavra no nome.'),
  H('As mais íngremes'),
  ruaL(R.mais_ingremes.slice(0,10),['%','m'],x=>[d1(x.v),x.metros]),
  N('Só ruas com 150 m ou mais. É uma estimativa: o mapa de altitudes tem um ponto a cada 30 m e mede a superfície, por isso em ruas estreitas os telhados podem enganar.'),
  H('Nas ilhas'),ruaL(R.mais_ingremes_ilhas.slice(0,6),['%','m'],x=>[d1(x.v),x.metros]),
  el('div',{class:'grid2'},
   el('div',{},H('Concelhos de ladeiras'),table(['Concelho','% típico'],R.concelhos_ingremes.slice(0,8).map(x=>[x[0],d1(x[2])]),[1])),
   el('div',{},H('Concelhos planos'),table(['Concelho','% típico'],R.concelhos_planos.slice(0,8).map(x=>[x[0],d1(x[2])]),[1]))),
  H('A que mais sobe e a mais alta'),
  el('div',{class:'grid2'},
   el('div',{},ruaL(R.maior_desnivel.slice(0,6),['m a subir'],x=>[x.v])),
   el('div',{},ruaL(R.mais_altas.slice(0,6),['altitude'],x=>[x.v]))),
  H('Ruas que sobem para a igreja'),
  P(`Em ${fmt(R.sobe_igreja)} ruas a ponta mais alta tem uma igreja ou capela, e a mais baixa não: o caminho de quem ia à missa. As maiores subidas:`),
  ruaL(R.sobe_igreja_ex.slice(0,6),['m a subir'],x=>[x.v])));
 // forma
 const fn=F.nos;
 M.append(secN('esquinas','Contar os braços de cada esquina','Esquinas em T e em cruz',
  el('div',{class:'fact'},el('span',{class:'big'},F.pct_cruz_pais+' %'),el('span',{},`das esquinas são em cruz (quatro braços). As outras são em T: ${fmt(fn.T)} esquinas em T, ${fmt(fn.X)} em cruz e ${fmt(fn.E)} em estrela (cinco ou mais).`)),
  P(`Portugal é um país de ruas em T: as ruas nasceram umas das outras, a partir de um caminho, e não a régua. Nas cidades há um pouco mais de cruzes (${F.pct_cruz_meio.Cidade} %) do que nas aldeias (${F.pct_cruz_meio['Aldeia e campo']} %).`),
  el('div',{class:'grid2'},
   el('div',{},H('Mais cruzes (quadrícula)'),table(['Concelho','% em cruz'],F.concelhos_quadricula.slice(0,8).map(x=>[x[0],x[2]]),[1])),
   el('div',{},H('Mais T'),table(['Concelho','% em cruz'],F.concelhos_em_T.slice(0,8).map(x=>[x[0],x[2]]),[1]))),
  N('Espinho, a Baixa de Lisboa e as vilas alentejanas de traçado regular ganham. Os concelhos de vales e encostas ficam com as esquinas em T.'),
  H('O tamanho do quarteirão'),
  P(`Entre duas esquinas da mesma rua há tipicamente ${F.quarteirao_med} m. Nas vilas do Alentejo, de casario apertado, menos de 60 m; nos concelhos de casas espalhadas, mais de 200 m.`),
  el('div',{class:'grid2'},
   el('div',{},H('Quarteirões pequenos'),table(['Concelho','m'],F.quarteirao_pequeno.slice(0,6).map(x=>[x[0],x[2]]),[1])),
   el('div',{},H('Quarteirões grandes'),table(['Concelho','m'],F.quarteirao_grande.slice(0,6).map(x=>[x[0],x[2]]),[1]))),
  H('A Rua Direita é mesmo o centro?'),
  P(`Em cada lugar com cinco ou mais ruas, vimos qual é a rua com mais esquinas, a espinha da terra. A Rua Direita é a mais ligada do seu lugar em ${d1(F.direita.pct_mais_ligada)} % dos casos, quatro vezes mais do que uma rua qualquer (${d1(F.direita.outras_pct_mais_ligada)} %). Só a Rua Principal ganha.`),
  table(['Nome','Ruas','É a mais ligada','Das 3 mais ligadas'],F.nomes_de_centro.map(x=>[x[0],x[1],d1(x[2])+' %',d1(x[3])+' %']),[1,2,3]),
  H('As ruas com mais esquinas'),ruaL(F.mais_cruzamentos.slice(0,6),['esquinas'],x=>[x.v])));
 // vida
 const vs=[];
 if(V.tem_dados&&V.totais){
  const lb={loja:'Lojas',mercearia:'Mercearias e supermercados',padaria:'Padarias e pastelarias',cafe:'Cafés',restaurante:'Restaurantes',bar:'Bares',farmacia:'Farmácias',banco:'Bancos',multibanco:'Multibancos',banco_jardim:'Bancos de jardim',arvore:'Árvores',parque_infantil:'Parques infantis',jardim:'Jardins',autocarro:'Paragens de autocarro',escola:'Escolas',igreja:'Igrejas',fonte:'Fontes',bebedouro:'Bebedouros',historico:'Marcos históricos',alojamento:'Alojamento',oficina:'Oficinas'};
  vs.push(P(`Juntámos a cada rua o que o mapa aberto tem a menos de 25 m: lojas, cafés, árvores, bancos, paragens. Só ${V.base_comercio} % das ruas têm algum comércio à porta e ${V.base_arvores} % têm árvores marcadas.`),
   bars(Object.entries(V.totais).filter(([k])=>lb[k]).slice(0,14),{label:k=>lb[k]}),
   H('O nome e a realidade'),
   P('A Rua do Comércio ainda tem comércio? A Avenida tem árvores?'),
   bars(Object.entries(V.nome_e_realidade).map(([k,v])=>[k,v[1]]),{suf:' %'}),
   N(`Percentagem dessas ruas com a coisa à porta. Para comparar: ${V.base_comercio} % de todas as ruas têm comércio e ${V.base_arvores} % árvores.`),
   el('div',{class:'grid2'},
    el('div',{},H('Mais lojas'),ruaL(V.mais_lojas.slice(0,6),['lojas'],x=>[x.v])),
    el('div',{},H('Mais cafés e restaurantes'),ruaL(V.mais_cafes.slice(0,6),['n.º'],x=>[x.v])),
    el('div',{},H('Mais árvores'),ruaL(V.mais_arvores.slice(0,6),['árvores'],x=>[x.v])),
    el('div',{},H('Mais árvores por 100 m'),ruaL(V.arvores_por_100m.slice(0,6),['por 100 m'],x=>[d1(x.v)]))));
 } else vs.push(P('A contagem de lojas, cafés e árvores chega numa próxima atualização.'));
 vs.push(H('Monumentos à porta'),P(`${fmt(V.com_monumento)} ruas têm pelo menos um dos locais do De Caminho a menos de 40 m.`),ruaL(V.mais_monumentos.slice(0,6),['locais'],x=>[x.v]),
  N('Contado no OpenStreetMap: onde o mapa ainda está incompleto (muitas aldeias), a conta fica curta.'));
 M.append(secN('vida','Lojas, cafés, árvores, bancos','A vida na rua',...vs));
 // nomes antigos
 M.append(secN('antigos','old_name e editais de Lisboa','Já se chamaram de outra maneira',
  P(`Sabemos o nome antigo de ${fmt(N_.com_nome_antigo)} ruas: ${fmt(N_.lisboa)} em Lisboa, pela toponímia da Câmara, e ${fmt(N_.osm)} no resto do país, onde alguém o escreveu no mapa. Das que mudaram, ${fmt(N_.agora['agora uma pessoa']||0)} passaram a ter nome de pessoa.`),
  H('O que desapareceu das placas'),
  bars(N_.palavras_antigas.slice(0,12)),
  N('Palavras nos nomes antigos. A Estrada e o Caminho viraram Rua; a Rua Direita mudou de nome dezenas de vezes.'),
  H('Mudanças com história'),
  table(['Hoje','Concelho','Antes','Até'],N_.exemplos.slice(0,14).map(x=>[x.nome,x.concelho,x.antes.split(' | ')[0],x.ano||'']),[3])));
 // fama
 const fs=[P(`Para os ${fmt(FA.pessoas)} homenageados identificados, juntámos quantas ruas têm e quanta gente os lê hoje: as visitas ao artigo na Wikipédia em português num ano (novembro de 2025 a outubro de 2026) e em quantas línguas há artigo.`)];
 if(FA.mais_vistos){
  fs.push(P(`Ruas e fama andam juntas, mas pouco (correlação de ${String(FA.spearman_ruas_visitas).replace('.',',')}, numa escala de 0 a 1): muitas ruas foram dadas a figuras locais ou do seu tempo que hoje quase ninguém procura.`),
   el('div',{class:'grid2'},
    el('div',{},H('Famosos com poucas ruas'),table(['Pessoa','Visitas','Ruas'],FA.esquecidos.slice(0,10).map(p=>[p.nome,p.visitas,p.ruas]),[1,2])),
    el('div',{},H('Muitas ruas, pouca fama'),table(['Pessoa','Ruas','Visitas'],FA.ruas_a_mais.slice(0,10).map(p=>[p.nome,p.ruas,p.visitas]),[1,2]))),
   H('Os mais lidos'),table(['Pessoa','Visitas num ano','Ruas'],FA.mais_vistos.slice(0,10).map(p=>[p.nome,p.visitas,p.ruas]),[1,2]));
 }
 fs.push(H('Muitas ruas, poucas línguas'),P('Com 15 ruas ou mais, mas com artigo em poucas línguas: heróis muito portugueses.'),
  table(['Pessoa','Ruas','Línguas'],FA.muitas_ruas_poucas_linguas.slice(0,10).map(p=>[p.nome,p.ruas,p.linguas]),[1,2]));
 M.append(secN('fama','Wikipédia','Fama e ruas',...fs));
 // distâncias
 M.append(secN('longe','Até à povoação e à vizinha','Longe de tudo',
  P(`Uma rua típica fica a ${d1(D.km_med_povoacao)} km do centro da povoação mais perto (cidade, vila ou aldeia marcada no mapa): ${d1(D.med_meio.Vila)} km nas vilas, ${d1(D.med_meio.Cidade)} km nas cidades e ${d1(D.med_meio['Aldeia e campo'])} km no campo.`),
  H('As ruas mais sozinhas'),P('A rua com nome mais longe de outra rua com nome.'),
  ruaL(D.mais_isoladas.slice(0,8),['km à vizinha'],x=>[d1(x.v)])));
}
function indice(M){const t=[...M.querySelectorAll('section')].map(s=>el('a',{href:'#'+s.id},s.querySelector('h2').firstChild.textContent));M.prepend(el('nav',{class:'indice','aria-label':'Secções'},...t))}
