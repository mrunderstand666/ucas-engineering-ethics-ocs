param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath '.venv-build\Scripts\python.exe')) {
        & $Python -m venv .venv-build
        if ($LASTEXITCODE -ne 0) { throw 'Creating build environment failed.' }
    }
    $buildPython = Join-Path $PSScriptRoot '.venv-build\Scripts\python.exe'
    & $buildPython -m pip install -r requirements-build.txt
    if ($LASTEXITCODE -ne 0) { throw 'Installing build dependencies failed.' }
    & $buildPython -m PyInstaller --noconfirm OCSLocalBank.spec
    if ($LASTEXITCODE -ne 0) { throw 'Building EXE failed.' }

    $version = & $buildPython -c 'from bank_server import VERSION; print(VERSION)'
    if ($LASTEXITCODE -ne 0) { throw 'Reading application version failed.' }
    $fileName = "OCS-Local-Question-Bank-v$version-windows-x64.exe"
    $exePath = Join-Path 'dist' $fileName
    if (-not (Test-Path -LiteralPath $exePath -PathType Leaf)) { throw "Missing build output: $exePath" }
    Write-Host "Build complete: $exePath"
} finally { Pop-Location }
