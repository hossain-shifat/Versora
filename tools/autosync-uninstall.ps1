<#
.SYNOPSIS
  Turns Versora AutoSync off: stops the helper and removes it from Windows startup.
  Add -RemoveFiles to delete the program copy in %LOCALAPPDATA%\Versora and the log too.
#>
param([switch]$RemoveFiles)
$ErrorActionPreference = 'Stop'
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -and $_.CommandLine -like '*versora.py*' -and $_.CommandLine -like '* watch*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
$lnk = Join-Path ([Environment]::GetFolderPath('Startup')) 'Versora AutoSync.lnk'
if (Test-Path -LiteralPath $lnk) { Remove-Item -LiteralPath $lnk -Force }
if ($RemoveFiles) {
    Remove-Item -LiteralPath (Join-Path $env:LOCALAPPDATA 'Versora') -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath (Join-Path $env:USERPROFILE '.versora-watch.log*') -Force -ErrorAction SilentlyContinue
}
Write-Host "Versora AutoSync is OFF." -ForegroundColor Yellow
