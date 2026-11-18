<?php
// Contador próprio do De Caminho, sem cookies (plano da v1, incremento 8; decisão do Paulo, 13 nov 2026).
// Conta só totais por dia e por acontecimento. Não guarda IP, nem identificador, nem posição, nem nada do navegador.
//   POST/GET contar.php?e=visita      -> soma 1 ao acontecimento de hoje (responde 204)
//   GET      contar.php?ver=1         -> totais dos últimos 90 dias, em JSON (são só números, podem ser públicos)
// Os totais ficam em contagem/AAAA-MM-DD.json (pasta fechada ao público pelo .htaccess dela).
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
$PERMITIDOS = ['visita', 'viagem', 'passeio', 'ida', 'paragem', 'selo', 'partilha', 'ouvir', 'rua', 'epoca', 'palavra', 'santos', 'percurso'];  // percurso: «Fazer este percurso» (18 nov 2026)
$PASTA = __DIR__ . '/contagem';

if (isset($_GET['ver'])) {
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
