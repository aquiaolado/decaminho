// Terras (22 nov 2026, pedido do Paulo): mapa de Portugal recortado pelos concelhos, com os Açores e a Madeira em caixas,
// pesquisa de concelhos e freguesias e a lista de quadradinhos por baixo. Limites: concelhos.js (OSM); números e endereços
// em <script id="trd">, gerados por ferramentas/paginas_site.py + montras_site.py. Freguesias: terras/freguesias.json.
(function(){
var el=document.getElementById('tmapa'),dt=document.getElementById('trd');if(!el||!dt||typeof CONCELHOS==='undefined')return;
var D=JSON.parse(dt.textContent),P='../';
function dec(t){var o=[],i=0,la=0,lo=0;while(i<t.length){for(var w=0;w<2;w++){var r=0,sh=0,b;do{b=t.charCodeAt(i++)-63;r|=(b&31)<<sh;sh+=5}while(b>=32);var v=(r&1)?~(r>>1):(r>>1);if(w)lo+=v;else la+=v}o.push([la/1e4,lo/1e4])}return o}
function h(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function nm(s){return (s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}
// [filtro, caixa x, y, largura, altura]
var Z=[{f:function(la,lo){return lo>-10&&la>36.8},x:150,y:0,w:470,h:860,n:''},
       {f:function(la,lo){return lo<-24},x:0,y:880,w:620,h:190,n:'Açores'},
       {f:function(la,lo){return lo>-18&&lo<-16&&la<34},x:170,y:1084,w:280,h:170,n:'Madeira'}];
var CC=CONCELHOS.c.map(function(c){return{c:c,an:c[5].map(dec)}});
Z.forEach(function(z){var a=90,b=180,c=-90,d=-180;CC.forEach(function(o){if(!z.f(o.c[2],o.c[3]))return;o.z=z;o.an.forEach(function(r){r.forEach(function(p){if(p[0]<a)a=p[0];if(p[0]>c)c=p[0];if(p[1]<b)b=p[1];if(p[1]>d)d=p[1]})})});
 var k=Math.cos((a+c)/2*Math.PI/180),s=Math.min((z.w-16)/((d-b)*k),(z.h-24)/(c-a));z.t=function(la,lo){return[z.x+8+(lo-b)*k*s+((z.w-16)-(d-b)*k*s)/2,z.y+16+(c-la)*s]}});
var svg='<svg viewBox="0 0 620 1260" role="img" aria-label="Mapa dos concelhos de Portugal">';
Z.slice(1).forEach(function(z){svg+='<rect class="cx" x="'+z.x+'" y="'+z.y+'" width="'+z.w+'" height="'+z.h+'" rx="8"/><text class="cn" x="'+(z.x+10)+'" y="'+(z.y+20)+'">'+z.n+'</text>'});
CC.forEach(function(o){if(!o.z)return;var kk=String(o.c[1]).split(';')[0],t=D.c[kk];if(!t)return;var dd=o.an.map(function(r){return 'M'+r.map(function(p){var q=o.z.t(p[0],p[1]);return q[0].toFixed(1)+' '+q[1].toFixed(1)}).join('L')+'Z'}).join('');
 svg+='<a href="'+h(P+t[1])+'" data-k="'+kk+'"><path class="cc" style="--v:'+(t[3]==null?0:t[3])+'" d="'+dd+'"><title>'+h(t[0])+': '+t[2]+' sítios no mapa</title></path></a>'});
svg+='</svg>';
el.innerHTML=svg+'<div class="tip" hidden></div>';
var tip=el.querySelector('.tip');
el.querySelectorAll('a[data-k]').forEach(function(a){var t=D.c[a.getAttribute('data-k')];
 a.addEventListener('mousemove',function(ev){var B=el.getBoundingClientRect();tip.innerHTML='<b>'+h(t[0])+'</b><br>'+t[2]+' sítios no mapa · montra '+(t[3]||0)+' %';tip.hidden=false;tip.style.left=Math.min(B.width-170,ev.clientX-B.left+12)+'px';tip.style.top=(ev.clientY-B.top+12)+'px'});
 a.addEventListener('mouseleave',function(){tip.hidden=true})});
// pesquisa: concelhos já aqui; freguesias carregam-se ao primeiro uso
var q=document.getElementById('tq'),res=document.getElementById('tres'),tiles=document.querySelectorAll('#tlista a'),FR=null;
function procura(){var v=nm(q.value.trim());
 tiles.forEach(function(a){a.hidden=v&&nm(a.textContent).indexOf(v)<0});
 el.querySelectorAll('a[data-k]').forEach(function(a){a.classList.toggle('on',!!v&&nm(D.c[a.getAttribute('data-k')][0]).indexOf(v)>=0)});
 if(!v||v.length<3){res.innerHTML='';return}
 if(!FR){FR=[];fetch('freguesias.json').then(function(r){return r.json()}).then(function(j){FR=j;procura()}).catch(function(){});return}
 var f=FR.filter(function(x){return nm(x[0]).indexOf(v)>=0}).slice(0,12);
 res.innerHTML=f.length?'<p class="note" style="margin:8px 0 4px">Freguesias:</p><div class="chips">'+f.map(function(x){return '<a href="'+h(P+x[2])+'">'+h(x[0])+' <small>('+h(x[1])+')</small></a>'}).join('')+'</div>':''}
if(q)q.addEventListener('input',procura);
})();
