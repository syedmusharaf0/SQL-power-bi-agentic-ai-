$ErrorActionPreference = "Stop"

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example. Edit it locally; never commit it."
}

$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v

Push-Location frontend
npm install
npm run build
Pop-Location

Write-Host "Setup complete. Run .\scripts\dev.ps1 to start FastAPI + React."
