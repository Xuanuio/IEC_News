$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

if (Get-Command conda -ErrorAction SilentlyContinue) {
    $condaBase = (conda info --base).Trim()
    $envPython = Join-Path $condaBase "envs\crawl\python.exe"

    if (Test-Path $envPython) {
        & $envPython main.py @args
    }
    else {
        Write-Error "Khong tim thay conda env 'crawl'. Hay chay: .\setup_env.ps1"
    }
}
elseif (Test-Path ".\.venv_crawl\Scripts\python.exe") {
    .\.venv_crawl\Scripts\python.exe main.py @args
}
else {
    Write-Error "Chua co moi truong Python. Hay chay: .\setup_env.ps1"
}
