# OCR gratuito com o motor que já vem no Windows (Windows.Media.Ocr, pt-PT).
# Uso: powershell -File ocr_windows.ps1 <pasta_com_png> <pasta_saida>
# Para cada imagem grava <nome>.json com as linhas: texto, x, y, largura, altura (em píxeis da imagem). Retoma: salta as já feitas.
param([string]$Entrada, [string]$Saida)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Esperar($op, [Type]$tipo) { $t = $asTask.MakeGenericMethod($tipo).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }
$null = [Windows.Globalization.Language, Windows.Foundation, ContentType = WindowsRuntime]
$motor = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('pt-PT'))
if ($null -eq $motor) { throw 'OCR pt-PT indisponivel' }
New-Item -ItemType Directory -Force $Saida | Out-Null
foreach ($f in Get-ChildItem $Entrada -Filter *.png | Sort-Object Name) {
    $dest = Join-Path $Saida ($f.BaseName + '.json')
    if (Test-Path $dest) { continue }
    $sf = Esperar ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
    $st = Esperar ($sf.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $dec = Esperar ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($st)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bmp = Esperar ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Esperar ($motor.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
    $linhas = foreach ($l in $res.Lines) {
        $ws = @($l.Words)
        $x0 = ($ws | ForEach-Object { $_.BoundingRect.X } | Measure-Object -Minimum).Minimum
        $y0 = ($ws | ForEach-Object { $_.BoundingRect.Y } | Measure-Object -Minimum).Minimum
        $x1 = ($ws | ForEach-Object { $_.BoundingRect.X + $_.BoundingRect.Width } | Measure-Object -Maximum).Maximum
        $y1 = ($ws | ForEach-Object { $_.BoundingRect.Y + $_.BoundingRect.Height } | Measure-Object -Maximum).Maximum
        [pscustomobject]@{ t = $l.Text; x = [int]$x0; y = [int]$y0; w = [int]($x1 - $x0); h = [int]($y1 - $y0) }
    }
    $obj = [pscustomobject]@{ pagina = $f.BaseName; largura = $bmp.PixelWidth; altura = $bmp.PixelHeight; linhas = @($linhas) }
    $obj | ConvertTo-Json -Depth 4 -Compress | Out-File -Encoding utf8 $dest
    $st.Dispose(); $bmp.Dispose()
}
'fim'
