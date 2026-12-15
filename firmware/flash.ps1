[CmdletBinding()]
param(
    [ValidateSet("reference","build","release")][string]$Kind,
    [string]$SerialNumber, [string]$Programmer, [string]$Sha256,
    [switch]$CheckOnly, [switch]$CompareOnly, [switch]$Offline
)
$ErrorActionPreference = "Stop"
$base = $PSScriptRoot
$kit = Split-Path -Parent $base
$console = Join-Path $kit 'tools/console.ps1'
if ((Test-Path -LiteralPath $console) -and (Test-Path -LiteralPath (Join-Path $kit 'tools/runtime-win64.zip'))) {
    & $console -CheckOnly
    $python = Join-Path $kit 'tools/runtime/python.exe'
} else {
    $python = (Get-Command python.exe -ErrorAction Stop).Source
}
$argv = @((Join-Path $base 'program.py'))
if ($Kind) { $argv += @('--kind',$Kind) }
if ($Programmer) { $argv += @('--programmer',$Programmer) }
if ($SerialNumber) { $argv += @('--serial',$SerialNumber) }
if ($Sha256) { $argv += @('--sha256',$Sha256) }
if ($Offline) { $argv += '--offline' }
if ($CompareOnly) { $argv += '--compare' }
if ($CheckOnly) { $argv += '--check' }
& $python @argv
if ($LASTEXITCODE -ne 0) { throw "No successful operation. See message above. Exit $LASTEXITCODE." }
