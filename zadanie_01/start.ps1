$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $python)) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        throw 'Nie udało się utworzyć środowiska Python 3.12.'
    }

    & $python -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        throw 'Nie udało się zainstalować pakietów.'
    }
}

$keyFile = Join-Path $PSScriptRoot '.secret-key'
if (-not (Test-Path -LiteralPath $keyFile)) {
    & $python -c "import secrets; print(secrets.token_urlsafe(48))" |
        Set-Content -LiteralPath $keyFile
}

$env:SECRET_KEY = (Get-Content -LiteralPath $keyFile -Raw).Trim()
$env:DATABASE_PATH = Join-Path $PSScriptRoot 'app.db'

& $python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000