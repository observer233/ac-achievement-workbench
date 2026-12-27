param([string]$Version = 'v0.3.1-beta')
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



# Illustrative diagrams; no actual user account or desktop capture.
StartPage '01' 'Refresh achievement requirements' '更新成就要求' '操作示意 / Illustration · Steam official catalog, no account or save upload.'
Rect 58 255 1484 520 $white $border
Txt '刺客信条 · 成就工作台' 90 276 33 $ink $true
Button '更新全部成就要求' 1190 276 310 $true
Line 82 342 1516 342
Rect 88 365 338 363 '#f4f7fa' $border
Txt '系列游戏（含未安装）' 103 384 24 $ink $true
Txt '刺客信条：启示录' 103 445 24 $ink
Txt '刺客信条 IV：黑旗' 103 487 24 $ink
Txt '刺客信条：英灵殿' 103 529 24 $ink
Rect 446 365 1060 363 $white $border
Txt '成就目录' 465 386 27 $ink $true
Button '在线获取 Steam 列表' 465 448 255 $true
Txt '① 更新全部作品（顶部按钮）' 760 450 25 $navy $true
Txt '② 或只更新当前选中的作品（右侧按钮）' 465 520 25 $ink
Txt '只发送 AppID 和语言；可在离线时使用已保存的目录。' 465 576 23 $muted
Txt 'Public data only; refreshed definitions are saved locally.' 465 628 23 $muted
Footer 'Refresh all works once, or refresh a selected game.' '首次使用点击更新即可获得公开成就定义；无需安装游戏。'
SavePage '01-refresh-requirements.png'
StartPage '02' 'Read Chinese requirements' '查看中文要求，保留英文名称' '操作示意 / Illustration · Example from Revelations, no personal unlock status.'
Rect 58 255 1484 520 $white $border
Txt '刺客信条：启示录' 88 279 33 $ink $true
Rect 88 350 1424 60 '#e4edf4' $border
Txt '成就名称 / Achievement title' 112 367 25 $ink $true
Txt '内部编号 / API name' 910 367 25 $ink $true
Rect 88 410 1424 64 $blue $navy
Txt 'The Early Years' 112 428 30 $ink $true
Txt 'ACRevelations_Ach_12' 910 429 25 $muted
Rect 88 474 1424 64 $white $border
Txt 'Best Served Cold' 112 492 28 $ink
Txt 'ACRevelations_Ach_13' 910 492 25 $muted
Rect 88 568 1424 145 '#eef6fb' $navy
Txt '成就要求：完成戴斯蒙德序列 1。' 112 589 32 $ink $true
Txt '点击成就后显示要求；没有官方中文名称时保留英文。' 112 643 24 $muted
Footer 'Search in Chinese, then select an achievement to read its requirement.' '免安装 Steam 模式也显示要求，写入权限另行提示。'
SavePage '02-read-requirements.png'
