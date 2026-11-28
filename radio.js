// De Caminho: «Rádio do caminho» (19 nov 2026, relatório «ideias para um site incontornável», ideia 1). As histórias gravadas
// com a voz Raquel (audio/ e audio/contos/) tocam como música: o nome do monumento e a fotografia aparecem no ecrã do carro
// (Bluetooth) e no ecrã bloqueado, e os botões do volante ou dos auscultadores passam à seguinte ou voltam atrás
// (Media Session API do navegador). Com o GPS ligado, a próxima é sempre a que vem à frente; numa ida, pela ordem do caminho;
// em casa, à volta de uma terra ou do sítio do mapa. Usa M, dist, bearing, scoreOf, nomeVis, thumb, audioDe, audioConto,
// pos, heading, watch, ida, map, toast e esc do index.html. Nada sai do aparelho.
(function(){
  const $=id=>document.getElementById(id);
  const MS='mediaSession' in navigator;
  let au=null, fila=[], i=-1, fonte=null, ligado=false, tocados=new Set(), espera=null;
  const audioM=m=>(typeof audioConto==='function'&&audioConto(m))||(typeof audioDe==='function'&&audioDe(m))||null;

  // ---------- a lista ----------
  function deIda(I){ return (I.stops||[]).map(x=>x.m).filter(audioM); }
  function deSitio(p,raio){ raio=raio||25; const out=[]; for(const m of M){ if(Math.abs(m.lat-p.lat)>raio/111||Math.abs(m.lon-p.lon)>raio/80) continue; if(!audioM(m)) continue; const d=dist(p.lat,p.lon,m.lat,m.lon); if(d<=raio) out.push({m,d}); }
    return out.sort((a,b)=>(scoreOf(b.m)/(1+b.d/6))-(scoreOf(a.m)/(1+a.d/6))).slice(0,30).map(x=>x.m); }
  // com o GPS: o que vem à frente primeiro (até 60° de cada lado), mais perto e mais importante
  function aFrente(){ const p=typeof pos!=='undefined'&&pos; if(!p) return null; const hd=typeof heading!=='undefined'?heading:null, out=[];
    for(const m of M){ if(tocados.has(m)) continue; if(Math.abs(m.lat-p.lat)>.25||Math.abs(m.lon-p.lon)>.3) continue; if(!audioM(m)) continue; const d=dist(p.lat,p.lon,m.lat,m.lon); if(d>20) continue;
      let v=scoreOf(m)/(1+d/4); if(hd!=null&&d>.5){ const df=Math.abs(((bearing(p.lat,p.lon,m.lat,m.lon)-hd+540)%360)-180); v*=df<60?1.5:df>110?.25:.8; } out.push({m,v}); }
    out.sort((a,b)=>b.v-a.v); return out.length?out[0].m:null; }

  // ---------- tocar ----------
  function meta(m){ if(!MS) return; try{
    navigator.mediaSession.metadata=new MediaMetadata({title:nomeVis(m).replace('…',''),artist:'De Caminho · Rádio do caminho',album:m.conc||'Portugal',
      artwork:m.img?[96,256,512].map(w=>({src:thumb(m.img,w),sizes:w+'x'+w,type:'image/jpeg'})):[{src:'marca/icone-512.png',sizes:'512x512',type:'image/png'}]});
    navigator.mediaSession.playbackState='playing'; }catch(e){} }
  function tocarM(m){ clearTimeout(espera); const src=audioM(m); if(!src){ seguinte(); return; }
    if(window.Voz) Voz.calar();
    if(!au){ au=new Audio(); au.onplay=au.onpause=()=>{ if(ligado) barra(fila[i]); }; } au.src=src; au.onended=()=>{ espera=setTimeout(seguinte,2500); }; au.onerror=()=>{ espera=setTimeout(seguinte,500); };
    tocados.add(m); meta(m); barra(m);
    const pr=au.play(); if(pr&&pr.catch) pr.catch(()=>{ barra(m,true); }); }
  function seguinte(){ if(!ligado) return;
    if(fonte==='gps'){ const m=aFrente(); if(m){ fila.push(m); i=fila.length-1; tocarM(m); } else { espera=setTimeout(seguinte,60000); barra(null); } return; }
    if(i+1<fila.length){ i++; tocarM(fila[i]); } else { parar(); toast('📻 Acabaram as histórias desta lista.'); } }
  function anterior(){ if(!ligado) return; if(au&&au.currentTime>5){ au.currentTime=0; return; } if(i>0){ i--; tocarM(fila[i]); } else if(au){ au.currentTime=0; } }
  function pausa(){ if(!au) return; if(au.paused){ au.play().catch(()=>{}); if(MS) navigator.mediaSession.playbackState='playing'; } else { au.pause(); if(MS) navigator.mediaSession.playbackState='paused'; } barra(fila[i]); }
  function parar(){ ligado=false; clearTimeout(espera); if(au){ au.pause(); au.removeAttribute('src'); } if(MS){ try{ navigator.mediaSession.metadata=null; navigator.mediaSession.playbackState='none'; }catch(e){} } const b=$('radio'); if(b) b.hidden=true; }
  // 28 nov 2026: a Companhia «Sem parar» também usa estes botões; ao começar a rádio, voltam a ser da rádio
  function maos(){ if(!MS) return; const A=(k,f)=>{ try{ navigator.mediaSession.setActionHandler(k,f); }catch(e){} };
    A('play',()=>{ if(au&&au.paused) pausa(); }); A('pause',()=>{ if(au&&!au.paused) pausa(); });
    A('nexttrack',()=>{ if(au) au.pause(); seguinte(); }); A('previoustrack',anterior); A('stop',parar);
    A('seekbackward',()=>{ if(au) au.currentTime=Math.max(0,au.currentTime-10); }); A('seekforward',()=>{ if(au) au.currentTime=Math.min(au.duration||1e9,au.currentTime+10); }); }
  maos();

  // ---------- a barra no ecrã (para quem não tem carro com ecrã) ----------
  function barra(m,bloq){ let b=$('radio'); if(!b){ b=document.createElement('div'); b.id='radio'; b.className='radio'; b.setAttribute('role','region'); b.setAttribute('aria-label','Rádio do caminho'); document.body.appendChild(b);
      b.addEventListener('click',e=>{ const k=e.target.closest('[data-r]'); if(!k) return; const a=k.dataset.r; if(a==='p') pausa(); else if(a==='n'){ if(au) au.pause(); seguinte(); } else if(a==='a') anterior(); else if(a==='x') parar(); else if(a==='v'&&fila[i]&&typeof map!=='undefined'&&map) map.setView([fila[i].lat,fila[i].lon],14); }); }
    b.hidden=false; const t=m?nomeVis(m):'À espera da próxima…', pa=!au||au.paused;
    b.innerHTML=`<span class="rk">📻 Rádio do caminho</span><button type="button" class="rt" data-r="v" title="Ver no mapa">${esc(t)}${m&&m.conc?' <small>· '+esc(m.conc)+'</small>':''}</button>
      <span class="rb"><button type="button" data-r="a" aria-label="Voltar atrás">⏮</button><button type="button" data-r="p" aria-label="${pa?'Tocar':'Pausa'}">${pa?'▶':'❚❚'}</button><button type="button" data-r="n" aria-label="Seguinte">⏭</button><button type="button" data-r="x" aria-label="Desligar">✕</button></span>
      ${bloq?'<small class="rn">Toca em ▶ para começar (o navegador pede um toque).</small>':''}`; }

  // ---------- começar ----------
  function tocar(op){ op=op||{}; tocados=new Set(); ligado=true; fila=[]; i=-1; maos(); if(window.Companhia&&Companhia.aFalarSempre&&Companhia.aFalarSempre()) Companhia.pausar();
    const gps=typeof watch!=='undefined'&&watch!=null&&typeof pos!=='undefined'&&pos;
    if(op.ida||(!op.p&&typeof ida!=='undefined'&&ida&&ida.stops)){ fonte='ida'; fila=deIda(op.ida||ida); }
    else if(gps&&!op.p){ fonte='gps'; }
    else { const p=op.p||(typeof pos!=='undefined'&&pos)||(typeof map!=='undefined'&&map&&{lat:map.getCenter().lat,lon:map.getCenter().lng}); if(!p){ ligado=false; toast('Escolhe uma terra ou um sítio no mapa.'); return; } fonte='sitio'; fila=deSitio(p); }
    if(fonte!=='gps'&&!fila.length){ ligado=false; toast('📻 Ainda não temos histórias gravadas por aqui. Experimenta noutra terra.'); return; }
    toast(fonte==='gps'?'📻 Rádio do caminho: vamos contando o que vem à frente. No carro, o botão «seguinte» do volante passa à próxima.':'📻 Rádio do caminho: '+fila.length+' histórias. O botão «seguinte» do volante ou dos auscultadores passa à próxima.');
    seguinte(); }
  window.RADIO={tocar,parar,seguinte,anterior,aTocar:()=>ligado&&!!au&&!au.paused,lista:()=>fila.slice()};
})();
// na entrada, «ouvir a rádio do caminho»: à volta da terra escolhida em «Agora perto de ti», ou da paragem de hoje
function radioEntrada(){ if(!window.RADIO) return;
  let p=null; try{ p=JSON.parse(localStorage.getItem('dc_agora_p')); }catch(x){}
  if(!p&&typeof ENTRADA!=='undefined'&&ENTRADA.hoje&&ENTRADA.hoje.length){ const H=ENTRADA.hoje, dia=Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5), h=H[dia%H.length]; p={lat:h.lat,lon:h.lon}; }
  RADIO.tocar({p:p||{lat:39.6,lon:-8.4}}); }
document.addEventListener('click',e=>{ if(e.target.closest('[data-radio]')) radioEntrada(); });
// vindo de outra página (explorar/): ../#radio
if(location.hash==='#radio'){ try{ history.replaceState(null,'',location.pathname); }catch(x){} setTimeout(radioEntrada,300); }
