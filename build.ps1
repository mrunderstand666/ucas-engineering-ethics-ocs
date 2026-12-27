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

    $version = & $buildPython -c 'from ocs_bank.bank_server import VERSION; print(VERSION)'
    if ($LASTEXITCODE -ne 0) { throw 'Reading application version failed.' }
    $fileName = "OCS-Local-Question-Bank-v$version-windows-x64.exe"
    $hash = (Get-FileHash -LiteralPath (Join-Path 'dist' $fileName) -Algorithm SHA256).Hash.ToLowerInvariant()
    Set-Content -LiteralPath 'dist\SHA256SUMS.txt' -Value "$hash  $fileName" -Encoding Ascii
    Write-Host "Build complete. See dist/$fileName and dist/SHA256SUMS.txt."
} finally { Pop-Location }
