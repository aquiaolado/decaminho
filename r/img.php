<?php
// Imagem de pré-visualização de um roteiro partilhado (1200×630): o traçado com as paragens numeradas, o título e até
// três fotografias (Wikimedia Commons). Feita uma vez e guardada em r/cache/ (pasta fechada ao público pelo .htaccess dela).
//   r/img.php?s=Q1.Q2.S333&t=<título>
require __DIR__ . '/comum.php';

$cods = array_slice(array_values(array_filter(explode('.', (string)($_GET['s'] ?? '')), 'dc_codigo_ok')), 0, 30);
$t = dc_curto($_GET['t'] ?? '', 70);
$chave = md5(implode('.', $cods) . '|' . $t . '|v1');
$dir = __DIR__ . '/cache';
$f = "$dir/$chave.jpg";
header('Content-Type: image/jpeg');
header('Cache-Control: public, max-age=2592000');
if (is_file($f)) { readfile($f); exit; }

$S = array_values(array_filter(array_map('dc_sitio', $cods)));
$W = 1200; $H = 630;
$im = imagecreatetruecolor($W, $H);
imageantialias($im, true);
$cor = fn($h) => imagecolorallocate($im, hexdec(substr($h, 1, 2)), hexdec(substr($h, 3, 2)), hexdec(substr($h, 5, 2)));
$fundo = $cor('#efe6d6'); $tinta = $cor('#23201b'); $vinho = $cor('#7a2e1f'); $branco = $cor('#ffffff'); $papel = $cor('#fff8ea');
imagefilledrectangle($im, 0, 0, $W, $H, $fundo);
$inter = __DIR__ . '/fontes/inter.ttf'; $fra = __DIR__ . '/fontes/fraunces.ttf';

// fotografias à direita (até 3), cada uma com 4 s no máximo; se falhar, fica o papel
$fotos = array_slice(array_values(array_filter($S, fn($x) => $x['img'] !== '')), 0, 3);
$ctx = stream_context_create(['http' => ['timeout' => 4, 'header' => "User-Agent: DeCaminho/1.0 (decaminho.pt)\r\n"]]);
$x0 = 660; $hh = 3 * 170 + 2 * 12; $y = (int)(($H - 60 - $hh) / 2);
for ($i = 0; $i < 3; $i++) {
    imagefilledrectangle($im, $x0, $y, $W - 40, $y + 170, $papel);
    if (isset($fotos[$i])) {
        $b = @file_get_contents(dc_foto($fotos[$i]['img'], 640), false, $ctx);
        $src = $b ? @imagecreatefromstring($b) : false;
        if ($src) {
            $sw = imagesx($src); $sh = imagesy($src); $tw = $W - 40 - $x0; $th = 170;
            $k = max($tw / $sw, $th / $sh); $cw = (int)($tw / $k); $ch = (int)($th / $k);
            imagecopyresampled($im, $src, $x0, $y, (int)(($sw - $cw) / 2), (int)(($sh - $ch) / 2), $tw, $th, $cw, $ch);
            imagedestroy($src);
        }
    }
    $y += 182;
}

// traçado à esquerda
$bx = 40; $by = 120; $bw = 580; $bh = 400;
imagefilledrectangle($im, $bx, $by, $bx + $bw, $by + $bh, $papel);
if ($S) {
    $la = array_column($S, 'lat'); $lo = array_column($S, 'lon');
    $k0 = cos(deg2rad(array_sum($la) / count($la)));
    $minx = min($lo) * $k0; $maxx = max($lo) * $k0; $miny = min($la); $maxy = max($la);
    $sx = max($maxx - $minx, 0.002); $sy = max($maxy - $miny, 0.002);
    $esc = min(($bw - 80) / $sx, ($bh - 80) / $sy);
    $ox = $bx + ($bw - $sx * $esc) / 2; $oy = $by + ($bh - $sy * $esc) / 2;
    $P = array_map(fn($x) => [(int)($ox + ($x['lon'] * $k0 - $minx + ($sx - ($maxx - $minx)) / 2) * $esc), (int)($oy + ($maxy - $x['lat'] + ($sy - ($maxy - $miny)) / 2) * $esc)], $S);
    imagesetthickness($im, 6);
    for ($i = 1; $i < count($P); $i++) imageline($im, $P[$i - 1][0], $P[$i - 1][1], $P[$i][0], $P[$i][1], $vinho);
    imagesetthickness($im, 1);
    foreach ($P as $i => [$px, $py]) {
        imagefilledellipse($im, $px, $py, 34, 34, $branco);
        imagefilledellipse($im, $px, $py, 28, 28, $vinho);
        $n = (string)($i + 1); $bb = imagettfbbox(14, 0, $inter, $n);
        imagettftext($im, 14, 0, $px - (int)(($bb[2] - $bb[0]) / 2) - 1, $py + 7, $branco, $inter, $n);
    }
}

// título e marca
$tt = strtr($t !== '' ? $t : 'Um roteiro do De Caminho', ['→' => '–', '·' => '·']);
$tam = mb_strlen($tt) > 40 ? 26 : 34;
imagettftext($im, $tam, 0, 40, 80, $tinta, $fra, $tt);
$bb = imagettftext($im, 20, 0, 40, $H - 40, $vinho, $fra, 'De Caminho');
imagettftext($im, 16, 0, $bb[2] + 14, $H - 41, $tinta, $inter, count($S) . ' paragens · decaminho.pt');

if (!is_dir($dir)) @mkdir($dir, 0755, true);
ob_start(); imagejpeg($im, null, 85); $jpg = ob_get_clean(); imagedestroy($im);
if (count(glob("$dir/*.jpg") ?: []) < 20000) @file_put_contents($f, $jpg);
echo $jpg;
