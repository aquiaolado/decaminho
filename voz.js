/* Voz do De Caminho (17 nov 2026). Só a voz do próprio aparelho (Web Speech API), gratuita e sem servidor.
   1. normalizar(): prepara o texto para ser lido em português de Portugal: números romanos (séc. XVI, D. João V,
      volume IX, II Guerra Mundial), abreviaturas (D., S., N.ª Sr.ª, n.º, séc., c., a.C., km, h), ordinais (1.º, 2.ª),
      intervalos de anos (1834-1910) e datas (12/03/1890).
   2. melhorVoz(): escolhe a melhor voz pt-PT que o aparelho tiver (as neurais do Edge, as melhoradas da Apple,
      as do Google no Android), e nunca uma brasileira se houver de Portugal. Quem quiser escolhe outra (fica guardada).
   3. falar(): lê frase a frase, com uma pausa curta entre frases, o que soa mais natural e evita que o Chrome
      se cale a meio de textos longos.
   Também serve no asfeiras e na Lagenda: não depende do resto do site. */
(function(){
  'use strict';
  const S = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null;

  // ---------- números por extenso ----------
  const UN = ['zero','um','dois','três','quatro','cinco','seis','sete','oito','nove','dez','onze','doze','treze','catorze','quinze','dezasseis','dezassete','dezoito','dezanove'];
  const DZ = ['','','vinte','trinta','quarenta','cinquenta','sessenta','setenta','oitenta','noventa'];
  function cardinal(n, fem){
    if(n < 20){ if(fem && n === 1) return 'uma'; if(fem && n === 2) return 'duas'; return UN[n]; }
    if(n < 100){ const d = Math.floor(n/10), u = n%10; return DZ[d] + (u ? ' e ' + cardinal(u, fem) : ''); }
    if(n === 100) return 'cem';
    return String(n); // o resto a voz do aparelho já lê bem
  }
  const OU = ['','primeir','segund','terceir','quart','quint','sext','sétim','oitav','non'];
  const OD = ['','décim','vigésim','trigésim','quadragésim','quinquagésim','sexagésim','septuagésim','octogésim','nonagésim'];
  function ordinal(n, fem){
    const e = fem ? 'a' : 'o';
    if(n < 1 || n > 99) return String(n);
    const d = Math.floor(n/10), u = n%10;
    return [d ? OD[d] + e : '', u ? OU[u] + e : ''].filter(Boolean).join(' ');
  }
  // em Portugal: séculos, reis e papas lêem-se por ordinal até ao dez e por cardinal daí para cima
  function regnal(n, fem){ return n <= 10 ? ordinal(n, fem) : cardinal(n, fem); }

  // ---------- números romanos ----------
  const RV = {I:1,V:5,X:10,L:50,C:100};
  function romano(s){
    if(!/^(?:C|XC|L?X{0,3})(?:IX|IV|V?I{0,3})$/.test(s) || !s) return 0;
    let t = 0; for(let i = 0; i < s.length; i++){ const a = RV[s[i]], b = RV[s[i+1]] || 0; t += a < b ? -a : a; }
    return t;
  }
  const ROM = '(?=[IVXLC])(C|XC|L?X{0,3}(?:IX|IV|V?I{0,3}))';
  // nomes femininos que podem levar número (rainhas, princesas) e nomes que pedem «Dona»
  const FEM = /^(Maria|Teresa|Leonor|Isabel|Beatriz|Filipa|Catarina|Amélia|Mafalda|Urraca|Estefânia|Carlota|Mariana|Luísa|Joana|Sancha|Dulce|Constança|Brites|Inês|Ana|Branca|Guiomar|Violante|Margarida|Vitória|Helena|Josefa|Antónia|Francisca)$/;
  const FEM_NOME = /^(Dinastia|Guerra|República|Grande|Bienal|Exposição|Cruzada|Invasão|Invasões|Feira|Cimeira|Conferência|Legião|Região|Divisão|Brigada|Liga|Internacional|Assembleia|Constituição|Carta|Série|Parte|Época|Idade)$/;
  const MAIUS = 'A-ZÁÉÍÓÚÂÊÔÃÕÇ';
  const MINUS = 'a-záéíóúâêôãõçàü';
  // palavras com maiúscula que NÃO são nomes de pessoa (para não ler «Rua V» como «Rua Quinto»)
  const NAO_NOME = /^(Rua|Avenida|Largo|Praça|Travessa|Estrada|Nacional|Bairro|Zona|Lote|Bloco|Porta|Piso|Sala|Anexo|Quadro|Figura|Tabela|Classe|Tipo|Grupo|Nível|Lado|Ala|Torre|Corpo|Fase|Estádio|Vitamina|A|O|E|Os|As|No|Na|Do|Da|De|Em)$/;

  function romanos(t){
    // séculos: «séc. XVI», «século XVI», «séculos XVII e XVIII», «sécs. XV-XVI»
    t = t.replace(new RegExp('\\b(s[ée]c(?:ulos?|s?\\.))\\s*' + ROM + '((?:\\s*(?:[-–—/]|\\be\\b|\\ba\\b|,|ou)\\s*' + ROM + ')*)(?![' + MAIUS + MINUS + '])', 'g'), (m, pal, r1, resto) => {
      const n1 = romano(r1); if(!n1) return m;
      const pl = /culos|cs/i.test(pal) || /[-–—]|\be\b|,/.test(resto || '');
      let out = (pl ? 'séculos ' : 'século ') + regnal(n1);
      if(resto){
        out += resto.replace(new RegExp('\\s*([-–—/]|\\be\\b|\\ba\\b|,|ou)\\s*' + ROM, 'g'), (mm, sep, r) => {
          const n = romano(r); if(!n) return mm;
          const s = /[-–—]|^a$/.test(sep) ? ' a ' : sep === '/' ? ' e ' : sep === ',' ? ', ' : ' ' + sep + ' ';
          return s + regnal(n);
        });
      }
      return out;
    });
    // «do século XIX para o XX», «no início do XX»: só quando o texto fala de séculos, e só do XI ao XXI
    if(/século/i.test(t)) t = t.replace(new RegExp('\\b(o|do|no|ao|pelo|até ao|e o)\\s+' + ROM + '(?![' + MAIUS + MINUS + '0-9])', 'g'), (m, a, r) => {
      const n = romano(r); return n >= 11 && n <= 21 ? a + ' ' + cardinal(n) : m;
    });
    // volumes, tomos, capítulos: cardinal («volume nove»)
    t = t.replace(new RegExp('\\b(vol(?:ume)?s?\\.?|tomo|t\\.|cap(?:ítulo)?\\.?|parte|livro|canto|ato|acto|cena|anexo|sala)\\s+' + ROM + '\\b', 'gi'), (m, p, r) => {
      const n = romano(r); if(!n) return m;
      const pal = /^vol/i.test(p) ? 'volume' : /^t\.$/i.test(p) ? 'tomo' : /^cap/i.test(p) ? 'capítulo' : p.toLowerCase();
      return pal + ' ' + cardinal(n);
    });
    // reis, rainhas, papas, nomes de navios: «João V», «Maria II», «Pio XII», «Luiz I»
    t = t.replace(new RegExp('\\b([' + MAIUS + '][' + MINUS + ']+)\\s+' + ROM + '(?![' + MAIUS + MINUS + '0-9])(?!\\.\\d)', 'g'), (m, nome, r) => {
      if(NAO_NOME.test(nome)) return m;
      const n = romano(r); if(!n || n > 40 || (r.length === 1 && r !== 'I' && r !== 'V' && r !== 'X')) return m;
      return nome + ' ' + regnal(n, FEM.test(nome)).replace(/^./, c => c.toUpperCase());
    });
    // antes de um nome: «II Guerra Mundial», «I Dinastia», «XV Congresso»
    t = t.replace(new RegExp('(^|[\\s(«"—–-])' + ROM + '\\s+([' + MAIUS + '][' + MINUS + ']+)', 'g'), (m, a, r, nome) => {
      const n = romano(r); if(!n || n > 99 || (r.length === 1 && r !== 'I' && r !== 'V' && r !== 'X')) return m;
      const fem = FEM_NOME.test(nome) || /(ção|dade|gem|a)$/.test(nome) && !/(ma|ta|pa)$/.test(nome);
      const w = ordinal(n, fem); return a + w.charAt(0).toUpperCase() + w.slice(1) + ' ' + nome;
    });
    return t;
  }

  // ---------- abreviaturas ----------
  const MES = ['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
  function abreviaturas(t){
    const N = '[' + MAIUS + ']';
    t = t
      .replace(/\bN\.?\s?ª\s?S(?:r|enhor)?\.?\s?ª|\bN\.\s?S(?:ra|r\.ª|ª)\.?|\bN\.ª\s?S\.ª/g, 'Nossa Senhora')
      .replace(/\bSr\.?ª|\bSra\./g, 'Senhora').replace(/\bSr\.(?=\s)/g, 'Senhor')
      .replace(/\bS\.ta\b\.?|\bSta\.|\bSt\.ª|\bStª/g, 'Santa').replace(/\bS\.to\b\.?|\bSto\.|\bStº/g, 'Santo')
      .replace(new RegExp('\\bD\\.\\s*(?=(' + N + '[' + MINUS + ']+))', 'g'), (m, nome) => FEM.test(nome) ? 'Dona ' : 'Dom ')
      .replace(new RegExp('\\bS\\.\\s*(?=' + N + ')', 'g'), 'São ')
      .replace(/\bPe\.\s*/g, 'Padre ').replace(/\bFr\.\s*/g, 'Frei ').replace(/\bDr\.ª\s*|\bDra\.\s*/g, 'Doutora ')
      .replace(/\bDr\.\s*/g, 'Doutor ').replace(/\bProf\.ª\s*|\bProfa\.\s*/g, 'Professora ').replace(/\bProf\.\s*/g, 'Professor ')
      .replace(/\bEng\.º?\s*/g, 'Engenheiro ').replace(/\bArq\.º?\s*/g, 'Arquiteto ').replace(/\bGen\.\s*/g, 'General ')
      .replace(/\bCel\.\s*/g, 'Coronel ').replace(/\bCón\.\s*/g, 'Cónego ').replace(/\bMons\.\s*/g, 'Monsenhor ')
      .replace(/\bAv\.\s*/g, 'Avenida ').replace(/\bLg\.?º?\s+/g, 'Largo ').replace(/\bPç\.\s*|\bPr\.\s*(?=[A-Z])/g, 'Praça ').replace(/\bTv\.\s*/g, 'Travessa ')
      .replace(/\bEN\s?(\d+)/g, 'Estrada Nacional $1').replace(/\bER\s?(\d+)/g, 'Estrada Regional $1').replace(/\bEM\s?(\d+)/g, 'Estrada Municipal $1')
      .replace(/\bn\.?\s?[ºo°]\s*(?=\d)|\bN\.?\s?[ºo°]\s*(?=\d)/g, 'número ').replace(/\bn\.os\s*/g, 'números ')
      .replace(/\bs[ée]cs\.\s*/gi, 'séculos ').replace(/\bs[ée]c\.\s*/gi, 'século ')
      .replace(/\b(?:c\.|ca\.|cerca\s+de)\s*(?=\d)/g, 'cerca de ')
      .replace(/\ba\.\s?C\./g, 'antes de Cristo').replace(/\bd\.\s?C\./g, 'depois de Cristo')
      .replace(/\bp\.\s?ex\./g, 'por exemplo').replace(/\betc\./g, 'etcétera').replace(/\baprox\.\s*/g, 'aproximadamente ')
      .replace(/\bséc\b/gi, 'século');
    // datas 12/03/1890 e 12-03-1890
    t = t.replace(/\b(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{4})\b/g, (m, d, me, a) => +me >= 1 && +me <= 12 && +d >= 1 && +d <= 31 ? (+d === 1 ? 'um' : +d) + ' de ' + MES[+me - 1] + ' de ' + a : m);
    // intervalos de anos e de números: 1834-1910 → 1834 a 1910 (para não ler «menos»)
    t = t.replace(/\b(\d{3,4})\s*[-–—]\s*(\d{2,4})\b/g, '$1 a $2');
    // ordinais 1.º, 2.ª, 3º
    t = t.replace(/\b(\d{1,2})\.?\s?([ºª°])(?![\w])/g, (m, n, g) => ordinal(+n, g === 'ª'));
    // unidades
    t = t
      .replace(/(\d+),(\d+)\s?km\b/g, '$1 vírgula $2 quilómetros').replace(/(\d+),(\d+)\s?m\b/g, '$1 vírgula $2 metros')
      .replace(/\b1\s?km\b/g, 'um quilómetro').replace(/(\d)\s?km\/h\b/g, '$1 quilómetros por hora').replace(/(\d)\s?km\b/g, '$1 quilómetros')
      .replace(/(\d)\s?m²/g, '$1 metros quadrados').replace(/(\d)\s?ha\b/g, '$1 hectares')
      .replace(/\b1\s?m\b(?![²\w])/g, 'um metro').replace(/(\d)\s?m\b(?![²\w])/g, '$1 metros')
      .replace(/\b(\d{1,2})h(\d{2})\b/g, (m, h, mi) => h + (+h === 1 ? ' hora e ' : ' horas e ') + (+mi) + (mi === '00' ? '' : ''))
      .replace(/\b(\d{1,2})\s?h\b/g, (m, h) => h + (+h === 1 ? ' hora' : ' horas'))
      .replace(/(\d)\s?min\b\.?/g, '$1 minutos').replace(/(\d)\s?%/g, '$1 por cento');
    return t;
  }

  // ---------- pontuação e ritmo ----------
  function pontuacao(t){
    return t
      .replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE0F}\u{200D}]/gu, ' ')      // emojis
      .replace(/[«»“”"]/g, '')
      .replace(/\s*[—–]\s*/g, ', ')                                              // travessões: pausa
      .replace(/\s*\(\s*/g, ', ').replace(/\s*\)\s*(?=[.,;:!?])/g, '').replace(/\s*\)\s*/g, ', ')
      .replace(/\s*·\s*/g, '. ').replace(/\s*\/\s*(?=[a-záéíóú])/gi, ' ou ').replace(/\s*&\s*/g, ' e ')
      .replace(/…/g, '...').replace(/\s*;\s*/g, '; ')
      .replace(/,\s*,/g, ',').replace(/\s+([.,;:!?])/g, '$1').replace(/([.,;:!?])(?=[A-Za-zÀ-ú])/g, '$1 ')
      .replace(/\s{2,}/g, ' ').trim();
  }

  // pronúncia: as vozes aprenderam com a grafia antiga e leem «teto» como «têto»; a consoante antiga abre a vogal
  const PRON = {teto:'tecto',tetos:'tectos',arquiteto:'arquitecto',arquitetos:'arquitectos',arquiteta:'arquitecta',arquitetura:'arquitectura',arquitetónico:'arquitectónico',arquitetónica:'arquitectónica',arquitetónicos:'arquitectónicos',
    direção:'direcção',direções:'direcções',coleção:'colecção',coleções:'colecções',proteção:'protecção',correção:'correcção',seleção:'selecção',receção:'recepção',adoção:'adopção',
    espetáculo:'espectáculo',espetáculos:'espectáculos',espetacular:'espectacular',batismo:'baptismo',batistério:'baptistério',batizado:'baptizado',batizou:'baptizou',Egito:'Egipto',
    objeto:'objecto',objetos:'objectos',projeto:'projecto',projetos:'projectos',projetou:'projectou',projetado:'projectado',projetada:'projectada',dialeto:'dialecto',aspeto:'aspecto',aspetos:'aspectos',
    afeto:'afecto',infeção:'infecção',reflete:'reflecte',refletem:'reflectem',inspeção:'inspecção',coletivo:'colectivo',coletiva:'colectiva',seletivo:'selectivo',
    ótimo:'óptimo',ótima:'óptima',exceção:'excepção',excecional:'excepcional',conceção:'concepção',perceção:'percepção'};
  const PRON_RE = new RegExp('(^|[^' + MINUS + MAIUS + '])(' + Object.keys(PRON).join('|') + ')(?![' + MINUS + MAIUS + '])', 'gi');
  function pronuncia(t){ return t.replace(PRON_RE, (m, a, w) => { const r = PRON[w.toLowerCase()] || PRON[w]; if(!r) return m; return a + (w[0] === w[0].toUpperCase() ? r[0].toUpperCase() + r.slice(1) : r); }); }

  function normalizar(txt){
    if(!txt) return '';
    let t = String(txt).replace(/<[^>]+>/g, ' ');
    t = romanos(t);           // antes das abreviaturas, para «séc. XVI» e «D. João V» ficarem certos
    t = abreviaturas(t);
    t = romanos(t);           // «século XVI» que só apareceu depois de expandir «séc.»
    return pronuncia(pontuacao(t));
  }

  // frases curtas: corta por frase, e as muito longas por «;», «:» ou pela vírgula mais perto do meio
  function frases(t){
    const out = [];
    (t.match(/[^.!?]+(?:[.!?]+|$)/g) || [t]).forEach(f => {
      f = f.trim(); if(!f) return;
      while(f.length > 180){
        const meio = f.length / 2; let corte = -1, melhor = 1e9;
        f.replace(/[;:,]\s/g, (m, i) => { const d = Math.abs(i - meio); if(i > 40 && f.length - i > 40 && d < melhor){ melhor = d; corte = i; } return m; });
        if(corte < 0) break;
        out.push(f.slice(0, corte + 1).trim()); f = f.slice(corte + 1).trim();
      }
      out.push(f);
    });
    return out;
  }

  // ---------- escolher a voz ----------
  let VOZES = [];
  function carregar(){ if(S) VOZES = S.getVoices() || []; return VOZES; }
  if(S){ carregar(); if('onvoiceschanged' in S) S.addEventListener('voiceschanged', () => { carregar(); if(Voz.aoMudar) Voz.aoMudar(); }); }
  const lang = v => (v.lang || '').replace('_', '-').toLowerCase();
  function pontos(v){
    const l = lang(v), n = v.name || ''; let p = 0;
    if(l === 'pt-pt') p += 1000; else if(/^pt/.test(l)) p += /br/.test(l) ? 100 : 300; else return -1;
    if(/portugal/i.test(n)) p += 50;
    if(/brasil|brazil/i.test(n)) p -= 200;
    if(/natural|neural|online/i.test(n)) p += 400;     // Edge: «Microsoft Raquel/Duarte Online (Natural)»
    if(/premium|enhanced|melhorad|aprimorad/i.test(n)) p += 300; // Apple: voz melhorada, descarregada
    if(/google/i.test(n)) p += 200;
    if(/joana|catarina|raquel|duarte|fernanda|inês|ines/i.test(n)) p += 30;
    if(/espeak|compact|eloquence/i.test(n)) p -= 400;
    if(v.localService === false) p += 20;              // vozes da rede costumam soar melhor
    return p;
  }
  function vozes(){ return carregar().filter(v => /^pt/.test(lang(v))).sort((a, b) => pontos(b) - pontos(a)); }
  function guardada(){ try{ return localStorage.getItem('dc-voz') || ''; }catch(e){ return ''; } }
  function escolher(nome){ try{ if(nome) localStorage.setItem('dc-voz', nome); else localStorage.removeItem('dc-voz'); }catch(e){} }
  function melhorVoz(){
    const vs = vozes(), g = guardada();
    return (g && vs.find(v => v.name === g)) || vs[0] || null;
  }

  // ---------- na app Android do De Caminho (29 nov 2026) ----------
  // A app (Capacitor) abre este mesmo site e junta o plugin «DeCaminho»: a voz do telemóvel lida pelo Android, que
  // baixa a música (Spotify, rádio) em vez de a parar e continua com o ecrã bloqueado. No navegador nada disto existe.
  let NAT;
  function nat(){
    if(NAT !== undefined) return NAT;
    const C = typeof window !== 'undefined' ? window.Capacitor : null;
    NAT = (C && C.isNativePlatform && C.isNativePlatform() && C.isPluginAvailable && C.isPluginAvailable('DeCaminho')) ? C.registerPlugin('DeCaminho') : null;
    return NAT;
  }
  // DCApp: o que a Companhia usa na app (serviço em primeiro plano, aviso com o que está a contar, GPS com o ecrã bloqueado)
  if(typeof window !== 'undefined' && !window.DCApp) Object.defineProperty(window, 'DCApp', { configurable: true, get(){
    const n = nat(); if(!n) return null;
    return { nativa: true,
      acompanhar: (ligar, texto) => n.acompanhar({ ligar: !!ligar, texto: texto || '' }).catch(() => {}),
      mostrar: texto => n.mostrar({ texto: String(texto || '').slice(0, 400) }).catch(() => {}),
      aoPosicao: fn => n.addListener('posicao', fn),
      aoParar: fn => n.addListener('parar', fn) };
  } });

  // Na app, todo o áudio do site (rádio do caminho, «Ouvir a história», histórias gravadas) passa pelo leitor do Android:
  // dentro da app o leitor da página às vezes não toca, e o do Android baixa a música dos outros e segue com o ecrã bloqueado.
  // Faz de «Audio» com o que o site usa: src, play(), pause(), paused, ended, currentTime, duration, loop e os eventos.
  function audioNativo(n){
    let atual = null;
    const abs = v => { try{ return v ? new URL(v, location.href).href : ''; }catch(e){ return v || ''; } };
    function NAudio(src){ this._src = abs(src); this.paused = true; this.ended = false; this.loop = false; this.volume = 1; this.muted = false;
      this.preload = 'auto'; this._pos = 0; this._dur = NaN; this._g = 0; this._aberto = false; this._ev = {};
      this.onplay = this.onpause = this.onended = this.onerror = this.ontimeupdate = this.onloadedmetadata = null; }
    const P = NAudio.prototype;
    Object.defineProperty(P, 'src', { get(){ return this._src; }, set(v){ this._parar(); this._src = abs(v); this._pos = 0; this.ended = false; } });
    Object.defineProperty(P, 'currentTime', { get(){ return this._pos; }, set(v){ this._pos = +v || 0; if(this === atual && this._aberto) n.irPara({ seg: this._pos }).catch(() => {}); } });
    Object.defineProperty(P, 'duration', { get(){ return this._dur; } });
    P.setAttribute = function(k, v){ if(k === 'src') this.src = v; };
    P.removeAttribute = function(k){ if(k === 'src'){ this._parar(); this._src = ''; } };
    P.load = function(){};
    P.canPlayType = function(){ return 'probably'; };
    P.addEventListener = function(t, f){ (this._ev[t] = this._ev[t] || []).push(f); };
    P.removeEventListener = function(t, f){ const l = this._ev[t]; if(l){ const i = l.indexOf(f); if(i >= 0) l.splice(i, 1); } };
    P._emit = function(t){ const e = { type: t, target: this, currentTarget: this }; try{ if(this['on' + t]) this['on' + t](e); }catch(x){ setTimeout(() => { throw x; }); }
      (this._ev[t] || []).slice().forEach(f => { try{ f(e); }catch(x){ setTimeout(() => { throw x; }); } }); };
    P._relogio = function(){ clearInterval(this._t); this._t = setInterval(() => {
      if(this !== atual || this.paused || !this._aberto){ clearInterval(this._t); return; }
      n.estadoAudio().then(e => { if(this !== atual) return; this._pos = e.pos; if(e.dur && this._dur !== e.dur){ this._dur = e.dur; this._emit('loadedmetadata'); } this._emit('timeupdate'); }).catch(() => {}); }, 1000); };
    P.play = function(){
      if(!this._src) return Promise.reject(new Error('Sem ficheiro'));
      if(this === atual && this._aberto){ if(this.paused){ this.paused = false; n.retomar().catch(() => {}); this._emit('play'); this._relogio(); } return Promise.resolve(); }
      if(atual && atual !== this) atual._largar();
      atual = this; const g = ++this._g, ini = this._pos; this.paused = false; this.ended = false; this._aberto = true;
      n.tocar({ url: this._src }).then(r => {
        if(g !== this._g) return;
        this._aberto = false; if(atual === this) atual = null; clearInterval(this._t);
        const e = r && r.estado;
        if(e === 'fim' && this.loop && !this.paused){ this._pos = 0; this.play(); return; }
        const tocava = !this.paused; this.paused = true;
        if(e === 'erro') this._emit('error');
        else if(e === 'fim'){ this.ended = true; this._pos = this._dur || this._pos; this._emit('pause'); this._emit('ended'); }
        else if(tocava) this._emit('pause');   // outra voz tomou o lugar
      }, () => { if(g !== this._g) return; this._aberto = false; this.paused = true; this._emit('error'); });
      if(ini > 0) n.irPara({ seg: ini }).catch(() => {});
      this._emit('play'); this._relogio();
      return Promise.resolve();
    };
    P.pause = function(){ if(this.paused) return; this.paused = true; if(this === atual && this._aberto) n.pausar().catch(() => {}); this._emit('pause'); };
    P._largar = function(){ this._g++; this._aberto = false; clearInterval(this._t); if(!this.paused){ this.paused = true; this._emit('pause'); } };
    P._parar = function(){ const era = this === atual && this._aberto; this._largar(); if(era){ atual = null; n.calar().catch(() => {}); } };
    window.Audio = NAudio;
  }
  // Na app, a posição pedida uma vez vem do Android (a da página pode nunca responder); se falhar, tenta a da página
  function posicaoNativa(n){
    const G = navigator.geolocation; if(!G) return;
    const orig = G.getCurrentPosition.bind(G);
    try{ G.getCurrentPosition = function(ok, ko, op){
      n.ondeEstou({ espera: Math.min((op && op.timeout) || 10000, 15000) }).then(p => ok({ timestamp: p.t || Date.now(),
        coords: { latitude: p.lat, longitude: p.lon, accuracy: p.precisao || 50, speed: p.vel != null ? p.vel : null, heading: p.rumo != null ? p.rumo : null, altitude: null, altitudeAccuracy: null } }),
        () => orig(ok, ko, op));
    }; }catch(e){}
  }
  if(typeof window !== 'undefined'){ const n0 = nat(); if(n0){ audioNativo(n0); posicaoNativa(n0); } }

  // ---------- falar ----------
  let geracao = 0, ativo = false;
  let AUD = null;
  function calar(){ geracao++; ativo = false; if(S) S.cancel(); if(AUD){ try{ AUD.pause(); }catch(e){} AUD = null; } if(nat()) nat().calar().catch(() => {}); }
  // na app: a voz gravada e a do telemóvel passam pelo Android (baixa a música, segue com o ecrã bloqueado)
  function falarNativo(txt, op){
    calar(); const g = geracao; ativo = true;
    const fim = () => { if(g !== geracao) return; ativo = false; if(op.aoAcabar) op.aoAcabar(); };
    const porVoz = () => { if(g !== geracao) return; const lista = frases(normalizar(txt));
      if(!lista.length){ fim(); return; }
      nat().falar({ frases: lista, rate: op.rate || 1 }).then(r => { if(!r || r.estado !== 'calado') fim(); }, fim); };
    if(op.audio){ let url = op.audio; try{ url = new URL(op.audio, location.href).href; }catch(e){}
      nat().tocar({ url }).then(r => { if(r && r.estado === 'erro') porVoz(); else if(!r || r.estado !== 'calado') fim(); }, porVoz); }
    else porVoz();
    return true;
  }
  // voz fraca: o aparelho não tem nenhuma voz boa de Portugal (para o site sugerir instalar uma)
  function fraca(){ if(nat()) return false; const v = melhorVoz(); return !v || pontos(v) < 1300; }
  // true enquanto houver texto a ler (também nas pausas entre frases)
  function aFalar(){ return ativo || !!(S && S.speaking); }
  // falar(texto, {aoAcabar, rate}) — devolve false se o aparelho não tiver voz
  function falar(txt, op){
    op = op || {};
    if(nat()) return falarNativo(txt, op);
    // voz gravada (ficheiro de áudio gerado com uma voz neural livre): se falhar, lê com a voz do aparelho
    if(op.audio && typeof Audio !== 'undefined'){
      calar(); const g = geracao, a = new Audio(op.audio); AUD = a; ativo = true;
      const fim = () => { if(g !== geracao) return; ativo = false; AUD = null; if(op.aoAcabar) op.aoAcabar(); };
      a.onended = fim;
      a.onerror = () => { if(g !== geracao) return; AUD = null; falar(txt, Object.assign({}, op, {audio: null})); };
      const p = a.play(); if(p && p.catch) p.catch(a.onerror);
      return true;
    }
    if(!S){ if(op.aoAcabar) setTimeout(op.aoAcabar, 0); return false; }
    calar();
    const g = geracao, v = melhorVoz(), boa = v && pontos(v) >= 1300;
    const lista = frases(normalizar(txt));
    if(!lista.length){ if(op.aoAcabar) op.aoAcabar(); return true; }
    let i = 0; ativo = true;
    const seguinte = () => {
      if(g !== geracao) return;
      if(i >= lista.length){ ativo = false; if(op.aoAcabar) op.aoAcabar(); return; }
      const u = new SpeechSynthesisUtterance(lista[i++]);
      u.lang = v ? v.lang : 'pt-PT'; if(v) u.voice = v;
      u.rate = op.rate || (boa ? .95 : .9); u.pitch = 1;
      let feito = false;
      const fim = () => { if(feito) return; feito = true; clearTimeout(guarda); if(g !== geracao) return; setTimeout(seguinte, /[,;:]$/.test(u.text) ? 180 : 380); };
      u.onend = fim; u.onerror = fim;
      // há aparelhos que nunca disparam «onend»: segue ao fim de um tempo razoável
      const guarda = setTimeout(fim, 2500 + u.text.length * 110);
      S.speak(u);
      // Chrome no computador: retoma se ficar em pausa sozinho
      if(S.paused) S.resume();
    };
    // pausa de entrada: muitas vozes comem o início se se começa logo a seguir a calar a anterior
    setTimeout(seguinte, 350);
    return true;
  }
  // desbloquear a voz no telemóvel (tem de ser dentro de um toque)
  function acordar(){ if(S) try{ S.speak(new SpeechSynthesisUtterance('')); }catch(e){} }

  const Voz = { normalizar, frases, falar, calar, aFalar, fraca, acordar, vozes, melhorVoz, escolher, guardada, pontos, aoMudar: null, nativa: () => !!nat() };
  Object.defineProperty(Voz, 'disponivel', { enumerable: true, get: () => !!S || !!nat() });
  if(typeof window !== 'undefined') window.Voz = Voz;
  if(typeof module !== 'undefined') module.exports = Voz;
})();
