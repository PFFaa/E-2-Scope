[CmdletBinding()]
param([ValidateSet("reference","build","release")][string]$Kind, [switch]$CheckOnly, [switch]$CompareOnly, [string]$SerialNumber, [string]$Sha256)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$fw = Join-Path $root 'firmware/flash.ps1'
& $fw -Offline @PSBoundParameters
