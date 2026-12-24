param([string]$Version = 'v0.2.0-beta')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$Root = Join-Path $PSScriptRoot "tutorials/$Version"
New-Item -ItemType Directory -Path $Root -Force | Out-Null
$W=1600; $H=900
$ink='#172c3e'; $navy='#234D68'; $muted='#536b7c'; $border='#d8e3eb'; $bg='#f1f5f8'; $white='#ffffff'; $green='#197653'; $blue='#e4f0fa'; $orange='#9b5b21'
function C([string]$s) { [System.Drawing.ColorTranslator]::FromHtml($s) }
function Rect($x,$y,$w,$h,$color,$outline='') {
    $brush=[System.Drawing.SolidBrush]::new((C $color)); $script:g.FillRectangle($brush,[float]$x,[float]$y,[float]$w,[float]$h); $brush.Dispose()
    if($outline){$pen=[System.Drawing.Pen]::new((C $outline),2);$script:g.DrawRectangle($pen,[float]$x,[float]$y,[float]$w,[float]$h);$pen.Dispose()}
}
function Txt($s,$x,$y,$size=23,$color=$ink,$bold=$false) {
    $style=if($bold){[System.Drawing.FontStyle]::Bold}else{[System.Drawing.FontStyle]::Regular}
    $font=[System.Drawing.Font]::new('Microsoft YaHei UI',[float]$size,$style,[System.Drawing.GraphicsUnit]::Pixel)
    $brush=[System.Drawing.SolidBrush]::new((C $color)); $script:g.DrawString([string]$s,$font,$brush,[float]$x,[float]$y);$font.Dispose();$brush.Dispose()
}
function Line($x1,$y1,$x2,$y2,$color=$border,$width=3) { $p=[System.Drawing.Pen]::new((C $color),$width);$script:g.DrawLine($p,$x1,$y1,$x2,$y2);$p.Dispose() }
function Button($label,$x,$y,$w,$accent=$false) {Rect $x $y $w 45 $(if($accent){$navy}else{'#f4f7fa'}) $(if($accent){$navy}else{$border}); Txt $label ($x+12) ($y+10) 19 $(if($accent){$white}else{$ink}) $true}
function Check($label,$x,$y,$selected=$false) {Rect $x ($y+4) 23 23 $white $navy;if($selected){Txt '✓' ($x+1) ($y-3) 24 $green $true};Txt $label ($x+33) $y 21 $ink}
function StartPage($num,$en,$zh,$subtitle) {
    $script:bitmap=[System.Drawing.Bitmap]::new($W,$H); $script:g=[System.Drawing.Graphics]::FromImage($script:bitmap)
    $script:g.SmoothingMode=[System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $script:g.TextRenderingHint=[System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $script:g.Clear((C $bg));Rect 0 0 $W 185 $navy
    Txt "AC ACHIEVEMENT WORKBENCH   /   $Version" 56 25 20 '#b9d7e9' $true
    Txt "$num  $en" 55 65 48 $white $true;Txt $zh 58 129 29 '#e2eef5' $true
    Txt $subtitle 58 207 24 $muted
}
function Footer($en,$zh) { Rect 0 810 $W 90 '#e4edf4'; Txt $en 56 825 23 $ink $true; Txt $zh 58 861 20 $muted }
function SavePage($name) {$path=Join-Path $Root $name;$script:g.Dispose();$script:bitmap.Save($path,[System.Drawing.Imaging.ImageFormat]::Png);$script:bitmap.Dispose();Write-Output $path}
function Tile($x,$y,$title,$zh,$en,$desc,$label) {
    Rect $x $y 710 235 $white $border; Rect ($x+23) ($y+25) 94 79 $navy
    Txt $label ($x+31) ($y+45) 24 $white $true;Txt $title ($x+145) ($y+25) 31 $ink $true
    Txt $zh ($x+147) ($y+71) 22 $muted;Line ($x+25) ($y+121) ($x+685) ($y+121)
    Txt $en ($x+25) ($y+145) 24 $ink;Txt $desc ($x+25) ($y+186) 20 $muted
}

StartPage '01' 'Choose a Windows package' '选择适合你的发行格式' "Download only from the project's official Releases page."
Tile 58 255 'Standalone EXE' '单文件直接运行' 'No installation or Python needed.' '解压不是必需的，直接双击 EXE。' 'EXE'
Tile 832 255 'MSI installer' 'Windows 安装版' 'Per-user installation and uninstall.' '适合日常固定使用，提供卸载入口。' 'MSI'
Tile 58 515 'Portable ZIP' '便携压缩包' 'Extract to a folder, then run the EXE.' '包含程序和使用文档，无需 Python。' 'ZIP'
Tile 832 515 'Source ZIP' 'Python 源码' 'For developers; Python 3.12 required.' '适合检查代码、开发与自定义。' 'PY'
Footer 'Verify SHA256SUMS.txt before running. The beta is unsigned.' '运行前核对 SHA-256；当前为未签名测试版，请勿关闭安全软件。'
SavePage '01-download.png'

StartPage '02' 'Find games and local caches' '自动发现游戏与本地成就缓存' 'The first scan is read-only. Select a title and inspect its candidate cache.'
Rect 58 255 1484 520 $white $border;Rect 58 255 1484 70 '#e5edf3';Txt 'AC Achievement Workbench' 82 273 30 $ink $true;Button 'Rescan' 1390 266 125 $true
Rect 82 345 320 395 '#f8fafc' $border;Txt 'Game catalog' 98 361 25 $ink $true;Txt '选择游戏' 98 396 19 $muted
Rect 98 441 288 58 $blue;Txt "Assassin's Creed Valhalla" 110 457 19 $ink $true;Txt 'Installed' 116 510 19 $green
Txt 'Other titles …' 113 565 21 $muted;Txt 'Installed / Cache / Saves' 98 690 17 $muted
Txt 'Selected title' 435 350 30 $ink $true;Txt 'Cache' 436 412 24 $ink;Rect 518 404 530 45 '#f4f7fa' $border;Txt 'example.spool  (illustration)' 534 415 20 $muted
Button 'Select .spool' 1060 404 202;Button 'Save folders' 1275 404 240
Line 438 477 1511 477;Txt '1. Rescan: locate installed games and caches.' 438 502 25 $ink $true;Txt '重新扫描：识别本地游戏、缓存和存档目录。' 438 541 21 $muted
Txt '2. Select the title and its cache; choose a .spool manually if needed.' 438 594 23 $ink $true;Txt '选择游戏与候选缓存；必要时手动选择 .spool 文件。' 438 630 21 $muted
Txt '3. Save folders only displays ordinary saves.' 438 685 23 $ink $true;Txt '查看存档只显示普通存档位置，不会修改它们。' 438 721 20 $muted
Footer 'Read-only discovery does not modify files. The cache path shown is illustrative.' '首次扫描不写入任何文件；图中的缓存名称仅用于示意。'
SavePage '02-discover.png'

StartPage '03' 'Inspect records and plan timestamps' '核对成就记录，再设置本地时间' 'Example data only. Steam identifiers do not prove Ubisoft ID mappings.'
Rect 58 255 1484 520 $white $border;Rect 80 275 1440 50 '#e5edf3';Txt 'Candidate ID' 95 288 20 $ink $true;Txt 'Achievement' 315 288 20 $ink $true;Txt 'Local status' 748 288 20 $ink $true;Txt 'Time / plan' 1070 288 20 $ink $true
Rect 80 325 1440 49 '#e4f0fa';Txt '101' 95 337 22 $ink;Txt 'Example record A' 315 337 22 $ink;Txt 'Missing' 748 337 22 $ink;Txt '—' 1070 337 22 $muted
Rect 80 375 1440 49 '#f8fafc';Txt '102' 95 387 22 $ink;Txt 'Example record B' 315 387 22 $ink;Txt 'Recorded' 748 387 22 $green;Txt 'Existing local time' 1070 387 22 $muted
Check 'I have verified candidate Ubi IDs' 90 447 $true;Txt 'Only confirm after you have verified the actual candidate mapping.' 90 483 21 $orange $true;Txt '只有在确实核对映射后才能选择此项。' 90 516 20 $muted
Line 90 551 1510 551;Txt 'Local time' 90 576 20 $ink;Rect 230 566 345 45 '#f4f7fa' $border;Txt '2025-01-01 12:00:00' 242 577 21 $ink
Txt 'Interval (s)' 605 576 20 $ink;Rect 739 566 125 45 '#f4f7fa' $border;Txt '0' 755 577 22 $ink;Button 'Add to plan' 892 566 190 $true;Button 'Clear plan' 1095 566 160
Txt 'Select records → enter the local time and interval → Add to plan.' 90 637 25 $ink $true;Txt '选择记录 → 输入本地时间与间隔秒数 → 加入计划。' 90 678 22 $muted
Txt 'This is a local plan, not a confirmed server achievement.' 90 726 22 $orange $true
Footer 'Unknown or unmapped records must not be assumed to match. Preview before export.' '不应把未知候选编号视为已验证映射；先预览计划，再导出。'
SavePage '03-plan.png'

StartPage '04' 'Preview, export and back up' '预览、导出和备份' 'Use the non-destructive export path before considering any local write.'
Rect 58 255 1484 470 $white $border
Button 'Import / correct ID map' 82 278 365;Button 'Back up & apply to cache' 777 278 363;Button 'Preview & export copy' 1152 278 366 $true
Line 1336 325 1336 382 $navy 4;Line 230 382 1336 382 $navy 4;Line 230 382 230 417 $navy 4;Line 800 382 800 417 $navy 4;Line 1336 382 1336 417 $navy 4
foreach($card in @(@(82,'Exported copy','独立导出副本','Original cache is not changed.'),@(617,'Original backup','原始文件备份','Keep it before any local apply.'),@(1152,'SHA-256 manifest','校验清单','Check the exported file integrity.'))){
    $x=$card[0];Rect $x 420 366 222 '#f5f9fc' $border;Txt $card[1] ($x+17) 444 25 $ink $true;Txt $card[2] ($x+17) 485 22 $muted;Line ($x+17) 530 ($x+349) 530;Txt $card[3] ($x+17) 552 17 $ink
}
Txt 'Direct apply requires explicit confirmation and stale-file checks.' 83 669 24 $orange $true;Txt '直接写入必须再次确认，且原缓存不能已被改变。' 84 752 22 $muted
Footer 'A backup protects local files only. Server-side synchronization is not guaranteed.' '备份只能恢复本地文件；无法保证 Steam / Ubisoft 服务器同步结果。'
SavePage '04-export.png'
