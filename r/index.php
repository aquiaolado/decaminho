<?php
// Página leve de um roteiro partilhado (24 nov 2026, estratégia de crescimento, bloco 5: «partilha que aterra»).
// Quem recebe uma ida, um passeio, um sábado, uma lista «Quero ver» ou um «Fui ali» abre esta página: rápida, sem o
// locais.js, com a imagem de pré-visualização desenhada (img.php) para o WhatsApp mostrar bem, e um botão para abrir tudo no mapa.
//   r/?t=<título>&d=<frase>&s=Q1.Q2.S333&a=<endereço da app sem #>&p=<f|r|s>
// p diz de que partilha veio a pessoa; o marca/lema.js soma 1 a «chega-<p>» no contar.php (só totais) e tira-o do endereço.
require __DIR__ . '/comum.php';

$t = dc_curto($_GET['t'] ?? '', 90);
$d = dc_curto($_GET['d'] ?? '', 160);
$a = (string)($_GET['a'] ?? '');
if (!preg_match('/^[a-z]{2,12}(=[^<>"\'\s]{0,500})?$/', $a)) $a = '';
$cods = array_slice(array_values(array_filter(explode('.', (string)($_GET['s'] ?? '')), 'dc_codigo_ok')), 0, 30);
$S = array_values(array_filter(array_map('dc_sitio', $cods)));

$um = count($S) === 1 && $t === '';
if ($t === '') $t = $um ? $S[0]['nome'] : 'Um roteiro do De Caminho';
if ($d === '') $d = $um ? ($S[0]['pq'] ?: $S[0]['classif'] . ', em ' . $S[0]['conc'] . '.') : (count($S) ? 'Pelo caminho: ' . implode(', ', array_map(fn($x) => $x['nome'], array_slice($S, 0, 3))) . (count($S) > 3 ? ' e mais ' . (count($S) - 3) . '.' : '.') : 'O que vale a pena ver no caminho, e porquê.');

$q = http_build_query(array_filter(['t' => $_GET['t'] ?? '', 'd' => $_GET['d'] ?? '', 's' => implode('.', $cods), 'a' => $a]));
$aqui = DC_SITE . 'r/' . ($q ? '?' . $q : '');
if ($um) $img = dc_foto($S[0]['img'], 1200);
else $img = count($S) ? DC_SITE . 'r/img.php?' . http_build_query(['s' => implode('.', $cods), 't' => $t]) : '';

dc_cabeca('../', $t, $d, dc_e($aqui), dc_e($img));
echo '<h2>' . dc_e($t) . '</h2>';
if ($um) {
    $x = $S[0];
    if ($x['img']) echo '<img class="rhero" src="' . dc_e(dc_foto($x['img'], 900)) . '" alt="Fotografia: ' . dc_e($x['nome']) . '">';
    echo '<p class="note">' . dc_e($x['classif']) . ' · ' . dc_e($x['conc']) . '</p>';
    if ($x['pq']) echo '<div class="card"><p><b>Porquê parar</b></p><p>' . dc_e($x['pq']) . '</p></div>';
    $abrir = $x['url'] ? '../' . $x['url'] : '../#ver=' . $x['lat'] . ',' . $x['lon'];
    echo '<p><a class="btn rbig" href="' . dc_e($abrir) . '"><b>Ver a história, ouvir e o que há perto</b></a></p>';
    echo '<p><button type="button" class="dcq" data-quero="' . dc_e($x['c']) . '" data-quero-n="' . dc_e($x['nome']) . '" data-quero-z="' . dc_e($x['conc']) . '" data-quero-la="' . dc_e($x['lat']) . '" data-quero-lo="' . dc_e($x['lon']) . '">＋ Quero ver um dia</button></p>';
    echo '<p class="note">Alguém que lá esteve mandou-te isto. O De Caminho diz-te o que vale a pena ver no caminho, e porquê.</p>';
    echo '<p class="note">Cuidas deste sítio? <a href="../s/autocolante.php?c=' . dc_e($x['c']) . '">Autocolante QR para a porta</a> · <a href="../kit/">Kit para quem divulga</a></p>';
} else {
    if ($d) echo '<p>' . dc_e($d) . '</p>';
    if (count($S) > 1) echo '<img class="rhero" src="img.php?' . dc_e(http_build_query(['s' => implode('.', $cods), 't' => $t])) . '" alt="O traçado do roteiro com as paragens numeradas" width="1200" height="630">';
    if ($a) echo '<p><a class="btn rbig" href="../#' . dc_e($a) . '"><b>Abrir no De Caminho</b> (mapa, voz e GPS)</a></p>';
    if ($S) {
        echo '<h3>As paragens</h3><ul class="rl">';
        foreach ($S as $i => $x) {
            $href = $x['url'] ? '../' . $x['url'] : '../#ver=' . $x['lat'] . ',' . $x['lon'];
            echo '<li>' . ($x['img'] ? '<img loading="lazy" src="' . dc_e(dc_foto($x['img'], 200)) . '" alt="">' : '<div class="ph"></div>')
                . '<div><a class="n" href="' . dc_e($href) . '"><span class="num">' . ($i + 1) . '</span>' . dc_e($x['nome']) . '</a><br><span class="note">' . dc_e($x['conc']) . '</span>'
                . ($x['pq'] ? '<br>' . dc_e(dc_curto($x['pq'], 160)) : '') . '</div></li>';
        }
        echo '</ul>';
    }
    if ($a) echo '<p><a class="btn rbig" href="../#' . dc_e($a) . '"><b>Fazer este roteiro</b></a></p>';
}
echo '<p><a href="../">Ir para o De Caminho</a> · Sem contas e sem publicidade. A tua posição nunca sai do teu telemóvel.</p>';
dc_pe('../');
