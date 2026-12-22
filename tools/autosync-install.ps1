<#
.SYNOPSIS
  Versora AutoSync: installs the background helper that sorts and names your USB files BY ITSELF.

.DESCRIPTION
  After this runs once, every time you are logged in to Windows the helper watches for a Ventoy USB.
  When you copy ISOs into ISO\ or tools into Tools\ it waits until the copy is finished, moves the files into
  Linux / Windows / Live OS / Applications ..., writes the clean menu names and updates the drive stats.
  No window, no admin rights. It starts at every logon (Startup folder) and starts now too.

  Needs Python 3 on this PC (https://www.python.org/downloads/ - tick "Add python.exe to PATH").
  Remove it again with autosync-uninstall.ps1.
#>
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$src = Join-Path $here 'versora.py'
if (-not (Test-Path -LiteralPath $src)) { throw "versora.py not found next to this script ($here)." }

# --- find a real Python (the Microsoft Store 'python.exe' stub does not count)
function Find-Python {
    $cands = @()
    foreach ($n in 'python', 'python3') {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        if ($c) { $cands += $c.Source }
    }
    $py = Get-Command 'py' -ErrorAction SilentlyContinue
    foreach ($exe in $cands) {
        try {
            $out = & $exe -c "import sys;print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $out -and (Test-Path -LiteralPath ($out | Select-Object -First 1))) { return ($out | Select-Object -First 1) }
        } catch { }
    }
    if ($py) {
        try {
            $out = & $py.Source -3 -c "import sys;print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $out) { return ($out | Select-Object -First 1) }
        } catch { }
    }
    return $null
}
$python = Find-Python
if (-not $python) {
    Write-Host "Python 3 was not found." -ForegroundColor Red
    Write-Host "Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again."
    exit 1
}
$pythonw = Join-Path (Split-Path -Parent $python) 'pythonw.exe'
if (-not (Test-Path -LiteralPath $pythonw)) { $pythonw = $python }

# --- keep a copy on this PC, so it works even when the USB is unplugged or has another drive letter
$dest = Join-Path $env:LOCALAPPDATA 'Versora'
New-Item -ItemType Directory -Force -Path $dest | Out-Null

# stop an older copy first
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -and $_.CommandLine -like '*versora.py*' -and $_.CommandLine -like '* watch*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Copy-Item -LiteralPath $src -Destination (Join-Path $dest 'versora.py') -Force
$script = Join-Path $dest 'versora.py'

# --- start at every logon
$startup = [Environment]::GetFolderPath('Startup')
$lnk = Join-Path $startup 'Versora AutoSync.lnk'
$sh = New-Object -ComObject WScript.Shell
$s = $sh.CreateShortcut($lnk)
$s.TargetPath = $pythonw
$s.Arguments = '"' + $script + '" watch'
$s.WorkingDirectory = $dest
$s.WindowStyle = 7
$s.Description = 'Versora AutoSync: sorts and names the files on your Ventoy USB'
$s.Save()

# --- and start it right now
Start-Process -FilePath $pythonw -ArgumentList ('"' + $script + '" watch') -WorkingDirectory $dest -WindowStyle Hidden

Write-Host ""
Write-Host "Versora AutoSync is ON." -ForegroundColor Green
Write-Host "  Python : $python"
Write-Host "  Program: $script"
Write-Host "  Starts : at every logon ($lnk)"
Write-Host "  Log    : $(Join-Path $env:USERPROFILE '.versora-watch.log')"
Write-Host ""
Write-Host "Now copy ISOs into ISO\ and tools into Tools\ on the USB. Wait about a minute after the copy ends;"
Write-Host "the files are sorted and named by themselves. Turn it off: autosync-uninstall.ps1"
