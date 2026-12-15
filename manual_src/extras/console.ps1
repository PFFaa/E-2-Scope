[CmdletBinding()]
param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$kit = Split-Path -Parent $PSScriptRoot
$archive = Join-Path $PSScriptRoot 'runtime-win64.zip'
$runtime = Join-Path $PSScriptRoot 'runtime'
$manifest = (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'runtime.sha256') -Raw).Trim()
$runtimePython = Join-Path $runtime 'python.exe'
if (-not [Environment]::Is64BitOperatingSystem) { throw 'This offline Python kit requires 64-bit Windows.' }
$stream = [IO.File]::OpenRead($archive)
$sha = [Security.Cryptography.SHA256]::Create()
try {
    $actual = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '')
} finally {
    $stream.Dispose()
    $sha.Dispose()
}
if ($actual -ne $manifest) { throw 'Runtime archive hash mismatch. Extract the original kit again.' }
$stamp = Join-Path $runtime '.ready'
if (Test-Path -LiteralPath $runtime) {
    if (-not (Test-Path -LiteralPath $stamp) -or ([IO.File]::ReadAllText($stamp)).Trim() -ne $manifest -or -not (Test-Path -LiteralPath $runtimePython)) {
        throw 'Incomplete or outdated runtime directory. Please extract the original kit into a fresh folder.'
    }
} else {
    $tempDir = Join-Path $PSScriptRoot ('.expand-' + [Guid]::NewGuid().ToString('N'))
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($archive, $tempDir)
    [IO.File]::WriteAllText((Join-Path $tempDir '.ready'), $manifest)
    [IO.Directory]::Move($tempDir, $runtime)
    if (-not (Test-Path -LiteralPath $runtimePython)) { throw 'Incomplete runtime folder. Extract a fresh copy of the kit.' }
}
$env:Path = $runtime + ';' + $env:Path
Set-Location -LiteralPath $kit
& $runtimePython -c "import sys,numpy,serial; print('E2-Scope ready: Python',sys.version.split()[0], '| numpy',numpy.__version__,'| pyserial',serial.__version__)"
if ($LASTEXITCODE -ne 0) { throw 'Offline runtime self-check failed.' }
if (-not $CheckOnly) { Write-Host 'Environment only. Choose a specific HEX before connecting a board.' }
