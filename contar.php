<?php
// Contador próprio do De Caminho, sem cookies (plano da v1, incremento 8; decisão do Paulo, 13 nov 2026).
// Conta só totais por dia e por acontecimento. Não guarda IP, nem identificador, nem posição, nem nada do navegador.
//   POST/GET contar.php?e=visita      -> soma 1 ao acontecimento de hoje (responde 204)
//   GET      contar.php?ver=1         -> totais dos últimos 90 dias, em JSON (são só números, podem ser públicos)
//   POST/GET contar.php?l=Q123456     -> soma 1 às visitas desse sítio neste mês (18 nov 2026, pedido do Paulo: dados agregados
//            de visitas para relatórios às câmaras e ao turismo). Só o código do sítio (QID da Wikidata ou S+SIPA), nunca a pessoa.
//   POST/GET contar.php?l=CQ123456    -> o mesmo, mas parou de carro ao lado (3 min, «Parei aqui», 18 nov 2026).
//   GET      contar.php?ver=lugares&mes=AAAA-MM -> visitas por sítio nesse mês; valores abaixo de 10 aparecem como "<10".
//            O relatório legível (nomes, concelho, a pé e de carro) está em visitas/.
// Os totais ficam em contagem/AAAA-MM-DD.json (pasta fechada ao público pelo .htaccess dela).
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
$PERMITIDOS = ['visita', 'viagem', 'passeio', 'ida', 'paragem', 'selo', 'partilha', 'ouvir', 'rua', 'epoca', 'palavra', 'santos', 'percurso'];  // percurso: «Fazer este percurso» (18 nov 2026)
$PASTA = __DIR__ . '/contagem';

if (isset($_GET['ver']) && $_GET['ver'] !== 'lugares') {
    header('Content-Type: application/json; charset=utf-8');
    $dias = [];
    for ($i = 89; $i >= 0; $i--) {
        $d = gmdate('Y-m-d', time() - $i * 86400);
        $f = "$PASTA/$d.json";
        if (is_file($f)) { $j = json_decode((string)file_get_contents($f), true); if (is_array($j)) $dias[$d] = $j; }
    }
    $total = [];
    foreach ($dias as $j) foreach ($j as $k => $v) $total[$k] = ($total[$k] ?? 0) + (int)$v;
    echo json_encode(['total_90_dias' => $total, 'por_dia' => $dias], JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_GET['ver'] ?? '') === 'lugares') {
    header('Content-Type: application/json; charset=utf-8');
    $mes = preg_match('/^\d{4}-\d{2}$/', $_GET['mes'] ?? '') ? $_GET['mes'] : gmdate('Y-m');
    $f = "$PASTA/lugares-$mes.json"; $j = is_file($f) ? json_decode((string)file_get_contents($f), true) : [];
    $out = []; foreach ((array)$j as $k => $v) $out[$k] = $v < 10 ? '<10' : (int)$v;
    arsort($out); echo json_encode(['mes' => $mes, 'visitas' => $out], JSON_UNESCAPED_UNICODE); exit;
}

$l = $_GET['l'] ?? '';
if ($l !== '') {
    // C antes do código (CQ123): paragem de carro, «Parei aqui» (18 nov 2026); sem C: chegada a pé
    if (!preg_match('/^C?(Q\d{1,10}|S\d{1,7})$/', $l)) { http_response_code(400); exit; }
    if (!is_dir($PASTA)) @mkdir($PASTA, 0755, true);
    $f = $PASTA . '/lugares-' . gmdate('Y-m') . '.json';
    $h = @fopen($f, 'c+');
    if ($h && flock($h, LOCK_EX)) {
        $j = json_decode((string)stream_get_contents($h), true); if (!is_array($j)) $j = [];
        if (isset($j[$l]) || count($j) < 30000) $j[$l] = ($j[$l] ?? 0) + 1;
        ftruncate($h, 0); rewind($h); fwrite($h, json_encode($j)); fflush($h); flock($h, LOCK_UN);
    }
    if ($h) fclose($h);
    http_response_code(204); exit;
}

$e = $_GET['e'] ?? '';
if (!in_array($e, $PERMITIDOS, true)) { http_response_code(400); exit; }
if (!is_dir($PASTA)) @mkdir($PASTA, 0755, true);
$f = $PASTA . '/' . gmdate('Y-m-d') . '.json';
$h = @fopen($f, 'c+');
if ($h && flock($h, LOCK_EX)) {
    $j = json_decode((string)stream_get_contents($h), true);
    if (!is_array($j)) $j = [];
    $j[$e] = ($j[$e] ?? 0) + 1;
    ftruncate($h, 0); rewind($h);
    fwrite($h, json_encode($j));
    fflush($h); flock($h, LOCK_UN);
}
if ($h) fclose($h);
http_response_code(204);
