$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw 'Run python -m venv .venv, then ./.venv/Scripts/python.exe -m pip install -r backend/requirements.lock.txt first.'
}
$apiProcess = Start-Process -FilePath $pythonPath -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--app-dir', 'backend', '--host', '127.0.0.1', '--port', '8000', '--no-access-log') -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
Write-Host "API started (PID $($apiProcess.Id)). Frontend: http://127.0.0.1:5178"
try {
    Push-Location (Join-Path $projectRoot 'frontend')
    npm run dev
} finally {
    Pop-Location
    Stop-Process -Id $apiProcess.Id -ErrorAction SilentlyContinue
}
