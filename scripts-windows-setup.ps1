# ABUDROP local setup for Windows 11 (PowerShell). Run from the project root.
# Prerequisites: Python 3.12, Node.js 22 LTS, Docker Desktop (for PostgreSQL/Redis).
$ErrorActionPreference = "Stop"

Write-Host "1/4 Creating .env from .env.example (if missing)..."
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env"; Write-Host "  Created .env - edit it before running." }

Write-Host "2/4 Starting PostgreSQL and Redis via Docker..."
docker compose up -d db redis

Write-Host "3/4 Installing backend dependencies..."
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
Set-Location ..

Write-Host "4/4 Installing frontend dependencies..."
Set-Location frontend
npm install
Set-Location ..
Write-Host "Setup finished. Next: .\scripts-windows-start.ps1"
