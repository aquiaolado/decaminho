<?php
// O intérprete do património (24 nov 2026, estratégia de crescimento, bloco 6; ideia do Paulo).
// decaminho.pt/s/<código> é o endereço do autocolante QR de cada sítio: página leve (sem locais.js), «Ouvir» logo no topo,
// e as camadas sempre pela mesma ordem: 1. O De Caminho conta · 2. Quem cuida deste sítio conta · 3. Quem lá foi conta (dicas revistas, 24 nov 2026).
// O QR leva ?p=q: a página soma 1 às leituras deste sítio no contar.php (só totais por mês, sem IP nem identificadores).
// A camada 2 e as legendas das peças vistas de fora vêm de comum/interpretacoes.json (asfeiras), copiado para r/d/interp.json.
require __DIR__ . '/../r/comum.php';

$c = (string)($_GET['c'] ?? '');
$x = dc_sitio($c);
if (!$x) { http_response_code(404); dc_cabeca('../', 'Sítio não encontrado', 'Este código não corresponde a nenhum sítio do De Caminho.', DC_SITE . 's/', ''); echo '<h2>Não encontrámos este sítio</h2><p>O código pode estar mal escrito. <a href="../">Ir para o mapa</a>.</p>'; dc_pe('../'); exit; }
$I = [];
$fi = __DIR__ . '/../r/d/interp.json';
if (is_file($fi)) { $j = json_decode((string)file_get_contents($fi), true); $I = $j['sitios'][$c] ?? []; }
$camadas = array_values(array_filter($I['camadas'] ?? [], fn($k) => ($k['estado'] ?? '') === 'publicado'));
$pecas = array_values(array_filter($I['pecas'] ?? [], fn($k) => ($k['estado'] ?? 'publicado') === 'publicado'));
$peca = (string)($_GET['e'] ?? '');  // o QR exterior de uma peça (portal, pelourinho…) leva &e=<id>

$pre = '../';
$desc = $x['pq'] ?: $x['classif'] . ', em ' . $x['conc'] . '.';
dc_cabeca($pre, $x['nome'] . ', ' . $x['conc'], $desc, DC_SITE . 's/' . $c, dc_e(dc_foto($x['img'], 1200)));
?>
<p class="note"><?= dc_e($x['classif']) ?> · <?= dc_e($x['conc']) ?></p>
<h2><?= dc_e($x['nome']) ?></h2>
<p><button class="btn rbig" type="button" id="ouvir" style="width:100%"><b>▶ Ouvir a história deste sítio</b></button></p>
<?php if ($x['img']): ?><img class="rhero" src="<?= dc_e(dc_foto($x['img'], 900)) ?>" alt="Fotografia: <?= dc_e($x['nome']) ?>"><?php endif; ?>
<?php
foreach ($pecas as $p) if ($peca !== '' && ($p['id'] ?? '') === $peca) {
    echo '<div class="peca" id="legenda"><b>' . dc_e($p['nome'] ?? '') . '</b>' . (!empty($p['quando']) ? ' <span class="note">· ' . dc_e($p['quando']) . '</span>' : '') . '<p data-ler>' . dc_e($p['texto'] ?? '') . '</p></div>';
}
?>
<div class="camada" id="c1"><h3>O De Caminho conta</h3>
<?php if ($x['pq']): ?><p data-ler><?= dc_e($x['pq']) ?></p><?php else: ?><p data-ler><?= dc_e($x['nome']) ?>: <?= dc_e(mb_strtolower($x['classif'])) ?>, em <?= dc_e($x['conc']) ?>.</p><?php endif; ?>
<p><a class="btn" href="<?= dc_e($x['url'] ? $pre . $x['url'] : $pre . '#ver=' . $x['lat'] . ',' . $x['lon']) ?>"><b>A história toda, o esquema e o que reparar</b></a></p>
<p><button type="button" class="dcq" data-quero="<?= dc_e($x['c']) ?>" data-quero-n="<?= dc_e($x['nome']) ?>" data-quero-z="<?= dc_e($x['conc']) ?>" data-quero-la="<?= dc_e($x['lat']) ?>" data-quero-lo="<?= dc_e($x['lon']) ?>">＋ Quero ver (guardar para voltar)</button></p>
</div>
<?php foreach ($camadas as $k): ?>
<div class="camada" style="border-color:#2f5d50"><h3>Quem cuida deste sítio conta</h3>
<p data-ler><?= nl2br(dc_e($k['texto'] ?? '')) ?></p>
<?php if (!empty($k['audio'])): ?><p><b>Recado de quem cuida deste sítio</b><br><audio controls preload="none" src="<?= dc_e($pre . 'audio/entidades/' . basename($k['audio'])) ?>"></audio></p><?php endif; ?>
<p class="assina">Texto de <?= dc_e($k['entidade'] ?? '') ?><?= !empty($k['revisto']) ? ', revisto a ' . dc_e(date('d/m/Y', strtotime($k['revisto']))) : '' ?> · <?= dc_e($k['licenca'] ?? 'CC BY 4.0') ?></p>
</div>
<?php endforeach; ?>
<?php if ($pecas && $peca === ''): ?>
<h3>O que ver por fora</h3>
<?php foreach ($pecas as $p): ?><div class="peca"><b><?= dc_e($p['nome'] ?? '') ?></b><?= !empty($p['quando']) ? ' <span class="note">· ' . dc_e($p['quando']) . '</span>' : '' ?><p><?= dc_e($p['texto'] ?? '') ?></p></div><?php endforeach; ?>
<?php endif; ?>
<?php if (!$camadas): ?>
<p class="note">Cuida deste sítio (paróquia, câmara, junta, museu, associação)? Pode acrescentar aqui a sua história, com o seu nome. <a href="<?= $pre ?>kit/entidades.html">Saiba como</a>.</p>
<?php endif; ?>
<div class="camada" id="dicas" style="border-color:#b4532a"><h3>Quem lá foi conta</h3>
<?php $dicas = $I['dicas'] ?? []; if ($dicas): foreach (array_reverse($dicas) as $k): ?>
<p>«<?= dc_e($k['texto'] ?? '') ?>»<br><span class="assina"><?= !empty($k['assina']) ? dc_e($k['assina']) . ', ' : '' ?><?= !empty($k['data']) ? dc_e(date('d/m/Y', strtotime($k['data']))) : '' ?></span></p>
<?php endforeach; else: ?><p class="note">Ainda ninguém deixou uma dica para quem vem a seguir.</p><?php endif; ?>
<p><a class="btn" href="<?= $pre ?>correcoes/?dica=1&amp;c=<?= dc_e($c) ?>">✍️ Deixar uma dica</a></p>
</div>
<h3>Daqui segue</h3>
<p><a class="btn" href="<?= dc_e($pre . '#ver=' . $x['lat'] . ',' . $x['lon']) ?>" data-seg><b>O que há perto, a pé</b></a> <a class="btn" href="<?= $pre ?>#passear"><b>🎧 Passear e ouvir</b></a> <a class="btn" href="<?= dc_e($pre . 'terras/' . dc_slug($x['conc']) . '/') ?>">Tudo o que ver em <?= dc_e($x['conc']) ?></a></p>
<p class="note">Este autocolante foi posto por quem cuida do sítio. O De Caminho é o intérprete do património português, cá fora, à porta de cada sítio. Sem contas e sem publicidade. · <a href="autocolante.php?c=<?= dc_e($c) ?>">Imprimir este autocolante</a></p>
<script>
(function(){
  var c=<?= json_encode($c) ?>;
  try{ if(/[?&]p=q(&|$)/.test(location.search)&&location.protocol==='https:'&&localStorage.getItem('dc_nao_contar')!=='1'){ var u='../contar.php?qr='+c+'&lg='+String(navigator.language||'').slice(0,2).toLowerCase(); if(!(navigator.sendBeacon&&navigator.sendBeacon(u))) fetch(u,{method:'POST',keepalive:true}); } }catch(e){}
  var a=document.querySelector('[data-seg]'); if(a) a.addEventListener('click',function(){ try{ navigator.sendBeacon('../contar.php?e=seg-perto'); }catch(e){} });
  var b=document.getElementById('ouvir'), falar=window.speechSynthesis;
  if(!falar){ b.hidden=true; return; }
  b.onclick=function(){ if(falar.speaking){ falar.cancel(); b.innerHTML='<b>▶ Ouvir a história deste sítio</b>'; return; }
    var t=document.querySelector('h2').textContent+'. '+Array.prototype.map.call(document.querySelectorAll('[data-ler]'),function(p){return p.textContent;}).join(' ');
    var u=new SpeechSynthesisUtterance(t); u.lang='pt-PT'; var v=falar.getVoices().filter(function(v){return /pt-PT|pt_PT/.test(v.lang);})[0]; if(v) u.voice=v; u.rate=.95;
    u.onend=function(){ b.innerHTML='<b>▶ Ouvir outra vez</b>'; }; falar.speak(u); b.innerHTML='<b>■ Parar</b>'; };
})();
</script>
<?php dc_pe($pre); ?>
