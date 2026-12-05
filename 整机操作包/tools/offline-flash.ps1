[CmdletBinding()]
param([switch]$CheckOnly, [string]$SerialNumber)
$ErrorActionPreference = 'Stop'
$kit = Split-Path -Parent $PSScriptRoot
$archive = Join-Path $PSScriptRoot 'openocd-win64.zip'
$known = '6bfd3c97135aafef8affc9af1acf34fd0e2b9ca26044506f6abd7f95b7630052'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $known) { throw 'OpenOCD archive hash mismatch.' }
$base = Join-Path $PSScriptRoot 'openocd-cache'
if (-not (Test-Path -LiteralPath $base)) {
    $tempDir = Join-Path $PSScriptRoot ('.openocd-' + [Guid]::NewGuid().ToString('N'))
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($archive, $tempDir)
    [IO.Directory]::Move($tempDir, $base)
}
$bundle = 'tools/openocd-cache/xpack-openocd-0.12.0-7'
$program = Join-Path $kit ($bundle + '/bin/openocd.exe')
$settings = @('-s',($bundle + '/openocd/scripts'),'-f','interface/stlink.cfg','-c','transport select swd','-f','target/stm32h7x_dual_bank.cfg','-c','reset_config srst_only','-c','adapter speed 1800','-c','gdb port disabled','-c','tcl port disabled','-c','telnet port disabled')
if ($SerialNumber) {
    if ($SerialNumber -notmatch '^[a-zA-Z0-9]+$') { throw 'Use the alphanumeric ST-LINK serial number.' }
    $settings += @('-c',("adapter serial " + $SerialNumber))
}
Push-Location -LiteralPath $kit
try {
    if ($CheckOnly) {
        & $program @settings -c 'shutdown'
    } else {
        $sha = ((Get-Content -LiteralPath 'firmware/images/SHA256SUMS' -Raw) -split '\s+')[0]
        if ((Get-FileHash -LiteralPath 'firmware/images/e2scope.hex' -Algorithm SHA256).Hash -ne $sha) { throw 'Firmware image hash mismatch.' }
        & $program @settings -c 'program {firmware/images/e2scope.hex} verify reset exit'
    }
    if ($LASTEXITCODE -ne 0) { throw "OpenOCD failed: exit $LASTEXITCODE. Check CN1, cable, JP2 and the ST-LINK USB driver." }
} finally { Pop-Location }
