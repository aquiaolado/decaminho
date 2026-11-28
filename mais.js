// De Caminho: ideias de outros sites, feitas à nossa maneira (17 nov 2026). Chega depois (DEPOIS no index.html) e não
// pede nada a servidor nenhum nosso. Cada parte diz de onde veio a ideia:
//  1. «Antes e agora»: fotografia antiga do mesmo sítio com uma barra para passar à de hoje (como On This Spot e Historypin).
//     Os dados (só fotografias até 1960 com licença livre do Wikimedia Commons) vêm em antes.js, se existir.
//  2. «Desafio no local»: perguntas que só se respondem estando lá (como as EarthCaches do Geocaching). Com GPS a menos de
//     300 m ganha-se o selo, guardado só no aparelho (localStorage dc_desafios); em casa pode treinar-se, sem selo.
//  3. «O que se vê da janela»: de carro ou de comboio, diz o que fica à esquerda e à direita (como o Autio e o HearHere).
//  4. «Viste estragos?»: quem visita ajuda a vigiar o património (como o Monument Monitor da Escócia), por email.
//  5. «Fotografa o que falta»: sítios sem fotografia, com publicação direta no Commons (como o Wiki Loves Monuments).
//  6. «Agora é época de…»: o que a paisagem e a terra dão em cada mês, e onde (como os calendários de turismo do Japão).
//  8. Acessibilidade em cadeira de rodas, do OpenStreetMap (como o Wheelmap), em acesso.js, se existir.
// O 7 («Mapa antigo») está no index.html, junto do «Visto de cima».
(function(){
  const LS={ler(k,d){try{const v=JSON.parse(localStorage.getItem(k)||'null');return v==null?d:v;}catch(e){return d;}},pôr(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
  const h=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const hoje=()=>new Date().toISOString().slice(0,10);
  const k=m=>m.nome+'|'+m.lat;
  const idx=m=>M.indexOf(m);
  const hash=s=>{let x=0;for(const c of String(s))x=(x*31+c.charCodeAt(0))|0;return Math.abs(x);};
  const baralha=(a,s)=>a.map((v,i)=>[hash(s+i+v),v]).sort((p,q)=>p[0]-q[0]).map(p=>p[1]);
  const frase1=t=>{const m=String(t||'').match(/^.*?[^\sA-Z.]{2}[.!?](?=\s+[A-ZÁÉÍÓÚÂÊÔÀ«]|\s*$)/);return (m?m[0]:String(t||'')).trim();};
  const perto=m=>typeof pos!=='undefined'&&pos&&dist(pos.lat,pos.lon,m.lat,m.lon)<0.3;

  // ---------- 1. Antes e agora ----------
  const cred=x=>`Fotografia antiga${x.ano?' de '+x.ano:''}: ${h(x.aut)}, ${x.licurl?`<a target="_blank" rel="noopener" href="${h(x.licurl)}">${h(x.lic)}</a>`:h(x.lic)}, <a target="_blank" rel="noopener" href="https://commons.wikimedia.org/wiki/File:${encodeURIComponent(x.f)}">Wikimedia Commons</a>`;
  function antes(m){
    if(typeof ANTES==='undefined'||!m.qid||!ANTES[m.qid]) return '';
    const l=ANTES[m.qid], f=l[0], agora=m.img?thumb(m.img,900):'';
    return `<details class="mais antes" data-antes="${idx(m)}"><summary>🕰 Antes e agora${f.ano?' · '+f.ano:''}</summary>
      ${agora?`<div class="aa" style="--p:50%"><img src="${h(agora)}" alt="Hoje" loading="lazy"><img class="velha" src="${h(f.u)}" alt="Antes${f.ano?', '+f.ano:''}" loading="lazy">
      <input type="range" min="0" max="100" value="50" aria-label="Passar da fotografia antiga para a de hoje"><span class="aal">${f.ano||'antes'}</span><span class="aar">hoje</span></div>`
      :`<img class="velha1" src="${h(f.u)}" alt="Antes${f.ano?', '+f.ano:''}" loading="lazy">`}
      ${f.desc?`<p class="meta">${h(f.desc)}</p>`:''}
      ${l.length>1?`<div class="chips aach">${l.map((x,i)=>`<button type="button" data-aa="${i}" aria-pressed="${!i}">${x.ano||'s/ data'}</button>`).join('')}</div>`:''}
      <p class="src aacred">${cred(f)}</p>
      <p class="meta">A fotografia antiga pode não ter sido tirada do mesmo ponto: arrasta a barra e procura o que mudou e o que ficou.</p></details>`;
  }
  document.addEventListener('input',e=>{ const r=e.target.closest('.aa input'); if(r) r.parentNode.style.setProperty('--p',r.value+'%'); });
  document.addEventListener('click',e=>{ const b=e.target.closest('[data-aa]'); if(!b) return; const d=b.closest('[data-antes]'), m=M[+d.dataset.antes], x=ANTES[m.qid][+b.dataset.aa];
    const v=d.querySelector('.velha,.velha1'); v.src=x.u; v.alt='Antes'+(x.ano?', '+x.ano:''); const l=d.querySelector('.aal'); if(l) l.textContent=x.ano||'antes';
    d.querySelectorAll('[data-aa]').forEach(y=>y.setAttribute('aria-pressed',y===b)); d.querySelector('.aacred').innerHTML=cred(x);
  });

  // ---------- 2. Desafio no local ----------
  const ROCHAS=['granito','xisto','calcario','aluviao','dunas','quartzito','gres-silves','vulcanico'];
  const RNOME={granito:'Granito',xisto:'Xisto',metamorfico:'Gnaisse e outras rochas metamórficas',quartzito:'Quartzito',calcario:'Calcário','gres-silves':'Grés vermelho',bacia:'Areias e argilas',aluviao:'Areia e cascalho de rio (aluvião)',dunas:'Areia de duna',vulcanico:'Rocha vulcânica (basalto)',gabro:'Gabro',sienito:'Sienito',glaciario:'Depósitos dos glaciares'};
  function perguntas(m){
    const q=[], s=k(m);
    // a) o santo: como se reconhece a imagem (atributos das cartas dos santos)
    const st=typeof santoDe==='function'?santoDe(m):null;
    if(st&&PALAVRAS.s.length>3){ const outros=baralha(PALAVRAS.s.filter(x=>x[0]!==st[0]),s).slice(0,2).map(x=>x[2]);
      q.push({id:'santo',p:`Procura a imagem de ${st[1]} (no altar, num nicho da fachada ou num azulejo). Como se reconhece?`,o:baralha([st[2],...outros],s),c:st[2],e:`${st[1]}: ${st[2]}.`}); }
    // b) o estilo que se vê (Wikidata P149 e notas «para que servia»)
    const g=typeof genDe==='function'?genDe(m):null, es=g&&g.estilo&&g.estilo[0]&&g.estilo[0].n;
    if(es){ const todos=GENERICAS.n.filter(n=>n[1]==='estilo'&&n[0]!==es[0]); const outros=baralha(todos,s).slice(0,2).map(n=>n[2]);
      q.push({id:'estilo',p:'Olha bem para a fachada, as janelas e os arcos. Que estilo tem, sobretudo?',o:baralha([es[2],...outros],s),c:es[2],e:es[2]+': '+frase1(es[3])}); }
    // c) uma parte do esquema «Ler um monumento» para encontrar (resposta tua, como nas EarthCaches)
    const eq=typeof esqDe==='function'?esqDe(m)[0]:null;
    if(eq){ const partes=eq[5].map(id=>PALAVRAS.p.find(p=>p[0]===id)).filter(Boolean); const p=baralha(partes,s)[0];
      if(p) q.push({id:'procura',p:`Procura: ${p[1]}. ${frase1(p[2])}`,o:['Encontrei','Aqui não há (ou não se vê)'],c:null,e:`Bem observado. Vê o esquema «${eq[1]}» para conheceres as outras partes.`}); }
    // d) a rocha da terra (Carta Litológica, «O chão que pisas»)
    const r=typeof chaoDe==='function'?chaoDe(m.lat,m.lon):null;
    if(r&&CHAO.g[r]&&r!=='ilha'){ const nome=x=>RNOME[x]||CHAO.g[x][0], outros=baralha(ROCHAS.filter(x=>x!==r&&CHAO.g[x]),s).slice(0,2);
      q.push({id:'rocha',p:'Repara nas pedras soltas, nos muros velhos e nas calçadas à volta (não no monumento: a pedra dele pode ter vindo de longe). De que rocha é o chão por aqui?',o:baralha([r,...outros],s).map(nome),c:nome(r),e:frase1(CHAO.g[r][1])}); }
    return q.slice(0,3);
  }
  function desafio(m){
    if(typeof PALAVRAS==='undefined') return '';
    const cq=m.qid?`<p class="meta"><a href="consegues/#sitio=${m.qid}">❓ Consegues? Cinco perguntas sobre este sítio</a>, para jogar sozinho ou em grupo.</p>`:'';
    const q=perguntas(m); if(!q.length) return cq?`<details class="mais desafio"><summary>🎯 Desafio no local</summary>${cq}</details>`:'';
    const feito=LS.ler('dc_desafios',{})[k(m)];
    return `<details class="mais desafio" data-des="${idx(m)}"><summary>🎯 Desafio no local${feito?' · ✓ selo ganho':''}</summary>
      <p class="meta">${q.length} ${q.length===1?'pergunta que só se responde':'perguntas que só se respondem'} estando aqui, de olhos abertos. ${perto(m)?'Estás aqui: acerta e ganhas o selo para o passaporte.':'Com o GPS ligado, a menos de 300 m, ganhas o selo; daqui podes só treinar.'}</p>
      ${q.map((x,i)=>`<fieldset class="desq" data-q="${i}"><legend>${h(x.p)}</legend>${x.o.map(o=>`<button type="button" data-r="${h(o)}">${h(o)}</button>`).join('')}<p class="dese" hidden></p></fieldset>`).join('')}
      <p class="desfim meta" aria-live="polite"></p>${cq}</details>`;
  }
  document.addEventListener('click',e=>{ const b=e.target.closest('.desq [data-r]'); if(!b) return; const d=b.closest('[data-des]'), m=M[+d.dataset.des], q=perguntas(m), f=b.closest('.desq'), x=q[+f.dataset.q];
    if(f.dataset.ok) return; const certo=x.c==null?b===f.querySelector('[data-r]'):b.dataset.r===x.c, nao=x.c==null&&!certo;
    f.dataset.ok=certo||nao?'1':''; b.classList.add(certo||nao?'certo':'errado');
    const ex=f.querySelector('.dese'); ex.hidden=false; ex.textContent=certo?'✓ '+x.e:nao?'Às vezes falta ou está escondido. Conta na mesma.':'Ainda não. Olha outra vez com calma.';
    if(!certo&&!nao){ f.dataset.ok=''; return; }
    if([...d.querySelectorAll('.desq')].every(y=>y.dataset.ok)){
      const fim=d.querySelector('.desfim');
      if(perto(m)){ const t=LS.ler('dc_desafios',{}); t[k(m)]={t:hoje(),nome:m.nome,conc:m.conc,n:q.length}; LS.pôr('dc_desafios',t);
        fim.innerHTML='🏅 <b>Selo ganho!</b> Fica no teu passaporte, só neste aparelho. <a href="passaporte/#desafios">Ver os selos</a>'; d.querySelector('summary').textContent='🎯 Desafio no local · ✓ selo ganho'; speak('Selo ganho! Muito bem.'); }
      else fim.textContent='Treino feito. Quando cá vieres, com o GPS ligado, ganhas o selo.'; }
  });

  // ---------- 3. O que se vê da janela ----------
  const GRANDE=/castelo|fortaleza|forte\b|torre|se\b|catedral|basilica|mosteiro|convento|santuario|aqueduto|ponte|farol|palacio|barragem|cidadela|muralha|igreja matriz/;
  const VALE=/monumento nacional|interesse publico|patrimonio mundial/;
  let JANS=new Set(), JANT=0, JC=null;
  function candidatos(){ if(JC) return JC; JC=M.filter(m=>GRANDE.test(norm(m.tipo+' '+m.nome.slice(0,25)))&&VALE.test(norm(m.classif))); return JC; }
  function janela(lat,lon,hd,vel){
    if(hd==null||isNaN(hd)||(vel!=null&&vel<8)||Date.now()-JANT<40000) return;
    let melhor=null;
    for(const m of candidatos()){ if(Math.abs(m.lat-lat)>0.03||Math.abs(m.lon-lon)>0.04||JANS.has(k(m))) continue;
      // 28 nov 2026: fora da autoestrada só o que está mesmo ao lado (600 m), e nunca o que já ficou para trás
      const d=dist(lat,lon,m.lat,m.lon); if(d<0.25||d>((vel||0)*3.6>=70?2.5:0.6)) continue;
      const rel=((bearing(lat,lon,m.lat,m.lon)-hd)+540)%360-180; if(Math.abs(rel)<30||Math.abs(rel)>100) continue;
      if(!melhor||d<melhor.d) melhor={m,d,rel}; }
    if(!melhor) return;
    JANS.add(k(melhor.m)); JANT=Date.now();
    const lado=melhor.rel<0?'À tua esquerda':'À tua direita', atras='';
    const txt=`${lado}${atras}, a ${melhor.d<1?Math.round(melhor.d*10)*100+' metros':String(Math.round(melhor.d*10)/10).replace('.',',')+' quilómetros'}: ${nomeVis(melhor.m)}.`;
    speak(txt); toast('🪟 '+txt);
  }
  // de que lado da estrada fica uma paragem da ida (para a lista «Paragens no caminho»)
  function lado(line,m){
    if(!line||line.length<2) return ''; let bi=0,bd=1e9;
    for(let i=0;i<line.length-1;i+=Math.max(1,Math.floor(line.length/4000))){ const d=dist(line[i].lat,line[i].lon,m.lat,m.lon); if(d<bd){bd=d;bi=i;} }
    if(bd<0.05) return 'na estrada · ';
    const a=line[bi], b=line[Math.min(bi+1,line.length-1)], c=(b.lon-a.lon)*(m.lat-a.lat)-(b.lat-a.lat)*(m.lon-a.lon);
    return (c>0?'⬅ à esquerda':'à direita ➡')+' · ';
  }

  // ---------- 4. Viste estragos? ----------
  const ESTADOS=[['bom','Está bem cuidado'],['estragos','Vi estragos (pedras caídas, grafitos, vandalismo)'],['abandono','Parece abandonado ou a cair'],['obras','Está em obras'],['fechado','Estava fechado sem aviso'],['sumiu','Já não existe ou não o encontrei']];
  function vigiar(m){
    return `<details class="mais vigiar" data-vig="${idx(m)}"><summary>🛡 Ajuda a vigiar este sítio</summary>
      <p class="meta">Quem passa vê o que ninguém vê. Diz-nos como o encontraste: juntamos os avisos e passamo-los a quem cuida dele (a câmara, a diocese ou o Património Cultural). Sem conta e sem servidor: segue por email, só quando carregares em enviar.</p>
      <div class="vigo" role="radiogroup">${ESTADOS.map(([v,t],i)=>`<label><input type="radio" name="vig${idx(m)}" value="${v}"${i?'':' checked'}> ${t}</label>`).join('')}</div>
      <label class="meta">O que viste (opcional)<textarea rows="2" maxlength="600"></textarea></label>
      <label class="meta">Fotografia (opcional) <input type="file" accept="image/*" capture="environment"></label>
      <div class="acts"><button type="button" class="pri" data-vigenv>Enviar aviso</button></div></details>`;
  }
  async function pequena(file){ const img=await createImageBitmap(file), s=Math.min(1,1600/Math.max(img.width,img.height)), c=document.createElement('canvas');
    c.width=Math.round(img.width*s); c.height=Math.round(img.height*s); c.getContext('2d').drawImage(img,0,0,c.width,c.height);
    return new Promise(ok=>c.toBlob(ok,'image/jpeg',.82)); }
  document.addEventListener('click',async e=>{ const b=e.target.closest('[data-vigenv]'); if(!b) return; const d=b.closest('[data-vig]'), m=M[+d.dataset.vig];
    const est=(d.querySelector('input[type=radio]:checked')||{}).value||'bom', t=ESTADOS.find(x=>x[0]===est)[1], nota=d.querySelector('textarea').value.trim(), fi=d.querySelector('input[type=file]').files[0];
    const assunto=`Aviso: ${m.nome} (${m.conc}) · ${t}`, corpo=`Sítio: ${m.nome}\nConcelho: ${m.conc}\nCoordenadas: ${m.lat}, ${m.lon}\n${m.code?'Ficha do Património Cultural: '+m.code+'\n':''}${m.qid?'Wikidata: '+m.qid+'\n':''}Data da visita: ${hoje()}\nEstado: ${t}\n${nota?'O que vi: '+nota+'\n':''}\nO meu nome (opcional): \n${fi?'\nAutorizo o De Caminho a usar esta fotografia, tirada por mim, com a licença CC BY 4.0.':''}`;
    if(fi){ try{ const bl=await pequena(fi), f=new File([bl],'decaminho-aviso-'+hoje()+'.jpg',{type:'image/jpeg'});
      if(navigator.canShare&&navigator.canShare({files:[f]})){ try{ await navigator.share({files:[f],title:assunto,text:'Para: estamos@decaminho.pt\n'+assunto+'\n'+corpo}); toast('Obrigado! O aviso seguiu.'); return; }catch(x){ if(x&&x.name==='AbortError') return; } }
      const a=document.createElement('a'); a.href=URL.createObjectURL(bl); a.download=f.name; document.body.appendChild(a); a.click(); setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove();},1500);
      location.href='mailto:estamos@decaminho.pt?subject='+encodeURIComponent(assunto)+'&body='+encodeURIComponent(corpo+'\n(Junta a fotografia que foi descarregada agora: '+f.name+')'); return; }catch(x){} }
    location.href='mailto:estamos@decaminho.pt?subject='+encodeURIComponent(assunto)+'&body='+encodeURIComponent(corpo);
  });

  // ---------- 5. Fotografa o que falta ----------
  function wizard(m){ const d=`${m.nome} (${m.local}). {{on Wikidata|${m.qid||''}}}`.replace(' {{on Wikidata|}}','');
    return 'https://commons.wikimedia.org/wiki/Special:UploadWizard?uselang=pt&descriptionlang=pt&description='+encodeURIComponent(d)+'&caption='+encodeURIComponent(m.nome)+'&categories='+encodeURIComponent('Cultural heritage monuments in Portugal'); }
  function semFoto(m){
    if(m.img) return '';
    return `<div class="mais semfoto"><b>📷 Ainda não há fotografia deste sítio.</b> Se estiveres aqui, tira uma e publica-a no Wikimedia Commons com licença livre: passa a aparecer aqui, na Wikipédia e em todo o lado. <a target="_blank" rel="noopener" href="${wizard(m)}">Publicar no Commons</a> · <a href="fotografar/">Outros sítios sem foto perto de ti</a></div>`;
  }

  // ---------- 6. Agora é época de… ----------
  // [id, título, meses (1–12), texto, concelhos onde se vê melhor, ícone]. Textos nossos (CC BY 4.0), só factos seguros.
  const EPOCA=[
    ['amendoeiras','Amendoeiras em flor',[2,3],'No Douro Superior as encostas ficam brancas e cor-de-rosa. É a festa das amendoeiras, com mercados e passeios.',['Vila Nova de Foz Côa','Torre de Moncorvo','Freixo de Espada à Cinta','Figueira de Castelo Rodrigo','Carrazeda de Ansiães'],'🌸'],
    ['amendoeiras-algarve','Amendoeiras em flor no Algarve',[1,2],'No barrocal algarvio as amendoeiras florescem cedo, no pino do inverno. Diz a lenda que um rei mouro as mandou plantar para a sua princesa do Norte ver «neve».',['Loulé','São Brás de Alportel','Tavira','Silves'],'🌸'],
    ['cerejeiras','Cerejeiras em flor',[3,4],'Os vales da cereja enchem-se de flor branca. Dois meses depois, é tempo de colher.',['Fundão','Resende','Alfândega da Fé','Penalva do Castelo'],'🌸'],
    ['cereja','Cereja',[5,6],'É a época da cereja: compra-se à beira da estrada e há festas da cereja nas terras que a criam.',['Fundão','Resende','Alfândega da Fé','Penalva do Castelo'],'🍒'],
    ['camelias','Camélias',[2,3],'As camélias, vindas do Oriente, enchem os jardins e as quintas do Norte de flores vermelhas, rosa e brancas, em pleno inverno.',['Porto','Celorico de Basto','Vila Nova de Gaia','Sintra'],'🌺'],
    ['campos-floridos','Campos floridos do Alentejo',[3,4,5],'Na primavera a planície enche-se de papoilas, malmequeres e rosmaninho. É a melhor altura para andar a pé no Alentejo, antes do calor.',['Mértola','Castro Verde','Évora','Monsaraz','Reguengos de Monsaraz','Serpa'],'🌼'],
    ['cegonhas','Cegonhas a fazer ninho',[2,3,4,5,6],'As cegonhas voltam aos campanários, aos postes e às falésias da Costa Vicentina, o único sítio do mundo onde fazem ninho em rochas sobre o mar.',['Aljezur','Odemira','Alcácer do Sal','Vila Franca de Xira'],'🪺'],
    ['jacarandas','Jacarandás',[5,6],'Lisboa fica lilás: os jacarandás, árvores vindas do Brasil, florescem nas avenidas e nos largos.',['Lisboa'],'💜'],
    ['santos-populares','Santos populares',[6],'Arraiais, sardinha, manjericos e marchas: Santo António em Lisboa (12 e 13), São João no Porto e em Braga (23 e 24), São Pedro a seguir.',['Lisboa','Porto','Braga'],'🎉'],
    ['searas','Searas douradas e girassóis',[6,7],'No Alentejo o trigo fica cor de ouro e os campos de girassóis viram-se para o sol. Ao fim da tarde a luz é das mais bonitas do ano.',['Beja','Castro Verde','Ferreira do Alentejo','Aljustrel'],'🌻'],
    ['sardinha','Sardinha',[6,7,8,9],'É o tempo da sardinha gorda, assada na brasa ao ar livre.',['Portimão','Peniche','Matosinhos','Setúbal','Lisboa'],'🐟'],
    ['romarias','Romarias do Minho',[8],'Agosto é o mês das grandes romarias, com trajes à vianesa, ourivesaria, gigantones e tapetes de flores.',['Viana do Castelo','Ponte de Lima','Arcos de Valdevez'],'💃'],
    ['ceu-escuro','Céu escuro e estrelas',[6,7,8,9],'Longe das luzes, à volta do Alqueva, vê-se a Via Láctea a olho nu. Escolhe uma noite sem lua.',['Reguengos de Monsaraz','Mourão','Moura','Portel','Alandroal'],'✨'],
    ['vindimas','Vindimas',[9,10],'Nas quintas apanham-se as uvas e em muitas ainda se pisam no lagar. A paisagem do Douro vinhateiro é património mundial.',['Peso da Régua','Alijó','Sabrosa','Tabuaço','São João da Pesqueira','Reguengos de Monsaraz','Vidigueira','Palmela','Monção','Melgaço'],'🍇'],
    ['aves-sagres','Aves de rapina a passar em Sagres',[9,10],'Na migração de outono, águias, abutres e cegonhas juntam-se no cabo antes de atravessar para África. Há observação organizada no início de outubro.',['Vila do Bispo'],'🦅'],
    ['brama','Brama dos veados',[9,10],'É a época do cio dos veados: ao fim da tarde ouve-se o bramido dos machos na serra.',['Lousã','Mafra'],'🦌'],
    ['outono-serra','Cores de outono',[10,11],'Os carvalhais, castanheiros e bétulas ficam amarelos e vermelhos nas serras do Norte e Centro.',['Terras de Bouro','Manteigas','Arouca','Montalegre','Seia'],'🍂'],
    ['castanhas','Castanhas e magusto',[10,11],'Apanha da castanha nos soutos e magustos pelo São Martinho (11 de novembro), com castanha assada e vinho novo.',['Bragança','Vinhais','Sernancelhe','Marvão','Valpaços','Trancoso'],'🌰'],
    ['medronho','Medronho',[10,11,12],'Os medronheiros ficam vermelhos de fruto nas serras do Sul; é dele que se faz a aguardente de medronho.',['Monchique','Silves','Aljezur'],'🍓'],
    ['flamingos','Flamingos',[10,11,12,1,2,3],'Bandos de flamingos cor-de-rosa juntam-se nas salinas e nos estuários.',['Castro Marim','Alcochete','Olhão','Setúbal'],'🦩'],
    ['ondas-nazare','Ondas gigantes',[10,11,12,1,2,3],'No inverno, o canhão submarino da Nazaré levanta das maiores ondas do mundo. Vêem-se do Forte de São Miguel Arcanjo.',['Nazaré'],'🌊'],
    ['azeitona','Apanha da azeitona',[11,12,1],'Varejam-se as oliveiras e os lagares trabalham dia e noite: é altura de provar o azeite novo.',['Mirandela','Moura','Serpa','Elvas','Castelo Branco','Valpaços'],'🫒'],
    ['neve','Neve na Serra da Estrela',[12,1,2,3],'O ponto mais alto do continente (1993 m) costuma ter neve no inverno. Vê o estado das estradas antes de subir.',['Seia','Covilhã','Manteigas','Gouveia'],'❄️'],
    ['cascatas','Cascatas no auge',[12,1,2,3],'Com as chuvas do inverno as cascatas da serra ficam no auge: é a melhor altura para as ver.',['Mondim de Basto','Arouca','Terras de Bouro','Arganil'],'💧'],
    ['lampreia','Lampreia e sável',[1,2,3,4],'É a época da lampreia, pescada nos rios como fazem há séculos, e servida em arroz ou à bordalesa.',['Monção','Penacova','Montemor-o-Velho','Vila Nova de Cerveira','Valença'],'🍲'],
    ['fumeiro','Fumeiro',[1,2],'Depois da matança fazem-se alheiras, salpicões e chouriças, e há feiras do fumeiro nas terras frias.',['Vinhais','Montalegre','Bragança'],'🔥'],
    ['laranjas','Laranjas do Algarve',[12,1,2,3],'Os laranjais do barrocal estão carregados; compra-se à beira da estrada.',['Silves','Tavira','Loulé'],'🍊'],
    ['mascarados','Caretos e mascarados',[12,1,2],'Do Natal ao Entrudo saem os caretos e os mascarados das festas de inverno de Trás-os-Montes, com máscaras de lata e madeira e chocalhos.',['Macedo de Cavaleiros','Bragança','Vinhais','Mogadouro'],'👹'],
    ['fatima','Peregrinações a Fátima',[5,10],'Nos dias 12 e 13 de maio e de outubro chegam a Fátima peregrinos de todo o país, muitos a pé, pelas bermas das estradas.',['Ourém'],'🕯'],
  ];
  let CC=null;
  function centros(){ if(CC) return CC; CC={}; const s={}; for(const m of M){ if(!m.conc) continue; const x=s[m.conc]||(s[m.conc]=[0,0,0]); x[0]+=m.lat; x[1]+=m.lon; x[2]++; }
    for(const [c,x] of Object.entries(s)) CC[c]=[x[0]/x[2],x[1]/x[2]]; return CC; }
  function epocaAgora(lat,lon,mes){ mes=mes||new Date().getMonth()+1; const c=centros();
    return EPOCA.filter(e=>e[2].includes(mes)).map(e=>{ const onde=e[4].filter(x=>c[x]).map(x=>({c:x,lat:c[x][0],lon:c[x][1],d:lat!=null?dist(lat,lon,c[x][0],c[x][1]):0})).sort((a,b)=>a.d-b.d);
      return {e,onde,d:onde.length?onde[0].d:1e9}; }).sort((a,b)=>lat!=null?a.d-b.d:0); }
  const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
  function epocaCartao(lat,lon){
    const l=epocaAgora(lat,lon); if(!l.length) return '';
    return `<p class="kick">Novo · Agora é época de…</p><h3>Em ${MESES[new Date().getMonth()]}, o que a terra e a paisagem dão</h3><div class="epoca">${l.map(x=>`<div class="epi"><b>${x.e[5]} ${h(x.e[1])}</b><p>${h(x.e[3])}</p><p class="meta">Onde: ${x.onde.map(o=>`<button type="button" class="lnk" data-epv="${o.lat.toFixed(4)},${o.lon.toFixed(4)}">${h(o.c)}</button>${lat!=null&&o.d<400?' ('+Math.round(o.d)+' km)':''}`).join(', ')}</p></div>`).join('')}</div>`;
  }
  function epocaFicha(m){ const l=epocaAgora(m.lat,m.lon).filter(x=>x.d<20); if(!l.length) return '';
    return `<div class="mais epf">${l.slice(0,2).map(x=>`<b>${x.e[5]} Nesta altura, por aqui: ${h(x.e[1].toLowerCase())}.</b> ${h(x.e[3])}`).join('<br>')}</div>`; }
  function encherEpoca(){ const el=document.getElementById('eepoca'); if(!el) return; const p=typeof pos!=='undefined'&&pos; const t=epocaCartao(p?p.lat:null,p?p.lon:null); if(t){ el.innerHTML=t; el.hidden=false; } }
  document.addEventListener('click',e=>{ const b=e.target.closest('[data-epv]'); if(!b) return; location.hash='ver='+b.dataset.epv; if(typeof verDoEndereco==='function') verDoEndereco(); });

  // ---------- 8. Acessibilidade ----------
  const CR={yes:['♿ Acessível em cadeira de rodas','ab'],limited:['♿ Acesso limitado em cadeira de rodas',''],no:['♿ Sem acesso em cadeira de rodas','fe']};
  function acessivel(m){ if(typeof CADEIRA==='undefined') return ''; const a=CADEIRA[m.lat+','+m.lon]; if(!a||!CR[a[0]]) return '';
    return `<div class="mais acs"><b class="${CR[a[0]][1]}">${CR[a[0]][0]}</b>${a[1]?' · '+h(a[1]):''}${a[2]==='yes'?' · casa de banho adaptada':''} <span class="meta">(OpenStreetMap: confirma antes de ir; <a target="_blank" rel="noopener" href="https://www.openstreetmap.org/${{n:'node',w:'way',r:'relation'}[a[3][0]]}/${a[3].slice(1)}">corrigir</a>)</span></div>`; }

  // ---------- na ficha ----------
  function ficha(m){ if(!m) return ''; return acessivel(m)+epocaFicha(m)+antes(m)+desafio(m)+semFoto(m)+vigiar(m); }

  window.MAIS={ficha,janela,lado,epocaAgora,epocaCartao,encherEpoca,perguntas,EPOCA,wizard};
})();
