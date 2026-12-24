param([string]$Version = 'v0.3.0-beta')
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



# Version-specific operation diagrams, no private account or actual app screenshots.
StartPage '01' 'Download and open v0.3.0 beta' '第 1 步 · 下载并运行新版' 'GitHub Releases → v0.3.0-beta → Assets. Download the Windows x64 standalone EXE.'
Rect 58 255 1484 520 $white $border
Txt 'Assets' 82 278 28 $ink $true;Line 82 325 1516 325
Rect 82 348 1436 70 $blue $navy;Txt 'AC-Achievement-Workbench-v0.3.0-windows-x64.exe' 102 365 27 $ink $true
Txt 'Download, verify SHA256SUMS.txt, and double-click the EXE.' 102 450 26 $ink $true
Txt '下载、核对 SHA256SUMS.txt 后双击运行，不需要 Python。' 102 491 23 $muted
Txt 'MSI: installer / 安装版     Portable ZIP: extract first / 先解压' 102 568 24 $muted
Txt 'Source ZIP is for developers, not the runnable Windows application.' 102 623 23 $muted
Footer 'No need to download Valhalla itself to open the new mode.' '仅运行工作台不需要下载英灵殿；Beta 未签名，遇到安全警示须核实。'
SavePage '01-download.png'

StartPage '02' 'Select the game and open Steam mode' '第 2 步 · 选择游戏并进入免安装模式' 'Select the title even when the local game installation is absent.'
Rect 58 255 1484 520 $white $border
Rect 82 280 370 470 '#f8fafc' $border
Txt 'Game catalog / 系列游戏' 98 300 24 $ink $true
Rect 98 365 335 70 $blue $navy;Txt "Assassin's Creed Valhalla" 110 375 21 $ink $true;Txt 'Not installed / 未安装' 110 410 19 $orange
Txt '① Select Valhalla / 选择英灵殿' 98 510 21 $ink $true
Rect 476 280 1040 470 '#ffffff' $border
Txt "Assassin's Creed Valhalla  |  App 2208920" 500 303 28 $ink $true
Txt 'The existing spool tools remain available in the main window.' 500 361 23 $muted
Button 'Import Steam schema' 500 430 260;Button 'Official achievements' 777 430 268;Button 'Steam mode (no install)' 1063 430 427 $true
Txt '② Click Steam mode (no install) / 免安装 Steam 模式' 500 506 27 $ink $true
Txt 'A separate dialog opens; no Ubisoft launch, no achievement changes.' 500 562 23 $muted
Txt '打开独立窗口，默认只读本机定义，不启动游戏或写入成就。' 500 602 22 $muted
Footer 'The game may remain uninstalled. The Steam client must be installed.' '游戏可以不安装，但 Steam 客户端仍需要安装并正常登录。'
SavePage '02-mode.png'

StartPage '03' 'Confirm account and read Steam status' '第 3 步 · 核对账号并读取真实成就' 'A compatible Valve-signed Steamworks DLL is located locally; it is not distributed.'
Rect 58 255 1484 520 $white $border
Txt 'Steam account (SteamID64) / Steam 登录账号' 86 280 25 $ink $true
Rect 86 330 685 58 '#f0f5f8' $border;Txt '7656…0000 (illustrative / 示例)' 106 343 25 $ink;Txt '▼' 728 342 24 $muted
Rect 813 330 700 58 '#e8f3ec' $border;Txt 'Valve-signed Steamworks runtime found' 833 345 23 $green $true
Txt '① Select the active account; the tool verifies the actual account and ownership.' 86 429 25 $ink $true
Txt '若发现多个历史登录账号，必须手动选中当前使用的正确 SteamID。' 86 471 22 $muted
Button 'Read Steam achievements' 86 537 410 $true;Button 'Choose runtime' 516 537 225;Button 'Open Steam achievement page' 761 537 430
Txt '② Read → confirm the short session. It may briefly show the game as running.' 86 615 24 $ink $true
Txt '点击读取，确认短时 Steamworks 会话；可能出现正在游玩状态或少量时长。' 86 654 22 $muted
Footer 'No account password, login cookie, or Ubisoft token is requested.' '不收集账号密码、登录 Cookie 或 Ubisoft 令牌。'
SavePage '03-read.png'

StartPage '04' 'Check permissions before any write' '第 4 步 · 检查成就权限' 'The two new Valhalla achievements are protected in the inspected Steam schema.'
Rect 58 255 1484 520 $white $border
Rect 86 290 1420 60 '#e5edf3'
Txt 'Steam API name' 104 305 22 $ink $true;Txt 'Permission / 权限' 630 305 22 $ink $true;Txt 'Steam status / 状态' 1125 305 22 $ink $true
Rect 86 350 1420 72 '#fdf1e4' $border;Txt 'ACValhalla_Ach_93' 104 372 25 $ink $true;Txt 'Server-protected (2)' 630 372 24 $orange $true;Txt 'Not read (example)' 1125 372 22 $muted
Rect 86 422 1420 72 '#fdf1e4' $border;Txt 'ACValhalla_Ach_94' 104 444 25 $ink $true;Txt 'Server-protected (2)' 630 444 24 $orange $true;Txt 'Not read (example)' 1125 444 22 $muted
Txt 'Permission 0: client-writable (if Steam accepts the operation)' 104 534 25 $green $true
Txt 'Nonzero or unknown: blocked; use the official game/service if available.' 104 582 25 $orange $true
Txt '写入权限为 0 才能尝试客户端提交；受保护或未知权限禁止写入。' 104 633 22 $muted
Footer 'A Steam session alone cannot unlock server-protected achievements.' '此处显示真实的权限类型；解锁状态为示意，未对真实账号执行提交。'
SavePage '04-permissions.png'

StartPage '05' 'Submit only a verified client-writable record' '第 5 步 · 仅提交经核对的客户端可写成就' 'Illustration for other supported titles, not a working Valhalla server bypass.'
Rect 58 255 1484 520 $white $border
Rect 86 280 1420 65 '#e5edf3';Txt 'Steam API name' 105 300 23 $ink $true;Txt 'Permission' 635 300 23 $ink $true;Txt 'Steam status' 1100 300 23 $ink $true
Rect 86 345 1420 70 $blue $border;Txt 'EXAMPLE_CLIENT_WRITABLE' 105 365 25 $ink $true;Txt 'Client-writable (0)' 635 365 25 $green $true;Txt 'Locked' 1100 365 25 $ink
Button 'Submit selected client-writable achievements' 86 460 652 $true
Txt 'Review exact account and selected record, then confirm.' 765 470 23 $ink $true
Rect 86 545 1420 148 '#edf5f0' $border
Txt 'Success requires Steam StoreStats acknowledgment AND a fresh read.' 106 568 26 $green $true
Txt 'Afterward open the Steam achievement page and independently check the result.' 106 613 23 $ink
Txt '收到提交回执并重新读取确认后，仍需在 Steam 个人成就页核实。' 106 654 21 $muted
Footer 'Steam chooses its own timestamp. Ubisoft synchronization is unverified.' 'Steam 决定线上时间；不支持批量回填历史时间，也未验证 Ubisoft 同步。'
SavePage '05-submit.png'
