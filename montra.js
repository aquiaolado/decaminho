// Montra ilustrada de cada concelho e freguesia (22 nov 2026, opção D do Paulo): a terra desenhada, os sítios mais
// importantes em postais à volta, ligados por linhas ao seu ponto, e os outros sítios no mapa, que mostram a fotografia
// ao passar por cima ou ao tocar. Os dados vêm na própria página (<script id="mtd">), gerados por ferramentas/montras_site.py.
(function(){
var el=document.getElementById('montra'),dt=document.getElementById('mtd');if(!el||!dt)return;
var D=JSON.parse(dt.textContent),P=el.getAttribute('data-pre')||'../../';
function dec(t){var o=[],i=0,la=0,lo=0;while(i<t.length){for(var w=0;w<2;w++){var r=0,sh=0,b;do{b=t.charCodeAt(i++)-63;r|=(b&31)<<sh;sh+=5}while(b>=32);var v=(r&1)?~(r>>1):(r>>1);if(w)lo+=v;else la+=v}o.push([la/1e4,lo/1e4])}return o}
function h(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function foto(img,w){return 'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(img.replace(/ /g,'_'))+'?width='+(w||320)}
function liga(x){return x.u?P+x.u:P+'#ver='+x.la+','+x.lo}
// projeção: a caixa do contorno, com folga, num quadro de 1000 de largura
var C=D.c.map(dec),a=90,b=180,c=-90,d=-180;C.forEach(function(r){r.forEach(function(p){if(p[0]<a)a=p[0];if(p[0]>c)c=p[0];if(p[1]<b)b=p[1];if(p[1]>d)d=p[1]})});
var k=Math.cos((a+c)/2*Math.PI/180),fw=(d-b)*k,fh=c-a,m=.06*Math.max(fw,fh),W=1000,s=W/(fw+2*m),H=Math.round((fh+2*m)*s);
function xy(la,lo){return[((lo-b)*k+m)*s,((c-la)+m)*s]}
function caminho(r){return 'M'+r.map(function(p){var q=xy(p[0],p[1]);return q[0].toFixed(1)+' '+q[1].toFixed(1)}).join('L')+'Z'}
var css='.mtl{position:relative;margin:6px 0 18px;container-type:inline-size}.mtl .gd{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.6fr) minmax(0,1fr);gap:12px;align-items:center}.mtl .cl{display:grid;gap:10px}'+
'.mtl svg.mp{width:100%;height:auto;max-height:min(600px,60vh);display:block;margin:0 auto;overflow:hidden}.mtl .ct{fill:var(--soft);stroke:var(--ink);stroke-width:2;stroke-linejoin:round}.mtl .vz{fill:var(--bg);stroke:var(--line);stroke-width:1.2}.mtl .vz:hover{fill:var(--soft)}'+
'.mtl .fg{fill:color-mix(in srgb,var(--okc) calc(var(--k)*1%),var(--soft));stroke:var(--mut);stroke-width:.8;stroke-dasharray:3 3}.mtl a:hover .fg{stroke:var(--acc);stroke-width:2;stroke-dasharray:none}'+
'.mtl .dt{fill:var(--mut);stroke:var(--card);stroke-width:1.5;cursor:pointer}.mtl .dt:hover,.mtl .dt.on{fill:var(--acc)}.mtl .nt{fill:var(--acc2)}'+
'.mtl .tp .d{fill:var(--acc);stroke:var(--card);stroke-width:3}.mtl .tp .r{fill:none;stroke:var(--acc);stroke-width:2;opacity:0;transform-box:fill-box;transform-origin:center;animation:mtp 2.6s ease-out infinite}.mtl .tp.on .d{r:13}'+
'.mtl .gh circle{fill:none;stroke:var(--acc);stroke-width:2.5;stroke-dasharray:5 5}.mtl .gh text,.mtl .lb{font:600 19px Inter,system-ui,sans-serif;fill:var(--ink);paint-order:stroke;stroke:var(--soft);stroke-width:5px}'+
'@keyframes mtp{0%{opacity:.7;transform:scale(.6)}100%{opacity:0;transform:scale(2.6)}}'+
'.mtl .pc{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:9px;overflow:hidden;text-decoration:none;color:var(--ink);transition:transform .2s,box-shadow .2s;min-width:0}.mtl .pc:hover,.mtl .pc.on{transform:translateY(-3px);box-shadow:0 8px 22px rgba(40,30,15,.18)}'+
'.mtl .pc .im{aspect-ratio:3/2;background:linear-gradient(140deg,var(--acc),var(--acc2));display:grid;place-items:center;color:#fff;font-size:30px}.mtl .pc .im{position:relative}.mtl .pc img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}'+
'.mtl .pc .tx{padding:6px 8px 8px;font-size:13px;line-height:1.25}.mtl .pc .tx small{display:block;color:var(--mut);font-size:11.5px;margin-top:2px}'+
'.mtl .pc.fx{border:1.5px dashed var(--acc);background:transparent}.mtl .pc.fx .im{background:repeating-linear-gradient(45deg,var(--soft) 0 8px,transparent 8px 16px);color:var(--acc);font:700 34px Familjen Grotesk,sans-serif}'+
'.mtl svg.fi{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.mtl svg.fi path{fill:none;stroke:var(--acc);stroke-width:1.5;opacity:.7}.mtl svg.fi path.on{stroke-width:3;opacity:1}'+
'.mtl .pop{position:absolute;z-index:3;width:190px;pointer-events:none;transition:opacity .2s}.mtl .pop[hidden]{display:none}.mtl .pop .pc{box-shadow:0 10px 26px rgba(40,30,15,.25)}'+
'.mtl .lg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--mut);margin-top:6px}.mtl .lg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}'+
'@container (max-width:900px){.mtl .gd{grid-template-columns:repeat(var(--n,4),minmax(0,1fr));gap:8px}.mtl .mc{grid-column:1/-1;order:1}.mtl .cl{display:contents}.mtl .cl.dd .pc{order:2}.mtl .pc .tx{font-size:11.5px}.mtl .pc .tx small{display:none}.mtl .pop{width:170px}}'+'@media (max-width:420px){.mtl .pc .tx{font-size:11px}}'+
'@media (prefers-reduced-motion:reduce){.mtl *{animation:none!important;transition:none!important}}';
var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
var T=D.t||[],O=D.o||[],N=D.n||[];
// postais
function postal(x,i){if(x.f)return '<a class="pc fx" href="#ajudar" data-i="'+i+'"><div class="im">?</div><div class="tx">'+h(x.n)+'<small>Onde fica? Ajude a pôr no mapa</small></div></a>';
 return '<a class="pc" href="'+h(liga(x))+'" data-i="'+i+'"><div class="im">'+(x.e||'📍')+(x.img?'<img loading="lazy" alt="" src="'+h(foto(x.img))+'" onerror="this.remove()">':'')+'</div><div class="tx">'+h(x.n)+(x.c?'<small>'+h(x.c)+'</small>':'')+'</div></a>'}
var mt=Math.ceil(T.length/2);
var sv='<svg class="mp" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Mapa de '+h(D.nome)+'">';
(D.v||[]).forEach(function(v){sv+='<a href="'+h(P+v.u)+'"><path class="vz" d="'+v.r.map(function(t){return caminho(dec(t))}).join('')+'"><title>'+h(v.n)+': '+v.k+' sítios no mapa</title></path></a>'});
sv+=C.map(function(r){return '<path class="ct" d="'+caminho(r)+'"/>'}).join('');
(D.f||[]).forEach(function(f){sv+='<a href="'+h(f.u)+'"><path class="fg" style="--k:'+Math.min(70,f.k*6)+'" d="'+f.r.map(function(t){return caminho(dec(t))}).join('')+'"><title>'+h(f.n)+': '+f.k+' sítios no mapa</title></path></a>'});
O.forEach(function(x,i){var q=xy(x.la,x.lo);sv+='<circle class="dt" data-o="'+i+'" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="6"/>'});
N.forEach(function(x,i){var q=xy(x.la,x.lo);sv+='<circle class="dt nt" data-n="'+i+'" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="6"/>'});
T.forEach(function(x,i){if(x.la==null)return;var q=xy(x.la,x.lo);
 if(x.f){sv+='<g class="gh" data-i="'+i+'"><circle cx="'+q[0]+'" cy="'+q[1]+'" r="24"/><text x="'+(q[0]+30)+'" y="'+(q[1]+7)+'">aqui?</text></g>';return}
 sv+='<g class="tp" data-i="'+i+'"><circle class="r" cx="'+q[0]+'" cy="'+q[1]+'" r="10" style="animation-delay:'+(i*.35%2.6)+'s"/><circle class="d" cx="'+q[0]+'" cy="'+q[1]+'" r="9"/></g>'});
sv+='</svg>';
el.innerHTML='<div class="gd" style="--n:'+Math.max(2,Math.min(4,mt))+'"><div class="cl ee">'+T.slice(0,mt).map(postal).join('')+'</div><div class="mc">'+sv+
 '<div class="lg"><span><i style="background:var(--acc)"></i>Em destaque</span>'+(O.length?'<span><i style="background:var(--mut)"></i>Outros '+O.length+' sítios: passe por cima</span>':'')+(N.length?'<span><i style="background:var(--acc2)"></i>Natureza e paisagem</span>':'')+(D.u?'<span><a href="#semlugar" style="color:inherit"><i style="border:1.5px dashed var(--acc)"></i>Sem lugar exato: '+D.u+' (lista por baixo)</a></span>':'')+'</div></div><div class="cl dd">'+
 T.slice(mt).map(function(x,j){return postal(x,j+mt)}).join('')+'</div></div><svg class="fi" aria-hidden="true"></svg><div class="pop" hidden></div>';
var fi=el.querySelector('svg.fi'),pop=el.querySelector('.pop');
function fios(){var B=el.getBoundingClientRect(),o='',mob=B.width<=900;
 el.querySelectorAll('.pc[data-i]').forEach(function(p){var i=p.getAttribute('data-i'),g=el.querySelector('.mp [data-i="'+i+'"] circle.d')||el.querySelector('.mp [data-i="'+i+'"] circle');if(!g)return;
  var r=p.getBoundingClientRect(),q=g.getBoundingClientRect(),px=q.left+q.width/2-B.left,py=q.top+q.height/2-B.top,cx,cy;
  if(mob){cx=r.left+r.width/2-B.left;cy=(r.top<q.top?r.bottom:r.top)-B.top}else{cx=(r.left<q.left?r.right:r.left)-B.left;cy=r.top+r.height/2-B.top}
  o+='<path data-i="'+i+'" d="M'+cx+' '+cy+'Q'+(mob?cx:(cx+px)/2)+' '+(mob?(cy+py)/2:cy)+' '+px+' '+py+'"/>'});
 fi.setAttribute('viewBox','0 0 '+B.width+' '+B.height);fi.innerHTML=o}
function desenhar(){fios();if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;fi.querySelectorAll('path').forEach(function(p,j){var L=p.getTotalLength();p.style.strokeDasharray=L;p.style.strokeDashoffset=L;p.getBoundingClientRect();p.style.transition='stroke-dashoffset 1s '+(.12*j)+'s ease';p.style.strokeDashoffset=0})}
function acende(i){el.querySelectorAll('[data-i]').forEach(function(e){e.classList.toggle('on',e.getAttribute('data-i')==i)})}
el.querySelectorAll('.pc[data-i],.mp [data-i]').forEach(function(e){var i=e.getAttribute('data-i');e.addEventListener('mouseenter',function(){acende(i)});e.addEventListener('focus',function(){acende(i)})});
// outros sítios: a fotografia (ou o nome) aparece ao passar por cima ou ao tocar; segundo toque abre
var aberto=null;
function mostra(c,x){var B=el.getBoundingClientRect(),q=c.getBoundingClientRect();pop.innerHTML=postal(x,'');pop.hidden=false;
 var l=q.left-B.left+14,t=q.top-B.top-30;if(l+200>B.width)l=q.left-B.left-200;pop.style.left=Math.max(0,l)+'px';pop.style.top=Math.max(0,t)+'px';
 el.querySelectorAll('.dt.on').forEach(function(e){e.classList.remove('on')});c.classList.add('on')}
el.querySelectorAll('.dt').forEach(function(c){var x=c.hasAttribute('data-o')?O[+c.getAttribute('data-o')]:N[+c.getAttribute('data-n')];
 c.addEventListener('mouseenter',function(){mostra(c,x)});c.addEventListener('mouseleave',function(){pop.hidden=true;c.classList.remove('on')});
 c.addEventListener('click',function(ev){if(aberto===c){location.href=liga(x);return}aberto=c;mostra(c,x);ev.stopPropagation()})});
document.addEventListener('click',function(){aberto=null;pop.hidden=true});
var to;addEventListener('resize',function(){clearTimeout(to);to=setTimeout(fios,150)});
if(document.readyState==='complete')desenhar();else addEventListener('load',desenhar);
})();
