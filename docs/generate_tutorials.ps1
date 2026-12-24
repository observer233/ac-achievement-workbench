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


# Each page follows the single-record walkthrough. All UI and record data are
# explicitly illustrative, never copied from a real user's account.

StartPage '01' 'Download and open the Windows app' '第 1 步 · 下载并运行程序' 'Open GitHub → Releases → v0.2.0-beta → Assets; choose the executable.'
Rect 58 255 1484 520 $white $border;Txt 'Assets' 82 270 27 $ink $true;Line 82 318 1516 318
Rect 82 338 1436 75 $blue $navy;Txt 'AC-Achievement-Workbench-v0.2.0-windows-x64.exe' 100 350 27 $ink $true;Txt '← Recommended / 推荐单文件版' 1040 365 20 $navy $true
Txt 'Double-click the downloaded EXE; no Python or installation needed.' 100 425 24 $ink;Txt '下载后双击运行；不需要 Python 或安装。' 100 459 21 $muted
Line 82 503 1516 503
Txt 'Other formats / 其他格式' 100 519 24 $ink $true
Txt 'windows-x64.msi — installer   |   windows-x64-portable.zip — extract first' 100 558 22 $muted
Txt 'source.zip — developer source; not the runnable Windows app' 100 594 22 $muted
Button 'SHA256SUMS.txt' 100 658 310;Txt 'Compare the download hash before running.' 430 667 22 $ink $true
Footer 'Use the official release page. This beta is unsigned; investigate unexpected warnings.' '仅从项目发行页下载；当前未签名，遇到异常安全提示须先核实。'
SavePage '01-download.png'

StartPage '02' 'Prepare the correct game and account' '第 2 步 · 准备游戏、账号和缓存' 'Launch through Steam normally, online, and verify the target before changing anything.'
Rect 58 255 1484 505 $white $border
Rect 84 282 685 183 '#f4f7fa' $border;Txt 'STEAM  /  游戏成就页' 104 303 25 $ink $true
Txt 'Target achievement: currently locked' 104 351 27 $ink $true;Txt '记录具体名称和未解锁状态（示意）' 104 398 21 $muted
Rect 798 282 716 183 '#f4f7fa' $border;Txt 'UBISOFT CONNECT  /  育碧账号' 818 303 25 $ink $true
Txt 'Same linked account, online' 818 351 27 $green $true;Txt '核对同一绑定账号及当前成就状态' 818 398 21 $muted
Txt '①  Start the game once normally; allow the client to generate its cache.' 95 499 26 $ink $true
Txt '正常联网启动一次游戏，让客户端有机会生成成就缓存。' 95 538 22 $muted
Txt '②  Exit the game, then exit Ubisoft Connect (and Steam if needed).' 95 603 26 $ink $true
Txt '正常退出游戏和客户端，避免缓存正在被同步时修改。' 95 644 22 $muted
Footer 'Do not delete ordinary saves or create fake real-account caches.' '不要删除普通存档，也不要创建虚假的真实账号缓存。'
SavePage '02-prepare.png'

StartPage '03' 'Select the exact game and cache' '第 3 步 · 选择游戏与真实缓存' 'Example: Valhalla, Steam AppID 2208920; candidate Ubisoft game ID 7013.'
Rect 58 255 1484 525 $white $border;Rect 58 255 1484 66 '#e5edf3';Txt 'AC Achievement Workbench' 82 270 28 $ink $true;Button 'Rescan' 1388 265 126 $true
Rect 82 340 350 390 '#f8fafc' $border;Txt 'Game catalog' 98 353 25 $ink $true
Rect 98 413 318 62 $blue $navy;Txt "Assassin's Creed Valhalla" 112 426 20 $ink $true;Txt 'Installed' 112 478 20 $green
Txt '① Select the exact edition.' 98 555 21 $ink $true;Txt '选择正确版本' 98 590 20 $muted
Txt 'Cache' 457 350 23 $ink $true;Rect 545 340 680 45 '#f4f7fa' $border;Txt '…\spool\<account-folder>\7013.spool' 556 351 21 $ink;Button 'Select .spool' 1238 340 276
Txt '②  Select the real candidate cache, not the normal save folder.' 458 414 24 $ink $true
Txt '默认扫描目录 / Default search location:' 458 455 20 $muted
Rect 458 493 1056 58 '#edf4f9' $border;Txt '%LOCALAPPDATA%\Ubisoft Game Launcher\spool\<account-folder>\7013.spool' 471 509 20 $ink
Txt '③  Expected: “Parsed … cache records” and the achievement table.' 457 583 24 $ink $true
Txt '状态栏出现成功解析记录，且可见成就表。' 458 624 20 $muted
Txt 'No valid cache? Launch the real game online, exit and rescan.' 458 684 22 $orange $true
Footer '7013 is a candidate game-cache ID, not an individual achievement ID.' '7013 是英灵殿 Steam 候选游戏缓存编号，不是单项成就编号。'
SavePage '03-discover.png'

StartPage '04' 'Select one missing record' '第 4 步 · 选择并核对一条成就' 'Synthetic example only. Never infer Ubisoft IDs from a Steam suffix alone.'
Rect 58 255 1484 520 $white $border
Rect 82 278 477 43 '#f4f7fa' $border;Txt 'ACValhalla_Ach_2' 94 287 22 $ink;Check 'Missing only' 581 286 $true;Button 'Select all missing' 812 278 245
Button 'Import Steam schema' 82 343 302;Button 'Official achievements' 405 343 295;Button 'Import / correct ID map' 720 343 350
Rect 82 411 1434 51 '#e5edf3';Txt 'Candidate ID' 95 423 20 $ink $true;Txt 'Achievement' 305 423 20 $ink $true;Txt 'Local state' 690 423 20 $ink $true;Txt 'Time / planned' 900 423 20 $ink $true;Txt 'Steam API name' 1190 423 20 $ink $true
Rect 82 462 1434 60 $blue $navy;Txt '2' 95 479 24 $ink $true;Txt 'Example record B' 305 479 22 $ink;Txt 'Missing' 690 479 22 $orange;Txt '—' 900 479 23 $muted;Txt 'ACValhalla_Ach_2' 1190 479 20 $ink
Txt '① Search and select a single missing row. Verify its exact mapping.' 98 558 25 $ink $true
Txt '搜索并只选一项未记录成就；核对其真实 Ubisoft 编号。' 98 595 21 $muted
Txt '② If the name is unclear: import the local schema or open the official page.' 98 646 23 $ink $true
Txt '内部名不清楚：导入本机 schema 或查看官方成就页。' 98 682 20 $muted
Footer 'The sample “ACValhalla_Ach_2 → 2” is not a verified online mapping. Stop if unknown.' '示例编号并非已验证的线上映射；无法核实具体编号时不要写入。'
SavePage '04-select.png'

StartPage '05' 'Enter a time and add the plan' '第 5 步 · 输入本地时间与加入计划' 'One record selected; use a valid past local time, with interval 0.'
Rect 58 255 1484 505 $white $border
Txt 'Local time' 86 282 23 $ink $true;Rect 224 272 385 48 '#f4f7fa' $border;Txt '2025-06-15 20:00:00' 239 284 24 $ink
Txt 'Interval (s)' 636 282 23 $ink $true;Rect 777 272 125 48 '#f4f7fa' $border;Txt '0' 795 284 25 $ink
Button 'Add to plan' 935 272 215 $true;Button 'Clear plan' 1165 272 190
Check 'Allow rewriting existing local times' 86 344 $false
Txt '① Click Add to plan / 加入计划' 86 402 26 $navy $true
Rect 82 451 1436 50 '#e5edf3';Txt 'Candidate ID' 96 463 20 $ink $true;Txt 'Achievement' 300 463 20 $ink $true;Txt 'Local state' 788 463 20 $ink $true;Txt 'Time / planned' 1070 463 20 $ink $true
Rect 82 501 1436 58 $blue;Txt '2' 96 517 24 $navy $true;Txt 'Example record B' 300 517 23 $navy;Txt 'Planned' 788 517 24 $navy $true;Txt '2025-06-15 20:00:00' 1070 517 23 $navy
Rect 82 594 1436 120 '#eef6f2' $border;Txt 'Previewed 1 planned entries. Original cache unchanged.' 102 616 27 $green $true
Txt '② 看到「待写入」和预定时间，这一步还没有修改原缓存。' 102 663 22 $muted
Footer 'Add to plan ≠ local write ≠ Steam unlock.' '加入计划 ≠ 写入本地缓存 ≠ Steam 账号成就已解锁。'
SavePage '05-plan.png'

StartPage '06' 'Preview and check the export' '第 6 步 · 预览并确认备份与导出' 'Only check the mapping confirmation after verifying the actual Ubisoft ID.'
Rect 58 255 1484 502 $white $border
Check 'I have verified candidate Ubi IDs' 86 277 $true;Button 'Preview & export copy' 1145 265 365 $true
Rect 86 342 700 240 '#f4f7fa' $border;Txt 'Confirmation / 确认操作' 101 357 27 $ink $true
Txt "Assassin's Creed Valhalla (synthetic example)" 101 399 23 $ink
Txt 'Original: 12 bytes; output: 24 bytes; 1 planned entries.' 101 440 19 $ink
Txt '#2: 2025-06-15 20:00:00' 101 477 23 $navy $true
Button 'Yes / 确认' 548 520 210 $true
Rect 820 342 694 240 '#f4f7fa' $border;Txt 'exports\7013_…\  (example)' 836 357 26 $ink $true
Txt 'original.spool.bak    — original backup' 837 402 22 $ink
Txt '7013.spool                 — separate patched copy' 837 448 22 $ink
Txt 'manifest.json            — hashes and plan' 837 494 22 $ink
Txt '① Check the one-record summary, then keep all three files.' 86 622 25 $ink $true
Txt '核对编号和时间，确认后保留原备份、修改副本及校验清单。' 86 660 21 $muted
Footer 'Preview & export copy leaves the real cache unchanged.' '预览并导出副本不会修改原缓存或账号；不要随意覆盖其他文件。'
SavePage '06-export.png'

StartPage '07' 'Back up and apply the local cache' '第 7 步 · 备份并写入选中缓存' 'Make sure the game and launcher are closed; use the same verified Steam candidate cache.'
Rect 58 255 1484 525 $white $border
Button 'Import / correct ID map' 82 279 344;Button 'Back up & apply to cache' 730 279 420 $true;Button 'Preview & export copy' 1163 279 350
Txt '①  Click Back up & apply to cache (not Preview & export copy).' 84 353 25 $ink $true
Txt '复核第二次确认弹窗：游戏、目标编号、时间和计划 1 项。' 84 392 21 $muted
Rect 84 445 1431 114 '#e9f6ee' '#bcdcc8';Txt 'Local cache written and checked.' 101 460 29 $green $true
Txt 'Backup: exports\…  |  Server synchronization is unverified.' 102 507 22 $ink
Rect 84 584 1431 45 '#e5edf3';Txt 'Candidate ID' 96 595 20 $ink $true;Txt 'Achievement' 310 595 20 $ink $true;Txt 'Local state' 794 595 20 $ink $true;Txt 'Time / planned' 1068 595 20 $ink $true
Rect 84 629 1431 55 '#eaf5ee';Txt '2' 96 644 24 $green $true;Txt 'Example record B' 310 644 22 $ink;Txt 'Recorded' 794 644 23 $green $true;Txt '2025-06-15 20:00:00' 1068 644 23 $ink
Txt '② Success here means local record + readback, not a server unlock.' 84 720 22 $orange $true
Footer 'If the source changed or direct apply is disallowed, stop and rescan; do not bypass.' '原文件已改变或不允许直接写入时，请停止、重新扫描并核对；不要绕过保护。'
SavePage '07-write.png'

StartPage '08' 'Verify the actual online outcome' '第 8 步 · 检查 Steam 账号是否真的解锁' 'Close the tool. Launch the same game normally online, allow ordinary sync, exit and refresh.'
Rect 58 255 1484 495 $white $border
Rect 82 278 684 204 '#eef6f2' '#bcdcc8';Txt 'LOCAL CACHE  /  本地记录' 103 299 25 $green $true
Txt 'Recorded + intended local time' 103 348 26 $ink $true;Txt '本地写入和回读通过' 103 394 22 $muted
Rect 795 278 720 204 '#f4f7fa' $border;Txt 'STEAM ACCOUNT  /  在线成就页' 814 299 25 $navy $true
Txt 'Check the same previously locked achievement' 814 348 23 $ink $true;Txt '核对同一成就是否显示已解锁及时间' 814 394 21 $muted
Rect 82 510 1433 87 '#eaf5ee' '#bcdcc8';Txt 'IF STEAM SHOWS UNLOCKED: observed online success.' 100 526 25 $green $true;Txt '如果 Steam 实际显示已解锁，才算 Steam 成功。' 100 562 20 $ink
Rect 82 610 1433 87 '#fff5e6' '#e9d5b9';Txt 'IF STEAM REMAINS LOCKED: local change only. Stop repeated writes.' 100 626 25 $orange $true;Txt '如果 Steam 仍未解锁，仅本地成功；不要反复覆盖缓存。' 100 662 20 $ink
Footer 'Online sync and server unlock time are not guaranteed. Keep the original backup.' '服务器是否同步及时间显示都不能保证；请保留原文件备份。'
SavePage '08-verify.png'
