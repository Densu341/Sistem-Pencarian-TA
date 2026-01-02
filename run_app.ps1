$ErrorActionPreference = "Stop"

Write-Host "Checking environment..."
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

Write-Host "Installing dependencies..."
& ".\venv\Scripts\pip" install -r requirements.txt

if (-not (Test-Path "data_ta.xlsx")) {
    Write-Host "Generating dummy data..."
    & ".\venv\Scripts\python" generate_data.py
}

Write-Host "Starting Streamlit App..."
& ".\venv\Scripts\streamlit" run app.py
