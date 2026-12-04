$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Run .\scripts\setup.ps1 first."
}

$env:PYTHONPATH = "src"
$backend = Start-Process -PassThru -NoNewWindow `
    -FilePath ".venv\Scripts\python.exe" `
    -ArgumentList "-m", "uvicorn", "enterprise_data_agent.api.app:app", "--reload", "--port", "8000"

try {
    Push-Location frontend
    if (-not (Test-Path "node_modules")) {
        npm install
    }
    npm run dev
}
finally {
    Pop-Location
    if (-not $backend.HasExited) {
        Stop-Process -Id $backend.Id
    }
}
