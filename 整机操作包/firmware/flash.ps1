[CmdletBinding()]
param([string]$SerialNumber, [string]$Programmer)
$ErrorActionPreference = 'Stop'
$firmwareRoot = $PSScriptRoot
$manifest = (Get-Content -LiteralPath (Join-Path $firmwareRoot 'images/SHA256SUMS') -Raw).Trim()
if ($manifest -notmatch '^([0-9A-Fa-f]{64})\s+e2scope\.hex$') { throw 'Invalid images/SHA256SUMS' }
$expectedHash = $Matches[1]
$imagePath = Join-Path $firmwareRoot 'images/e2scope.hex'
if ((Get-FileHash -LiteralPath $imagePath -Algorithm SHA256).Hash -ne $expectedHash) { throw 'Image SHA256 mismatch.' }
if (-not $Programmer) {
    $cmd = Get-Command STM32_Programmer_CLI.exe -ErrorAction SilentlyContinue
    if ($cmd) { $Programmer = $cmd.Source }
}
if (-not $Programmer) {
    $programs = Get-ChildItem 'C:/ST/STM32CubeIDE*/STM32CubeIDE/plugins/*cubeprogrammer*/tools/bin/STM32_Programmer_CLI.exe' -ErrorAction SilentlyContinue | Sort-Object FullName -Descending
    if ($programs) { $Programmer = @($programs)[0].FullName }
}
if (-not $Programmer) {
    $standalone = Join-Path $env:ProgramFiles 'STMicroelectronics/STM32Cube/STM32CubeProgrammer/bin/STM32_Programmer_CLI.exe'
    if (Test-Path -LiteralPath $standalone) { $Programmer = $standalone }
}
if (-not $Programmer) {
    $offline = Join-Path $firmwareRoot '../tools/offline-flash.ps1'
    if (Test-Path -LiteralPath $offline) {
        & $offline -SerialNumber $SerialNumber
        return
    }
}
if (-not $Programmer -or -not (Test-Path -LiteralPath $Programmer)) { throw 'Install STM32CubeProgrammer or pass -Programmer with its executable path.' }
$arguments = @('-c','port=SWD')
if ($SerialNumber) { $arguments += "sn=$SerialNumber" }
$arguments += @('-d','images/e2scope.hex','-v','-rst')
Push-Location -LiteralPath $firmwareRoot
try {
    & $Programmer @arguments
    if ($LASTEXITCODE -ne 0) { throw "Programmer failed: exit $LASTEXITCODE" }
} finally { Pop-Location }
