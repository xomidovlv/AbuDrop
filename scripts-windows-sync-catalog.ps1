# Downloads ByMykel catalog into PostgreSQL. Needs internet access.
$ErrorActionPreference = "Stop"
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m app.catalog sync --dataset skins_not_grouped
Set-Location ..
