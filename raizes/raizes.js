// Viagem às raízes (17 nov 2026, ideia 5.1 do relatório «ideias de outros mundos»): para emigrantes e lusodescendentes,
// a terra da família. Escolhe-se a freguesia (também pelo nome antigo, de antes da união de 2013) e a página mostra a igreja
// paroquial (onde ficavam os registos de batismo e casamento), o arquivo distrital que guarda esses livros, como era a terra
// no fim do século XIX (Pinho Leal) e o que ver perto. Em português, francês e inglês (só os textos da página; os dados
// ficam em português). Serve para preparar a ida e para conhecer a terra em casa. Tudo corre no aparelho; as «minhas terras»
// ficam em localStorage (dc_raizes) e a ligação ?f=<código da freguesia> pode mandar-se à família.
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const normF=s=>norm(s).replace(/^uniao (das|de) freguesias (de|do|da|dos|das) /,'').replace(/[^a-z0-9]+/g,' ').trim();
const rad=x=>x*Math.PI/180, dist=(a,b,c,d)=>{const x=rad(c-a),y=rad(d-b),h=Math.sin(x/2)**2+Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(y/2)**2;return 12742*Math.asin(Math.sqrt(h));};
const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const gravar=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
const thumb=(img,w)=>'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(img.replace(/ /g,'_'))+'?width='+w;
if(typeof FREGUESIAS==='undefined'||typeof RAW==='undefined'){ $('rres').textContent='Não foi possível carregar as freguesias. Tente mais tarde.'; return; }

// ---------- textos nas três línguas ----------
const T={
 pt:{tit:'Viagem às raízes',lead:'A terra da sua família: escolha a freguesia dos seus avós e mostramos a igreja onde provavelmente foram batizados, onde estão os registos, como era a terra no tempo deles e o que ver perto. Para preparar a ida, ou para conhecer a terra a partir de casa.',
  perg:'<b>De que freguesia era a sua família?</b>',ph:'Ex.: Freixo de Espada à Cinta, Melgaço, Sátão…',aqui:'Estou cá',nota:'Pode escrever o nome antigo da freguesia: muitas juntaram-se em 2013 e o nome de então continua dentro do novo. Nada sai deste aparelho.',
  minhas:'As terras da minha família',guardar:'Guardar como terra da família',guardada:'✓ Guardada',partilhar:'Mandar à família',copiado:'Ligação copiada',imprimir:'Imprimir',
  freg:'Freguesia',conc:'concelho',dist:'distrito',igreja:'A igreja da freguesia',igrejaTxt:'Antes de 1911, os batismos, casamentos e óbitos eram escritos pelo padre da paróquia. É muito provável que os seus avós tenham sido batizados aqui.',
  semIgreja:'Ainda não temos a igreja paroquial desta freguesia no mapa. Procure «Igreja Matriz» ou «Igreja Paroquial» quando lá for.',
  tempo:'Como era a terra no tempo deles',fogos:n=>'No fim do século XIX tinha '+n+' fogos (casas habitadas).',orago:o=>'O padroeiro era '+o+'.',foral:(r,a)=>'Recebeu foral de '+r+(a?' em '+a:'')+'.',fonte:'Fonte',
  reg:'Onde estão os registos',regTxt:a=>'Os livros da paróquia (batismos, casamentos e óbitos, até 1911) estão no <b>'+a+'</b>. A maior parte está digitalizada e vê-se de graça na internet.',
  passos:['Saiba o nome da freguesia (o antigo, se mudou) e o ano aproximado do batismo ou do casamento.','Abra a pesquisa do arquivo e procure «Paróquia de …» com o nome da freguesia.','Escolha o livro certo (por exemplo, «Batismos 1880–1890») e veja as imagens página a página.','Depois de 1911, os registos estão nas Conservatórias do Registo Civil.'],
  abrir:'Abrir o arquivo',digitarq:'Pesquisa em todos os arquivos públicos (Digitarq)',fs:'FamilySearch (registos indexados, conta gratuita)',
  perto:'O que ver na freguesia e perto',ir:'Planear a ida',mapa:'Ver no mapa e o que há perto',como:'Como chegar',
  nada:'Não encontrei essa freguesia. Experimente só uma parte do nome, ou o nome do concelho.',gps:'A procurar onde está…',semGps:'Não foi possível saber onde está.',km:'km',
  conta:'Conte como era',contaTxt:'Lembra-se de como era a terra, ou tem um familiar que se lembre? Em breve vai poder gravar e partilhar essas memórias no De Caminho.'},
 fr:{tit:'Voyage aux racines',lead:'Le village de votre famille : choisissez la paroisse (freguesia) de vos grands-parents et nous vous montrons l’église où ils ont probablement été baptisés, où se trouvent les registres, comment était le village à leur époque et ce qu’il y a à voir autour. Pour préparer le voyage, ou pour découvrir le village depuis chez vous.',
  perg:'<b>De quelle freguesia venait votre famille ?</b>',ph:'Ex. : Freixo de Espada à Cinta, Melgaço, Sátão…',aqui:'Je suis ici',nota:'Vous pouvez écrire l’ancien nom : beaucoup de freguesias ont fusionné en 2013 et l’ancien nom reste dans le nouveau. Rien ne quitte cet appareil.',
  minhas:'Les villages de ma famille',guardar:'Garder comme village de la famille',guardada:'✓ Gardé',partilhar:'Envoyer à la famille',copiado:'Lien copié',imprimir:'Imprimer',
  freg:'Freguesia',conc:'commune (concelho)',dist:'district',igreja:'L’église de la paroisse',igrejaTxt:'Avant 1911, les baptêmes, mariages et décès étaient inscrits par le curé de la paroisse. Il est très probable que vos grands-parents aient été baptisés ici.',
  semIgreja:'Nous n’avons pas encore l’église paroissiale de cette freguesia sur la carte. Cherchez « Igreja Matriz » ou « Igreja Paroquial » sur place.',
  tempo:'Le village à leur époque',fogos:n=>'À la fin du XIXe siècle, il comptait '+n+' foyers (maisons habitées).',orago:o=>'Le saint patron était '+o+'.',foral:(r,a)=>'Il a reçu une charte (foral) de '+r+(a?' en '+a:'')+'.',fonte:'Source',
  reg:'Où sont les registres',regTxt:a=>'Les livres de la paroisse (baptêmes, mariages et décès, jusqu’en 1911) sont conservés à l’<b>'+a+'</b>. La plupart sont numérisés et consultables gratuitement en ligne.',
  passos:['Notez le nom de la freguesia (l’ancien, s’il a changé) et l’année approximative du baptême ou du mariage.','Ouvrez la recherche des archives et cherchez « Paróquia de … » avec le nom de la freguesia.','Choisissez le bon livre (par exemple « Batismos 1880–1890 ») et parcourez les images page par page.','Après 1911, les actes sont aux « Conservatórias do Registo Civil ».'],
  abrir:'Ouvrir les archives',digitarq:'Recherche dans toutes les archives publiques (Digitarq)',fs:'FamilySearch (registres indexés, compte gratuit)',
  perto:'À voir dans la freguesia et autour',ir:'Préparer le voyage',mapa:'Voir sur la carte et les environs',como:'Itinéraire',
  nada:'Freguesia introuvable. Essayez une partie du nom, ou le nom de la commune.',gps:'Recherche de votre position…',semGps:'Position introuvable.',km:'km',
  conta:'Racontez comment c’était',contaTxt:'Vous vous souvenez du village d’autrefois, ou un proche s’en souvient ? Bientôt, vous pourrez enregistrer et partager ces souvenirs sur De Caminho.'},
 en:{tit:'Journey to your roots',lead:'Your family’s home: choose your grandparents’ parish (freguesia) and we show you the church where they were most likely baptised, where the records are kept, what the place was like in their time and what to see nearby. To plan the trip, or to get to know the place from home.',
  perg:'<b>Which freguesia was your family from?</b>',ph:'E.g. Freixo de Espada à Cinta, Melgaço, Sátão…',aqui:'I’m here',nota:'You can type the old name: many freguesias merged in 2013 and the old name is kept inside the new one. Nothing leaves this device.',
  minhas:'My family’s places',guardar:'Save as a family place',guardada:'✓ Saved',partilhar:'Send to family',copiado:'Link copied',imprimir:'Print',
  freg:'Freguesia',conc:'municipality (concelho)',dist:'district',igreja:'The parish church',igrejaTxt:'Before 1911, baptisms, marriages and deaths were written down by the parish priest. Your grandparents were very likely baptised here.',
  semIgreja:'We don’t have this freguesia’s parish church on the map yet. Look for the «Igreja Matriz» or «Igreja Paroquial» when you get there.',
  tempo:'What it was like in their time',fogos:n=>'At the end of the 19th century it had '+n+' households.',orago:o=>'The patron saint was '+o+'.',foral:(r,a)=>'It received a charter (foral) from '+r+(a?' in '+a:'')+'.',fonte:'Source',
  reg:'Where the records are',regTxt:a=>'The parish books (baptisms, marriages and deaths, up to 1911) are kept at the <b>'+a+'</b>. Most are digitised and free to view online.',
  passos:['Write down the freguesia’s name (the old one, if it changed) and the approximate year of the baptism or marriage.','Open the archive’s search and look for «Paróquia de …» with the freguesia’s name.','Pick the right book (for example «Batismos 1880–1890») and browse the images page by page.','After 1911, records are kept by the Civil Registry offices («Conservatórias do Registo Civil»).'],
  abrir:'Open the archive',digitarq:'Search all public archives (Digitarq)',fs:'FamilySearch (indexed records, free account)',
  perto:'What to see in the freguesia and nearby',ir:'Plan the trip',mapa:'See it on the map, and what’s nearby',como:'Directions',
  nada:'Freguesia not found. Try part of the name, or the municipality.',gps:'Finding where you are…',semGps:'Couldn’t find your position.',km:'km',
  conta:'Tell us how it was',contaTxt:'Do you remember what the place was like, or does a relative? Soon you’ll be able to record and share those memories on De Caminho.'}
};
const qs=new URLSearchParams(location.search);
let LG=qs.get('l')||ler('dc_lingua','')||(/^fr/i.test(navigator.language)?'fr':/^en/i.test(navigator.language)?'en':'pt'); if(!T[LG]) LG='pt';
const t=k=>T[LG][k]!=null?T[LG][k]:T.pt[k];

// ---------- arquivos que guardam os registos paroquiais, por distrito (código DICOFRE; endereços da Wikidata) ----------
const ARQ={'01':['Arquivo Distrital de Aveiro','http://adavr.dglab.gov.pt/'],'02':['Arquivo Distrital de Beja','http://adbja.dglab.gov.pt/'],
 '03':['Arquivo Distrital de Braga','http://pesquisa.adb.uminho.pt/'],'04':['Arquivo Distrital de Bragança','http://adbgc.dglab.gov.pt/'],
 '05':['Arquivo Distrital de Castelo Branco','http://adctb.dglab.gov.pt/'],'06':['Arquivo da Universidade de Coimbra','http://pesquisa.auc.uc.pt/'],
 '07':['Arquivo Distrital de Évora','http://adevr.dglab.gov.pt/'],'08':['Arquivo Distrital de Faro','http://adfar.dglab.gov.pt/'],
 '09':['Arquivo Distrital da Guarda','https://digitarq.arquivos.pt/'],'10':['Arquivo Distrital de Leiria','http://adlra.dglab.gov.pt/'],
 '11':['Arquivo Nacional da Torre do Tombo','http://antt.dglab.gov.pt/'],'12':['Arquivo Distrital de Portalegre','http://adptg.dglab.gov.pt/'],
 '13':['Arquivo Distrital do Porto','http://www.adporto.dglab.gov.pt/'],'14':['Arquivo Distrital de Santarém','http://adstr.dglab.gov.pt/'],
 '15':['Arquivo Distrital de Setúbal','http://adstb.dglab.gov.pt/'],'16':['Arquivo Distrital de Viana do Castelo','http://advct.dglab.gov.pt/'],
 '17':['Arquivo Distrital de Vila Real','http://www.advrl.org.pt/'],'18':['Arquivo Distrital de Viseu','http://advis.dglab.gov.pt/'],
 '31':['Arquivo e Biblioteca da Madeira','https://abm.madeira.gov.pt/'],'32':['Arquivo e Biblioteca da Madeira','https://abm.madeira.gov.pt/'],
 '41':['Biblioteca Pública e Arquivo Regional de Ponta Delgada','https://digitarq.arquivos.pt/'],'42':['Biblioteca Pública e Arquivo Regional de Ponta Delgada','https://digitarq.arquivos.pt/'],
 '43':['Biblioteca Pública e Arquivo de Angra do Heroísmo','https://bparlsr.azores.gov.pt/'],'44':['Biblioteca Pública e Arquivo de Angra do Heroísmo','https://bparlsr.azores.gov.pt/'],
 '45':['Biblioteca Pública e Arquivo de Angra do Heroísmo','https://bparlsr.azores.gov.pt/'],'46':['Biblioteca Pública e Arquivo Regional da Horta','https://digitarq.arquivos.pt/'],
 '47':['Biblioteca Pública e Arquivo Regional da Horta','https://digitarq.arquivos.pt/'],'48':['Biblioteca Pública e Arquivo Regional da Horta','https://digitarq.arquivos.pt/'],
 '49':['Biblioteca Pública e Arquivo Regional da Horta','https://digitarq.arquivos.pt/']};
const DIST={'01':'Aveiro','02':'Beja','03':'Braga','04':'Bragança','05':'Castelo Branco','06':'Coimbra','07':'Évora','08':'Faro','09':'Guarda','10':'Leiria','11':'Lisboa','12':'Portalegre','13':'Porto','14':'Santarém','15':'Setúbal','16':'Viana do Castelo','17':'Vila Real','18':'Viseu','31':'Madeira','32':'Madeira'};
const distDe=c=>DIST[c]||(+c>=41?'Açores':'');

// ---------- dados ----------
function decPoly(s){ const out=[]; let i=0,la=0,lo=0; while(i<s.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=s.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } out.push([la/1e4,lo/1e4]); } return out; }
function dentro(la,lo,an){ let c=false; for(const x of an) for(let i=0,j=x.length-1;i<x.length;j=i++){ const [a,b]=x[i],[cc,d]=x[j]; if((a>la)!==(cc>la)&&lo<(d-b)*(la-a)/(cc-a)+b) c=!c; } return c; }
const CN=CONCELHOS.c;
const F=FREGUESIAS.f.map((r,i)=>({i,nome:r[0],cod:r[1],conc:(CN[r[2]]||[''])[0],lat:r[3],lon:r[4],pl:r[5],n:norm(r[0])}));
const M=RAW.d.map(r=>({nome:r[0],lat:r[1],lon:r[2],tipo:r[3],conc:r[4],classif:r[5],img:r[6],wp:r[7],qid:r[8],freg:r[11]||''}));
const PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{}, PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{};
const nomeVis=m=>PN[m.qid]||m.nome;
function valor(m){ const c=norm(m.classif); let s=/mundial/.test(c)?12:/monumento nacional/.test(c)?10:/vias/.test(c)?2.5:/interesse publico/.test(c)?6:/municipal/.test(c)?4:3;
  if(m.img)s+=2; if(m.wp)s+=2.5; if(PQ[m.qid]) s+=1.5; return s; }
function prep(f){ if(f.an) return f; f.an=f.pl.map(decPoly); let a=90,b=180,c=-90,d=-180; for(const x of f.an) for(const [la,lo] of x){ if(la<a)a=la; if(lo<b)b=lo; if(la>c)c=la; if(lo>d)d=lo; } f.bb=[a,b,c,d]; return f; }
const partes=f=>norm(f.nome).replace(/^uniao (das|de) freguesias (de|do|da|dos|das) /,'').split(/\s*(?:,|\be\b|\(|\))\s*/).map(x=>x.trim()).filter(x=>x.length>2);

// ---------- procurar ----------
function procurar(q){ q=norm(q).trim(); if(q.length<2) return [];
  const r=[]; for(const f of F){ let s=-1; const cn=norm(f.conc);
    if(f.n===q) s=100; else if(partes(f).includes(q)) s=90; else if(f.n.startsWith(q)) s=70; else if(f.n.includes(q)) s=50; else if(cn===q) s=30; else if(cn.startsWith(q)) s=20;
    if(s>=0) r.push([s,f]); }
  return r.sort((a,b)=>b[0]-a[0]||a[1].nome.localeCompare(b[1].nome,'pt')).slice(0,12).map(x=>x[1]); }
function sugerir(){ const l=procurar($('rq').value), ul=$('rsug');
  ul.innerHTML=l.map(f=>`<li role="option" tabindex="0" data-f="${f.i}">${esc(f.nome)} <span class="note">· ${esc(f.conc)}</span></li>`).join('')||($('rq').value.trim().length>2?`<li class="note">${esc(t('nada'))}</li>`:'');
  ul.querySelectorAll('[data-f]').forEach(li=>{ const go=()=>{ ul.innerHTML=''; mostrar(F[+li.dataset.f]); }; li.onclick=go; li.onkeydown=e=>{ if(e.key==='Enter') go(); }; }); }
$('rq').addEventListener('input',sugerir);
$('rq').addEventListener('keydown',e=>{ if(e.key==='Enter'){ const l=procurar($('rq').value); if(l[0]){ $('rsug').innerHTML=''; mostrar(l[0]); } } });
$('raqui').onclick=()=>{ if(!navigator.geolocation){ $('rres').innerHTML=`<p class="note">${esc(t('semGps'))}</p>`; return; }
  $('rres').innerHTML=`<p class="note">${esc(t('gps'))}</p>`;
  navigator.geolocation.getCurrentPosition(p=>{ const la=p.coords.latitude, lo=p.coords.longitude;
    const c=F.filter(f=>Math.abs(f.lat-la)<.15&&Math.abs(f.lon-lo)<.2).map(prep).find(f=>{ const [a,b,c,d]=f.bb; return la>=a&&la<=c&&lo>=b&&lo<=d&&dentro(la,lo,f.an); });
    if(c) mostrar(c); else $('rres').innerHTML=`<p class="note">${esc(t('semGps'))}</p>`; },()=>{ $('rres').innerHTML=`<p class="note">${esc(t('semGps'))}</p>`; },{enableHighAccuracy:false,timeout:15000}); };

// ---------- as minhas terras ----------
let MINHAS=ler('dc_raizes',[]);
function minhas(){ const el=$('rminhas'); const l=MINHAS.map(c=>F.find(f=>f.cod===c)).filter(Boolean);
  el.innerHTML=l.length?`<p><b>${esc(t('minhas'))}:</b> `+l.map(f=>`<button type="button" class="chip" data-m="${f.i}">🌳 ${esc(f.nome)}</button>`).join(' ')+'</p>':'';
  el.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>mostrar(F[+b.dataset.m])); }

// ---------- notas do Pinho Leal (fim do séc. XIX), por cada freguesia antiga ----------
function notas(f){ if(typeof NOTAS==='undefined') return [];
  const out=[], cn=normF(f.conc), vistos=new Set(), ps=new Set([normF(f.nome),...partes(f).map(normF)]);
  for(const k of Object.keys(NOTAS.k)){ const [fg,c]=k.split('|'); if(c!==cn||!ps.has(fg)) continue; for(const i of NOTAS.k[k]) if(!vistos.has(i)){ vistos.add(i); out.push(NOTAS.n[i]); } }
  return out.filter(n=>ps.has(normF(n[0]))||out.length===1).slice(0,4); }

// ---------- mostrar uma freguesia ----------
let mapa=null;
function mostrar(f){ prep(f); const dc=f.cod.slice(0,2), arq=ARQ[dc]||['Digitarq','https://digitarq.arquivos.pt/'], distN=distDe(dc);
  try{ history.replaceState(null,'','?f='+f.cod+(LG!=='pt'?'&l='+LG:'')); }catch(e){}
  const [a,b,c,d]=f.bb;
  const dentroF=M.filter(m=>m.lat>=a&&m.lat<=c&&m.lon>=b&&m.lon<=d&&dentro(m.lat,m.lon,f.an));
  const igrejas=dentroF.filter(m=>/igreja|matriz|paroquial/i.test(m.nome+' '+m.tipo)&&/matriz|paroquial/i.test(m.nome)).sort((x,y)=>valor(y)-valor(x));
  if(!igrejas.length) igrejas.push(...dentroF.filter(m=>/^igreja/i.test(m.nome)).sort((x,y)=>valor(y)-valor(x)).slice(0,2));
  const perto=M.filter(m=>!igrejas.includes(m)&&Math.abs(m.lat-f.lat)<.15&&Math.abs(m.lon-f.lon)<.2).map(m=>({m,d:dentroF.includes(m)?0:dist(f.lat,f.lon,m.lat,m.lon)}))
    .filter(x=>x.d<12).sort((x,y)=>(valor(y.m)-y.d*.35)-(valor(x.m)-x.d*.35)).slice(0,8);
  const ns=notas(f), lin=m=>`<li>${m.img?`<img src="${thumb(m.img,160)}" alt="" loading="lazy">`:'<span class="sf"></span>'}<div><b><a href="../#ponto=${m.lat},${m.lon},${encodeURIComponent(nomeVis(m))}">${esc(nomeVis(m))}</a></b>${m.freg?` <span class="note">· ${esc(m.freg)}</span>`:''}${PQ[m.qid]?'<br>'+esc(PQ[m.qid]):''}</div></li>`;
  const guard=MINHAS.includes(f.cod);
  $('rres').innerHTML=`<section class="card">
    <h3 style="margin-top:0">🌳 ${esc(f.nome)}</h3>
    <p class="note">${esc(t('freg'))} · ${esc(t('conc'))} ${esc(f.conc)}${distN?' · '+esc(t('dist'))+' '+esc(distN):''}</p>
    <div id="rmapa" class="rmapa"></div>
    <p><button type="button" class="vbtn" id="rguar">${esc(guard?t('guardada'):t('guardar'))}</button> <button type="button" class="vbtn sec" id="rpart">${esc(t('partilhar'))}</button> <button type="button" class="vbtn sec" onclick="print()">${esc(t('imprimir'))}</button></p>
  </section>
  <section class="card"><h3 style="margin-top:0">⛪ ${esc(t('igreja'))}</h3>${igrejas.length?`<p>${esc(t('igrejaTxt'))}</p><ul class="rl">${igrejas.slice(0,4).map(lin).join('')}</ul>`:`<p>${esc(t('semIgreja'))}</p>`}</section>
  ${ns.length?`<section class="card"><h3 style="margin-top:0">🕰️ ${esc(t('tempo'))}</h3>${ns.map(n=>{ const fr=[]; if(n[1]) fr.push(t('foral')(n[1],n[2])); if(n[3]) fr.push(t('fogos')(n[3].toLocaleString(LG==='en'?'en-GB':LG==='fr'?'fr-FR':'pt-PT'))); if(n[4]) fr.push(t('orago')(n[4]));
      return `<p><b>${esc(n[0])}.</b> ${esc(fr.join(' '))}</p>`; }).join('')}<p class="note">${esc(t('fonte'))}: Pinho Leal, <a target="_blank" rel="noopener" href="https://archive.org/details/gri_33125005925${NOTAS.v[ns[0][5]]}">Portugal Antigo e Moderno</a>, vol. ${ns[0][5]} (1873–1890).</p></section>`:''}
  <section class="card"><h3 style="margin-top:0">📜 ${esc(t('reg'))}</h3><p>${t('regTxt')(esc(arq[0]))}</p><ol class="passos">${t('passos').map(p=>`<li>${esc(p)}</li>`).join('')}</ol>
    <p><a class="btn" target="_blank" rel="noopener" href="${esc(arq[1])}">${esc(t('abrir'))}: ${esc(arq[0])}</a></p>
    <p><a target="_blank" rel="noopener" href="https://digitarq.arquivos.pt/">${esc(t('digitarq'))}</a><br><a target="_blank" rel="noopener" href="https://www.familysearch.org/search/catalog/results?count=20&placeId=&query=%2Bplace%3A${encodeURIComponent('Portugal, '+(distN||f.conc)+', '+f.conc)}">${esc(t('fs'))}</a></p></section>
  ${perto.length?`<section class="card"><h3 style="margin-top:0">📍 ${esc(t('perto'))}</h3><ul class="rl">${perto.map(x=>lin(x.m).replace('</b>',`</b> <span class="note">${x.d?'· '+x.d.toFixed(1).replace('.',',')+' '+t('km'):''}</span>`)).join('')}</ul></section>`:''}
  <section class="card"><h3 style="margin-top:0">🚗 ${esc(t('ir'))}</h3><p><a class="btn" href="../#ponto=${f.lat},${f.lon},${encodeURIComponent(f.nome)}">${esc(t('mapa'))}</a> <a class="btn sec" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${(igrejas[0]||f).lat},${(igrejas[0]||f).lon}">${esc(t('como'))}</a></p></section>
  <section class="card"><h3 style="margin-top:0">🎙️ ${esc(t('conta'))}</h3><p>${esc(t('contaTxt'))}</p></section>`;
  if(mapa){ mapa.remove(); mapa=null; }
  if(typeof L!=='undefined'){ mapa=L.map('rmapa',{scrollWheelZoom:false}); L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:17,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(mapa);
    const pg=L.polygon(f.an,{color:'#7a2e1f',weight:2,fillOpacity:.08}).addTo(mapa); mapa.fitBounds(pg.getBounds(),{padding:[10,10]});
    igrejas.slice(0,4).forEach(m=>L.marker([m.lat,m.lon]).addTo(mapa).bindTooltip('⛪ '+nomeVis(m)));
    perto.forEach(x=>L.circleMarker([x.m.lat,x.m.lon],{radius:6,color:'#b4532a',fillOpacity:.8}).addTo(mapa).bindTooltip(nomeVis(x.m))); }
  $('rguar').onclick=()=>{ const i=MINHAS.indexOf(f.cod); if(i>=0) MINHAS.splice(i,1); else MINHAS.push(f.cod); gravar('dc_raizes',MINHAS); $('rguar').textContent=MINHAS.includes(f.cod)?t('guardada'):t('guardar'); minhas(); };
  $('rpart').onclick=()=>{ const u=location.origin+location.pathname+'?f='+f.cod+(LG!=='pt'?'&l='+LG:''), txt=t('tit')+': '+f.nome+' ('+f.conc+')';
    if(navigator.share) navigator.share({title:txt,url:u}).catch(()=>{}); else try{ navigator.clipboard.writeText(u).then(()=>{ $('rpart').textContent=t('copiado'); }); }catch(e){} };
  $('rres').scrollIntoView({behavior:'smooth',block:'start'});
}

// ---------- língua ----------
function lingua(l){ LG=l; gravar('dc_lingua',l); document.documentElement.lang=l==='pt'?'pt-PT':l;
  document.querySelectorAll('[data-t]').forEach(el=>{ el.innerHTML=t(el.dataset.t); });
  document.querySelectorAll('[data-tp]').forEach(el=>{ el.placeholder=t(el.dataset.tp); });
  document.querySelectorAll('.lang button').forEach(b=>b.classList.toggle('on',b.dataset.l===l));
  document.title=t('tit')+' · De Caminho'; minhas();
  const cur=new URLSearchParams(location.search).get('f'), f=cur&&F.find(x=>x.cod===cur); if(f) mostrar(f); }
document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>lingua(b.dataset.l));
lingua(LG);
})();
