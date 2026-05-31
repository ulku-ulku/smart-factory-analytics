# Akilli Fabrika - Yerel Baslatma (Windows)
# Docker ve PostgreSQL gerekmez

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "=== Akilli Fabrika Yerel Baslatma ===" -ForegroundColor Cyan

# Sanal ortam
if (-not (Test-Path "venv")) {
    Write-Host "Sanal ortam olusturuluyor..." -ForegroundColor Yellow
    python -m venv venv
}

& ".\venv\Scripts\Activate.ps1"

# Bagimliliklar
Write-Host "Bagimliliklar yukleniyor..." -ForegroundColor Yellow
pip install -q -r requirements-local.txt

# Dizinler
New-Item -ItemType Directory -Force -Path "data", "logs", "models" | Out-Null

# Veritabani ve veri
if (-not (Test-Path "data\fabrika.db")) {
    Write-Host "Veritabani ve ornek veriler olusturuluyor (ilk seferde birkaç dakika surebilir)..." -ForegroundColor Yellow
    python scripts/init_db.py
    python scripts/seed_data.py
    python scripts/train_model.py
} else {
    Write-Host "Veritabani mevcut, atlanıyor." -ForegroundColor Green
}

# API baslat
Write-Host "API baslatiliyor: http://localhost:8000/docs" -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ProjectRoot'; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

Start-Sleep -Seconds 3

# Dashboard baslat
Write-Host "Dashboard baslatiliyor: http://localhost:8501" -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ProjectRoot'; .\venv\Scripts\Activate.ps1; `$env:API_BASE_URL='http://127.0.0.1:8000'; `$env:STREAMLIT_SERVER_HEADLESS='true'; streamlit run dashboard/app.py --server.port 8501 --server.address 127.0.0.1"

Write-Host ""
Write-Host "Hazir!" -ForegroundColor Cyan
Write-Host "  API:       http://localhost:8000/docs"
Write-Host "  Dashboard: http://localhost:8501"
Write-Host ""
Write-Host "Kapatmak icin acilan terminal pencerelerini kapatin." -ForegroundColor Gray
