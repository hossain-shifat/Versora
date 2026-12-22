<#
.SYNOPSIS
  Versora repo cleanup: removes files the release does not use. Safe by default: it only SHOWS what it would delete.

.DESCRIPTION
  Removes (only when nothing that is kept refers to it):
    1. old per-resolution theme folders  ventoy\themes\versora-<theme>-<W>x<H>
    2. old per-resolution configs        single-theme\<theme>\ventoy-<W>x<H>.json, ventoy-fixed-*.json,
                                         ventoy-auto-size.json, ventoy-max.json (only if they point at the old folders)
    3. unused fonts                      ventoy\themes\fonts\*.pf2 that no kept theme.txt uses
    4. junk                              __pycache__, *.pyc, *.bak, Thumbs.db, .DS_Store, desktop.ini, *.pf2.tmp
    5. with -IncludeStray                stray ventoy\themes\background.png, main-box.png and *.grubstudio.json
  Never touches: the six themes in their 4 UI scales (standard, compact, large, xlarge), assets, build, .git, your USB.

.EXAMPLE
  pwsh -ExecutionPolicy Bypass -File tools\cleanup.ps1             # preview only
  pwsh -ExecutionPolicy Bypass -File tools\cleanup.ps1 -Apply      # really delete
  powershell -ExecutionPolicy Bypass -File tools\cleanup.ps1 -Apply -IncludeStray

  Undo: git checkout .   (the repo is in git, so a delete can always be restored)
#>
param(
    [string]$Root = (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)),
    [switch]$Apply,
    [switch]$IncludeStray,
    [switch]$Force
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath $Root).Path
$themes = Join-Path $Root 'ventoy\themes'
if (-not (Test-Path -LiteralPath $themes)) { throw "ventoy\themes not found in $Root - run this from the Versora repository." }

$names = 'fusion', 'midnight', 'graphite', 'verdant', 'clay', 'liquid'
$scales = '', '-compact', '-large', '-xlarge'
$todo = New-Object System.Collections.Generic.List[object]     # @{Path; Why; Size}

function Get-Size([string]$p) {
    if (Test-Path -LiteralPath $p -PathType Container) {
        $m = Get-ChildItem -LiteralPath $p -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
        if ($m.Sum) { return [long]$m.Sum } else { return 0 }
    }
    return [long](Get-Item -LiteralPath $p -Force).Length
}
function Add-Item([string]$p, [string]$why) { $todo.Add([pscustomobject]@{ Path = $p; Why = $why; Size = (Get-Size $p) }) }

# ---- safety: the 24 folders the release needs must exist
$keep = @()
$missing = @()
foreach ($n in $names) { foreach ($s in $scales) {
    $d = Join-Path $themes "versora-$n$s"
    if (Test-Path -LiteralPath (Join-Path $d 'theme.txt')) { $keep += $d } else { $missing += $d }
} }
if ($missing.Count -gt 0 -and -not $Force) {
    Write-Host "STOP: these needed theme folders are missing, nothing was changed:" -ForegroundColor Red
    $missing | ForEach-Object { Write-Host "  $_" }
    exit 1
}

# ---- 1. per-resolution theme folders (+ check that nothing kept points at them)
$old = @(Get-ChildItem -LiteralPath $themes -Directory | Where-Object { $_.Name -match '^versora-[a-z]+-\d{3,4}x\d{3,4}$' })
$keptJson = @()
$keptJson += Get-ChildItem -LiteralPath (Join-Path $Root 'ventoy') -Filter '*.json' -File -ErrorAction SilentlyContinue
$keptJson += Get-ChildItem -LiteralPath (Join-Path $Root 'configs') -Filter '*.json' -File -ErrorAction SilentlyContinue
$st = Join-Path $Root 'single-theme'
if (Test-Path -LiteralPath $st) {
    $keptJson += Get-ChildItem -LiteralPath $st -Recurse -Filter '*.json' -File | Where-Object { $_.Name -notmatch '^ventoy-(\d{3,4}x\d{3,4}|fixed-.*|auto-size|max)\.json$' }
}
$blocked = @()
foreach ($f in $keptJson) {
    $txt = Get-Content -LiteralPath $f.FullName -Raw -ErrorAction SilentlyContinue
    if ($txt -match 'versora-[a-z]+-\d{3,4}x\d{3,4}') { $blocked += $f.FullName }
}
if ($blocked.Count -gt 0 -and -not $Force) {
    Write-Host "NOT removing per-resolution folders: these kept files still point at them (fix them or use -Force):" -ForegroundColor Yellow
    $blocked | ForEach-Object { Write-Host "  $_" }
} else {
    foreach ($d in $old) { Add-Item $d.FullName 'old per-resolution theme folder' }
}

# ---- 2. per-resolution configs
if (Test-Path -LiteralPath $st) {
    Get-ChildItem -LiteralPath $st -Recurse -File -Filter 'ventoy-*.json' |
        Where-Object { $_.Name -match '^ventoy-(\d{3,4}x\d{3,4}|fixed-.*|auto-size|max)\.json$' } | ForEach-Object {
            $txt = Get-Content -LiteralPath $_.FullName -Raw
            if ($txt -match 'versora-[a-z]+-\d{3,4}x\d{3,4}' -or $txt -match 'resolution_fit') {
                Add-Item $_.FullName 'old per-resolution config'
            } else {
                Write-Host "kept (does not look like the old format): $($_.FullName)" -ForegroundColor DarkGray
            }
        }
}

# ---- 3. unused fonts (only when the kept themes clearly name their fonts)
$used = @{}
foreach ($d in $keep) {
    $t = Join-Path $d 'theme.txt'
    if (-not (Test-Path -LiteralPath $t)) { continue }
    foreach ($m in [regex]::Matches((Get-Content -LiteralPath $t -Raw), '"(VS\w+) \w+ (\d+)"')) {
        $used["$($m.Groups[1].Value)-$($m.Groups[2].Value).pf2".ToLower()] = $true
    }
}
$fdir = Join-Path $themes 'fonts'
if ((Test-Path -LiteralPath $fdir) -and $used.Count -ge 100) {
    Get-ChildItem -LiteralPath $fdir -Filter '*.pf2' -File | Where-Object { -not $used.ContainsKey($_.Name.ToLower()) } |
        ForEach-Object { Add-Item $_.FullName 'font no kept theme uses' }
} elseif (Test-Path -LiteralPath $fdir) {
    Write-Host "fonts: skipped (only $($used.Count) font references found, expected 100+; not safe to judge)" -ForegroundColor Yellow
}

# ---- 4. junk
Get-ChildItem -LiteralPath $Root -Recurse -Force -ErrorAction SilentlyContinue | Where-Object {
    $_.FullName -notmatch '[\\/]\.git([\\/]|$)' -and (
        ($_.PSIsContainer -and $_.Name -eq '__pycache__') -or
        (-not $_.PSIsContainer -and $_.Name -match '^(Thumbs\.db|\.DS_Store|desktop\.ini)$|\.(pyc|bak)$|\.pf2\.tmp$'))
} | ForEach-Object { if ($_.FullName -notmatch '__pycache__[\\/].+') { Add-Item $_.FullName 'junk' } }

# ---- 5. stray files at the top of ventoy\themes
if ($IncludeStray) {
    foreach ($f in 'background.png', 'main-box.png') {
        $p = Join-Path $themes $f
        if (Test-Path -LiteralPath $p) { Add-Item $p 'stray file (not inside a theme)' }
    }
    Get-ChildItem -LiteralPath $themes -File -Filter '*.grubstudio.json' | ForEach-Object { Add-Item $_.FullName 'GRUB Theme Studio project file' }
}

# ---- report
$total = ($todo | Measure-Object -Property Size -Sum).Sum
if (-not $total) { $total = 0 }
if ($todo.Count -eq 0) { Write-Host "Nothing to clean. The repository is already tidy." -ForegroundColor Green; exit 0 }
$todo | Group-Object Why | ForEach-Object {
    $mb = [math]::Round((($_.Group | Measure-Object -Property Size -Sum).Sum) / 1MB, 1)
    Write-Host ("{0,5} x {1}   ({2} MB)" -f $_.Count, $_.Name, $mb)
}
Write-Host ("Total: {0} items, {1} MB" -f $todo.Count, [math]::Round($total / 1MB, 1)) -ForegroundColor Cyan

if (-not $Apply) {
    Write-Host "`nPreview only, nothing deleted. Run again with -Apply to delete." -ForegroundColor Yellow
    if (-not $IncludeStray) { Write-Host "Add -IncludeStray to also remove the stray files in ventoy\themes." }
    exit 0
}
foreach ($i in $todo) {
    if (Test-Path -LiteralPath $i.Path) { Remove-Item -LiteralPath $i.Path -Recurse -Force }
}
Write-Host "Deleted. Undo with: git checkout ." -ForegroundColor Green
