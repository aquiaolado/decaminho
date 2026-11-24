// Postal do caminho (17 nov 2026, ideia 6.1 do relatório «ideias de outros mundos»): um postal feito no próprio telemóvel
// com a fotografia do sítio (a do Commons ou a da pessoa), o nome, a frase «porquê parar», um carimbo com a data e a terra,
// o logótipo e um código QR para o sítio no De Caminho. Partilha-se pelo WhatsApp (navigator.share com o ficheiro) ou guarda-se.
// Nada sai do aparelho antes de a pessoa carregar em «Enviar». Serve na viagem («estou aqui») e em casa («olha o que descobri»).
// Também faz a imagem de «O teu ano» (POSTAL.desenhar com um corpo próprio). API: window.POSTAL = {fazer, ficha, abrir, partilhar}.
(function(){
const BASE=((document.currentScript&&document.currentScript.src)||'').replace(/postal\.js(\?.*)?$/,'');
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let QRL=null;
function qr(txt,px){ QRL=QRL||new Promise((ok,ko)=>{ if(window.QRCode) return ok(); const s=document.createElement('script'); s.src=BASE+'lib/qrcode.min.js'; s.onload=ok; s.onerror=ko; document.head.appendChild(s); });
  return QRL.then(()=>new Promise(ok=>{ const d=document.createElement('div'); new QRCode(d,{text:txt,width:px,height:px,colorDark:'#23201b',colorLight:'#fff8ea',correctLevel:QRCode.CorrectLevel.M});
    setTimeout(()=>ok(d.querySelector('canvas')),30); })).catch(()=>null); }
function imagem(src){ return new Promise(ok=>{ if(!src) return ok(null); const i=new Image(); i.crossOrigin='anonymous'; i.onload=()=>ok(i); i.onerror=()=>ok(null); i.src=src; }); }
function linhas(ctx,txt,max,n){ const ps=String(txt||'').split(/\s+/), out=[]; let l='';
  for(const p of ps){ const t=l?l+' '+p:p; if(ctx.measureText(t).width>max&&l){ out.push(l); l=p; if(out.length===n) break; } else l=t; }
  if(out.length<n&&l) out.push(l); else if(out.length===n&&ps.join(' ').length>out.join(' ').length){ let u=out[n-1]; while(ctx.measureText(u+'…').width>max&&u.includes(' ')) u=u.replace(/\s+\S*$/,''); out[n-1]=u.replace(/[,.;:]$/,'')+'…'; }
  return out; }
function simbolo(ctx,x,y,r){ ctx.save(); ctx.translate(x,y); ctx.scale(r/50,r/50); ctx.translate(-50,-50);
  ctx.fillStyle='#fff8ea'; ctx.strokeStyle='#7a2e1f'; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(50,50,46,0,7); ctx.fill(); ctx.stroke();
  ctx.setLineDash([3.2,3.6]); ctx.lineWidth=2.6; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(26,82); ctx.bezierCurveTo(33,70,38,58,42,46); ctx.bezierCurveTo(46,36,62,30,88,30); ctx.stroke(); ctx.setLineDash([]);
  [[30,74,5,'#d9913a'],[43,43,12.5,'#7a2e1f'],[70,31,8,'#b4532a']].forEach(([a,b,c,f])=>{ ctx.fillStyle=f; ctx.beginPath(); ctx.arc(a,b,c,0,7); ctx.fill(); }); ctx.restore(); }
function carimbo(ctx,x,y,terra,data){ ctx.save(); ctx.translate(x,y); ctx.rotate(-.18); ctx.strokeStyle='rgba(122,46,31,.85)'; ctx.fillStyle='rgba(122,46,31,.9)';
  ctx.lineWidth=5; ctx.beginPath(); ctx.arc(0,0,92,0,7); ctx.stroke(); ctx.lineWidth=2; ctx.beginPath(); ctx.arc(0,0,78,0,7); ctx.stroke();
  ctx.textAlign='center'; ctx.font='600 22px Inter,sans-serif'; ctx.fillText('DE CAMINHO',0,-38); ctx.font='600 30px Fraunces,serif';
  const t=terra.length>14?terra.slice(0,13)+'…':terra; ctx.fillText(t,0,8); ctx.font='500 22px Inter,sans-serif'; ctx.fillText(data,0,44); ctx.restore(); }
async function fontes(){ try{ await Promise.all(['600 60px Fraunces','400 34px Inter','600 30px Inter'].map(f=>document.fonts.load(f))); }catch(e){} }
// d: {img (url ou objeto), titulo, frase, lugar, terra, link, rotulo}
async function fazer(d){ await fontes(); const W=1080,H=1350,c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d');
  x.fillStyle='#fff8ea'; x.fillRect(0,0,W,H);
  const FH=820, im=d.imgEl||await imagem(d.img);
  if(im){ const r=Math.max(W/im.width,FH/im.height), w=im.width*r, h=im.height*r; x.drawImage(im,(W-w)/2,(FH-h)/2,w,h); }
  else { const g=x.createLinearGradient(0,0,W,FH); g.addColorStop(0,'#b4532a'); g.addColorStop(1,'#7a2e1f'); x.fillStyle=g; x.fillRect(0,0,W,FH); x.globalAlpha=.25; simbolo(x,W/2,FH/2,260); x.globalAlpha=1; }
  // borda de postal
  x.strokeStyle='#fff8ea'; x.lineWidth=28; x.strokeRect(0,0,W,FH+14);
  const hoje=new Date().toLocaleDateString('pt-PT',{day:'numeric',month:'short',year:'numeric'});
  if(d.terra) carimbo(x,W-150,150,d.terra,hoje);
  let y=FH+78; x.fillStyle='#7a2e1f'; x.font='600 58px Fraunces,serif'; x.textBaseline='alphabetic';
  for(const l of linhas(x,d.titulo,W-120,2)){ x.fillText(l,56,y); y+=66; }
  x.fillStyle='#23201b'; x.font='400 31px Inter,sans-serif'; y+=4;
  for(const l of linhas(x,d.frase,W-330,4)){ x.fillText(l,56,y); y+=42; }
  if(d.lugar){ x.fillStyle='#665e52'; x.font='500 26px Inter,sans-serif'; x.fillText(linhas(x,d.lugar,W-330,1)[0]||'',56,Math.min(y+8,H-110)); }
  // rodapé: símbolo, nome e QR
  simbolo(x,92,H-62,36); x.fillStyle='#7a2e1f'; x.font='600 34px Inter,sans-serif'; x.fillText('De Caminho',142,H-62);
  x.fillStyle='#665e52'; x.font='400 22px Inter,sans-serif'; x.fillText(d.rotulo||'Aproveita cada ida. · decaminho.pt',142,H-30);
  const q=d.link&&await qr(d.link,200); if(q){ x.fillStyle='#fff8ea'; x.fillRect(W-250,H-262,224,224); x.drawImage(q,W-238,H-250,200,200); }
  return c; }
function blob(c){ return new Promise(ok=>{ try{ c.toBlob(b=>ok(b),'image/jpeg',.9); }catch(e){ ok(null); } }); }
async function partilhar(c,nome,txt){ const b=await blob(c); if(!b) return false;
  const f=new File([b],(nome||'postal').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-zA-Z0-9]+/g,'-').toLowerCase()+'.jpg',{type:'image/jpeg'});
  if(navigator.canShare&&navigator.canShare({files:[f]})){ try{ await navigator.share({files:[f],text:txt||''}); return true; }catch(e){ if(e&&e.name==='AbortError') return true; } }
  const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=f.name; document.body.appendChild(a); a.click(); setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); },2000); return true; }
// caixa com a pré-visualização, «Enviar», «Guardar» e «Usar a minha fotografia»
function abrir(d){ let dlg=document.getElementById('pc-dlg');
  if(!dlg){ dlg=document.createElement('dialog'); dlg.id='pc-dlg'; dlg.style.cssText='border:0;border-radius:18px;padding:0;max-width:min(460px,94vw);width:100%;background:var(--card,#fffdf8);color:var(--ink,#23201b)'; document.body.appendChild(dlg); }
  dlg.innerHTML=`<div style="padding:14px 16px"><button type="button" class="pc-x" aria-label="Fechar" style="float:right;border:0;background:none;width:auto;height:auto;padding:0 4px;box-shadow:none;font-size:22px;cursor:pointer;color:inherit">×</button>
    <p style="font:600 18px Fraunces,serif;margin:0 0 8px">Postal do caminho</p><div class="pc-v" style="min-height:200px;display:flex;align-items:center;justify-content:center"><span class="note">A fazer o postal…</span></div>
    <p style="display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0"><button type="button" class="pc-env" style="border:0;cursor:pointer;font:inherit;font-weight:600;background:var(--acc,#7a2e1f);color:var(--on,#fff);border-radius:999px;padding:10px 18px">✉️ Enviar</button>
    <label style="cursor:pointer;font-weight:600;background:var(--soft,#ece4d4);color:var(--acc,#7a2e1f);border-radius:999px;padding:10px 18px">📷 A minha fotografia<input type="file" accept="image/*" hidden class="pc-f"></label></p>
    <p class="note" style="margin:8px 0 0">O postal é feito neste aparelho. Só sai dele se o enviar.</p></div>`;
  const v=dlg.querySelector('.pc-v'); let cv=null;
  const fazerJa=async()=>{ v.innerHTML='<span class="note">A fazer o postal…</span>'; cv=await fazer(d);
    let url=''; try{ url=cv.toDataURL('image/jpeg',.85); }catch(e){ d.img=''; d.imgEl=null; cv=await fazer(d); url=cv.toDataURL('image/jpeg',.85); }
    v.innerHTML=`<img src="${url}" alt="Postal: ${esc(d.titulo)}" style="width:100%;border-radius:10px;box-shadow:0 4px 16px rgba(0,0,0,.18)">`; };
  dlg.querySelector('.pc-x').onclick=()=>dlg.close();
  dlg.querySelector('.pc-env').onclick=()=>{ if(cv) partilhar(cv,d.titulo,d.titulo+' · '+(d.link||'https://decaminho.pt/')); };
  dlg.querySelector('.pc-f').onchange=e=>{ const f=e.target.files&&e.target.files[0]; if(!f) return; const i=new Image(); i.onload=()=>{ d.imgEl=i; fazerJa(); }; i.src=URL.createObjectURL(f); };
  if(dlg.showModal) dlg.showModal(); else dlg.setAttribute('open',''); fazerJa(); }
// na ficha do mapa
function ficha(m){ return `<button type="button" class="postb" data-postal="${typeof M!=='undefined'?M.indexOf(m):-1}">✉️ Enviar postal</button>`; }
document.addEventListener('click',e=>{ const b=e.target.closest('[data-postal]'); if(!b||typeof M==='undefined') return; const m=M[+b.dataset.postal]; if(!m) return;
  const nome=typeof nomeVis==='function'?nomeVis(m):m.nome; let frase=''; try{ frase=typeof porqueDe==='function'?porqueDe(m):''; }catch(x){}
  if(!frase) frase=(m.classif&&!/sem prote/i.test(m.classif)?m.classif+'. ':'')+'De caminho, vale a pena parar.';
  abrir({img:m.img&&m.img!==m.noite?'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(m.img.replace(/ /g,'_'))+'?width=1200':'',
    titulo:nome,frase,lugar:m.local||m.conc,terra:m.conc||'',link:window.DCROT&&DCROT.cod(m)?DCROT.url({ms:[m],p:'c'}):'https://decaminho.pt/#ponto='+m.lat+','+m.lon+','+encodeURIComponent(nome)}); });
window.POSTAL={fazer,abrir,ficha,partilhar,simbolo,linhas,qr};
})();
