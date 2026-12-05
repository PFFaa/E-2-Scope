[CmdletBinding()]
param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$kit = Split-Path -Parent $PSScriptRoot
$archive = Join-Path $PSScriptRoot 'runtime-win64.zip'
$runtime = Join-Path $PSScriptRoot 'runtime'
$manifest = (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'runtime.sha256') -Raw).Trim()
$runtimePython = Join-Path $runtime 'python.exe'
if (-not [Environment]::Is64BitOperatingSystem) { throw 'This offline Python kit requires 64-bit Windows.' }
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $manifest) { throw 'Runtime archive hash mismatch. Extract the original kit again.' }
if (-not (Test-Path -LiteralPath (Join-Path $runtime '.ready'))) {
    $tempDir = Join-Path $PSScriptRoot ('.expand-' + [Guid]::NewGuid().ToString('N'))
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($archive, $tempDir)
    if (-not (Test-Path -LiteralPath $runtime)) { [IO.Directory]::Move($tempDir, $runtime) }
    if (-not (Test-Path -LiteralPath $runtimePython)) { throw 'Incomplete runtime folder. Extract a fresh copy of the kit.' }
    [IO.File]::WriteAllText((Join-Path $runtime '.ready'), $manifest)
}
$env:Path = $runtime + ';' + $env:Path
Set-Location -LiteralPath $kit
& $runtimePython -c "import sys,numpy,serial; print('E2-Scope ready: Python',sys.version.split()[0], '| numpy',numpy.__version__,'| pyserial',serial.__version__)"
if ($LASTEXITCODE -ne 0) { throw 'Offline runtime self-check failed.' }
& $runtimePython 'firmware/verify_image.py'
if ($LASTEXITCODE -ne 0) { throw 'Firmware image check failed.' }
if (-not $CheckOnly) { Write-Host 'This window is at the kit root. Follow the commands printed on your current manual page.' }
