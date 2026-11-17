// A hora certa para chegar (17 nov 2026, ideia 7.1 do relatório «ideias de outros mundos»): a que horas o sol nasce e se põe
// em cada sítio, a hora dourada e, nos sítios de vista e nas igrejas antigas, quando a luz é melhor. Calcula-se no aparelho
// (equação do nascer do sol, como a do NOAA/SunCalc), sem bibliotecas nem servidores. Serve na viagem e em casa (outro dia).
(function(){
  const R=Math.PI/180;
  function jd(d){ return d.getTime()/86400000+2440587.5; }
  // devolve {nasce, poe, ouro} (Date) para a data d no sítio lat/lon; ouro = quando o sol desce abaixo de 6° ao fim da tarde
  function sol(d,lat,lon){
    const n=Math.round(jd(new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate(),12)))-2451545+0.0008);
    const Js=n-lon/360, M=(357.5291+0.98560028*Js)%360, C=1.9148*Math.sin(M*R)+0.02*Math.sin(2*M*R)+0.0003*Math.sin(3*M*R);
    const lam=(M+C+180+102.9372)%360, Jt=2451545+Js+0.0053*Math.sin(M*R)-0.0069*Math.sin(2*lam*R);
    const dec=Math.asin(Math.sin(lam*R)*Math.sin(23.4397*R));
    const w=h=>{ const c=(Math.sin(h*R)-Math.sin(lat*R)*Math.sin(dec))/(Math.cos(lat*R)*Math.cos(dec)); return c<-1||c>1?null:Math.acos(c)/R; };
    const data=J=>new Date((J-2440587.5)*86400000), w0=w(-0.833), w6=w(6);
    return {nasce:w0==null?null:data(Jt-w0/360), poe:w0==null?null:data(Jt+w0/360), ouro:w6==null?null:data(Jt+w6/360)};
  }
  const tz=lon=>lon<-20?'Atlantic/Azores':lon<-15?'Atlantic/Madeira':'Europe/Lisbon';
  const h=(d,lon)=>{ try{ return d.toLocaleTimeString('pt-PT',{hour:'2-digit',minute:'2-digit',timeZone:tz(lon)}).replace(':','h'); }catch(e){ return d.getHours()+'h'+String(d.getMinutes()).padStart(2,'0'); } };
  const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
  function vista(m){ const s=norm(m.nome+' '+m.tipo); return /miradouro|castelo|torre|atalaia|fortaleza|forte|farol|santuario|ermida|capela de (nossa senhora|n\.? ?a? ?sr|santa|sao)|alto|monte|serra|penedo|cabo|praia/.test(s); }
  function igrejaAntiga(m){ const s=norm(m.nome+' '+m.tipo); return /igreja|matriz|se |catedral|capela|ermida|mosteiro|convento/.test(' '+s+' ')&&!/moderna|sec\. xx|seculo xx/.test(s); }
  function ficha(m,quando){
    if(!m||m.lat==null) return ''; const d=quando||new Date(), s=sol(d,m.lat,m.lon); if(!s.poe) return '';
    const agora=Date.now(), hoje=!quando;
    let t=`<b>🌅 A luz${hoje?' hoje':''}.</b> O sol nasce às ${h(s.nasce,m.lon)} e põe-se às ${h(s.poe,m.lon)}; a hora dourada começa por volta das ${h(s.ouro,m.lon)}.`;
    if(vista(m)) t+=` Para ver o pôr do sol daqui, chegue antes das ${h(new Date(s.poe.getTime()-20*60000),m.lon)}.`;
    else if(igrejaAntiga(m)) t+=' As igrejas antigas têm quase sempre o altar virado a nascente e a fachada a poente: a luz do fim da tarde bate-lhe de frente, a da manhã entra pelas janelas da capela-mor.';
    if(hoje&&agora>s.poe.getTime()&&agora<s.poe.getTime()+3*3600000) t+=' Já é de noite: de fora, muitos monumentos ficam iluminados.';
    return '<div class="mais hora">'+t+'</div>';
  }
  window.HORA={sol,ficha,h};
})();
